from .base import BaseModel, Field, validator
from .validators import iso8601


class Result(BaseModel):
    """Result of processing a message from the topic <base_topic>/set or
    <base_topic>/cmd, sent to the topic <base_topic>/set/result or
    <base_topic>/cmd/result.

    The processing stops at the first error, so the list of errors is either
    empty (everything succeeded) or contains the message of the error.

    Example:
        Result(dt='2026-11-15T07:05:00Z', errors=[])
        Result(dt='2026-11-15T07:05:00Z',
               errors=['Setting "wifi.ssid" can not be changed remotely.'])
    """
    dt: str = Field(type=str)  # time of processing (ISO 8601, UTC)
    errors: list = Field(default_factory=list)  # error messages; empty list = success

    @validator('dt')
    def check_dt(self, value):
        iso8601(value)
