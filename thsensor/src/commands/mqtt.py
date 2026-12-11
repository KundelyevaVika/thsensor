import json
import sys

from constants import ALIAS_WIFI, MQTT_KEEPALIVE
from exceptions import NetworkError, MQTTError
from identity import DEVICE_ID
from models.status import Status
from .base import BaseCommand
import gc

# max. time (s) for every socket operation while connecting; without it an unreachable
# broker blocks for tens of seconds and the watchdog (16 s) resets the device
CONNECT_TIMEOUT = 5


class MQTT(BaseCommand):
    name = 'mqtt'
    description = 'Manage MQTT client.'
    usage = (
        ('mqtt connect', 'Connect to broker from settings.'),
        ('mqtt disconnect', 'Disconnect from broker.'),
        ('mqtt pub <topic> <json>', 'Publish JSON message.'),
        ('mqtt clear <topic>', 'Remove retained message from topic.'),
    )

    def connect(self) -> None:
        # TLS handshake needs a big continuous block of RAM -> free memory first
        gc.collect()
        from umqtt.simple import MQTTClient, MQTTException

        if not self.context.devices.get(ALIAS_WIFI).isconnected():
            raise NetworkError('Not connected to network.')
        if self.context.mqtt is not None:
            raise MQTTError('Already connected to broker.')

        settings = self.context.settings
        cfg = settings.mqtt
        if cfg.broker is None:
            raise MQTTError('MQTT broker is not configured.')

        ssl_ctx = False
        if cfg.tls:
            import ssl
            # TLS - Transport Layer Security
            ssl_ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
            # отключает проверку сертификата сервера
            ssl_ctx.verify_mode = ssl.CERT_NONE

        client = MQTTClient(
            client_id=DEVICE_ID,
            server=cfg.broker,
            port=cfg.port,
            user=cfg.username,
            password=cfg.password,
            keepalive=MQTT_KEEPALIVE,
            ssl=ssl_ctx,
        )

        # set last will
        will = Status(dt=None, status='offline').model_dump()
        client.set_last_will(f'{settings.base_topic()}/status',
                             json.dumps(will), retain=True, qos=1)

        try:
            client.connect(timeout=CONNECT_TIMEOUT)
        except MQTTException as ex:
            raise MQTTError(f'Broker refused connection (code {ex}).')
        except OSError as ex:
            raise MQTTError(f'Broker {cfg.broker}:{cfg.port} unreachable ({ex}).')

        self.context.mqtt = client

    def disconnect(self) -> None:
        client = self.context.mqtt
        if client is None:
            raise MQTTError('Not connected to broker.')
        self.context.mqtt = None          # aj pri chybe
        try:
            client.disconnect()
        except OSError as ex:
            raise MQTTError(f'Disconnect failed ({ex}).')

    # publish message
    def pub(self, topic: str, message: dict, retain: bool = False, qos: int = 0) -> None:
        if qos not in (0, 1):
            # QoS - Quality of Service - guarantee of broker receiving message
            # 0 - no confirmation of receiving
            # 1 - one confirmation of receiving
            raise ValueError('QoS must be 0 or 1.')
        client = self.context.mqtt
        if client is None:
            raise MQTTError('Not connected to broker.')
        try:
            client.publish(topic, json.dumps(message), retain, qos)
        except OSError as ex:
            raise MQTTError(f'Publish failed ({ex}).')

    # remove retained message from the topic
    # empty message + retain=True -> broker deletes the stored message
    def clear(self, topic: str) -> None:
        client = self.context.mqtt
        if client is None:
            raise MQTTError('Not connected to broker.')
        try:
            # qos 0 -> doesn't wait for answer -> can be called from on_message
            client.publish(topic, b'', True, 0)
        except OSError as ex:
            raise MQTTError(f'Clear failed ({ex}).')


    def __call__(self, params: list, out=sys.stdout) -> None:
        if not params:
            print('Error: Wrong usage.', file=out)
            return
        sub, args = params[0], params[1:]

        if sub == 'connect' and not args:
            if not self.context.devices.get(ALIAS_WIFI).isconnected():
                print('Error: Not connected to network.', file=out)
                return
            if self.context.mqtt is None:
                print(f'Connecting to {self.context.settings.mqtt.broker}...', file=out)
            try:
                self.connect()
                print('Connected.', file=out)
            except (NetworkError, MQTTError) as ex:
                print(f'Error: {ex}', file=out)

        elif sub == 'disconnect' and not args:
            try:
                self.disconnect()
                print('Disconnected.', file=out)
            except MQTTError as ex:
                print(f'Error: {ex}', file=out)

        elif sub == 'pub':
            if len(args) < 2:
                print('Error: Wrong usage.', file=out)
                return
            topic = args[0]
            try:
                # convert Python list to json message
                message = json.loads(' '.join(args[1:]))
                if not isinstance(message, dict):
                    raise ValueError
            except ValueError:
                print('Error: Message is not a valid JSON object.', file=out)
                return
            try:
                self.pub(topic, message)
                print(f'Published to {topic}.', file=out)
            except MQTTError as ex:
                print(f'Error: {ex}', file=out)

        elif sub == 'clear':
            if len(args) != 1:
                print('Error: Wrong usage.', file=out)
                return
            try:
                self.clear(args[0])
                print(f'Cleared {args[0]}.', file=out)
            except MQTTError as ex:
                print(f'Error: {ex}', file=out)

        else:
            print('Error: Wrong usage.', file=out)
