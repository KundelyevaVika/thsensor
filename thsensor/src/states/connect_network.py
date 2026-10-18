import network
import time
from states.base import BaseState
from states.Sleep import Sleep
from constants import ALIAS_WIFI


class ConnectNetwork(BaseState):
    def enter(self):
        print(">> Entering state CONNECT NETWORK")

    def exit(self):
        print(">> Exiting state CONNECT NETWORK")

    def exec(self):
        settings = self.context.settings.wifi
        wifi = self.context.devices.get(ALIAS_WIFI)

        if not settings.ssid:
            print("WiFi network is not configured.")
            return Sleep(self.context)

        try:
            wifi.active(True)

            # connect to wifi if not connected
            if not wifi.isconnected():
                print(f"Connecting to {settings.ssid}...")
                started_at = time.ticks_ms()
                # connect to wifi from the loaded settings
                wifi.connect(settings.ssid, settings.password)

                # try again and again (like in command net connect)
                while not wifi.isconnected():
                    status = wifi.status()

                    if status in (
                        network.STAT_WRONG_PASSWORD,
                        network.STAT_NO_AP_FOUND,
                        network.STAT_CONNECT_FAIL,
                    ):
                        print(f"Connection failed. Status: {status}")
                        wifi.disconnect()
                        return Sleep(self.context)

                    elapsed = time.ticks_diff(time.ticks_ms(), started_at)
                    if elapsed >= settings.timeout * 1000:
                        print("Connection timed out.")
                        wifi.disconnect()
                        return Sleep(self.context)

                    time.sleep_ms(100)

            ip, mask = wifi.ipconfig('addr4')
            print(f"Connected. IP: {ip}")

        except Exception as error:
            print(f"WiFi error: {error}")

        return Sleep(self.context)