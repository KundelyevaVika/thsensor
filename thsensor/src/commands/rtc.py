import sys
import time
import machine
import ntptime
from constants import ALIAS_RTC
from .base import BaseCommand


class RTC(BaseCommand):
    name = 'rtc'
    description = 'Manage real-time clock.'

    # init state calls this func
    def restore(self):
        hw_rtc = self.context.devices.get(ALIAS_RTC)
        if hw_rtc:
            # read time from rtc
            dt = hw_rtc.datetime()
            # rewrite time in pico
            machine.RTC().datetime(dt)

    def now(self):
        t = time.gmtime()
        return f"{t[0]:04d}-{t[1]:02d}-{t[2]:02d}T{t[3]:02d}:{t[4]:02d}:{t[5]:02d}Z"

    def set(self, dt_str):
        try:
            # parse given str
            date_part, time_part = dt_str[:-1].split('T')
            y, m, d = map(int, date_part.split('-'))
            h, min, s = map(int, time_part.split(':'))

            # get weekday
            t_tuple = (y, m, d, h, min, s, 0, 0)
            timestamp = time.mktime(t_tuple)
            weekday = time.gmtime(timestamp)[6]

            # set time in pico
            new_dt = (y, m, d, weekday, h, min, s, 0)
            machine.RTC().datetime(new_dt)

            # set time in rtc
            hw_rtc = self.context.devices.get(ALIAS_RTC)
            if hw_rtc:
                hw_rtc.datetime(new_dt)

            return self.now()
        except Exception:
            raise ValueError(f'Invalid date and time "{dt_str}", expected YYYY-MM-DDTHH:MM:SSZ.')

    def sync(self):
        wifi = self.context.devices.get('wifi')
        if not wifi or not wifi.isconnected():
            raise Exception("Not connected to network.")

        try:
            # get time from server
            ntptime.host = self.context.settings.ntp.server
            # set time in pico
            ntptime.settime()

            # set time in rtc
            hw_rtc = self.context.devices.get(ALIAS_RTC)
            if hw_rtc:
                t = time.gmtime()
                new_dt = (t[0], t[1], t[2], t[6], t[3], t[4], t[5], 0)
                hw_rtc.datetime(new_dt)
        except OSError:
            raise Exception("NetworkError: NTP sync failed.")

    def __call__(self, params: list, out=sys.stdout) -> None:
        if not params:
            print("Error: Wrong usage.", file=out)
            return

        subcmd = params[0]
        if subcmd == 'now':
            print(self.now(), file=out)
        elif subcmd == 'set':
            if len(params) != 2:
                print("Error: Wrong usage.", file=out)
                return
            try:
                print(self.set(params[1]), file=out)
            except ValueError as e:
                print(f"Error: {e}", file=out)
        elif subcmd == 'sync':
            try:
                self.sync()
            except Exception as e:
                print(f"Error: {e}", file=out)
        else:
            print("Error: Wrong usage.", file=out)