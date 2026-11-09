from commands.mqtt import MQTT
from commands.net import Net
from commands.rtc import RTC
from exceptions import NetworkError, MQTTError
from models.status import Status
from .base import BaseState
from .sleep import Sleep


class DisconnectNetwork(BaseState):
    def enter(self):
        pass

    def exec(self):
        if self.context.mqtt is not None:
            mqtt = MQTT(self.context)
            try:
                status = Status(dt=RTC(self.context).now(), status='sleeping')
                # send status sleeping
                mqtt.pub(f'{self.context.settings.base_topic()}/status',
                         status.model_dump(), retain=True, qos=1)
            except MQTTError as ex:
                print(f'Status not published: {ex}')
            try:
                mqtt.disconnect()
            except MQTTError as ex:
                print(f'MQTT disconnect failed: {ex}')

        net = Net(self.context)
        try:
            net.disconnect()
        except NetworkError:
            pass
        net.deactivate()

        return Sleep(self.context)

    def exit(self):
        pass
