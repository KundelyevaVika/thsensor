import sys
from time import ticks_ms, ticks_diff

from .base import BaseCommand


class Uptime(BaseCommand):
    name = 'uptime'
    description = 'Show time elapsed since last restart.'

    def get(self) -> int:
        # diff between all time until now and all time until beginning of program
        return ticks_diff(ticks_ms(), self.context.started_at)

    def __call__(self, params: list, out=sys.stdout) -> None:
        ms = self.get()
        s = ms // 1000
        days, s = divmod(s, 86400)
        hours, s = divmod(s, 3600)
        minutes, s = divmod(s, 60)
        print(f'up {days} days, {hours:02d}:{minutes:02d}:{s:02d} ({ms} ms)', file=out)
