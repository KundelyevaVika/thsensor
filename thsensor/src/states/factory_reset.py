# resets device

import json
import os
import machine
from constants import DATA_FOLDER, SETTINGS_FILE
from models.settings import Settings
from states.base import BaseState


class FactoryReset(BaseState):
    def enter(self):
        print(">> Entering state FACTORY RESET")

    def exec(self) -> BaseState:
        # get info of folder otherwise create it
        try:
            # creates folder
            os.stat(DATA_FOLDER)
        except OSError:
            os.mkdir(DATA_FOLDER)

        with open(SETTINGS_FILE, 'w') as file:
            # turns file into dictionary
            # dump() writes python data into json file
            json.dump(Settings().model_dump(), file)

        machine.reset()

    def exit(self):
        print(">> Exiting state FACTORY RESET")