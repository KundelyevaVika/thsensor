from machine import UART
from .base import BaseDevice
from .mixins.io.serial import SerialMixin

class SerialPort(SerialMixin, BaseDevice):
    name = 'SerialPort'
    description = 'Serial port (UART)'

    def __init__(self, uart_id: int, tx_pin: int, rx_pin: int, baudrate: int, alias=None):
        BaseDevice.__init__(self, alias)
        self.pins = {'tx': tx_pin, 'rx': rx_pin}
        # create uart
        self.uart = UART(uart_id, tx=tx_pin, rx=rx_pin, baudrate=baudrate)

    def read(self, *args, **kwargs):
        return self.uart.read(*args, **kwargs)

    def write(self, *args, **kwargs):
        return self.uart.write(*args, **kwargs)

    # how many bytes were received and are ready for reading
    def any(self):
        return self.uart.any()

    def deinit(self):
        self.uart.deinit()