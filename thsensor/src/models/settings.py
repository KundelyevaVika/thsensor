from hw.mixins.sensors.temperature import TemperatureUnit
from models.base import BaseModel, Field, validator


class WiFi(BaseModel):
    # class for strings with different args
    ssid: str = Field(default=None, type=str, optional=True)
    password: str = Field(default=None, type=str, optional=True)
    timeout: int = 10

    # check timeout
    @validator('timeout')
    def positive(self, value):
        if value <= 0:
            raise ValueError("Timeout must be positive.")


class Settings(BaseModel):
    wifi: WiFi = Field(default_factory=WiFi, type=WiFi)
    # Celsius
    units: str = TemperatureUnit.METRIC

    # method checks value of variable "units"
    # is automatically called when variable "units" is changed
    @validator('units')
    # check if value is "imperial", "metric", etc.
    def check_units(self, value):
        if value not in (
            TemperatureUnit.METRIC,
            TemperatureUnit.IMPERIAL,
            TemperatureUnit.STANDARD,
        ):
            raise ValueError(f'Unknown temperature unit "{value}".')