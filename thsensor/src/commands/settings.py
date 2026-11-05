import sys
import json
from constants import SETTINGS_FILE
from models.settings import Settings
from .base import BaseCommand


class SettingsCmd(BaseCommand):
    name = 'settings'
    description = 'Manage user settings.'

    def __call__(self, params: list, out=sys.stdout) -> None:
        if self.context.settings is None:
            self.context.settings = Settings()
        if not params:
            print("Error: Wrong usage.", file=out)
            return

        subcmd = params[0]

        # print all existing settings
        if subcmd == 'show':
            print(json.dumps(self.context.settings.model_dump()), file=out)

        elif subcmd == 'get':
            if len(params) != 2:
                print("Error: Wrong usage.", file=out)
                return
            # split and create a list of parameters
            # parameters have its own hierarchy f.e. wifi->ssid->smth else....
            keys = params[1].split('.')
            # whole settings object - start point to search
            val = self.context.settings
            try:
                # go till the last word of user's input f.e. if wifi.ssid - then the last is ssid
                for key in keys:
                    val = getattr(val, key)
                # if it's complicated object
                if hasattr(val, '__dict__'):
                    # convert and print a list
                    print(json.dumps(val.model_dump()), file=out)
                else:
                    print(val, file=out)
            except AttributeError:
                print(f'Error: Key "{params[1]}" not found.', file=out)

        elif subcmd == 'set':
            if len(params) != 3:
                print("Error: Wrong usage.", file=out)
                return
            keys = params[1].split('.')
            val = self.context.settings
            try:
                # go to one before last of user's words (because we'll change last one)
                for key in keys[:-1]:
                    val = getattr(val, key)
                last_key = keys[-1]
                # check if user called nonexistent setting f.e. wifi.apple
                # hasattr checks by parameter's name - so it's ok to give user's input
                if not hasattr(val, last_key):
                    print(f'Error: Key "{params[1]}" not found.', file=out)
                    return
                current_val = getattr(val, last_key)
                # if it's a complicated object
                if hasattr(current_val, '__dict__'):
                    print(f'Error: "{params[1]}" is a section, not a value.', file=out)
                    return

                # cast and set
                new_val = type(current_val)(params[2]) if current_val is not None else params[2]
                setattr(val, last_key, new_val)
                print(f"{params[1]} = {new_val}", file=out)
            except AttributeError:
                print(f'Error: Key "{params[1]}" not found.', file=out)
            except ValueError as e:
                print(f"Error: {e}", file=out)

        elif subcmd == 'load':
            try:
                with open(SETTINGS_FILE, 'r') as f:
                    self.context.settings = Settings(**json.load(f))
                print("Settings loaded.", file=out)
            except OSError:
                print("Error: Settings file not found.", file=out)
            except Exception as e:
                print(f"Error: {e}", file=out)

        elif subcmd == 'save':
            try:
                with open(SETTINGS_FILE, 'w') as f:
                    json.dump(self.context.settings.model_dump(), f)
                print("Settings saved.", file=out)
            except Exception as e:
                print(f"Error: {e}", file=out)
        else:
            print("Error: Wrong usage.", file=out)