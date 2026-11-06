from .base import BaseState
from .sleep import Sleep
from commands.net import Net
from commands.mqtt import MQTT

class DisconnectNetwork(BaseState):
    def exec(self):
        net_cmd = Net(self.context)
        # disconnect from broker
        try:
            MQTT(self.context).disconnect()
        except Exception as e:
            print(f"MQTT disconnect error: {e}")
        net_cmd.disconnect()
        net_cmd.deactivate()
        return Sleep(self.context)