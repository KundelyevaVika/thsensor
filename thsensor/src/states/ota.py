import json
from time import ticks_ms, ticks_diff, sleep_ms

from commands.mqtt import MQTT
from commands.rtc import RTC
from commands.settings import Settings as SettingsCommand
from exceptions import MQTTError
from models.base import BaseModel
from models.result import Result
from models.settings import Settings
from .base import BaseState
from .disconnect_network import DisconnectNetwork
from commands.blink import Blink
from commands.devices import Devices
from commands.measure import Measure
from commands.uptime import Uptime
from commands.version import Version
from parser import Parser

# how long to wait for retained messages after subscribing
CHECK_DURATION = 1000  # ms

# sections that can't be changed remotely:
# wrong wifi/mqtt = device loses connection and can't be fixed remotely anymore,
# ap/admin = passwords, must not be changed by anyone who can publish to the broker
FORBIDDEN_SECTIONS = ('wifi', 'mqtt', 'ap', 'admin')
ALLOWED_COMMANDS = (Blink, Measure, Version, Uptime, Devices)


# find the place of the setting in the tree, e.g. "ntp.server" -> (settings.ntp, 'server')
def resolve(settings: Settings, key: str) -> tuple:
    parent, name, node = None, None, settings
    for part in key.split('.'):
        # __fields__ instead of hasattr -> methods (e.g. base_topic) are not settings
        if not isinstance(node, BaseModel) or part not in node.__class__.__fields__:
            raise ValueError(f'Unknown setting "{key}".')
        parent, name, node = node, part, getattr(node, part)
    return parent, name


# OTA = Over The Air: device receives settings and commands through MQTT
class OTA(BaseState):
    def enter(self):
        self.mqtt = MQTT(self.context)
        base = self.context.settings.base_topic()
        self.topic_set = f'{base}/set'
        self.topic_cmd = f'{base}/cmd'
        # results waiting to be published from exec() (QoS 1 not allowed in on_message)
        self.pending = []

        client = self.context.mqtt
        if client is None:
            return
        # callback FIRST - retained messages can arrive right after subscribe
        client.set_callback(self.on_message)
        client.subscribe(self.topic_set)
        client.subscribe(self.topic_cmd)

    # ---------- operations ----------
    def update_settings(self, changes) -> None:
        if not isinstance(changes, dict):
            raise ValueError('Message is not a valid JSON object.')

        # work on a COPY -> if anything fails, current settings stay untouched (all or nothing)
        new = Settings(**self.context.settings.model_dump())

        for key, value in changes.items():
            if key.split('.')[0] in FORBIDDEN_SECTIONS:
                raise ValueError(f'Setting "{key}" can not be changed remotely.')
            parent, name = resolve(new, key)
            # whole section (e.g. "ntp": {...}) is not allowed, only single values
            if isinstance(getattr(parent, name), BaseModel) or isinstance(value, dict):
                raise ValueError(f'"{key}" is a section, not a value.')
            try:
                # BaseModel checks the type and runs validators here
                setattr(parent, name, value)
            except ValueError as ex:
                raise ValueError(f'Setting "{key}": {ex}')

        # everything OK -> use new settings and save them to file
        self.context.settings = new
        SettingsCommand(self.context).save()

    def run_commands(self, commands) -> None:
        if not isinstance(commands, list) or \
                not all(isinstance(line, str) for line in commands):
            raise ValueError('Message is not a valid JSON array of strings.')

        # own parser with ALLOWED commands only (the terminal's parser is empty in normal run)
        parser = Parser()
        for command in ALLOWED_COMMANDS:
            parser.register(command(self.context))

        # 1. check ALL commands first -> if one is forbidden, run none
        parsed = []
        for line in commands:
            cmd, params = parser.parse(line)
            # Empty/UnknownCommand = not in whitelist
            if not isinstance(cmd, ALLOWED_COMMANDS):
                name = line.split()[0] if line.strip() else line
                raise ValueError(f'Command "{name}" can not be run remotely.')
            parsed.append((line, cmd, params))

        # 2. run them in order, stop at the first failure
        for line, cmd, params in parsed:
            try:
                cmd(params)
            except Exception as ex:
                raise ValueError(f'Command "{line}" failed: {ex}')

    # ---------- receiving ----------
    # called by umqtt from check_msg() for every received message
    # called by umqtt from check_msg() for every received message
    def on_message(self, topic: bytes, message: bytes):
        topic = topic.decode()
        # empty message = our own "clear" came back from broker -> ignore
        if not message:
            return
        print(f'{topic}: {message.decode()}')

        # remove the message from broker FIRST (success or not),
        # so a bad message can't be processed again after every wake-up
        try:
            self.mqtt.clear(topic)
        except MQTTError as ex:
            print(f'Message not cleared: {ex}')

        # which operation processes which topic
        handlers = {
            self.topic_set: self.update_settings,
            self.topic_cmd: self.run_commands,
        }
        handler = handlers.get(topic)
        if handler is None:
            return

        errors = []
        try:
            handler(json.loads(message))
            print('Done.')
        except Exception as ex:
            # catch everything -> bad message must not crash the device
            errors.append(str(ex))
            print(f'Failed: {ex}')

        # don't publish here (QoS 1), only remember it -> exec() sends it
        result = Result(dt=RTC(self.context).now(), errors=errors)
        self.pending.append((f'{topic}/result', result.model_dump()))

    def exec(self):
        client = self.context.mqtt
        if client is None:
            return DisconnectNetwork(self.context)

        start = ticks_ms()
        try:
            while ticks_diff(ticks_ms(), start) < CHECK_DURATION:
                # check_msg() doesn't block: if a message is waiting, it calls on_message
                client.check_msg()
                self.context.feed()
                sleep_ms(50)
        except OSError as ex:
            print(f'Receiving messages failed: {ex}')

        # publish results now - outside of on_message, QoS 1 is OK here
        for topic, result in self.pending:
            try:
                self.mqtt.pub(topic, result, retain=True, qos=1)
            except MQTTError as ex:
                print(f'Result not published: {ex}')

        return DisconnectNetwork(self.context)

    def exit(self):
        client = self.context.mqtt
        if client is None:
            return
        try:
            client.unsubscribe(self.topic_set)
            client.unsubscribe(self.topic_cmd)
        except OSError as ex:
            print(f'Unsubscribe failed: {ex}')