import sys
from .base import BaseCommand

class Commands(BaseCommand):
    name = 'commands'
    description = 'Show list of available commands.'

    def __call__(self, params: list, out=sys.stdout) -> None:
        print("List of available commands:", file=out)
        # parser is iterable
        for cmd in self.context.parser:
            print(f"  {cmd.name:<12} {cmd.description}", file=out)