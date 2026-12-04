from machine import ADC, Pin

from .base import BaseDevice
from .mixins.sensors.power import PowerSourceMixin, BatteryVoltageMixin, PowerSource


class PowerMonitor(PowerSourceMixin, BatteryVoltageMixin, BaseDevice):
    name = 'PowerMonitor'
    description = 'Battery and power source monitor'

    def __init__(self, alias=None):
        BaseDevice.__init__(self, alias)
        self.pins = {'vbus': 'WL_GPIO2', 'vsys': 29}

    # WL_GPIO2: 1 - USB power, 0 - battery
    def power_source(self) -> str:
        vbus = Pin('WL_GPIO2', Pin.IN)
        return PowerSource.USB if vbus.value() else PowerSource.BATTERY

    # voltage on VSYS in volts
    # GP25 and GP29 are shared with the WiFi chip -> measure only when WiFi is off!
    def battery_voltage(self) -> float:
        # GP25 = 1 -> GP29 is connected to the voltage divider, not to WiFi
        Pin(25, Pin.OUT, value=1)
        # GP29 switched from WiFi clock to ADC input
        adc = ADC(Pin(29))
        adc.read_u16()  # first reading is often wrong -> throw away
        total = 0
        for _ in range(8):
            total += adc.read_u16()
        # VSYS goes through divider 1:3, ADC reference 3.3 V, 16-bit value
        value = (total / 8) * 3 * 3.3 / 2 ** 16
        # restore original state of pins for WiFi
        Pin(29, Pin.ALT, pull=Pin.PULL_DOWN, alt=7)
        Pin(25, Pin.OUT, value=0, pull=Pin.PULL_DOWN)
        return value