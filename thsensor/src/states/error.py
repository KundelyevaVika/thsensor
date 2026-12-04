import sys
from time import sleep_ms

from constants import ALIAS_DIAG_LED
from hw.mixins.actuators.colorlight import Color
from .base import BaseState


class Error(BaseState):
    name = 'Error'

    def __init__(self, context, exception: Exception):
        BaseState.__init__(self, context)
        self.exception = exception

    def exec(self):
        print('Unhandled error:')
        # write with traceback
        sys.print_exception(self.exception)

        # red diode
        led = self.context.devices.get(ALIAS_DIAG_LED)
        led.color(Color.RED)
        sleep_ms(300)
        led.off()

        # go to disconnect wifi
        from .disconnect_network import DisconnectNetwork
        return DisconnectNetwork(self.context)