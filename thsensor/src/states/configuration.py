from commands.ap import AP
from constants import ALIAS_DIAG_LED
from hw.mixins.actuators.colorlight import Color
from web.routes import app
from .base import BaseState


class Configuration(BaseState):
    def enter(self):
        # diode is orange
        self.context.devices.get(ALIAS_DIAG_LED).color(Color.ORANGE)
        AP(self.context).start()

    def exec(self) -> BaseState:
        # web interface is created before context is created in routes.py. It has its own parameter context -
        # it needs to access settings etc., that's why we give it our context
        app.context = self.context
        # run HTTP server on port 80
        # it blocks program until isn't closed
        app.run(port=80)

        from .commissioning import Commissioning
        return Commissioning(self.context)

    def exit(self):
        # turns stop access point (not stop net tho)
        AP(self.context).stop()
