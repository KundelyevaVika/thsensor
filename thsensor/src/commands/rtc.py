import sys
import time

import machine

from constants import ALIAS_RTC, ALIAS_WIFI
from exceptions import NetworkError
from .base import BaseCommand


def parse_iso(text: str) -> tuple:
    error = ValueError(f'Invalid date and time "{text}", expected YYYY-MM-DDTHH:MM:SSZ.')
    if len(text) != 20 or text[4] != '-' or text[7] != '-' or text[10] != 'T' \
            or text[13] != ':' or text[16] != ':' or text[19] != 'Z':
        raise error
    try:
        y, mo, d = int(text[0:4]), int(text[5:7]), int(text[8:10])
        h, mi, s = int(text[11:13]), int(text[14:16]), int(text[17:19])
    except ValueError:
        raise error

    try:
        # normalized is needed only to take the weekday
        # mktime can transform data out of range (f.e. 32st January) into normal one
        normalized = time.gmtime(time.mktime((y, mo, d, h, mi, s, 0, 0)))
    except (ValueError, OverflowError):
        raise error
    # if data is out of range or not normal
    if tuple(normalized[:6]) != (y, mo, d, h, mi, s):
        raise error
    weekday = normalized[6]
    return (y, mo, d, weekday, h, mi, s, 0)

# format tuple into date
def format_iso(dt: tuple) -> str:
    y, mo, d, _, h, mi, s, _ = dt
    return f'{y:04d}-{mo:02d}-{d:02d}T{h:02d}:{mi:02d}:{s:02d}Z'


class RTC(BaseCommand):
    name = 'rtc'
    description = 'Manage real-time clock.'
    usage = (
        ('rtc now', 'Show time of the RTC module.'),
        ('rtc set <YYYY-MM-DDTHH:MM:SSZ>', 'Set time.'),
        ('rtc sync', 'Synchronize time using NTP.'),
    )

    def _clock(self):
        return self.context.devices.get(ALIAS_RTC)

    # copy time from rtc to pico
    def restore(self) -> None:
        machine.RTC().datetime(self._clock().datetime())

    def now(self) -> str:
        return format_iso(self._clock().datetime())

    def set(self, text: str) -> str:
        # user enters without a weekday
        dt = parse_iso(text)
        self._clock().datetime(dt)
        machine.RTC().datetime(dt)
        return format_iso(dt)

    # get time online from server
    def sync(self) -> None:
        import ntptime
        if not self.context.devices.get(ALIAS_WIFI).isconnected():
            raise NetworkError('Not connected to network.')

        settings = self.context.settings
        ntptime.host = settings.ntp.server if settings is not None else 'ntp.tuke.sk'
        try:
            # connects to ntp server as a client and asks for time
            ntptime.settime()
        except OSError as ex:
            raise NetworkError(f'NTP server {ntptime.host} not responding ({ex}).')

        self._clock().datetime(machine.RTC().datetime())


    def __call__(self, params: list, out=sys.stdout) -> None:
        if not params:
            print('Error: Wrong usage.', file=out)
            return
        sub, args = params[0], params[1:]

        if sub == 'now' and not args:
            print(self.now(), file=out)
        elif sub == 'set' and len(args) == 1:
            try:
                print(self.set(args[0]), file=out)
            except ValueError as ex:
                print(f'Error: {ex}', file=out)
        elif sub == 'sync' and not args:
            try:
                self.sync()
                print(self.now(), file=out)
            except NetworkError as ex:
                print(f'Error: {ex}', file=out)
        else:
            print('Error: Wrong usage.', file=out)
