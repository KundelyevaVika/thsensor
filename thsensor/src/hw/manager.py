# to register devices

class DeviceManager:
    def __init__(self):
        self._devices = []

    def register(self, device) -> None:
        # only unique devices
        for alias in device.aliases:
            if self.get(alias) is not None:
                raise ValueError(f'Device with alias "{alias}" already registered.')
        self._devices.append(device)

    def get(self, alias_or_capability):
        # find by device's alias or ability
        for device in self._devices:
            if isinstance(alias_or_capability, str):
                if alias_or_capability in device.aliases:
                    return device
            elif isinstance(device, alias_or_capability):
                return device
        return None

    # iterable
    def __iter__(self):
        return iter(self._devices)

    def __len__(self):
        return len(self._devices)
