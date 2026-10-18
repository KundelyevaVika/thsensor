import time

_uart = None


def attach(uart) -> None:
    global _uart
    _uart = uart


def detach() -> None:
    global _uart
    _uart = None


def print(*args) -> None:
    # writes arguments separated by space and a CRLF line ending
    _uart.write(' '.join(str(a) for a in args) + '\r\n')


def input(prompt: str = '') -> str:
    """Reads one line from UART with echo and backspace support."""
    _uart.write(prompt)
    line = ''
    while True:
        if not _uart.any():
            time.sleep_ms(10)
            continue
        char = _uart.read(1)
        if char in (b'\r', b'\n'):
            _uart.write('\r\n')
            return line
        if char in (b'\x7f', b'\x08'):          # backspace
            if line:
                line = line[:-1]
                _uart.write('\b \b')
        elif 32 <= char[0] < 127:               # printable ASCII
            line += chr(char[0])
            _uart.write(char)