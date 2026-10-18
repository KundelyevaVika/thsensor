from commands.base import BaseCommand
from commands.empty import EmptyCommand
from commands.unknown import UnknownCommand


class Parser:
    """
    Service terminal command parser implemented using the Registry design pattern.

    Commands are registered via the `register()` method. The parser then parses
    an input line, looks up the command in the registry and returns it together
    with its parameters.

    Supports iteration over registered commands, the `in` operator for
    checking whether a command exists in the registry and indexing by name
    (`parser['reset']`) for getting a registered command.

    Usage:
        parser = Parser()
        parser.register(MyCommand(context))

        result = parser.parse('mycommand arg1 arg2')
        if result:
            cmd, params = result
            cmd(params)

    References:
        https://dev.to/dentedlogic/stop-writing-giant-if-else-chains-master-the-python-registry-pattern-ldm
    """

    def __init__(self):
        self._commands: dict[str, BaseCommand] = {}

    def __contains__(self, key: str) -> bool:
        """Returns True if a command with the given name is registered."""
        return key in self._commands

    def __getitem__(self, key: str) -> BaseCommand:
        """Returns the registered command with the given name."""
        return self._commands[key]

    def __iter__(self):
        """Iterates over all registered command instances."""
        return iter(self._commands.values())

    def parse(self, line: str) -> tuple:
        """
        Parses an input line and returns a (command, params) tuple.

        Returns `EmptyCommand` for an empty line and `UnknownCommand` if the
        command is not found in the registry.
        """
        line = line.strip()
        if line == '':
            return EmptyCommand(None), []

        name, *params = line.split()
        if name not in self._commands:
            return UnknownCommand(None, name), params

        return self._commands[name], params

    def register(self, command: BaseCommand):
        """Registers a command into the registry under its name."""
        self._commands[command.name] = command
