import sys


class BaseCommand:
    """Base class for all service terminal commands.

    Implements the Command design pattern. Each concrete command handles
    a specific terminal instruction identified by its name.

    Commands are registered with a Parser instance and invoked when the
    technician types the corresponding name in the service terminal.

    Example:
        class Blink(BaseCommand):
            name = 'blink'
            description = 'Blinks the diagnostic LED'
            usage = (
                ('blink', 'Blinks the LED once'),
            )

            def __call__(self, params: list, out=sys.stdout) -> None:
                self.context.devices.get(WS2812B).toggle()
                print('LED toggled.', file=out)
    """

    name: str
    description: str
    usage: tuple[tuple[str, str], ...] = None

    def __init__(self, context):
        """
        Args:
            context: The shared application context.
        """
        self.context = context

    def __call__(self, params: list, out=sys.stdout) -> None:
        """Execute the command.

        Args:
            params: List of string arguments passed to the command.
            out: Stream the command writes its output to (an object with
                a `write()` method, e.g. UART). Defaults to `sys.stdout`.

        Raises:
            NotImplementedError: If the subclass does not implement this method.
        """
        raise NotImplementedError()
