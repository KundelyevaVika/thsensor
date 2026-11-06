from .base import BaseState
from commands.measure import Measure
from .connect_network import ConnectNetwork

class Measurement(BaseState):
    def exec(self):
        # use func from command measure - DRY (don't repeat yourself)
        # otherwise there would be 2 same codes - here and in measure.py. If in the future smth is changed,
        # two codes will be needed to change, but by using methods of this command here (that has become
        # more kind of an independent module than a basic command at this point), there's only one code
        # having measurement logic
        values = Measure(self.context).measure()
        # save in a var so that PublishData could access
        self.context.last_measurements = values
        print(f"Temperature: {values['temperature']}°C | Humidity: {values['humidity']}%")

        return ConnectNetwork(self.context)