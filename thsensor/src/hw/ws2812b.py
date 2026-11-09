from machine import Pin
from neopixel import NeoPixel
from .base import BaseDevice
from .mixins.actuators.colorlight import ColorlightMixin, Color
from .mixins.actuators.onoff import OnOffMixin


# diode class
class WS2812B(OnOffMixin, ColorlightMixin, BaseDevice):
    name = 'WS2812B'
    description = 'RGB LED controller'

    def __init__(self, pin: int, number: int = 1, alias=None):
        BaseDevice.__init__(self, alias)
        self.pins = {'data': pin}
        self._np = NeoPixel(Pin(pin), number)
        # current color
        self._color = Color.WHITE
        # current state - on/off
        self._is_on = False

    def _show(self, rgb):
        self._np.fill(rgb)
        self._np.write()

    def on(self) -> None:
        self._is_on = True
        self._show(self._color)

    def off(self) -> None:
        self._is_on = False
        self._show(Color.OFF)

    def toggle(self) -> None:
        self.off() if self._is_on else self.on()

    def is_on(self) -> bool:
        return self._is_on

    # set color
    def color(self, rgb=None):
        if rgb is None:
            return self._color
        self._color = tuple(rgb)
        self.on()
