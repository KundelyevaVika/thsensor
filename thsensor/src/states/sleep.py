from .base import BaseState
from constants import ALIAS_DIAG_LED

class Sleep(BaseState):
    def exec(self):
        led = self.context.devices.get(ALIAS_DIAG_LED)
        if led:
            led.off()
        return None