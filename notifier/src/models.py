# connection configuration
from functools import cache

from pydantic_settings import BaseSettings, SettingsConfigDict

from pydantic import BaseModel


class Notification(BaseModel):
    # can be one or several receivers
    urls: str | list[str]
    title: str = 'Alert'
    body: str
    attachments: list | None = None

# Pydantic looks for value for vars in environment. If doesn't find - take default
class Settings(BaseSettings):
    broker: str
    port: int = 1883
    username: str | None = None
    password: str | None = None
    ssl: bool = False
    cafile: str | None = None
    topic_prefix: str = 'service/notifier'
    uid: str

    model_config = SettingsConfigDict(
        # to differenciate vars with the same name
        env_prefix='NOTIFIER_',
        env_file_encoding='utf-8',
        # use .env to find values of vars
        env_file='.env',
        extra='ignore'
    )

    def base_topic(self) -> str:
        return f'{self.topic_prefix}/{self.uid}'

# do not create new Settings() if there's already Settings, return already created object
@cache
def get_settings() -> Settings:
    return Settings()