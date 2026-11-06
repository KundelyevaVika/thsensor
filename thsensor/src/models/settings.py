from hw.mixins.sensors.temperature import TemperatureUnit
from models.base import BaseModel, Field, validator
from constants import DEVICE_TYPE
from identity import DEVICE_ID

def base_topic(self) -> str:
    return f"{self.mqtt.topic_prefix}/{DEVICE_ID}"

class MQTT(BaseModel):
    broker: str = Field(default=None, type=str, optional=True)
    port: int = 1883
    username: str = Field(default=None, type=str, optional=True)
    password: str = Field(default=None, type=str, optional=True)
    tls: bool = False
    topic_prefix: str = DEVICE_TYPE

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
    mqtt: MQTT = Field(default_factory=MQTT, type=MQTT)

    def base_topic(self) -> str:
        return f"{self.mqtt.topic_prefix}/{DEVICE_ID}"

    @validator('units')
    def check_units(self, value):
        if value not in (TemperatureUnit.METRIC, TemperatureUnit.IMPERIAL, TemperatureUnit.STANDARD):
            raise ValueError(f'Unknown temperature unit "{value}".')