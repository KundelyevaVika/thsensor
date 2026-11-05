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
