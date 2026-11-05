import network
from .base import BaseDevice
from .mixins.network.network import NetworkMixin
from .mixins.network.wifi import WiFiMixin


class CYW43439(NetworkMixin, WiFiMixin, BaseDevice):
    name = 'CYW43439'
    description = 'Built-in WiFi module (Raspberry Pi Pico 2 W)'

    def __init__(self, alias=None):
        BaseDevice.__init__(self, alias)
        self.wlan = network.WLAN(network.STA_IF)

    def active(self, *args, **kwargs):
        return self.wlan.active(*args, **kwargs)

    def connect(self, *args, **kwargs):
        return self.wlan.connect(*args, **kwargs)

    def disconnect(self):
        return self.wlan.disconnect()

    def isconnected(self):
        return self.wlan.isconnected()

    def scan(self):
        return self.wlan.scan()

    def status(self, *args, **kwargs):
        return self.wlan.status(*args, **kwargs)

    def ifconfig(self, *args, **kwargs):
        return self.wlan.ifconfig(*args, **kwargs)

    def config(self, *args, **kwargs):
        return self.wlan.config(*args, **kwargs)