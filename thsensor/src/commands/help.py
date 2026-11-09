import sys

from .base import BaseCommand


def print_help(cmd, out):
    print(f'{cmd.name}: {cmd.description}', file=out)
    if cmd.usage:
        print('Usage:', file=out)
        for usage, description in cmd.usage:
            print(f'  {usage:<30} {description}', file=out)


class Help(BaseCommand):
    name = 'help'
    description = 'Show usage of a given command.'
    usage = (
        ('help <cmd>', 'Show usage of the command <cmd>.'),
    )

    def __call__(self, params: list, out=sys.stdout) -> None:
        if len(params) != 1:
            print('Wrong number of parameters.', file=out)
            # print info about help command
            print_help(self, out)
            return

        parser = self.context.parser
        if params[0] not in parser:
            print('Command not found.', file=out)
            return

        # print everything for 1 command
        print_help(parser[params[0]], out)
