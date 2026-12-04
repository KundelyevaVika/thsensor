from commands.mqtt import MQTT
from commands.rtc import RTC
from exceptions import MQTTError
from models.metric import Metric
from models.telemetry import Telemetry
from .base import BaseState
from .ota import OTA


class PublishData(BaseState):
    def exec(self):
        # returns list
        # {
        #     'temperature': sensor.temperature(unit),
        #     'celsius':     sensor.temperature(TemperatureUnit.METRIC),
        #     'unit':        unit,
        #     'symbol':      SYMBOLS[unit],
        #     'humidity':    devices.get(ALIAS_HUMIDITY).humidity(),
        # }
        values = self.context.measurement
        settings = self.context.settings

        # prepare data for sending
        # Telemetry class is needed to check according to validators
        # we could make suitable class for sending from the start, but then we wouldn't check
        # correctness of the data we're sending
        telemetry = Telemetry(
            # time of sending measurement
            dt=RTC(self.context).now(),
            metrics=[
                Metric(dt=values['dt'], name='temperature',
                       value=values['celsius'], units='Cel'),
                Metric(dt=values['dt'], name='humidity',
                       value=values['humidity'], units='%RH'),
            ],
        )

        # battery metric only when running on battery (see Measurement)
        if 'battery' in values:
            telemetry.metrics.append(
                Metric(dt=values['dt'], name='battery',
                       value=values['battery'], units='V'))

        try:
            # publish measurement
            MQTT(self.context).pub(f'{settings.base_topic()}/data',
                                   telemetry.model_dump())
        except MQTTError as ex:
            print(f'Publishing failed: {ex}')

        return OTA(self.context)
