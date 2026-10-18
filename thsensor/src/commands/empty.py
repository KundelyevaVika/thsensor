import sys

from .base import BaseCommand


class EmptyCommand(BaseCommand):
    """Null Object returned by the parser for an empty line. Does nothing."""

    name = ''
    description = 'Does nothing.'

    def __call__(self, params: list, out=sys.stdout) -> None:
        pass
