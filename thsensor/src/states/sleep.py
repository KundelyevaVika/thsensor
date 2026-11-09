from constants import ALIAS_DIAG_LED
from .base import BaseState


class Sleep(BaseState):
    def enter(self):
        pass

    def exec(self):
        # turn off diode
        self.context.devices.get(ALIAS_DIAG_LED).off()
        # end of state machine
        return None

    def exit(self):
        pass
