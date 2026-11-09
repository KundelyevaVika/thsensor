import sys
from .base import BaseCommand


class Commands(BaseCommand):
    name = 'commands'
    description = 'Show list of available commands.'

    def list(self) -> list:
        return [(cmd.name, cmd.description) for cmd in self.context.parser]

    def __call__(self, params: list, out=sys.stdout) -> None:
        print('List of available commands:', file=out)
        # go through all commands in parser
        for name, description in self.list():
            print(f'  {name:<12} {description}', file=out)
