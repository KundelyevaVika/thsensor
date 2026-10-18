from machine import UART
from .base import BaseDevice
from .mixins.io.serial import SerialMixin


class SerialPort(SerialMixin, BaseDevice):
    name = "SerialPort"
    description = "Serial port (UART)"

    def __init__(self, uart_id: int, tx_pin: int, rx_pin: int, baudrate: int, alias=None):
        BaseDevice.__init__(self, alias)
        self.pins = {'tx': tx_pin, 'rx': rx_pin}
        self.uart = UART(uart_id, tx=tx_pin, rx=rx_pin, baudrate=baudrate)

    def read(self, *args):
        return self.uart.read(*args)

    def write(self, data):
        return self.uart.write(data)

    # Returns an integer counting the number of characters that can be read without blocking
    def any(self):
        return self.uart.any()

    # Turn off the UART bus
    def deinit(self):
        self.uart.deinit()