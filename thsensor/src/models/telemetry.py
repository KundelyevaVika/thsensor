from .base import BaseModel, Field, validator
from .validators import iso8601


class Telemetry(BaseModel):
    """Telemetry of the device: the metrics sent at once in a single message.

    Example:
        Telemetry(dt='2026-10-26T07:05:00Z', metrics=[
            Metric(dt='2026-10-26T07:00:00Z', name='humidity', value=70, units='%RH'),
        ])
    """
    dt: str = Field(type=str)  # time of sending (ISO 8601, UTC)
    metrics: list = Field(default_factory=list)  # list of Metric

    @validator('dt')
    def check_dt(self, value):
        iso8601(value)
