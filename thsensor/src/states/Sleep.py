from states.base import BaseState
from constants import (ALIAS_DIAG_LED)


class Sleep(BaseState):

    def enter(self):
        print(">> Entering state SLEEP")
        pass

    def exit(self):
        print(">> Exiting state SLEEP")
        pass

    def exec(self):
        # self.context.diode.fill((0, 0, 0))
        # self.context.diode.write()
        led = self.context.devices.get(ALIAS_DIAG_LED)
        led.off()
        return None