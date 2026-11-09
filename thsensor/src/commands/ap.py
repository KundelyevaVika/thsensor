import sys

import network

from constants import ALIAS_AP, DEVICE_TYPE
from identity import DEVICE_ID
from .base import BaseCommand


class AP(BaseCommand):
    name = 'ap'
    description = 'Manage access point.'
    usage = (
        ('ap start', 'Start access point.'),
        ('ap stop', 'Stop access point.'),
        ('ap stat', 'Show access point status.'),
    )

    def _ap(self):
        return self.context.devices.get(ALIAS_AP)

    # ---------- операции ----------
    def ssid(self) -> str:
        return f'{DEVICE_TYPE}-{DEVICE_ID}'

    def password(self):
        settings = self.context.settings
        if settings is None:
            return None
        return settings.ap.password

    def start(self) -> None:
        ap = self._ap()
        password = self.password()
        if password is None:
            ap.config(ssid=self.ssid(), security=network.WLAN.SEC_OPEN)
        else:
            ap.config(ssid=self.ssid(), key=password,
                      security=network.WLAN.SEC_WPA_WPA2)
        ap.active(True)

    def stop(self) -> None:
        self._ap().active(False)

    def stat(self) -> dict:
        ap = self._ap()
        result = {'active': ap.active()}
        if result['active']:
            try:
                security = ap.config('security')
            except (ValueError, OSError):
                security = None if self.password() is None else 1
            result['ssid'] = ap.config('ssid')
            result['security'] = 'open' if not security else 'WPA/WPA2'
            result['ip'] = ap.ifconfig()[0]
            result['clients'] = len(ap.status('stations'))
        return result

    # ---------- вывод ----------
    def __call__(self, params: list, out=sys.stdout) -> None:
        if len(params) != 1 or params[0] not in ('start', 'stop', 'stat'):
            print('Error: Wrong usage.', file=out)
            return

        sub = params[0]
        if sub == 'start':
            self.start()
            print(f'Access point {self.ssid()} started.', file=out)
        elif sub == 'stop':
            self.stop()
            print('Access point stopped.', file=out)
        else:
            s = self.stat()
            print(f"Active   : {'yes' if s['active'] else 'no'}", file=out)
            if s['active']:
                print(f"SSID     : {s['ssid']}", file=out)
                print(f"Security : {s['security']}", file=out)
                print(f"IP       : {s['ip']}", file=out)
                print(f"Clients  : {s['clients']}", file=out)
