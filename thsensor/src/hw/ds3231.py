from machine import I2C, Pin

import ds3231_gen
from ds3231_gen import DS3231 as Driver

from .base import BaseDevice
from .mixins.actuators.alarm import AlarmMixin, AlarmRepeat
from .mixins.sensors.clock import ClockMixin

# our constants (AlarmRepeat) -> constants of the library (register masks of the chip)
REPEAT = {
    AlarmRepeat.EVERY_SECOND: ds3231_gen.EVERY_SECOND,
    AlarmRepeat.EVERY_MINUTE: ds3231_gen.EVERY_MINUTE,
    AlarmRepeat.EVERY_HOUR: ds3231_gen.EVERY_HOUR,
    AlarmRepeat.EVERY_DAY: ds3231_gen.EVERY_DAY,
    AlarmRepeat.EVERY_WEEK: ds3231_gen.EVERY_WEEK,
    AlarmRepeat.EVERY_MONTH: ds3231_gen.EVERY_MONTH,
}


# rtc class
class DS3231(ClockMixin, AlarmMixin, BaseDevice):
    name = 'DS3231'
    description = 'Real-time clock'

    def __init__(self, i2c_id: int, sda: int, scl: int, alias=None):
        BaseDevice.__init__(self, alias)
        # 2 cables to communicate
        self.pins = {'sda': sda, 'scl': scl}
        self._rtc = Driver(I2C(i2c_id, sda=Pin(sda), scl=Pin(scl)))

    def datetime(self, dt=None):
        # (year, month, day, weekday, hours, minutes, seconds, subseconds)
        if dt is None:
            y, mo, d, h, mi, s, wd, _ = self._rtc.get_time()
            return (y, mo, d, wd, h, mi, s, 0)
        y, mo, d, wd, h, mi, s, _ = dt
        self._rtc.set_time((y, mo, d, h, mi, s, wd, 0))

    # DS3231 has 2 alarms, numbered 1 and 2 like in its documentation
    def _alarm(self, alarm_id: int):
        if alarm_id == 1:
            return self._rtc.alarm1
        if alarm_id == 2:
            return self._rtc.alarm2
        raise ValueError(f'Invalid alarm {alarm_id}, DS3231 has alarms 1 and 2.')

    def set_alarm(self, when: int, day=None, hour=None, minute=None, second=None,
                  alarm_id: int = 1):
        if when not in REPEAT:
            raise ValueError(f'Invalid alarm repeat mode {when}.')
        # alarm 2 has no seconds register -> can't ring every second, ignores seconds
        if alarm_id == 2 and when == AlarmRepeat.EVERY_SECOND:
            raise ValueError('Alarm 2 does not support EVERY_SECOND.')
        self._alarm(alarm_id).set(REPEAT[when],
                                  day=day or 0, hr=hour or 0,
                                  min=minute or 0, sec=second or 0)

    # when the alarm rings, the chip sets a flag and holds SQW pin at 0
    # until the flag is cleared
    def clear_alarm(self, alarm_id: int = 1):
        self._alarm(alarm_id).clear()