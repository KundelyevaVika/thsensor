from time import ticks_ms
from hw.manager import DeviceManager
from parser import Parser
from states.error import Error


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
        # True if settings were successfully verified and saved
        self.commissioned = False
        # watchdog timer
        # off at start
        self.wdt = None
        # current state
        self.state = initial_state(self)

    def feed(self):
        # if off, do nothing
        if self.wdt is not None:
            # WDT object, initializes in Init
            self.wdt.feed()

    # state machine
    def run(self):
        from time import ticks_ms, ticks_diff, sleep
        while self.state is not None:
            # every state transition -> device is alive -> feed watchdog
            self.feed()
            t = ticks_ms()
            try:
                self.state.enter()
                next_state = self.state.exec()
                self.state.exit()
            except Exception as ex:
                if isinstance(self.state, Error):
                    raise
                next_state = Error(self, ex)
            print(f'{self.state.name}: {ticks_diff(ticks_ms(), t)} ms')
            self.state = next_state