import sys
import time
from .base import BaseCommand

class Uptime(BaseCommand):
    name = 'uptime'
    description = 'Show time elapsed since last restart.'

    def __call__(self, params: list, out=sys.stdout) -> None:
        # subtract all time before starting from all time till now
        elapsed_ms = time.ticks_diff(time.ticks_ms(), self.context.started_at)
        total_seconds = elapsed_ms // 1000
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        seconds = total_seconds % 60

        print(f"Uptime: {hours:02d}:{minutes:02d}:{seconds:02d}", file=out)