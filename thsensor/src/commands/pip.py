import sys

from constants import ALIAS_WIFI
from .base import BaseCommand


class Pip(BaseCommand):
    name = 'pip'
    description = 'Install packages.'
    usage = (
        ('pip install <package>', 'Install package using mip.'),
    )

    def install(self, package: str) -> None:
        import mip
        mip.install(package)

    def __call__(self, params: list, out=sys.stdout) -> None:
        if len(params) != 2 or params[0] != 'install':
            print('Error: Wrong usage.', file=out)
            return
        if not self.context.devices.get(ALIAS_WIFI).isconnected():
            print('Error: Not connected.', file=out)
            return

        print(f'Installing {params[1]}...', file=out)
        try:
            self.install(params[1])
            print('Done.', file=out)
        except Exception as ex:
            print(f'Error: {ex}', file=out)
