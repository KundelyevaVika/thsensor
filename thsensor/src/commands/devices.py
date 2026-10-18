import sys
from .base import BaseCommand


class Devices(BaseCommand):
    name = 'devices'
    description = 'List registered devices.'

    def __call__(self, params: list, out=sys.stdout) -> None:
        # in each device print its description
        for i, device in enumerate(self.context.devices):
            info = device.info()
            # join glues parts in one str
            aliases = ', '.join(info['aliases'])
            pins = ', '.join(f'{k}={v}' for k, v in info['pins'].items())
            capabilities = ', '.join(info['capabilities'])

            print(f"[{i}] {info['name']} ({aliases})", file=out)
            print(f"  description : {info['description']}", file=out)
            print(f"  pins        : {pins}", file=out)
            print(f"  capabilities: {capabilities}", file=out)