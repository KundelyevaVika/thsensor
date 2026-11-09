import machine

from commands.mqtt import MQTT
from commands.net import Net
from commands.rtc import RTC
from commands.settings import Settings as SettingsCommand
from constants import ALIAS_DIAG_LED
from hw.mixins.actuators.colorlight import Color
from exceptions import NetworkError, MQTTError
from models.status import Status
from .base import BaseState


# class to check entered settings on web in practice
class Commissioning(BaseState):
    def enter(self):
        # diode cyan color
        self.context.devices.get(ALIAS_DIAG_LED).color(Color.CYAN)

    # disconnect from mqtt and network
    def _disconnect(self):
        if self.context.mqtt is not None:
            try:
                MQTT(self.context).disconnect()
            except MQTTError as ex:
                print(f'MQTT disconnect failed: {ex}')
        net = Net(self.context)
        try:
            net.disconnect()
        except Exception:
            pass
        net.deactivate()

    def exec(self):
        settings = self.context.settings
        try:
            # connect to network
            if settings.wifi.ssid is None:
                raise NetworkError('WiFi is not configured.')
            Net(self.context).connect(settings.wifi.ssid, settings.wifi.password)

            # synchronize time
            rtc = RTC(self.context)
            try:
                rtc.sync()
            except NetworkError as ex:
                print(f'Time not synchronized: {ex}')

            # connect to mqtt
            mqtt = MQTT(self.context)
            mqtt.connect()
            status = Status(dt=rtc.now(), status='online')
            # publish status online
            mqtt.pub(f'{settings.base_topic()}/status', status.model_dump(),
                     retain=True, qos=1)

            # disconnect
            self._disconnect()

        except (NetworkError, MQTTError) as ex:
            print(f'Commissioning failed: {ex}')
            self._disconnect()
            self.context.commissioning_error = str(ex)
            from .configuration import Configuration
            # if error - go back to Configuration (cycle)
            return Configuration(self.context)

        # success - save settings in file
        SettingsCommand(self.context).save()
        # reset machine
        machine.reset()

    def exit(self):
        pass
