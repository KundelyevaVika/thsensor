from .base import BaseModel, Field, validator
from .validators import iso8601, one_of

STATES = ('online', 'sleeping', 'offline')

# return status and time it was announced
class Status(BaseModel):
    """
    Example:
        Status(dt='2026-10-31T07:05:00Z', status='online')
        Status(dt=None, status='offline')   # posledná vôľa
    """
    dt: str = Field(default=None, type=str, optional=True)
    status: str = Field(type=str)

    @validator('dt')
    def check_dt(self, value):
        if value is not None:
            # check to standard
            iso8601(value)

    @validator('status')
    def check_status(self, value):
        one_of(value, STATES)
