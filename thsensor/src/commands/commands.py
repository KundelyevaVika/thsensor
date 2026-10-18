import sys
from .base import BaseCommand


class Commands(BaseCommand):
    name = 'commands'
    description = 'Show list of available commands.'

    def __call__(self, params: list, out=sys.stdout) -> None:
        print('List of available commands:', file=out)
        # parser has iterator
        for cmd in self.context.parser:
            # <12 aligns the name to the left within a 12-character-wide field
            print(f'  {cmd.name:<12} {cmd.description}', file=out)