import json
import os
import sys

from constants import SETTINGS_FILE, DATA_FOLDER
from models.base import BaseModel
from models.settings import Settings as SettingsModel
from .base import BaseCommand


class KeyNotFound(Exception):
    pass


def to_text(value) -> str:
    return json.dumps(value)        # "text", 10, true, null

# indent - how many spaces put in str (is needed because of recursion)
def print_section(section: dict, out, indent=0):
    for key, value in section.items():
        if isinstance(value, dict):
            print(f"{' ' * indent}{key}:", file=out)
            print_section(value, out, indent + 2)
        else:
            print(f"{' ' * indent}{key}: {to_text(value)}", file=out)

# check what text says - yes or no
def parse_bool(text: str) -> bool:
    text = text.lower()
    if text in ('true', '1', 'yes', 'on'):
        return True
    if text in ('false', '0', 'no', 'off'):
        return False
    raise ValueError(f'Invalid boolean value "{text}".')


class Settings(BaseCommand):
    name = 'settings'
    description = 'Manage user settings.'
    usage = (
        ('settings show', 'Show current settings.'),
        ('settings get <key>', 'Show value of <key> (e.g. wifi.ssid).'),
        ('settings set <key> <value>', 'Set value of <key> (in memory).'),
        ('settings load', 'Load settings from file.'),
        ('settings save', 'Save settings to file.'),
    )

    # find place in settings tree where the parameter is, f.e. settings.mqtt.port
    def _resolve(self, key: str):
        # returns parent of the parameter, f.e. settings.mqtt
        parent = None
        # returns name of parameter
        name = None
        # starting node, head, just settings
        node = self.context.settings
        for part in key.split('.'):
            if not isinstance(node, BaseModel) or not hasattr(node, part):
                raise KeyNotFound(key)
            parent, name, node = node, part, getattr(node, part)
        return parent, name, node

    def get(self, key: str):
        return self._resolve(key)[2]

    def set(self, key: str, text: str):
        parent, name, current = self._resolve(key)
        if isinstance(current, BaseModel):
            raise ValueError(f'"{key}" is a section, not a value.')

        # cast to type as user's input - str
        if isinstance(current, bool):
            value = parse_bool(text)
        elif isinstance(current, int):
            value = int(text)
        elif isinstance(current, float):
            value = float(text)
        else:
            # str
            value = text
        setattr(parent, name, value)  # spustí validátor
        return value

    def load(self) -> None:
        with open(SETTINGS_FILE, 'r') as file:
            data = json.load(file)
        # unpacking dictionary
        self.context.settings = SettingsModel(**data)

    def save(self) -> None:
        try:
            os.mkdir(DATA_FOLDER)
        except OSError:
            # if dir exists - just continue
            pass
        with open(SETTINGS_FILE, 'w') as file:
            json.dump(self.context.settings.model_dump(), file)


    def __call__(self, params: list, out=sys.stdout) -> None:
        if not params:
            print('Error: Wrong usage.', file=out)
            return
        sub, args = params[0], params[1:]

        if sub == 'show' and not args:
            # model_dump turns model into dictionary
            print_section(self.context.settings.model_dump(), out)

        elif sub == 'get':
            if len(args) != 1:
                print('Error: Wrong usage.', file=out)
                return
            try:
                value = self.get(args[0])
            except KeyNotFound:
                print(f'Error: Key "{args[0]}" not found.', file=out)
                return
            if isinstance(value, BaseModel):
                print_section(value.model_dump(), out)
            else:
                print(value, file=out)

        elif sub == 'set':
            if len(args) != 2:
                print('Error: Wrong usage.', file=out)
                return
            try:
                value = self.set(args[0], args[1])
                print(f'{args[0]} = {value}', file=out)
            except KeyNotFound:
                print(f'Error: Key "{args[0]}" not found.', file=out)
            except Exception as ex:
                print(f'Error: {ex}', file=out)

        elif sub == 'load' and not args:
            try:
                self.load()
                print('Settings loaded.', file=out)
            except OSError:
                print('Error: Settings file not found.', file=out)
            except Exception as ex:
                print(f'Error: {ex}', file=out)

        elif sub == 'save' and not args:
            self.save()
            print('Settings saved.', file=out)

        else:
            print('Error: Wrong usage.', file=out)
