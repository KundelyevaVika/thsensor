# class for rgb diode
# WS2812B - name for diode microcontroller

from machine import Pin
from neopixel import NeoPixel
from .base import BaseDevice
from .mixins.actuators.onoff import OnOffMixin
from .mixins.actuators.colorlight import ColorlightMixin


class WS2812B(OnOffMixin, ColorlightMixin, BaseDevice):
    name = 'WS2812B'
    description = 'RGB LED controller'

    def __init__(self, pin: int, number: int = 1, alias=None):
        BaseDevice.__init__(self, alias)
        self.pins = {'data': pin}
        self._np = NeoPixel(Pin(pin), number)
        self._color = (255, 255, 255)
        self._is_on = False
        self.off()

    def _apply(self, color):
        self._np.fill(color)
        self._np.write()

    def on(self):
        self._is_on = True
        self._apply(self._color)

    def off(self):
        self._is_on = False
        self._apply((0, 0, 0))

    def toggle(self):
        if self._is_on:
            self.off()
        else:
            self.on()

    def color(self, value=None):
        if value is None:
            return self._color
        self._color = tuple(value)
        self.on()