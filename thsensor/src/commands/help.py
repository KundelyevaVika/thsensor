import sys
from .base import BaseCommand


class Help(BaseCommand):
    name = 'help'
    description = 'Show usage of a given command.'
    usage = (
        ('help <cmd>', 'Show usage of the command <cmd>.'),
    )

    def __call__(self, params: list, out=sys.stdout) -> None:
        if len(params) != 1:
            print('Wrong number of parameters.', file=out)
            self._show(self, out)
            return

        parser = self.context.parser
        if params[0] not in parser:
            print('Command not found.', file=out)
            return

        self._show(parser[params[0]], out)

    # just reg func, don't need vars from this class
    @staticmethod
    def _show(cmd, out):
        print(f'{cmd.name}: {cmd.description}', file=out)
        if cmd.usage:
            print('Usage:', file=out)
            # check if there are several descriptions
            for usage, desc in cmd.usage:
                print(f'  {usage:<30} {desc}', file=out)