import network

from .base import BaseDevice
from .mixins.network.network import NetworkMixin
from .mixins.network.wifi import WiFiMixin

# parents are: WiFiMixin, NetworkMixin, BaseDevice
class CYW43439(WiFiMixin, NetworkMixin, BaseDevice):
    name = 'CYW43439'
    description = 'Built-in WiFi module (Raspberry Pi Pico 2 W)'

    def __init__(self, alias=None):
        BaseDevice.__init__(self, alias)
        # as network client
        self._wlan = network.WLAN(network.STA_IF)

    # ---------- NetworkMixin ----------
    def active(self, is_active=None):
        if is_active is None:
            return self._wlan.active()
        return self._wlan.active(is_active)

    def isconnected(self) -> bool:
        return self._wlan.isconnected()

    def status(self, param=None):
        if param is None:
            return self._wlan.status()
        return self._wlan.status(param)

    def ipconfig(self, param=None, **kwargs):
        if param is None:
            return self._wlan.ipconfig(**kwargs)
        return self._wlan.ipconfig(param)

    def ifconfig(self, *args):            # staršie API, (ip, mask, gw, dns)
        return self._wlan.ifconfig(*args)

    def config(self, param=None, **kwargs):
        if param is None:
            return self._wlan.config(**kwargs)
        return self._wlan.config(param)

    def deinit(self):
        self._wlan.deinit()

    # ---------- WiFiMixin ----------
    def connect(self, ssid=None, key=None, *, bssid=None):
        if bssid is None:
            return self._wlan.connect(ssid, key)
        return self._wlan.connect(ssid, key, bssid=bssid)

    def disconnect(self):
        return self._wlan.disconnect()

    def scan(self) -> list:
        return self._wlan.scan()
