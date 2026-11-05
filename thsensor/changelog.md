# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2026.12] - 2026-11-02

### Added

- `constants.py`
  - constant `ALIAS_AP` – alias of the WiFi access point
- `lib/microdot/`
  - web framework Microdot 2.7.0 with the extensions `utemplate` and `auth`
- `lib/utemplate/`
  - template engine used by Microdot
- `lib/ds3231_gen.py`
  - driver of the real-time clock DS3231
- `web/static/pico.min.css`
  - stylesheet Pico CSS for the web interface
- `hw/mixins/actuators/colorlight.py`
  - color `Color.CYAN`

### Changed

- `lib/readme.md`
  - homepage, source and license of the third-party libraries


## [2026.11] - 2026-10-27

### Added

- `constants.py`
  - constant `DEVICE_TYPE` – type of the device (`'thsensor'`); used e.g. as
    the default prefix of MQTT topics
- `models/metric.py`
  - model `Metric` – a single measured value of the device (`dt`, `name`,
    `value`, `units`); `dt` is checked by `iso8601()`
- `models/telemetry.py`
  - model `Telemetry` – the metrics of the device sent at once in a single
    message (`dt`, `metrics`); `dt` is checked by `iso8601()`
- `models/validators.py`
  - reusable checks of field values of the models; the only skeleton file
    you may extend with your own checks (keep it when copying a new version)
  - function `iso8601()` – checks that the value is a date and time in UTC
    in the format `YYYY-MM-DDTHH:MM:SSZ`


## [2026.10] - 2026-10-26

### Added

- `constants.py`
  - constant `MQTT_KEEPALIVE` – keepalive interval of the MQTT connection in
    seconds; the broker publishes the last will of the device when it hears
    nothing from it for about 1.5 times this interval
- `exceptions.py`
  - exceptions of the smart device: base class `DeviceError` and its
    subclasses `NetworkError`, `MQTTError` and `SensorError`
- `hw/mixins/io/serial.py`
  - class variable `newline` of `SerialMixin` – line ending used on the serial
    line (`b'\r\n'`); a device may override it
- `hw/mixins/sensors/pressure.py`
  - `PressureMixin` – capability of a sensor measuring atmospheric pressure;
    method `pressure()` returns the pressure in hectopascals (hPa)

### Changed

- `hw/mixins/io/serial.py`
  - `SerialMixin.input()` echoes the end of the line as `newline` instead of
    the fixed `b'\r\n'`


## [2026.9] - 2026-10-12

### Changed

- `states/base.py`
  - type hints of `BaseState` allow `None`: class variable `name` is
    `str | None` and `exec()` returns `BaseState | None`

### Fixed

- `hw/mixins/network/wifi.py`
  - the docstring of `WiFiMixin.scan()` describes the values returned by
    the CYW43439 module: `security` is a bit mask and the last item is
    the number of times the access point was seen (`count`), not `hidden`;
    the values of the ESP32 port were described before
- `models/base.py`
  - `BaseModel` runs field validators before the value is stored; when
    a validator raises an exception, the field keeps its previous value


## [2026.8] - 2026-10-11

### Fixed

- `hw/mixins/io/serial.py`
  - `SerialMixin` derives from `io.IOBase`; without it `print(..., file=device)`
    with a serial device failed in MicroPython with `OSError: stream operation
    not supported`


## [2026.7] - 2026-10-11

### Added

- `constants.py`
  - constant `ALIAS_SERIAL` – alias of the serial line of the service
    terminal
- `hw/mixins/actuators/colorlight.py`
  - colors `OFF`, `WHITE`, `ORANGE` and `PURPLE` in the class `Color`
- `hw/mixins/io/serial.py`
  - method `input()` of `SerialMixin` – reads a line typed by the user over
    a serial device and echoes it back; built on `read()`, `write()` and
    `any()`

### Changed

- `hw/mixins/io/serial.py`
  - `SerialMixin` no longer requires `readline()`; nothing used it
  - `write()` accepts both bytes and strings like `machine.UART.write()`, so
    a serial device can be the output stream of `print()`
  - documentation of the module, the mixin and all its methods
- `commands/base.py`
  - `.__call__()` declares the return type `None` like the commands
    implementing it
  - `.__call__()` takes the stream `out` the command writes its output to
    (defaults to `sys.stdout`), so the caller decides where the output goes
  - the example in the docstring writes its output to the stream `out`
- `commands/empty.py`, `commands/unknown.py`
  - `.__call__()` takes the stream `out` like `BaseCommand.__call__()`;
    `UnknownCommand` writes its message to it


## [2026.6] - 2026-10-06

### Added

- `commands/empty.py`
  - class `EmptyCommand` – Null Object returned by the parser for an empty
    line; it does nothing
- `commands/unknown.py`
  - class `UnknownCommand` – Null Object returned by the parser for a command
    which is not registered; it prints `Unknown command: <name>`
- `parser.py`
  - indexing by name (`parser['reset']`) returns the registered command

### Changed

- `parser.py`
  - `.parse()` always returns the pair `(command, params)`; instead of `None`
    it returns `EmptyCommand` for an empty line and `UnknownCommand` for an
    unknown command
  - the usage example in the docstring calls the command as `cmd(params)`

### Removed

- `commands/base.py`
  - method `.__str__()`; the class variable `usage` stays


## [2026.5] - 2026-10-05

### Added

- `version.py`
  - version of the firmware (`VERSION`, `VERSION_TUPLE`), date of the build
    (`BUILD_DATE`), git commit (`BUILD`) and the board (`BOARD`); the command
    `version` in the service terminal shows them


## [2026.4] - 2026-10-05

### Fixed

- `commands/__init__.py`
  - the package imported commands which are not part of the skeleton, so
    importing `commands.base` (and `parser.py`) failed with `ImportError`;
    the file is empty now
- `parser.py`
  - `.parse()` failed with `ValueError` for an empty line (or a line with
    whitespace only); it returns `None` now, like for an unknown command


## [2026.3] - 2026-10-04

### Added

- `constants.py`
  - constant `UART_ID` – number of the UART bus used by the service terminal
    (must match the pins `UART_TX_PIN` and `UART_RX_PIN`)
  - constant `I2C_ID` – number of the I2C bus (must match the pins
    `I2C_SDA_PIN` and `I2C_SCL_PIN`)
- `parser.py`
  - class `Parser` – command parser for the diagnostic mode (service terminal)
    implemented with the Registry design pattern: commands derived from
    `commands.base.BaseCommand` are registered with `.register()`, the method
    `.parse()` looks up the command for an input line and returns it together
    with its parameters
- `states/base.py`
  - return type for method `.exec()` is `BaseState`
  - exception `NotImplementedError` is added in `.exec()` method as default

### Changed

- `constants.py`
  - `SVC_PIN` is `15` instead of `16`, because pin `16` is used by the service
    terminal as `UART_TX_PIN`
- `states/base.py`
  - updated documentation for method `.exec()`


## [2026.2] - 2026-09-29

### Added

- `changelog.md` - this changelog file

### Changed

- `constants.py` - fixed issue with non-existing package pathlib


## [2026.1] - 2026-09-28

### Added

- Initial release.

[latest]: https://kurzy.kpi.fei.tuke.sk/iot1/downloads/thsensor-2026.4.tgz

