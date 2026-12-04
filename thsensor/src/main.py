from constants import (DHT_PIN, DIAG_LED_PIN, BTN_PIN, SVC_PIN,
                       I2C_ID, I2C_SDA_PIN, I2C_SCL_PIN,
                       UART_ID, UART_TX_PIN, UART_RX_PIN, UART_BAUDRATE,
                       ALIAS_TEMP, ALIAS_HUMIDITY, ALIAS_DIAG_LED, ALIAS_RTC,
                       ALIAS_SERVICE_BTN, ALIAS_CONTROL_BTN, ALIAS_SERIAL,
                       ALIAS_WIFI, ALIAS_AP, ALIAS_POWER)
from context import Context
from hw.button import Button
from hw.cyw43439 import CYW43439
from hw.cyw43439_ap import CYW43439AP
from hw.dht11 import DHT11
from hw.ds3231 import DS3231
from hw.manager import DeviceManager
from hw.serial_port import SerialPort
from hw.ws2812b import WS2812B
from states.init import Init
from hw.power_monitor import PowerMonitor
import sys
import time
import machine


def register_devices() -> DeviceManager:
    devices = DeviceManager()
    # register all devices attached to microcontroller
    devices.register(DHT11(DHT_PIN, alias=[ALIAS_TEMP, ALIAS_HUMIDITY]))
    devices.register(WS2812B(DIAG_LED_PIN, 1, alias=ALIAS_DIAG_LED))
    devices.register(DS3231(I2C_ID, I2C_SDA_PIN, I2C_SCL_PIN, alias=ALIAS_RTC))
    devices.register(Button(SVC_PIN, alias=ALIAS_SERVICE_BTN))
    devices.register(SerialPort(UART_ID, UART_TX_PIN, UART_RX_PIN,
                                UART_BAUDRATE, alias=ALIAS_SERIAL))
    devices.register(Button(BTN_PIN, alias=ALIAS_CONTROL_BTN))
    devices.register(CYW43439(alias=ALIAS_WIFI))
    devices.register(CYW43439AP(alias=ALIAS_AP))
    devices.register(PowerMonitor(alias=ALIAS_POWER))
    return devices


if __name__ == '__main__':
    # run context (that's where it all has started)
    try:
        context = Context(register_devices(), Init)
        context.run()
    except Exception as ex:
        print('Fatal error, restarting:')
        sys.print_exception(ex)
        # give user some time to read error message or press Ctrl + C before reset
        time.sleep(5)
        machine.reset()