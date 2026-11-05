import sys
from version import VERSION, BUILD_DATE, BOARD
from .base import BaseCommand

class Version(BaseCommand):
    name = 'version'
    description = 'Show firmware version.'

    # out= - send to output obj (uart)
    # call class as a function
    def __call__(self, params: list, out=sys.stdout) -> None:
        print(f'Version   : {VERSION}', file=out)
        print(f'Build date: {BUILD_DATE}', file=out)
        print(f'Board     : {BOARD}', file=out)