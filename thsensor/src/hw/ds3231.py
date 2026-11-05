from machine import Pin, I2C
from ds3231_gen import DS3231 as DS3231_Driver
from .base import BaseDevice
from .mixins.sensors.clock import ClockMixin


class DS3231(ClockMixin, BaseDevice):
    name = 'DS3231'
    description = 'Real-time clock'

    def __init__(self, i2c_id: int, sda: int, scl: int, alias=None):
        BaseDevice.__init__(self, alias)
        self.pins = {'sda': sda, 'scl': scl}

        # Initialization of the I2C bus and driver clock
        i2c = I2C(i2c_id, sda=Pin(sda), scl=Pin(scl))
        self._rtc = DS3231_Driver(i2c)

    def datetime(self, dt=None):
        if dt is None:
            # read from rtc
            year, month, day, hours, minutes, seconds, weekday, _ = self._rtc.get_time()
            return (year, month, day, weekday, hours, minutes, seconds, 0)

        else:
            # put new time
            year, month, day, weekday, hours, minutes, seconds, subseconds = dt
            new_time = (year, month, day, hours, minutes, seconds, weekday, 0)
            self._rtc.set_time(new_time)