from states.base import BaseState
from states.connect_network import ConnectNetwork
from constants import (ALIAS_TEMP, ALIAS_HUMIDITY)

class Measurement(BaseState):


    def enter(self):
        print(">> Entering state MEASUREMENT")
        pass

    def exit(self):
        print(">> Exiting state MEASUREMENT")
        pass

    def exec(self):
        # self.context.sensor.measure()
        # temperature = self.context.sensor.temperature()
        # humidity = self.context.sensor.humidity()

        temperature = self.context.devices.get(ALIAS_TEMP).temperature()
        humidity = self.context.devices.get(ALIAS_HUMIDITY).humidity()

        print(f"Temperature: {temperature} °C | Humidity: {humidity} %")

        return ConnectNetwork(self.context)