from .base import BaseDevice


class DeviceManager:
    def __init__(self):
        self._devices = []

    # add device
    def register(self, device: BaseDevice):
        for alias in device.aliases:
            if self._find_by_alias(alias) is not None:
                raise ValueError(f'Device with alias "{alias}" already registered.')
        self._devices.append(device)

    def _find_by_alias(self, alias: str):
        for device in self._devices:
            if alias in device.aliases:
                return device
        return None

    def get(self, alias_or_capability):
        # if gave str, look for str
        if isinstance(alias_or_capability, str):
            return self._find_by_alias(alias_or_capability)
        # if gave class, look for class (is device a given class?)
        for device in self._devices:
            if isinstance(device, alias_or_capability):
                return device
        return None

    # makes devices[] iterable
    def __iter__(self):
        return iter(self._devices)