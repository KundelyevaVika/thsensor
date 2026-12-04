from machine import Pin
from .base import BaseDevice
from .mixins.inputs.button import ButtonMixin
from .mixins.inputs.button_interrupt import ButtonInterruptMixin

# button for factory reset
class Button(ButtonInterruptMixin, ButtonMixin, BaseDevice):
    name = 'Button'
    description = 'Push button'

    def __init__(self, pin: int, alias=None):
        BaseDevice.__init__(self, alias)
        # only 1 cable to communicate
        self.pins = {'data': pin}
        self._pin = Pin(pin, Pin.IN, Pin.PULL_UP)

    def is_pressed(self) -> bool:
        return not self._pin.value()

    # обработчик событий для нажатия на кнопку
    # callback - функция-обработчик
    def on_press(self, callback) -> None:
        # trigger (pressed button) + handler (callback)
        self._pin.irq(trigger=Pin.IRQ_FALLING, handler=callback)

    def on_release(self, callback) -> None:
        self._pin.irq(trigger=Pin.IRQ_RISING, handler=callback)