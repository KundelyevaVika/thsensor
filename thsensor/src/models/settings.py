from constants import DEVICE_TYPE
from hw.mixins.sensors.temperature import TemperatureUnit
from identity import DEVICE_ID
from .base import BaseModel, Field, validator
from .validators import one_of, min_length, hostname, port, topic_prefix, positive


class WiFi(BaseModel):
    ssid: str = Field(default=None, type=str, optional=True)
    password: str = Field(default=None, type=str, optional=True)
    timeout: int = 10

    @validator('timeout')
    def positive(self, value):
        if value <= 0:
            raise ValueError('Timeout must be positive.')


class NTP(BaseModel):
    server: str = 'ntp.tuke.sk'

    @validator('server')
    def check_server(self, value):
        # from validators.py
        hostname(value)


class MQTT(BaseModel):
    broker: str = Field(default=None, type=str, optional=True)
    port: int = 1883
    username: str = Field(default=None, type=str, optional=True)
    password: str = Field(default=None, type=str, optional=True)
    tls: bool = False
    topic_prefix: str = 'kpi/caprica/thsensor'

    @validator('broker')
    def check_host(self, value):
        hostname(value)

    @validator('port')
    def check_port(self, value):
        port(value)

    @validator('topic_prefix')
    def check_topic_prefix(self, value):
        topic_prefix(value)


class AP(BaseModel):                                            # lab 6, úloha 1.3
    password: str = Field(default=None, type=str, optional=True)

    @validator('password')
    def check_password(self, value):
        # WPA2 needs password >= 8
        min_length(value, 8, 'Access point password')


class Admin(BaseModel):
    username: str = Field(default=None, type=str, optional=True)
    password: str = Field(default=None, type=str, optional=True)

    @validator('username')
    def check_username(self, value):
        if value is not None and not value.strip():
            raise ValueError('Username must not be empty.')

    @validator('password')
    def check_password(self, value):
        min_length(value, 8, 'Password')

class Measurement(BaseModel):
    # how long it takes between measurements
    interval: int = 900

    @validator('interval')
    def check_interval(self, value):
        positive(value, 'Measurement interval')

class Settings(BaseModel):
    wifi: WiFi = Field(default_factory=WiFi, type=WiFi)
    units: str = TemperatureUnit.METRIC
    ntp: NTP = Field(default_factory=NTP, type=NTP)
    mqtt: MQTT = Field(default_factory=MQTT, type=MQTT)
    ap: AP = Field(default_factory=AP, type=AP)
    admin: Admin = Field(default_factory=Admin, type=Admin)
    measurement: Measurement = Field(default_factory=Measurement, type=Measurement)

    @validator('units')
    def check_units(self, value):
        if value not in (TemperatureUnit.METRIC, TemperatureUnit.IMPERIAL,
                         TemperatureUnit.STANDARD):
            raise ValueError(f'Unknown temperature unit "{value}".')

    def base_topic(self) -> str:
        return f'{self.mqtt.topic_prefix}/{DEVICE_ID}'
