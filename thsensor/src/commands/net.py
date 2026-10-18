import sys
from .base import BaseCommand
from constants import ALIAS_WIFI
import network
import time


class Net(BaseCommand):
    name = 'net'
    description = 'Manage network interface.'

    def __call__(self, params: list, out=sys.stdout) -> None:
        if not params:
            print('Error: Wrong usage.', file=out)
            return

        # first - subcommand, other - para  meters
        subcommand = params[0]
        arguments = params[1:]
        # uses methods from class CYW43439
        self.wifi = self.context.devices.get(ALIAS_WIFI)

        if subcommand == 'scan':
            self.scan(arguments, out)
        elif subcommand == 'connect':
            self.connect(arguments, out)
        elif subcommand == 'disconnect':
            self.disconnect(arguments, out)
        elif subcommand == 'deactivate':
            self.deactivate(arguments, out)
        elif subcommand == 'stat':
            self.stat(arguments, out)
        else:
            print('Error: Wrong usage.', file=out)

    def scan(self, params, out):
        if params:
            print('Error: Wrong usage.', file=out)
            return

        try:
            self.wifi.active(True)
            networks = self.wifi.scan()
        except Exception as error:
            print(f'Error: {error}', file=out)
            return

        print(f'{"SSID":32}  {"CH":>3}  {"RSSI":>5}  SECURITY', file=out)
        print('-' * 58, file=out)

        for item in networks:
            ssid = item[0].decode() if item[0] else '(hidden)'
            channel = item[2]
            rssi = item[3]
            security = item[4]

            if security & 2 and security & 4:
                label = 'WPA/WPA2'
            elif security & 4:
                label = 'WPA2'
            elif security & 2:
                label = 'WPA'
            elif security & 1:
                label = 'WEP'
            elif security == 0:
                label = 'open'
            else:
                label = 'unknown'

            print(
                f'{ssid:32}  {channel:3}  {rssi:5}  {label}',
                file=out,
            )

    def connect(self, params, out):
        if len(params) != 2:
            print('Error: Wrong usage.', file=out)
            return

        if self.context.settings is None:
            print('Error: Settings not loaded.', file=out)
            return

        ssid, password = params
        timeout_ms = self.context.settings.wifi.timeout * 1000

        print(f'Connecting to {ssid}...', file=out)

        try:
            self.wifi.active(True)
            self.wifi.disconnect()

            started_at = time.ticks_ms()
            self.wifi.connect(ssid, password)

            # try again and again
            while not self.wifi.isconnected():
                status = self.wifi.status()

                if status == network.STAT_WRONG_PASSWORD:
                    self.wifi.disconnect()
                    print('Error: Wrong password.', file=out)
                    return

                if status == network.STAT_NO_AP_FOUND:
                    self.wifi.disconnect()
                    print('Error: Network not found.', file=out)
                    return

                if status == network.STAT_CONNECT_FAIL:
                    self.wifi.disconnect()
                    print('Error: Connection failed.', file=out)
                    return

                if time.ticks_diff(time.ticks_ms(), started_at) >= timeout_ms:
                    self.wifi.disconnect()
                    print('Error: Connection timed out.', file=out)
                    return

                time.sleep_ms(100)

            # read parameters
            ip, mask = self.wifi.ipconfig('addr4')
            gateway = self.wifi.ipconfig('gw4')
            dns = network.ipconfig('dns')

            print(f'SSID      : {ssid}', file=out)
            print(f'IP        : {ip}', file=out)
            print(f'Mask      : {mask}', file=out)
            print(f'Gateway   : {gateway}', file=out)
            print(f'DNS       : {dns}', file=out)

        except Exception as error:
            print(f'Error: {error}', file=out)

    def disconnect(self, params, out):
        if params:
            print('Error: Wrong usage.', file=out)
            return

        try:
            if not self.wifi.isconnected():
                print('Error: Not connected.', file=out)
                return

            print('Disconnecting from network...', file=out)
            self.wifi.disconnect()
        except Exception as error:
            print(f'Error: {error}', file=out)

    def deactivate(self, params, out):
        if params:
            print('Error: Wrong usage.', file=out)
            return

        try:
            if not self.wifi.active():
                print('Interface is already deactivated.', file=out)
                return

            self.wifi.deinit()
            print('Deactivating interface.', file=out)
        except Exception as error:
            print(f'Error: {error}', file=out)

    def stat(self, params, out):
        if params:
            print('Error: Wrong usage.', file=out)
            return

        try:
            active = self.wifi.active()
            status = self.wifi.status()

            status_names = {
                network.STAT_IDLE: 'idle',
                network.STAT_CONNECTING: 'connecting',
                network.STAT_GOT_IP: 'connected',
                network.STAT_WRONG_PASSWORD: 'wrong password',
                network.STAT_NO_AP_FOUND: 'no AP found',
                network.STAT_CONNECT_FAIL: 'connection failed',
            }

            status_text = status_names.get(status, str(status))
            # mac address of pico
            mac = self.wifi.config('mac')
            # make normal str from mac bytes
            mac_text = ':'.join(f'{byte:02x}' for byte in mac)

            active_text = 'yes' if active else 'no'
            print(f'Active    : {active_text}', file=out)
            print(f'Status    : {status_text}', file=out)
            print(f'MAC       : {mac_text}', file=out)

            if not self.wifi.isconnected():
                return

            ssid = self.wifi.config('ssid')
            channel = self.wifi.config('channel')
            rssi = self.wifi.status('rssi')
            ip, mask = self.wifi.ipconfig('addr4')
            gateway = self.wifi.ipconfig('gw4')
            dns = network.ipconfig('dns')

            print(f'SSID      : {ssid}', file=out)
            print(f'Channel   : {channel}', file=out)
            print(f'RSSI      : {rssi} dBm', file=out)
            print(f'IP        : {ip}', file=out)
            print(f'Mask      : {mask}', file=out)
            print(f'Gateway   : {gateway}', file=out)
            print(f'DNS       : {dns}', file=out)

        except Exception as error:
            print(f'Error: {error}', file=out)