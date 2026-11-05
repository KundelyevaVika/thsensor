# import time
# import network
# import requests
# from machine import Pin
# from dht import DHT11 as DHT
#
# WIFI_SSID = 'SamsungS24FENetwork'
# WIFI_PASS = 'kivivika'
# WEBHOOK_URL = 'https://webhook.site/33aa0b92-fddf-4870-9cbc-c98ebc6606c8'
# SENSOR_PIN = 3
#
# # connect to wifi
# # STA_IF - device is a client
# wlan = network.WLAN(network.STA_IF)
# wlan.active(True)
#
# if not wlan.isconnected():
#     print('Connecting...')
#     wlan.connect(WIFI_SSID, WIFI_PASS)
#     # wait to connect
#     while not wlan.isconnected():
#         pass
#
# print('Wi-Fi подключен:', wlan.ifconfig())
#
# sensor = DHT(Pin(SENSOR_PIN, Pin.IN, Pin.PULL_UP))
#
# while True:
#     try:
#         # sensor measures
#         sensor.measure()
#         temp = sensor.temperature()
#         hum = sensor.humidity()
#         print(f"Temperature: {temp} °C | Humidity: {hum} %")
#
#         # send on website
#         # post() transforms Python dictionary to json format
#         response = requests.post(
#             WEBHOOK_URL,
#             json={"temperature": temp, "humidity": hum}
#         )
#         # close() to free controller's RAM
#         response.close()
#
#     except Exception as e:
#         print("Error: ", e)
#
#     # pause before next measurement
#     time.sleep(10)


from constants import (
    DHT_PIN, DIAG_LED_PIN, I2C_ID, I2C_SDA_PIN, I2C_SCL_PIN,
    SVC_PIN, UART_ID, UART_TX_PIN, UART_RX_PIN, UART_BAUDRATE,
    ALIAS_TEMP, ALIAS_HUMIDITY, ALIAS_DIAG_LED, ALIAS_RTC,
    ALIAS_SERVICE_BTN, ALIAS_SERIAL, ALIAS_WIFI
)
from hw.manager import DeviceManager
from hw.dht11 import DHT11
from hw.ws2812b import WS2812B
from hw.ds3231 import DS3231
from hw.button import Button
from hw.serial_port import SerialPort
from context import Context
from states.init import Init
from hw.cyw43439 import CYW43439

def register_devices() -> DeviceManager:
    # register devices in manager
    manager = DeviceManager()
    manager.register(DHT11(DHT_PIN, alias=[ALIAS_TEMP, ALIAS_HUMIDITY]))
    manager.register(WS2812B(DIAG_LED_PIN, 1, alias=ALIAS_DIAG_LED))
    manager.register(DS3231(I2C_ID, I2C_SDA_PIN, I2C_SCL_PIN, alias=ALIAS_RTC))
    manager.register(Button(SVC_PIN, alias=ALIAS_SERVICE_BTN))
    manager.register(SerialPort(UART_ID, UART_TX_PIN, UART_RX_PIN, UART_BAUDRATE, alias=ALIAS_SERIAL))
    manager.register(CYW43439(alias=ALIAS_WIFI))
    return manager

if __name__ == '__main__':
    context = Context(register_devices(), Init)
    context.run()