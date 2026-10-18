import sys

from .base import BaseCommand


class UnknownCommand(BaseCommand):
    """Null Object returned by the parser for a command missing in the registry."""

    name = '?'
    description = 'Report an unknown command.'

    def __init__(self, context, command: str):
        """
        Args:
            context: The shared application context.
            command: Name of the unknown command as typed by the user.
        """
        super().__init__(context)
        self.command = command

    def __call__(self, params: list, out=sys.stdout) -> None:
        print(f'Unknown command: {self.command}', file=out)
