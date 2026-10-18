import sys
from .base import BaseCommand
from constants import ALIAS_WIFI


class Pip(BaseCommand):
    name = 'pip'
    description = 'Install packages.'

    def __call__(self, params: list, out=sys.stdout) -> None:
        if len(params) != 2 or params[0] != 'install':
            print('Error: Wrong usage.', file=out)
            return

        # need wifi to install packages
        wifi = self.context.devices.get(ALIAS_WIFI)
        if wifi is None or not wifi.isconnected():
            print('Error: Not connected.', file=out)
            return

        # take package name
        package = params[1]
        print(f'Installing {package}...', file=out)

        try:
            import mip
            mip.install(package)
        except Exception as error:
            print(f'Error: {error}', file=out)
            return

        print('Done.', file=out)