from .base import BaseState
from constants import ALIAS_DIAG_LED, ALIAS_SERIAL
from commands.version import Version
from commands.devices import Devices
from commands.uptime import Uptime
from commands.reset import Reset
from commands.measure import Measure
from commands.commands import Commands
from commands.help import Help
from commands.net import Net
from commands.pip import Pip
from commands.rtc import RTC
from commands.settings import SettingsCmd
from commands.mqtt import MQTT


class ServiceTerminal(BaseState):
    def enter(self):
        self.led = self.context.devices.get(ALIAS_DIAG_LED)
        if self.led:
            self.led.color((5, 5, 5))

        self.serial = self.context.devices.get(ALIAS_SERIAL)

        # register commands in parser
        parser = self.context.parser
        parser.register(Version(self.context))
        parser.register(Devices(self.context))
        parser.register(Uptime(self.context))
        parser.register(Reset(self.context))
        parser.register(Measure(self.context))
        parser.register(Commands(self.context))
        parser.register(Help(self.context))
        parser.register(Net(self.context))
        parser.register(Pip(self.context))
        parser.register(RTC(self.context))
        parser.register(SettingsCmd(self.context))
        parser.register(MQTT(self.context))

    def exec(self):
        print('\r\n# Welcome to Service Terminal', file=self.serial)

        while True:
            # read from uart
            line = self.serial.input('> ').strip()
            if line == '':
                continue

            # parse str
            cmd, params = self.context.parser.parse(line)

            # execute cmd (received command)
            # print back in uart (out=)
            cmd(params, out=self.serial)

    def exit(self):
        if self.led:
            self.led.off()