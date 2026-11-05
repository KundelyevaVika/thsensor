import sys
import machine
from .base import BaseCommand


class Reset(BaseCommand):
    name = 'reset'
    description = 'Reset the device (soft or hard).'

    usage = (
        ('reset soft', 'Soft reset.'),
        ('reset hard', 'Hard reset.'),
    )

    def __call__(self, params: list, out=sys.stdout) -> None:
        if not params:
            print("Error: Specify 'soft' or 'hard'.", file=out)
            return

        mode = params[0]
        if mode == 'soft':
            # soft reset
            print("Performing soft reset...", file=out)
            machine.soft_reset()
        elif mode == 'hard':
            # hard reset
            print("Performing hard reset...", file=out)
            machine.reset()
        else:
            print("Error: Unknown reset mode.", file=out)