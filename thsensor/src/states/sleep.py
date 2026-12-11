import time
from machine import Pin, lightsleep

from constants import ALIAS_DIAG_LED, ALIAS_RTC, RTC_ALARM_PIN
from hw.mixins.actuators.alarm import AlarmRepeat
from .base import BaseState

# sleep in short chunks and feed the watchdog after each (WDT timeout is 16 s)
WDT_CHUNK_MS = 5000
# if the next measurement is closer than this, skip to the one after
# (the alarm could ring before we fall asleep and we would miss it)
MIN_SLEEP = 2  # s


class Sleep(BaseState):
    def enter(self):
        # set by the ISR when DS3231 rings
        self.alarm_rang = False

    # ISR (interrupt handler): must be short, no printing, no allocating memory
    def on_alarm(self, pin):
        self.alarm_rang = True

    # current time from DS3231 in seconds (the alarm runs on DS3231 time, not Pico's)
    def _now(self, rtc) -> int:
        y, mo, d, wd, h, mi, s, _ = rtc.datetime()
        return time.mktime((y, mo, d, h, mi, s, 0, 0))

    def _set_alarm(self, rtc, interval: int) -> None:
        now = self._now(rtc)
        # next multiple of the interval -> measurements don't drift
        # (e.g. interval 900 s -> xx:00, xx:15, xx:30, xx:45)
        next_time = (now // interval + 1) * interval
        if next_time - now < MIN_SLEEP:
            next_time += interval
        y, mo, d, h, mi, s, wd, yd = time.gmtime(next_time)
        print(f'Next measurement at {h:02d}:{mi:02d}:{s:02d} UTC')

        # clear the flag FIRST, otherwise SQW stays at 0 and no new falling edge comes
        rtc.clear_alarm()
        if interval < 3600:
            # rings every hour at xx:mi:s -> the next one is the right one
            rtc.set_alarm(AlarmRepeat.EVERY_HOUR, minute=mi, second=s)
        else:
            rtc.set_alarm(AlarmRepeat.EVERY_DAY, hour=h, minute=mi, second=s)

    def exec(self):
        self.context.devices.get(ALIAS_DIAG_LED).off()
        settings = self.context.settings
        interval = settings.measurement.interval if settings is not None else 900

        rtc = self.context.devices.get(ALIAS_RTC)
        self._set_alarm(rtc, interval)

        # DS3231 pulls SQW down to 0 when the alarm rings -> falling edge
        pin = Pin(RTC_ALARM_PIN, Pin.IN, Pin.PULL_UP)
        pin.irq(trigger=Pin.IRQ_FALLING, handler=self.on_alarm)

        # safety: if the alarm never comes (e.g. SQW wire disconnected),
        # wake up anyway after twice the interval
        limit = 2 * interval * 1000
        slept = 0
        while not self.alarm_rang and slept < limit:
            chunk = min(WDT_CHUNK_MS, limit - slept)
            # light sleep: CPU stops, RAM is kept; the pin interrupt wakes it up earlier
            lightsleep(chunk)
            self.context.feed()
            slept += chunk

        print('Woken by RTC alarm.' if self.alarm_rang else 'Woken by timeout (no alarm).')

        # turn off the interrupt and clear the alarm for the next cycle
        pin.irq(handler=None)
        rtc.clear_alarm()

        from .measurement import Measurement
        return Measurement(self.context)