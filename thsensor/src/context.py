from machine import Pin
from dht import DHT11
from neopixel import NeoPixel
from constants import DIAG_LED_PIN, BTN_PIN, DHT_PIN
from hw.manager import DeviceManager
import time
from parser import Parser
from hw.manager import DeviceManager
from models.settings import Settings, MQTT


class Context:
    # devices - name of parameters, DeviceManager - data type
    def __init__(self, devices: DeviceManager, initial_state):
        self.devices = devices
        # remember time of start for uptime command
        self.started_at = time.ticks_ms()
        # so that PublishData could get the measured values
        self.last_measurements = None
        self.parser = Parser()
        self.state = initial_state(self)
        self.settings: Settings | None = None
        self.mqtt: MQTT | None = None

    def run(self):
        while self.state is not None:
            self.state.enter()
            next_state = self.state.exec()
            self.state.exit()
            self.state = next_state