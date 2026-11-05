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
            print("Wrong number of parameters.", file=out)
            print("help: Show usage of a given command.", file=out)
            print("Usage:", file=out)
            print("  help <cmd>                     Show usage of the command <cmd>.", file=out)
            return

        cmd_name = params[0]
        # check if command is in parser
        if cmd_name not in self.context.parser:
            print("Command not found.", file=out)
            return

        # take out from parser by name
        cmd = self.context.parser[cmd_name]
        print(f"{cmd.name}: {cmd.description}", file=out)

        # if has usage
        if hasattr(cmd, 'usage') and cmd.usage:
            print("Usage:", file=out)
            for usage_example, desc in cmd.usage:
                print(f"  {usage_example:<30} {desc}", file=out)