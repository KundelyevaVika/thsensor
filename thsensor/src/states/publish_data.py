from states.base import BaseState
from states.disconnect_network import DisconnectNetwork
from commands.mqtt import MQTT
from models.metric import Metric
from models.telemetry import Telemetry
import time


class PublishData(BaseState):
    def enter(self) -> None:
        pass

    def exec(self) -> BaseState:
        # last_measure has measured data from sensor. Value was given in Measurement class
        values = getattr(self.context, 'last_measurements', None)
        if values:
            metrics = [
                 # Metric - contains ONE measured value
                Metric(name="temperature", value=values['temperature'], unit="°C"),
                Metric(name="humidity", value=values['humidity'], unit="%")
            ]
            # Telemetry - "container" for all metrics together
            telemetry = Telemetry(metrics=metrics)

            topic = f"{self.context.settings.base_topic()}/data"
            try:
                # use MQTT command from dir commands
                # telemetry.model_dump() - converts "container" of metrics into a Python list
                MQTT(self.context).pub(topic, telemetry.model_dump())
                print(f"Telemetry published to {topic}")
            except Exception as e:
                print(f"Failed to publish telemetry: {e}")

        return DisconnectNetwork(self.context)

    def exit(self) -> None:
        pass