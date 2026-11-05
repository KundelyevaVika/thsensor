import sys
from constants import ALIAS_TEMP, ALIAS_HUMIDITY
from hw.mixins.sensors.temperature import TemperatureUnit
from .base import BaseCommand

class Measure(BaseCommand):
    name = 'measure'
    description = 'Measure temperature and humidity.'

    # get tempera
    def measure(self) -> dict:
        unit = TemperatureUnit.METRIC
        return {
            'temperature': self.context.devices.get(ALIAS_TEMP).temperature(unit),
            'unit': unit,
            'humidity': self.context.devices.get(ALIAS_HUMIDITY).humidity(),
        }

    def __call__(self, params: list, out=sys.stdout) -> None:
        values = self.measure()
        print(f"Temperature : {values['temperature']} °C", file=out)
        print(f"Humidity    : {values['humidity']} %", file=out)