class DeviceManager:
    def __init__(self):
        self._devices = []

    def register(self, device):
        # register new device if new alias (or new device completely)
        for existing in self._devices:
            for alias in device.aliases:
                if alias in existing.aliases:
                    raise ValueError(f'Device with alias "{alias}" already registered.')

        self._devices.append(device)

    def __iter__(self):
        # can iterate
        return iter(self._devices)

    def get(self, alias_or_capability):
        # find by alias
        if isinstance(alias_or_capability, str):
            for device in self._devices:
                if alias_or_capability in device.aliases:
                    return device

        # find by mixin (device)
        else:
            for device in self._devices:
                # check if device is in devices
                if isinstance(device, alias_or_capability):
                    return device

        return None