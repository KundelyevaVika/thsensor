import sys

from .base import BaseCommand


class Devices(BaseCommand):
    name = 'devices'
    description = 'List registered devices.'

    def list(self) -> list:
        return [device.info() for device in self.context.devices]

    def __call__(self, params: list, out=sys.stdout) -> None:
        # go through all devices in manager
        for i, info in enumerate(self.list()):
            pins = ', '.join(f'{k}={v}' for k, v in info['pins'].items())
            print(f"[{i}] {info['name']} ({', '.join(info['aliases'])})", file=out)
            print(f"  description : {info['description']}", file=out)
            print(f"  pins        : {pins}", file=out)
            print(f"  capabilities: {', '.join(info['capabilities'])}", file=out)
