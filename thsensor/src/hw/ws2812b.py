from machine import Pin
from neopixel import NeoPixel
from .base import BaseDevice
from .mixins.actuators.onoff import OnOffMixin
from .mixins.actuators.colorlight import ColorlightMixin


class WS2812B(OnOffMixin, ColorlightMixin, BaseDevice):
    name = 'WS2812B'
    description = 'RGB LED controller'

    def __init__(self, pin: int, number: int, alias=None):
        BaseDevice.__init__(self, alias)
        self.pins = {'data': pin}
        self._led = NeoPixel(Pin(pin, Pin.OUT), number)
        self._current_color = (255, 255, 255)
        self._is_on = False
        # turn off in the beginning
        self.off()

    def on(self):
        self._led.fill(self._current_color)
        self._led.write()
        self._is_on = True

    def off(self):
        self._led.fill((0, 0, 0))
        self._led.write()
        self._is_on = False

    def toggle(self):
        if self._is_on:
            self.off()
        else:
            self.on()

    def color(self, rgb=None):
        if rgb is None:
            return self._current_color

        self._current_color = rgb
        self.on()