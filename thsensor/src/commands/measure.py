import sys

from constants import ALIAS_TEMP, ALIAS_HUMIDITY
from exceptions import SensorError
from hw.mixins.sensors.temperature import TemperatureUnit
from .base import BaseCommand

SYMBOLS = {
    TemperatureUnit.METRIC: '°C',
    TemperatureUnit.IMPERIAL: '°F',
    TemperatureUnit.STANDARD: 'K',
}


class Measure(BaseCommand):
    name = 'measure'
    description = 'Measure temperature and humidity.'

    def measure(self) -> dict:
        """Operácia: odmeria hodnoty a vráti ich (nič nevypisuje).

        'temperature' je v jednotkách z nastavení (na zobrazenie),
        'celsius' je vždy v °C (na telemetriu – SenML jednotka 'Cel').
        """
        settings = self.context.settings
        unit = settings.units if settings is not None else TemperatureUnit.METRIC
        devices = self.context.devices
        try:
            sensor = devices.get(ALIAS_TEMP)
            return {
                # call temperature function just hoping object with alias ALIAS_TEMP has this func (duck typing)
                'temperature': sensor.temperature(unit),
                'celsius': sensor.temperature(TemperatureUnit.METRIC),
                'unit': unit,
                'symbol': SYMBOLS[unit],
                'humidity': devices.get(ALIAS_HUMIDITY).humidity(),
            }
        except OSError as ex:
            raise SensorError(f'Sensor does not respond ({ex}).')

    def __call__(self, params: list, out=sys.stdout) -> None:
        try:
            v = self.measure()
        except SensorError as ex:
            print(f'Error: {ex}', file=out)
            return
        print(f"Temperature : {v['temperature']} {v['symbol']}", file=out)
        print(f"Humidity    : {v['humidity']} %", file=out)
