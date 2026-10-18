from time import ticks_ms, ticks_diff
from .base import BaseCommand
import sys


class Uptime(BaseCommand):
    name = 'uptime'
    description = 'Show time elapsed since last restart.'

    def __call__(self, params: list, out=sys.stdout) -> None:
        # check how much time program is running
        # started_at is the same ticks_ms() (initiated in context.py), but because
        # ticks_ms() doesn't reset to 0 after soft reset, we need to subtract
        elapsed = ticks_diff(ticks_ms(), self.context.started_at)
        # divides by 1000 to int
        seconds = elapsed // 1000
        minutes = seconds // 60
        hours = minutes // 60
        days = hours // 24
        seconds %= 60
        minutes %= 60
        hours %= 24
        day_word = 'day' if days == 1 else 'days'
        print(f'up {days} {day_word}, {hours:02d}:{minutes:02d}:{seconds:02d}', file=out)