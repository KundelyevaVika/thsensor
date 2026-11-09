import dht
from machine import Pin
from time import ticks_ms, ticks_diff

from .base import BaseDevice
from .mixins.sensors.humidity import HumidityMixin
from .mixins.sensors.temperature import TemperatureMixin, TemperatureUnit


# convert celsius to whatever we want
def convert(celsius: float, unit: str) -> float:
    if unit == TemperatureUnit.IMPERIAL:
        return celsius * 9 / 5 + 32
    if unit == TemperatureUnit.STANDARD:
        return celsius + 273.15
    return celsius


class DHT11(TemperatureMixin, HumidityMixin, BaseDevice):
    name = 'DHT11'
    description = 'Temperature and humidity sensor'
    # between 2 measurements
    MIN_INTERVAL = 1000
    _driver = dht.DHT11

    def __init__(self, pin: int, alias=None):
        BaseDevice.__init__(self, alias)
        self.pins = {'data': pin}
        self._sensor = self._driver(Pin(pin, Pin.IN, Pin.PULL_UP))
        self._last = None

    def _measure(self):
        now = ticks_ms()
        # check time between measurements
        if self._last is None or ticks_diff(now, self._last) >= self.MIN_INTERVAL:
            self._sensor.measure()
            self._last = ticks_ms()

    def temperature(self, unit=TemperatureUnit.METRIC) -> float:
        self._measure()
        # ofc convert
        return convert(self._sensor.temperature(), unit)

    def humidity(self) -> float:
        self._measure()
        return self._sensor.humidity()
