from machine import Pin
from .base import BaseDevice
from .mixins.inputs.button import ButtonMixin

# button for factory reset
class Button(ButtonMixin, BaseDevice):
    name = 'Button'
    description = 'Push button'

    def __init__(self, pin: int, alias=None):
        BaseDevice.__init__(self, alias)
        # only 1 cable to communicate
        self.pins = {'data': pin}
        self._pin = Pin(pin, Pin.IN, Pin.PULL_UP)

    def is_pressed(self) -> bool:
        return not self._pin.value()
