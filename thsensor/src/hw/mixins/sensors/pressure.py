class PressureMixin:
    def pressure(self) -> float:
        """Return the current atmospheric pressure in hectopascals (hPa).

        :return: Pressure as a floating-point value.
        :raises NotImplementedError: If not implemented by subclass.
        """
        raise NotImplementedError
