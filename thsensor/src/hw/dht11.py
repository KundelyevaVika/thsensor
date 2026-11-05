import time
from machine import Pin
from dht import DHT11 as DHT  # Если у вас DHT22, поменяйте здесь
from .base import BaseDevice
from .mixins.sensors.temperature import TemperatureMixin
from .mixins.sensors.humidity import HumidityMixin

# several mixins for different aims
class DHT11(TemperatureMixin, HumidityMixin, BaseDevice):
    name = 'DHT11'
    description = 'Temperature and humidity sensor'

    def __init__(self, pin: int, alias=None):
        BaseDevice.__init__(self, alias)
        self.pins = {'data': pin}
        self._sensor = DHT(Pin(pin))
        # to control time
        self._last_read = 0

    # to measure safely - at least 1 s between measurements
    def _measure_safely(self):
        now = time.ticks_ms()
        if self._last_read == 0 or time.ticks_diff(now, self._last_read) >= 1000:
            self._sensor.measure()
            self._last_read = now # change the time of last measurement

    def temperature(self, unit=None) -> float:
        self._measure_safely()
        return self._sensor.temperature()

    def humidity(self) -> float:
        self._measure_safely()
        return self._sensor.humidity()