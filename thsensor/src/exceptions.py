"""Exceptions of the smart device.

All errors of the device derive from DeviceError, so they can be caught
at once and told apart from errors in the program (e.g. TypeError) or in
the libraries. The subclasses group the errors by the area in which they
occurred; the specific cause is described by the message of the exception.

Low-level exceptions of the libraries (e.g. OSError of a sensor driver)
should be caught where they occur and raised again as one of these
exceptions, so the states of the device do not depend on the libraries.

Example:
    if not wlan.isconnected():
        raise NetworkError('Not connected.')
"""


class DeviceError(Exception):
    """Base class of all errors of the smart device."""


class NetworkError(DeviceError):
    """The network is not available (e.g. wrong password, network not found,
    connection timed out, not connected)."""


class MQTTError(DeviceError):
    """Connection to the MQTT broker or communication with it failed."""


class SensorError(DeviceError):
    """Measurement failed (e.g. the sensor does not respond)."""
