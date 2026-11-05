import sys
from .base import BaseCommand

class Devices(BaseCommand):
    name = 'devices'
    description = 'List registered devices.'

    def __call__(self, params: list, out=sys.stdout) -> None:
        # manager has iterator
        for i, device in enumerate(self.context.devices):
            info = device.info()
            print(f"[{i}] {info['name']} ({', '.join(info['aliases'])})", file=out)
            print(f"  description : {info['description']}", file=out)
            # print pins
            pins_str = ', '.join([f"{k}={v}" for k, v in info['pins'].items()])
            print(f"  pins        : {pins_str}", file=out)
            # print mixins
            print(f"  capabilities: {', '.join(info['capabilities'])}", file=out)