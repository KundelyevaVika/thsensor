import sys

from version import VERSION, BUILD_DATE, BOARD

from .base import BaseCommand


class Version(BaseCommand):
    name = 'version'
    description = 'Show firmware version.'

    def get(self) -> dict:
        return {'version': VERSION, 'build_date': BUILD_DATE, 'board': BOARD}

    def __call__(self, params: list, out=sys.stdout) -> None:
        v = self.get()
        print(f"Version   : {v['version']}", file=out)
        print(f"Build date: {v['build_date']}", file=out)
        print(f"Board     : {v['board']}", file=out)
