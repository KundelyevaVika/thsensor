import sys
import mip
from constants import ALIAS_WIFI
from .base import BaseCommand


class Pip(BaseCommand):
    name = 'pip'
    description = 'Install packages.'

    def __call__(self, params: list, out=sys.stdout) -> None:
        if len(params) != 2 or params[0] != 'install':
            print("Error: Wrong usage.", file=out)
            return

        wifi = self.context.devices.get(ALIAS_WIFI)
        if not wifi or not wifi.isconnected():
            print("Error: Not connected.", file=out)
            return

        pkg = params[1]
        print(f"Installing {pkg}...", file=out)
        try:
            # mip installs from the name of a package
            mip.install(pkg)
            print("Done.", file=out)
        except Exception as e:
            print(f"Error installing {pkg}: {e}", file=out)