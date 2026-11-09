from .base import BaseModel, Field, validator
from .validators import iso8601


class Metric(BaseModel):
    """A single measured value of the device.

    Besides the measured quantities (e.g. temperature or humidity), a metric
    can describe the device itself (e.g. battery level or signal strength).

    Example:
        Metric(dt='2026-10-26T07:00:00Z', name='humidity', value=70, units='%RH')
    """
    dt: str = Field(type=str)  # time of the measurement (ISO 8601, UTC)
    name: str = Field(type=str)
    value: float = Field(type=(int, float))
    units: str = Field(default=None, type=str, optional=True)  # SenML unit code (RFC 8428), e.g. 'Cel'

    @validator('dt')
    def check_dt(self, value):
        iso8601(value)
