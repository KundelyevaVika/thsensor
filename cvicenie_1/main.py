from machine import Pin
from dht import DHT11 as DHT
import time
import network
import requests



wlan = network.WLAN(network.STA_IF)
wlan.active(True)

if not wlan.isconnected():
    print('Connecting to network...')
    wlan.connect('SamsungS24FENetwork', 'kivivika')
    while not wlan.isconnected():
        pass

print('Network config:', wlan.ifconfig())

sensor = DHT(Pin(3, Pin.IN, Pin.PULL_UP))

while True:
    sensor.measure()
    temperature = sensor.temperature()
    humidity = sensor.humidity()

    print(f"Temperature: {temperature} °C | Humidity: {humidity} %")

    response = requests.post(
        "https://webhook.site/ead0d6eb-9b37-4441-b41f-e2600aa8459e",
        json={
            "temperature": temperature,
            "humidity": humidity,
        },
    )

    response.close()

    time.sleep(10)