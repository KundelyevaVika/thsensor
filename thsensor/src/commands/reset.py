import machine
import sys
from .base import BaseCommand
from constants import ALIAS_SERVICE_BTN
from states.factory_reset import FactoryReset


class Reset(BaseCommand):
    name = 'reset'
    description = 'Reset the device or restore factory settings.'
    usage = (
        ('reset soft', 'Soft reset.'),
        ('reset hard', 'Hard reset.'),
        ('reset factory', 'Restore factory settings.'),
    )

    def __call__(self, params: list, out=sys.stdout) -> None:
        if len(params) != 1 or params[0] not in ('soft', 'hard', 'factory'):
            print('Error: Wrong usage.', file=out)
            print(f"Type 'help {self.name}' for usage.", file=out)
            return

        btn = self.context.devices.get(ALIAS_SERVICE_BTN)
        if btn.is_pressed():
            print('SVC_PIN is still grounded, disconnect it first.', file=out)
            return

        if params[0] == 'soft':
            machine.soft_reset()
        elif params[0] == 'hard':
            machine.reset()
        # if 'factory', then factory reset from factory_reset state
        else:
            print('Restoring factory settings...', file=out)
            FactoryReset(self.context).exec()