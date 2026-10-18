from machine import Pin
from .base import BaseDevice
from .mixins.inputs.button import ButtonMixin


class Button(ButtonMixin, BaseDevice):
    # variables of class
    name = 'Button'
    description = 'Push button'

    def __init__(self, pin: int, alias=None): # alias - other names for one device
        BaseDevice.__init__(self, alias)
        # variables of one class object (can be different for each object)
        self.pins = {'data': pin}
        self._pin = Pin(pin, Pin.IN, Pin.PULL_UP)

    def is_pressed(self) -> bool:
        return not self._pin.value() # if pressed button returns 0 because pull up resistor, so invert
        # same for short circuit with GND: it's the same pin as for the button