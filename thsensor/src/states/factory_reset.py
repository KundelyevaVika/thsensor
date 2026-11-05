import os
import json
import machine
from constants import DATA_FOLDER, SETTINGS_FILE
from models.settings import Settings
from .base import BaseState


class FactoryReset(BaseState):
    def exec(self):
        # create folder if there isn't
        try:
            os.stat(DATA_FOLDER)
        except OSError:
            os.mkdir(DATA_FOLDER)

        # reset settings
        settings = Settings()
        with open(SETTINGS_FILE, 'w') as f:
            json.dump(settings.model_dump(), f)

        # hard reset
        machine.reset()