import sys

from .base import BaseCommand
from states.Sleep import Sleep


class Exit(BaseCommand):
    name = 'exit'
    description = 'Exit the Service Terminal.'
    usage = (
        ('exit', 'Exit the Service Terminal.'),
    )

    def __call__(self, params: list, out=sys.stdout):
        if params:
            print('Error: Wrong usage.', file=out)
            return

        print('Exiting Service Terminal...', file=out)
        return Sleep(self.context)