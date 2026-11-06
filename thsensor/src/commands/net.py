import sys
import time
import network
from constants import ALIAS_WIFI
from .base import BaseCommand


class Net(BaseCommand):
    name = 'net'
    description = 'Manage network interface.'

    def scan(self):
        wifi = self.context.devices.get(ALIAS_WIFI)
        if not wifi.active():
            wifi.active(True)
        # fr scan all available networks by one command (omg)
        return wifi.scan()

    def connect(self, ssid, password):
        wifi = self.context.devices.get(ALIAS_WIFI)
        if not wifi.active():
            wifi.active(True)
        wifi.connect(ssid, password)

        timeout = 10
        if self.context.settings is not None:
            timeout = self.context.settings.wifi.timeout

        start = time.time()
        # wait until get IP or error status < 0
        # ждём, пока не получим IP или не случится ошибка (статус < 0)
        while wifi.status() != network.STAT_GOT_IP and wifi.status() >= 0:
            if time.time() - start > timeout:
                return "Error: Connection timed out."
            time.sleep(0.5)

        status = wifi.status()
        if status == network.STAT_GOT_IP:
            return wifi.ifconfig()
        elif status == network.STAT_WRONG_PASSWORD:
            return "Error: Wrong password."
        elif status == network.STAT_NO_AP_FOUND:
            return "Error: Network not found."
        else:
            return f"Error: Failed to connect (status {status})."

    def disconnect(self):
        wifi = self.context.devices.get(ALIAS_WIFI)
        if wifi.isconnected():
            wifi.disconnect()
            return True
        return False

    def deactivate(self):
        wifi = self.context.devices.get(ALIAS_WIFI)
        wifi.active(False)

    def stat(self):
        wifi = self.context.devices.get(ALIAS_WIFI)
        import ubinascii
        # get mac-address
        mac = ubinascii.hexlify(wifi.config('mac'), ':').decode()
        return {
            'active': wifi.active(),
            'status': wifi.status(),
            'mac': mac,
            'isconnected': wifi.isconnected(),
            'ifconfig': wifi.ifconfig() if wifi.isconnected() else None,
            'ssid': wifi.config('ssid') if wifi.isconnected() else None
        }

    def __call__(self, params: list, out=sys.stdout) -> None:
        if not params:
            print("Error: Wrong usage.", file=out)
            return

        subcmd = params[0]

        if subcmd == 'scan':
            print(f"{'SSID':<32} {'CH':>3} {'RSSI':>5}  {'SECURITY'}", file=out)
            print("-" * 60, file=out)
            for net in self.scan():
                # if network is hidden, net[0] has empty str
                ssid = net[0].decode() if net[0] else "(hidden)"
                ch = net[2]
                rssi = net[3]
                sec_raw = net[4]
                # WPA - Wi-Fi Protected Access
                sec = "open" if sec_raw == 0 else "WPA/WPA2"
                print(f"{ssid:<32} {ch:>3} {rssi:>5}  {sec}", file=out)

        elif subcmd == 'connect':
            if len(params) != 3:
                print("Error: Wrong usage.", file=out)
                return
            print(f"Connecting to {params[1]}...", file=out)
            res = self.connect(params[1], params[2])
            if isinstance(res, tuple):
                print(f"SSID      : {params[1]}", file=out)
                print(f"IP        : {res[0]}", file=out)
                print(f"Mask      : {res[1]}", file=out)
                print(f"Gateway   : {res[2]}", file=out)
                print(f"DNS       : {res[3]}", file=out)
            else:
                print(res, file=out)

        elif subcmd == 'disconnect':
            if self.disconnect():
                print("Disconnecting from network...", file=out)
            else:
                print("Error: Not connected.", file=out)

        elif subcmd == 'deactivate':
            self.deactivate()
            print("Deactivating interface.", file=out)

        elif subcmd == 'stat':
            s = self.stat()
            print(f"Active    : {'yes' if s['active'] else 'no'}", file=out)
            print(f"Status    : {s['status']}", file=out)
            print(f"MAC       : {s['mac']}", file=out)
            if s['isconnected']:
                print(f"SSID      : {s['ssid']}", file=out)
                print(f"IP        : {s['ifconfig'][0]}", file=out)
                print(f"Mask      : {s['ifconfig'][1]}", file=out)
                print(f"Gateway   : {s['ifconfig'][2]}", file=out)
                print(f"DNS       : {s['ifconfig'][3]}", file=out)
        else:
            print("Error: Wrong usage.", file=out)