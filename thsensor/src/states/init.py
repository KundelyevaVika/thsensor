import time
import json
from .base import BaseState
from .measurement import Measurement
from .service_terminal import ServiceTerminal
from .factory_reset import FactoryReset
from constants import ALIAS_DIAG_LED, ALIAS_SERVICE_BTN, ALIAS_CONTROL_BTN, SETTINGS_FILE, LONG_PRESS_DURATION
from models.settings import Settings
from commands.rtc import RTC

class Init(BaseState):
    def exec(self):
        led = self.context.devices.get(ALIAS_DIAG_LED)
        if led:
            led.color((0, 255, 0))

        # copy time from rtc to pico
        RTC(self.context).restore()

        # go to service mode if pin is grounded
        svc_btn = self.context.devices.get(ALIAS_SERVICE_BTN)
        if svc_btn and svc_btn.is_pressed():
            return ServiceTerminal(self.context)

        # check long button press for factory reset
        ctrl_btn = self.context.devices.get(ALIAS_CONTROL_BTN)
        if ctrl_btn and ctrl_btn.is_pressed():
            start_press = time.ticks_ms()
            while ctrl_btn.is_pressed():
                if time.ticks_diff(time.ticks_ms(), start_press) >= LONG_PRESS_DURATION:
                    if led:
                        led.color((128, 0, 128))
                    # when button isn't pressed again - go to factory reset mode
                    while ctrl_btn.is_pressed():
                        pass
                    return FactoryReset(self.context)

        # load settings
        try:
            with open(SETTINGS_FILE, 'r') as f:
                data = json.load(f)
                self.context.settings = Settings(**data)
        except (OSError, ValueError):
            return FactoryReset(self.context)

        return Measurement(self.context)