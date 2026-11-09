import os
import sys

import machine

from constants import ALIAS_SERVICE_BTN, SETTINGS_FILE
from .base import BaseCommand


class Reset(BaseCommand):
    name = 'reset'
    description = 'Reset the device (soft or hard).'
    usage = (
        ('reset soft', 'Soft reset.'),
        ('reset hard', 'Hard reset.'),
        ('reset factory', 'Delete settings and restart (factory reset).'),
    )

    def soft(self):
        machine.soft_reset()

    def hard(self):
        machine.reset()

    def factory(self):
        try:
            os.remove(SETTINGS_FILE)
        except OSError:
            pass
        machine.reset()

    def __call__(self, params: list, out=sys.stdout) -> None:
        if len(params) != 1 or params[0] not in ('soft', 'hard', 'factory'):
            print('Error: Wrong usage.', file=out)
            print(f"Type 'help {self.name}' for usage.", file=out)
            return

        if self.context.devices.get(ALIAS_SERVICE_BTN).is_pressed():
            print('SVC_PIN is still grounded, disconnect it first.', file=out)
            return

        getattr(self, params[0])()
