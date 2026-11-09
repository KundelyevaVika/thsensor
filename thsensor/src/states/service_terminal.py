from commands.ap import AP
from commands.commands import Commands
from commands.devices import Devices
from commands.help import Help
from commands.measure import Measure
from commands.mqtt import MQTT
from commands.net import Net
from commands.pip import Pip
from commands.reset import Reset
from commands.rtc import RTC
from commands.settings import Settings
from commands.uptime import Uptime
from commands.version import Version
from constants import ALIAS_DIAG_LED, ALIAS_SERIAL
from models.settings import Settings as SettingsModel
from .base import BaseState

SERVICE_COLOR = (5, 5, 5)


class ServiceTerminal(BaseState):
    def enter(self):
        self.context.devices.get(ALIAS_DIAG_LED).color(SERVICE_COLOR)
        self.serial = self.context.devices.get(ALIAS_SERIAL)

        if self.context.settings is None:
            try:
                Settings(self.context).load()
            except Exception as ex:
                print(f'Settings not loaded: {ex}')
                # go to terminal before reading settings file, so create empty Settings object
                self.context.settings = SettingsModel()

        parser = self.context.parser
        # register and parse all commands
        for command in (Version, Devices, Uptime, Reset, Measure, Commands, Help,  # lab 3
                        Settings, Net, RTC, Pip,                                   # lab 4
                        MQTT,                                                      # lab 5
                        AP):                                                       # lab 6
            parser.register(command(self.context))

    def exec(self):
        print('# Welcome to Service Terminal', file=self.serial)
        # infinite loop - can't exit terminal
        while True:
            line = self.serial.input('> ').strip()
            cmd, params = self.context.parser.parse(line)
            try:
                cmd(params, self.serial)
            except Exception as ex:
                print(f'Error: {ex}', file=self.serial)

    def exit(self):
        self.context.devices.get(ALIAS_DIAG_LED).off()
