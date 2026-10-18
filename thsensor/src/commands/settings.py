# change vars values is Settings class

import sys
from .base import BaseCommand
import json
import errno
from constants import SETTINGS_FILE
from models.settings import Settings as SettingsModel


class Settings(BaseCommand):
    name = 'settings'
    description = 'Manage user settings.'

    usage = (
        ('settings show', 'Show all settings.'),
        ('settings get <key>', 'Get a setting, e.g. wifi.timeout.'),
        ('settings set <key> <value>', 'Change a setting in memory.'),
        ('settings save', 'Save current settings to file.'),
        ('settings load', 'Load settings and discard unsaved changes.'),
    )

    def __call__(self, params: list, out=sys.stdout) -> None:
        if not params:
            print('Error: Wrong usage.', file=out)
            return

        subcommand = params[0]
        arguments = params[1:]

        if subcommand == 'show':
            self.show(arguments, out)
        elif subcommand == 'get':
            self.get(arguments, out)
        elif subcommand == 'set':
            self.set(arguments, out)
        elif subcommand == 'save':
            self.save(arguments, out)
        elif subcommand == 'load':
            self.load(arguments, out)
        else:
            print('Error: Wrong usage.', file=out)

    def show(self, params, out):
        if params:
            print('Error: Wrong usage.', file=out)
            return

        if self.context.settings is None:
            print('Error: Settings not loaded.', file=out)
            return

        # load settings in var
        data = self.context.settings.model_dump()

        # print settings
        for key, value in data.items():
            if isinstance(value, dict):
                print(f'{key}:', file=out)
                # to print wifi properly
                for nested_key, nested_value in value.items():
                    print(f'  {nested_key}: {json.dumps(nested_value)}', file=out)
            else:
                print(f'{key}: {json.dumps(value)}', file=out)

    def get(self, params, out):
        # only one key to get
        if len(params) != 1:
            print('Error: Wrong usage.', file=out)
            return

        if self.context.settings is None:
            print('Error: Settings not loaded.', file=out)
            return

        key = params[0]
        # turn settings into dictionary
        value = self.context.settings.model_dump()

        # splits into 'wifi', 'ssid' etc.
        for part in key.split('.'):
            if not isinstance(value, dict) or part not in value:
                print(f'Error: Key "{key}" not found.', file=out)
                return
            value = value[part]

        # in wifi
        if isinstance(value, dict):
            # print all components
            for nested_key, nested_value in value.items():
                print(f'{nested_key}: {json.dumps(nested_value)}', file=out)
        elif value is None:
            print('null', file=out)
        else:
            print(value, file=out)

    def set(self, params, out):
        # should be 2 keys f.e. wifi.timeout 15
        if len(params) != 2:
            print('Error: Wrong usage.', file=out)
            return

        if self.context.settings is None:
            print('Error: Settings not loaded.', file=out)
            return

        key, raw_value = params
        parts = key.split('.')
        value = self.context.settings.model_dump()

        # Проверяем путь и находим текущее значение.
        for part in parts:
            # if not dictionary or if dictionary exists but there's no such key in it
            if not isinstance(value, dict) or part not in value:
                print(f'Error: Key "{key}" not found.', file=out)
                return
            value = value[part]

        if isinstance(value, dict):
            print(f'Error: "{key}" is a section, not a value.', file=out)
            return

        # go deeper in settings in each iteration
        target = self.context.settings
        for part in parts[:-1]:
            target = getattr(target, part)

        try:
            # turn str into correct data type
            new_value = raw_value if value is None else type(value)(raw_value)
            setattr(target, parts[-1], new_value)
        except (ValueError, TypeError) as error:
            # use errors from settings file
            print(f'Error: {error}', file=out)
            return

        print(f'{key} = {new_value}', file=out)

    def save(self, params, out):
        # no parameters
        if params:
            print('Error: Wrong usage.', file=out)
            return

        if self.context.settings is None:
            print('Error: Settings not loaded.', file=out)
            return

        try:
            data = self.context.settings.model_dump()
            # with - works with files and closes them automatically
            with open(SETTINGS_FILE, 'w') as file:
                # write in file current settings
                json.dump(data, file)
        except Exception as error:
            print(f'Error: {error}', file=out)
            return

        print('Settings saved.', file=out)

    def load(self, params, out):
        # no parameters
        if params:
            print('Error: Wrong usage.', file=out)
            return

        # change current settings only if file with settings already exists
        try:
            with open(SETTINGS_FILE) as file:
                data = json.load(file)
            # ** - unpacks dictionary into keyword arguments
            new_settings = SettingsModel(**data)
        except OSError as error:
            if error.args and error.args[0] == errno.ENOENT:
                print('Error: Settings file not found.', file=out)
            else:
                print(f'Error: {error}', file=out)
            return
        except Exception as error:
            print(f'Error: {error}', file=out)
            return

        # change settings
        self.context.settings = new_settings
        print('Settings loaded.', file=out)