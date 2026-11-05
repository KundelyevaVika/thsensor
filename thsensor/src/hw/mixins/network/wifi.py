from .network import NetworkMixin


class WiFiMixin(NetworkMixin):
    def connect(self, ssid=None, key=None, *, bssid=None):
        """Connect to a wireless network.

        ssid: network name
        key: password / authentication key
        bssid: optional MAC address of a specific access point to connect to
        """
        raise NotImplementedError

    def disconnect(self):
        """Disconnect from the current wireless network."""
        raise NotImplementedError

    def scan(self) -> list:
        """Scan for available wireless networks.

        Returns a list of tuples:
            (ssid, bssid, channel, rssi, security, count)

        ssid: network name (bytes), b'' for a hidden network
        bssid: MAC address of the access point (bytes)
        channel: channel number
        rssi: signal strength in dBm
        security: bit mask of the security of the network
            bit 0 (1) = encrypted (WEP, if no other bit is set)
            bit 1 (2) = WPA
            bit 2 (4) = WPA2 (or WPA3)
            common values: 0 = open, 1 = WEP, 3 = WPA, 5 = WPA2,
            7 = WPA/WPA2
        count: how many times the access point was seen during the scan

        Note: the meaning of security and of the last item is valid for
        the CYW43439 module (RPi Pico 2 W). On other microcontrollers it may
        differ, e.g. on ESP32 security is a code (0 = open, 1 = WEP,
        2 = WPA-PSK, 3 = WPA2-PSK, 4 = WPA/WPA2-PSK, ...) and the last item
        tells whether the network is hidden.
        """
        raise NotImplementedError
