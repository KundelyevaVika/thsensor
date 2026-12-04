# boot.py – runs before main.py
import network
import machine

from constants import DEVICE_TYPE, CPU_FREQ
from identity import DEVICE_ID

# must be set before connecting to WiFi, is lost after hard reset -> set on every start
network.hostname(f'{DEVICE_TYPE}-{DEVICE_ID}')

# working frequency of the microcontroller is part of device design
machine.freq(CPU_FREQ)