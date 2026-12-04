import sys
from time import sleep_ms

from constants import ALIAS_DIAG_LED
from exceptions import UsageError
from .base import BaseCommand


class Blink(BaseCommand):
    name = 'blink'
    description = 'Blink the diagnostic LED.'
    usage = (
        ('blink', 'Blink the LED once.'),
        ('blink <count>', 'Blink the LED <count> times (1-10).'),
    )

    # operation: blink, then put the LED back to the state it was in
    def blink(self, count: int = 1) -> None:
        led = self.context.devices.get(ALIAS_DIAG_LED)
        was_on = led.is_on()
        for _ in range(count):
            led.on()
            sleep_ms(200)
            led.off()
            sleep_ms(200)
        if was_on:
            led.on()

    def __call__(self, params: list, out=sys.stdout) -> None:
        if len(params) > 1:
            raise UsageError('Wrong usage.')
        count = 1
        if params:
            try:
                count = int(params[0])
            except ValueError:
                raise UsageError(f'Invalid count "{params[0]}".')
            if not 1 <= count <= 10:
                raise UsageError('Count must be in range 1-10.')
        self.blink(count)
        print('Blinked.', file=out)