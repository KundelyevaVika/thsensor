from version import VERSION, BUILD_DATE, BOARD
from .base import BaseCommand
import sys


class Version(BaseCommand):
    name = 'version'
    description = 'Show firmware version.'

    # call() to call class as a func
    # params - what user entered
    # : list - clue for programmer
    # -> None - clue for programmer that func returns nothing
    def __call__(self, params: list, out=sys.stdout) -> None:
        print(f'Version   : {VERSION}', file=out)
        print(f'Build date: {BUILD_DATE}', file=out)
        print(f'Board     : {BOARD}', file=out)