from hw.mixins.sensors.temperature import TemperatureUnit
from models.base import BaseModel, Field, validator

class WiFi(BaseModel):
    ssid: str = Field(default=None, type=str, optional=True)
    password: str = Field(default=None, type=str, optional=True)
    timeout: int = 10

    # @validator - is called anytime parameter 'timeout' is changed
    @validator('timeout')
    def positive(self, value):
        if value <= 0:
            raise ValueError("Timeout must be positive.")

class NTP(BaseModel):
    server: str = "ntp.tuke.sk"

class Settings(BaseModel):
    wifi: WiFi = Field(default_factory=WiFi, type=WiFi)
    ntp: NTP = Field(default_factory=NTP, type=NTP)
    units: str = TemperatureUnit.METRIC

    @validator('units')
    def check_units(self, value):
        if value not in (TemperatureUnit.METRIC, TemperatureUnit.IMPERIAL, TemperatureUnit.STANDARD):
            raise ValueError(f'Unknown temperature unit "{value}".')