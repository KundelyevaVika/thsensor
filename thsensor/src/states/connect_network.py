from .base import BaseState
from .disconnect_network import DisconnectNetwork
from commands.net import Net
from commands.rtc import RTC
from commands.mqtt import MQTT


class ConnectNetwork(BaseState):
    def exec(self):
        ssid = self.context.settings.wifi.ssid
        pwd = self.context.settings.wifi.password

        if not ssid:
            print("WiFi is not configured.")
            return DisconnectNetwork(self.context)

        net_cmd = Net(self.context)
        res = net_cmd.connect(ssid, pwd)

        if isinstance(res, tuple):
            print("Connected to WiFi.")

            # connect to broker
            MQTT(self.context).connect()

            # according to the task, time should be synchronized
            try:
                RTC(self.context).sync()
                print("Time synchronized.")
            except Exception as e:
                print(f"Time sync failed: {e}")
        else:
            print(res)

        return DisconnectNetwork(self.context)