import sys

from constants import ALIAS_POWER, ALIAS_WIFI
from exceptions import UsageError, ExecutionError
from .base import BaseCommand


class Power(BaseCommand):
    name = 'power'
    description = 'Show power source and battery voltage.'
    usage = (
        ('power stat', 'Show power source and battery voltage.'),
    )

    # operation: returns data, prints nothing
    def stat(self) -> dict:
        # voltage measurement uses pins shared with WiFi -> not allowed while WiFi is on
        if self.context.devices.get(ALIAS_WIFI).active():
            raise ExecutionError('Can not measure voltage while WiFi is active, '
                                 'run "net deactivate" first.')
        power = self.context.devices.get(ALIAS_POWER)
        return {
            'source': power.power_source(),
            'voltage': round(power.battery_voltage(), 2),
        }

    def __call__(self, params: list, out=sys.stdout) -> None:
        if len(params) != 1 or params[0] != 'stat':
            raise UsageError('Wrong usage.')
        s = self.stat()
        print(f"Source  : {s['source']}", file=out)
        print(f"Voltage : {s['voltage']} V", file=out)