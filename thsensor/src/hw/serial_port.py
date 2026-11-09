from machine import UART
from .base import BaseDevice
from .mixins.io.serial import SerialMixin


class SerialPort(SerialMixin, BaseDevice):
    name = 'SerialPort'
    description = 'Serial port (UART)'

    def __init__(self, uart_id: int, tx_pin: int, rx_pin: int, baudrate: int, alias=None):
        BaseDevice.__init__(self, alias)
        # 2 cables to communicate
        self.pins = {'tx': tx_pin, 'rx': rx_pin}
        self.uart = UART(uart_id, tx=tx_pin, rx=rx_pin, baudrate=baudrate)

    # args is any number - read this amount of bytes
    # args is None - read all
    def read(self, *args):
        return self.uart.read(*args)

    def write(self, data):
        return self.uart.write(data)

    # how many bytes are waiting for reading them
    def any(self) -> int:
        return self.uart.any()

    # clear UART
    def deinit(self) -> None:
        self.uart.deinit()
