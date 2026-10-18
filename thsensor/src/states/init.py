from states.base import BaseState
import time
from states.measurement import Measurement
from states.service_terminal import ServiceTerminal
from constants import (ALIAS_DIAG_LED, ALIAS_SERVICE_BTN, ALIAS_CONTROL_BTN,
                       LONG_PRESS_DURATION, SETTINGS_FILE)
import json
from models.settings import Settings
from states.factory_reset import FactoryReset


class Init(BaseState):
    def enter(self):
        print(">> Entering state INIT")
        # print(self.context.diode.buf)

    def exit(self):
        print(">> Exiting state INIT")
        self.context.devices.get(ALIAS_DIAG_LED).off()

    def exec(self) -> BaseState:
        # reads settings from json file
        try:
            with open(SETTINGS_FILE) as file:
                data = json.load(file)
            self.context.settings = Settings(**data)
        except Exception as error:
            print("Cannot load settings:", error)
            return FactoryReset(self.context)

        btn = self.context.devices.get(ALIAS_SERVICE_BTN)
        # check if pin is grounded
        if btn.is_pressed():
            return ServiceTerminal(self.context)

        # if hold 6 s goes to factory_reset
        control_btn = self.context.devices.get(ALIAS_CONTROL_BTN)
        if control_btn.is_pressed():
            pressed_at = time.ticks_ms()
            reset_requested = False

            # check if is held 6 s
            while control_btn.is_pressed():
                if time.ticks_diff(time.ticks_ms(), pressed_at) >= LONG_PRESS_DURATION:
                    self.context.devices.get(ALIAS_DIAG_LED).color((255, 0, 255))
                    reset_requested = True
                    break
                time.sleep_ms(20)

            # waits until button is no longer pressed and goes to reset_factory
            if reset_requested:
                while control_btn.is_pressed():
                    time.sleep_ms(20)
                return FactoryReset(self.context)

        led = self.context.devices.get(ALIAS_DIAG_LED)
        led.color((255, 0, 255))
        time.sleep(0.5)
        led.color((0, 255, 255))
        time.sleep(0.5)
        led.color((255, 255, 0))
        time.sleep(0.5)
        return Measurement(self.context)



