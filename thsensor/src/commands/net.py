import sys
from time import ticks_ms, ticks_diff, sleep_ms

import network

from constants import ALIAS_WIFI
from exceptions import NetworkError
from .base import BaseCommand

STATUS = {
    network.STAT_IDLE: 'idle',
    network.STAT_CONNECTING: 'connecting',
    network.STAT_GOT_IP: 'connected',
    network.STAT_WRONG_PASSWORD: 'wrong password',
    network.STAT_NO_AP_FOUND: 'no AP found',
    network.STAT_CONNECT_FAIL: 'connection failed',
}


# turn number into security mask
def security_name(mask: int) -> str:
    # 1 = WEP, 2 = WPA, 4 = WPA2
    if mask == 0:
        return 'open'
    wpa, wpa2 = mask & 2, mask & 4
    if wpa and wpa2:
        return 'WPA/WPA2'
    if wpa2:
        return 'WPA2'
    if wpa:
        return 'WPA'
    if mask & 1:
        return 'WEP'
    return 'unknown'


class Net(BaseCommand):
    name = 'net'
    description = 'Manage network interface.'
    usage = (
        ('net scan', 'Scan WiFi networks.'),
        ('net connect <ssid> <password>', 'Connect to WiFi network.'),
        ('net disconnect', 'Disconnect from network.'),
        ('net deactivate', 'Turn off network interface.'),
        ('net stat', 'Show interface status.'),
    )

    def _wifi(self):
        return self.context.devices.get(ALIAS_WIFI)

    # scan available networks
    def scan(self) -> list:
        wifi = self._wifi()
        if not wifi.active():
            wifi.active(True)
        result = []
        for ssid, bssid, channel, rssi, security, hidden in wifi.scan():
            result.append({
                'ssid': ssid.decode() or '(hidden)',
                'channel': channel,
                'rssi': rssi,
                'security': security_name(security),
            })
        return result

    def connect(self, ssid: str, password: str) -> dict:
        settings = self.context.settings
        timeout = settings.wifi.timeout if settings is not None else 10

        wifi = self._wifi()
        wifi.active(True)
        # doesn't block program - connecting process is parallel
        wifi.connect(ssid, password)

        start = ticks_ms()
        while ticks_diff(ticks_ms(), start) < timeout * 1000:
            # connecting is up to 10 s usually - watchdog timer 8 s
            self.context.feed()
            status = wifi.status()
            if status == network.STAT_GOT_IP:
                return self.stat()
            if status == network.STAT_WRONG_PASSWORD:
                wifi.disconnect()
                raise NetworkError('Wrong password.')
            if status == network.STAT_NO_AP_FOUND:
                wifi.disconnect()
                raise NetworkError('Network not found.')
            if status == network.STAT_CONNECT_FAIL:
                wifi.disconnect()
                raise NetworkError('Connection failed.')
            sleep_ms(200)

        wifi.disconnect()
        raise NetworkError('Connection timed out.')

    def disconnect(self) -> None:
        wifi = self._wifi()
        if not wifi.isconnected():
            raise NetworkError('Not connected.')
        wifi.disconnect()

    def deactivate(self) -> None:
        self._wifi().active(False)

    def stat(self) -> dict:
        wifi = self._wifi()
        mac = wifi.config('mac')
        result = {
            'active': wifi.active(),
            'status': STATUS.get(wifi.status(), str(wifi.status())),
            'mac': ':'.join(f'{b:02x}' for b in mac),
        }
        if wifi.isconnected():
            ip, mask, gateway, dns = wifi.ifconfig()
            result.update({
                'ssid': wifi.config('ssid'),
                'channel': wifi.config('channel'),
                'rssi': wifi.status('rssi'),
                'ip': ip, 'mask': mask, 'gateway': gateway, 'dns': dns,
            })
        return result

    def _print_connection(self, s, out):
        print(f"SSID      : {s['ssid']}", file=out)
        print(f"IP        : {s['ip']}", file=out)
        print(f"Mask      : {s['mask']}", file=out)
        print(f"Gateway   : {s['gateway']}", file=out)
        print(f"DNS       : {s['dns']}", file=out)

    def __call__(self, params: list, out=sys.stdout) -> None:
        if not params:
            print('Error: Wrong usage.', file=out)
            return
        sub, args = params[0], params[1:]

        if sub == 'scan' and not args:
            print(f"{'SSID':<32}  {'CH':>3}  {'RSSI':>5}  SECURITY", file=out)
            print(f"{'-' * 32}  ---  -----  ---------", file=out)
            for n in self.scan():
                print(f"{n['ssid']:<32}  {n['channel']:>3}  {n['rssi']:>5}  {n['security']}",
                      file=out)

        elif sub == 'connect':
            if len(args) != 2:
                print('Error: Wrong usage.', file=out)
                return
            print(f'Connecting to {args[0]}...', file=out)
            try:
                self._print_connection(self.connect(args[0], args[1]), out)
            except NetworkError as ex:
                print(f'Error: {ex}', file=out)

        elif sub == 'disconnect' and not args:
            try:
                self.disconnect()
                print('Disconnecting from network...', file=out)
            except NetworkError as ex:
                print(f'Error: {ex}', file=out)

        elif sub == 'deactivate' and not args:
            self.deactivate()
            print('Deactivating interface.', file=out)

        elif sub == 'stat' and not args:
            s = self.stat()
            print(f"Active    : {'yes' if s['active'] else 'no'}", file=out)
            print(f"Status    : {s['status']}", file=out)
            print(f"MAC       : {s['mac']}", file=out)
            if 'ip' in s:
                print(f"SSID      : {s['ssid']}", file=out)
                print(f"Channel   : {s['channel']}", file=out)
                print(f"RSSI      : {s['rssi']} dBm", file=out)
                print(f"IP        : {s['ip']}", file=out)
                print(f"Mask      : {s['mask']}", file=out)
                print(f"Gateway   : {s['gateway']}", file=out)
                print(f"DNS       : {s['dns']}", file=out)

        else:
            print('Error: Wrong usage.', file=out)
