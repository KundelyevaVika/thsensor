from constants import ALIAS_DIAG_LED, ALIAS_SERIAL
from .base import BaseState
from commands.version import Version
from commands.devices import Devices
from commands.uptime import Uptime
from commands.reset import Reset
from commands.commands import Commands
from commands.help import Help
from commands.settings import Settings
from commands.net import Net
from commands.pip import Pip
from commands.exit import Exit


class ServiceTerminal(BaseState):

    def enter(self):
        self.led = self.context.devices.get(ALIAS_DIAG_LED)
        self.led.color((5, 5, 5))
        self.serial = self.context.devices.get(ALIAS_SERIAL)

        parser = self.context.parser
        parser.register(Version(self.context))
        parser.register(Devices(self.context))
        parser.register(Uptime(self.context))
        parser.register(Reset(self.context))
        parser.register(Commands(self.context))
        parser.register(Help(self.context))
        parser.register(Settings(self.context))
        parser.register(Net(self.context))
        parser.register(Pip(self.context))
        parser.register(Exit(self.context))

    def exec(self):
        while True:
            line = self.serial.input('> ').strip()
            cmd, params = self.context.parser.parse(line)
            # calls function parser found thanks to __call__()
            # cmd(params, self.serial)

            # to catch exit
            next_state = cmd(params, self.serial)
            if isinstance(next_state, BaseState):
                return next_state

    def exit(self):
        self.led.off()