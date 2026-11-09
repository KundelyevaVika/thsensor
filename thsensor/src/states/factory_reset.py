import os

import machine

from constants import SETTINGS_FILE
from .base import BaseState


class FactoryReset(BaseState):
    def enter(self):
        pass

    def exec(self):
        try:
            os.remove(SETTINGS_FILE)
        except OSError:
            # if file already doesn't exist
            pass

        machine.reset()

    def exit(self):
        pass
