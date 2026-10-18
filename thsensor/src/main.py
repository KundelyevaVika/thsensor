from context import Context
from states.init import Init
from constants import (DHT_PIN, DIAG_LED_PIN,
                       ALIAS_TEMP, ALIAS_HUMIDITY, ALIAS_DIAG_LED, SVC_PIN, ALIAS_SERVICE_BTN,
                       UART_ID, UART_TX_PIN, UART_RX_PIN, UART_BAUDRATE, ALIAS_SERIAL, ALIAS_CONTROL_BTN,
                       BTN_PIN)
from hw.manager import DeviceManager
from hw.dht11 import DHT11
from hw.ws2812b import WS2812B
from hw.button import Button
from hw.serial_port import SerialPort
from hw.cyw43439 import CYW43439
from constants import ALIAS_WIFI

# -> - hint which class returns
def register_devices() -> DeviceManager:
    devices = DeviceManager()
    devices.register(DHT11(DHT_PIN, alias=[ALIAS_TEMP, ALIAS_HUMIDITY]))
    devices.register(WS2812B(DIAG_LED_PIN, 1, alias=ALIAS_DIAG_LED))
    devices.register(Button(SVC_PIN, alias=ALIAS_SERVICE_BTN))
    devices.register(SerialPort(UART_ID, UART_TX_PIN, UART_RX_PIN, UART_BAUDRATE, alias=ALIAS_SERIAL))
    devices.register(Button(BTN_PIN, alias=ALIAS_CONTROL_BTN))
    devices.register(CYW43439(alias=ALIAS_WIFI))
    return devices

if __name__ == "__main__":
    print('Smart Device Starts Here')

    context = Context(register_devices(), Init)
    context.run()

