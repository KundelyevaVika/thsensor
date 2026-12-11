from time import ticks_ms, ticks_diff, sleep_ms
from commands.rtc import RTC
from commands.settings import Settings as SettingsCommand
from constants import (ALIAS_DIAG_LED, ALIAS_SERVICE_BTN, ALIAS_CONTROL_BTN,
                       SHORT_PRESS_DURATION, LONG_PRESS_DURATION)
from hw.mixins.actuators.colorlight import Color
from models.settings import Settings
from .base import BaseState
from .factory_reset import FactoryReset
from .measurement import Measurement
from .service_terminal import ServiceTerminal
import machine
from machine import WDT
WDT_TIMEOUT = 16000  # ms; max. on RP2350 is ~16.7 s, TLS handshake takes several seconds

# ISR - обработчик прерывания
# there's a block GPIO inside microcontroller - continuously checks if voltage dropped
def restart(pin):
    machine.reset()

class Init(BaseState):
    def enter(self):
        # green light in the beginning
        self.led = self.context.devices.get(ALIAS_DIAG_LED)
        self.led.color(Color.GREEN)

    # how long button is being pressed
    def _press_duration(self) -> int:
        btn = self.context.devices.get(ALIAS_CONTROL_BTN)
        start = ticks_ms()
        while btn.is_pressed():
            # if more than 6 s, change color
            if ticks_diff(ticks_ms(), start) >= LONG_PRESS_DURATION:
                self.led.color(Color.PURPLE)
            sleep_ms(10)
        return ticks_diff(ticks_ms(), start)

    def exec(self):
        # first things first write current time from rtc to pico
        try:
            RTC(self.context).restore()
        except Exception as ex:
            print(f'RTC not restored: {ex}')

        # open service terminal if pin is grounded
        if self.context.devices.get(ALIAS_SERVICE_BTN).is_pressed():
            return ServiceTerminal(self.context)

        duration = self._press_duration()
        # long press - factory reset
        if duration >= LONG_PRESS_DURATION:
            return FactoryReset(self.context)
        short_press = duration >= SHORT_PRESS_DURATION

        # wait for bouncing of button to end
        sleep_ms(50)
        # from now, every press restarts Device
        # register interruption handler
        self.context.devices.get(ALIAS_CONTROL_BTN).on_press(restart)

        try:
            SettingsCommand(self.context).load()
        except Exception as ex:
            print(f'Settings not loaded: {ex}')
            self.context.settings = Settings()
            from .configuration import Configuration  # lenivý import (pamäť)
            # if no settings or corrupted - configuration
            return Configuration(self.context)

        # short press - configuration
        if short_press:
            from .configuration import Configuration
            return Configuration(self.context)

        # initialize watchdog var
        # turn on watchdog timer
        # turn on only before the normal run of program
        self.context.wdt = WDT(timeout=WDT_TIMEOUT)

        return Measurement(self.context)

    def exit(self):
        pass
