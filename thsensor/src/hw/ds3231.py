from machine import I2C, Pin

from ds3231_gen import DS3231 as Driver

from .base import BaseDevice
from .mixins.sensors.clock import ClockMixin


# rtc class
class DS3231(ClockMixin, BaseDevice):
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
