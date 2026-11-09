from time import ticks_ms
from hw.manager import DeviceManager
from parser import Parser


class Context:
    def __init__(self, devices: DeviceManager, initial_state):
        # all important vars of Device, aka "global" vars

        # registered devices
        self.devices = devices
        # parser of commands
        self.parser = Parser()
        # initial time
        self.started_at = ticks_ms()
        # user's settings
        self.settings = None
        # mqtt client
        self.mqtt = None
        # last measurement
        self.measurement = None
        # settings's error
        self.commissioning_error = None
        # current state
        self.state = initial_state(self)

    # state machine
    def run(self):
        while self.state is not None:
            self.state.enter()
            next_state = self.state.exec()
            self.state.exit()
            self.state = next_state
