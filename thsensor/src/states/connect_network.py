from commands.mqtt import MQTT
from commands.net import Net
from commands.rtc import RTC
from exceptions import NetworkError, MQTTError
from models.status import Status
from .base import BaseState
from .disconnect_network import DisconnectNetwork
from .publish_data import PublishData


class ConnectNetwork(BaseState):
    def enter(self):
        pass

    def exec(self):
        settings = self.context.settings

        # WiFi
        if settings.wifi.ssid is None:
            print('WiFi is not configured.')
            return DisconnectNetwork(self.context)
        try:
            # connect using class
            Net(self.context).connect(settings.wifi.ssid, settings.wifi.password)
            print("Connected to WiFi")
        except NetworkError as ex:
            print(f'WiFi connection failed: {ex}')
            return DisconnectNetwork(self.context)

        # synchronize time
        rtc = RTC(self.context)
        # WiFi connect is over, NTP can take a while
        self.context.feed()
        try:
            rtc.sync()
            print("Time was synchronized")
        except NetworkError as ex:
            print(f'Time not synchronized: {ex}')

        mqtt = MQTT(self.context)
        # TLS handshake can take several seconds, watchdog can't be fed during it
        self.context.feed()
        try:
            mqtt.connect()
            print("Connected to broker")
            # get status and time it was announced
            status = Status(dt=rtc.now(), status='online')
            # publish status
            mqtt.pub(f'{settings.base_topic()}/status', status.model_dump(),
                     retain=True, qos=1)
            print("Info was published")
        except (NetworkError, MQTTError) as ex:
            print(f'MQTT connection failed: {ex}')
            return DisconnectNetwork(self.context)

        return PublishData(self.context)

    def exit(self):
        pass
