"""Capability of a device that communicates over a serial line."""

import io
import time


class SerialMixin(io.IOBase):
    """Serial communication capability (e.g. UART).

    A device with this capability implements the low-level methods read(),
    write() and any(). In return it gets the high-level method input(),
    which reads a line typed by the user.

    The mixin derives from io.IOBase, so MicroPython treats every serial
    device as a stream and it can be used with print(..., file=device).
    Without it, print() fails with "OSError: stream operation not supported".

    Example:
        class SerialPort(SerialMixin, BaseDevice):
            ...

        port = SerialPort(...)
        line = port.input('> ')
    """

    # line ending used on the serial line (CR LF, the standard for terminals);
    # a device may override it, e.g. newline = b'\n'
    newline = b'\r\n'

    def read(self, n: int) -> bytes:
        """Read up to n bytes from the serial line.

        Args:
            n: Maximum number of bytes to read.

        Returns:
            The bytes read; may be shorter than n or empty if no data
            is available.
        """
        raise NotImplementedError

    def write(self, data: str | bytes) -> int:
        """Write data to the serial line.

        Accepts both bytes and strings (like machine.UART.write()), so the
        device can be used as a stream for print(..., file=device).

        Args:
            data: Bytes or string to send.

        Returns:
            Number of bytes written.
        """
        raise NotImplementedError

    def any(self) -> int:
        """Return the number of bytes waiting to be read.

        Returns:
            Number of bytes that can be read without waiting; 0 if none.
        """
        raise NotImplementedError

    def input(self, prompt: str = '') -> str:
        """Read a line typed by the user, echoing it back (like built-in input()).

        Built on read(), write() and any(), so every serial device gets it
        for free. The line ends with Enter (CR or LF); Backspace and Delete
        remove the last character. The method blocks until the line ends;
        the end of the line is echoed as newline.

        Args:
            prompt: Text written to the serial line before reading.

        Returns:
            The line without the line ending.
        """
        self.write(prompt.encode())
        buffer = bytearray()

        while True:
            if not self.any():
                time.sleep_ms(10)
                continue

            char = self.read(1)

            if char in (b'\r', b'\n'):
                self.write(self.newline)
                return buffer.decode()

            if char in (b'\x08', b'\x7f'):
                if buffer:
                    buffer = buffer[:-1]
                    self.write(b'\x08 \x08')
                continue

            buffer += char
            self.write(char)
