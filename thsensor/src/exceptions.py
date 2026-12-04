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


class CommandError(DeviceError):
    """The command of the service terminal can not be executed
    (e.g. wrong usage or unknown subcommand).

    Commands raise this exception instead of printing the error. The caller
    decides how to present it: the service terminal prints "Error: <message>",
    a remote command reports the message in the result of processing.
    """


class UsageError(CommandError):
    """The command was called incorrectly (e.g. wrong number of parameters,
    unknown subcommand)."""


class ExecutionError(CommandError):
    """The command was called correctly, but could not be carried out
    (e.g. settings file not found).

    Errors of the operations (e.g. NetworkError, MQTTError) are not
    translated to this exception, the command lets them pass through.
    """
