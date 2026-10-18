from dht import DHT11
from machine import Pin
from neopixel import NeoPixel
import constants
import log
from time import ticks_ms
from parser import Parser
from hw.manager import DeviceManager


log.LOG_LEVEL = log.DEBUG

class Context:

    # в конструктор передается переменная initial_state
    def __init__(self, devices: DeviceManager, initial_state):
        self.devices = devices
        self.settings = None
        self.state = initial_state(self)

        self.devices = devices
        # в переменную state записывается объект класса Init, в который в свою очередь передается
        # объект Context, которому принадлежит эта самая переменная state
        self.state = initial_state(self)
        self.sensor = DHT11(Pin(constants.DHT_PIN, Pin.IN))
        self.diode = NeoPixel(Pin(constants.DIAG_LED_PIN, Pin.OUT), 1)
        self.btn = Pin(constants.BTN_PIN, Pin.IN)

        # write how many seconds from start of the program
        self.started_at = ticks_ms()
        self.parser = Parser()

    def run(self):
        # переход между всеми состояниями
        while self.state is not None:
            self.state.enter()
            next_state = self.state.exec()
            self.state.exit()
            self.state = next_state
        log.info("End of program")
