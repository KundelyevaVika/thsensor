import dht
from machine import Pin
from time import ticks_ms, ticks_diff
from .base import BaseDevice
from .mixins.sensors.temperature import TemperatureMixin, TemperatureUnit
from .mixins.sensors.humidity import HumidityMixin


class DHT11(TemperatureMixin, HumidityMixin, BaseDevice):
    name = 'DHT11'
    description = 'Temperature and humidity sensor'

    _MIN_INTERVAL_MS = 1000

    def __init__(self, pin: int, alias=None):
        BaseDevice.__init__(self, alias)
        self.pins = {'data': pin}
        self._sensor = dht.DHT11(Pin(pin))
        self._last_measure = None

    def _measure(self):
        now = ticks_ms()
        # if 1 sec passed
        if self._last_measure is None or ticks_diff(now, self._last_measure) >= self._MIN_INTERVAL_MS:
            self._sensor.measure()
            self._last_measure = now

    def temperature(self, unit=TemperatureUnit.METRIC):
        self._measure()
        value = self._sensor.temperature()
        # Fahrenheit
        if unit == TemperatureUnit.IMPERIAL:
            return value * 9 / 5 + 32
        # Kelvin
        if unit == TemperatureUnit.STANDARD:
            return value + 273.15
        return value

    def humidity(self) -> float:
        self._measure()
        return self._sensor.humidity()