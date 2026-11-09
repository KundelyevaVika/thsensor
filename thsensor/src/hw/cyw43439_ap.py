import network

from .base import BaseDevice
from .mixins.network.network import NetworkMixin


class CYW43439AP(NetworkMixin, BaseDevice):
    name = 'CYW43439 AP'
    description = 'Access point of the built-in WiFi module (Raspberry Pi Pico 2 W)'

    def __init__(self, alias=None):
        BaseDevice.__init__(self, alias)
        # connects to network as access point
        self._wlan = network.WLAN(network.AP_IF)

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

    # ipconfig - IP settings of network interface (address, gate etc.)
    def ipconfig(self, param=None, **kwargs):
        if param is None:
            # ipconfig(addr4='192.168.4.1/24', gw4='192.168.4.1') - set settings
            return self._wlan.ipconfig(**kwargs)
        # ipconfig('gw4') - only read and return
        return self._wlan.ipconfig(param)

    # return IP settings if None, otherwise set settings
    def ifconfig(self, *args):
        return self._wlan.ifconfig(*args)

    # like ipconfig, but Wi-Fi settings instead of IP
    def config(self, param=None, **kwargs):
        if param is None:
            return self._wlan.config(**kwargs)
        return self._wlan.config(param)

    # clear driver (aka turn off)
    def deinit(self):
        self._wlan.deinit()
