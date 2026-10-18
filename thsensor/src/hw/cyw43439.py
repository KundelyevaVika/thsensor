import network
from .base import BaseDevice
from .mixins.network.network import NetworkMixin
from .mixins.network.wifi import WiFiMixin


# CYW43439 - wireless communication chip models
class CYW43439(WiFiMixin, NetworkMixin, BaseDevice):
    name = 'CYW43439'
    description = 'Built-in WiFi module (Raspberry Pi Pico 2 W)'

    def __init__(self, alias=None):
        BaseDevice.__init__(self, alias)
        # creat wlan object
        self._wlan = network.WLAN(network.WLAN.IF_STA)

    # turns on, turn off
    def active(self, is_active=None):
        if is_active is None:
            return self._wlan.active()
        return self._wlan.active(is_active)

    def isconnected(self) -> bool:
        return self._wlan.isconnected()

    # returns status of exact indicator, f.e. rssi
    def status(self, param=None):
        if param is None:
            return self._wlan.status()
        return self._wlan.status(param)

    # read IP parameters or set them
    def ipconfig(self, param=None, **kwargs):
        if param is None:
            # just read
            return self._wlan.ipconfig(**kwargs)
        # set
        return self._wlan.ipconfig(param, **kwargs)

    # if parameters to set (f.e. dhcp4=True), then only kwargs
    # if parameters to get (f.e. addr4), then only param
    def config(self, param=None, **kwargs):
        if param is None:
            return self._wlan.config(**kwargs)
        return self._wlan.config(param, **kwargs)

    # bssid - mac address of share point
    def connect(self, ssid=None, key=None, *, bssid=None):
        if bssid is None:
            return self._wlan.connect(ssid, key)
        return self._wlan.connect(ssid, key, bssid=bssid)

    # disconnects from wifi but interface is on
    def disconnect(self):
        return self._wlan.disconnect()

    # finds available wifi networks
    def scan(self) -> list:
        return self._wlan.scan()

    # turns off interface
    def deinit(self):
        self._wlan.active(False)