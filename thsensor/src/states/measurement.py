from commands.measure import Measure
from commands.rtc import RTC
from exceptions import SensorError
from .base import BaseState
from .connect_network import ConnectNetwork
from .sleep import Sleep


class Measurement(BaseState):
    def exec(self):
        try:
            # measure
            values = Measure(self.context).measure()
        except SensorError as ex:
            print(f'Measurement failed: {ex}')
            # go to Sleep if error
            return Sleep(self.context)

        # get time from rtc
        values['dt'] = RTC(self.context).now()
        # write measurement in terminal
        print(f"Temperature: {values['temperature']}{values['symbol']} | "
              f"Humidity: {values['humidity']}%")

        # save time of measurement
        self.context.measurement = values
        return ConnectNetwork(self.context)
