from .base import BaseState
from .sleep import Sleep
from commands.net import Net

class DisconnectNetwork(BaseState):
    def exec(self):
        net_cmd = Net(self.context)
        net_cmd.disconnect()
        net_cmd.deactivate()
        return Sleep(self.context)