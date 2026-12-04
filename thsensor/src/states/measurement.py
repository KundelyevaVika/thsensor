from commands.measure import Measure
from commands.rtc import RTC
from constants import ALIAS_POWER
from exceptions import SensorError
from hw.mixins.sensors.power import PowerSource
from .base import BaseState
from .connect_network import ConnectNetwork
from .sleep import Sleep


class Measurement(BaseState):
    def exec(self):
        try:
            values = Measure(self.context).measure()
        except SensorError as ex:
            print(f'Measurement failed: {ex}')
            return Sleep(self.context)

        values['dt'] = RTC(self.context).now()

        # battery voltage: only on battery power, and NOW - before WiFi is turned on
        # (the voltage measurement uses pins shared with the WiFi chip)
        power = self.context.devices.get(ALIAS_POWER)
        if power.power_source() == PowerSource.BATTERY:
            values['battery'] = round(power.battery_voltage(), 2)

        print(f"Temperature: {values['temperature']}{values['symbol']} | "
              f"Humidity: {values['humidity']}%"
              + (f" | Battery: {values['battery']} V" if 'battery' in values else ''))

        self.context.measurement = values
        return ConnectNetwork(self.context)