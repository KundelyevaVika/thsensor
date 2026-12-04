"""Reusable checks of field values of the models.

Each check raises ValueError when the value is not valid, so it can be
called from a validator of any model. Besides the checks of the skeleton,
add your own reusable checks to this module (see the end of the file).

Example:
    class Metric(BaseModel):
        dt: str = Field(type=str)

        @validator('dt')
        def check_dt(self, value):
            iso8601(value)
"""

DIGITS = '0123456789'

# positions of the separators in "YYYY-MM-DDTHH:MM:SSZ"
SEPARATORS = {4: '-', 7: '-', 10: 'T', 13: ':', 16: ':', 19: 'Z'}

# date standard
def iso8601(value: str) -> None:
    """Checks that the value is a date and time in UTC in the format
    YYYY-MM-DDTHH:MM:SSZ (ISO 8601), e.g. "2026-10-26T07:05:00Z".

    Raises:
        ValueError: If the value is not in this format.
    """
    error = ValueError(f'Invalid date and time "{value}", expected YYYY-MM-DDTHH:MM:SSZ.')

    if len(value) != 20:
        raise error

    for index, char in enumerate(value):
        if index in SEPARATORS:
            if char != SEPARATORS[index]:
                raise error
        elif char not in DIGITS:
            raise error

    month = int(value[5:7])
    day = int(value[8:10])
    hour = int(value[11:13])
    minute = int(value[14:16])
    second = int(value[17:19])

    if not (1 <= month <= 12 and 1 <= day <= 31 and hour <= 23 and minute <= 59 and second <= 59):
        raise error


# Your own reusable checks follow. This module is the only file of the skeleton
# you may change, so do not overwrite it when copying a new skeleton version.

# one of given
def one_of(value, allowed) -> None:
    """Checks that the value is one of the allowed values."""
    if value not in allowed:
        raise ValueError(f'Value "{value}" must be one of: {", ".join(str(a) for a in allowed)}.')


def min_length(value: str, length: int, name: str = 'Value') -> None:
    """Checks that the string has at least `length` characters (None is allowed)."""
    if value is not None and len(value) < length:
        raise ValueError(f'{name} must have at least {length} characters.')


def hostname(value: str) -> None:
    """Checks a domain name or an IP address (no scheme, port or spaces)."""
    if value is None:
        return
    if value == '' or ' ' in value or '://' in value or ':' in value or '/' in value:
        raise ValueError(f'Invalid host "{value}", expected e.g. "broker.example.com".')
    for label in value.split('.'):
        if not label or len(label) > 63 or label.startswith('-') or label.endswith('-'):
            raise ValueError(f'Invalid host "{value}".')
        for char in label:
            if not (char.isalpha() or char.isdigit() or char == '-'):
                raise ValueError(f'Invalid host "{value}".')


def port(value: int) -> None:
    """Checks that the value is a TCP/UDP port number (1-65535)."""
    if not 1 <= value <= 65535:
        raise ValueError('Port must be in range 1-65535.')


def topic_prefix(value: str) -> None:
    """Checks a prefix of MQTT topics: no wildcards, no leading/trailing '/',
    no empty level."""
    if not value or '+' in value or '#' in value or value.startswith('/') \
            or value.endswith('/') or '//' in value:
        raise ValueError(f'Invalid topic prefix "{value}".')

def positive(value: int, name: str = 'Value') -> None:
    """Checks that the value is a positive number."""
    if value <= 0:
        raise ValueError(f'{name} must be a positive number.')