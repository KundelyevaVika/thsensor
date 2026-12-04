class AlarmRepeat:
    """How often the alarm repeats (the value of the parameter `when`)."""
    EVERY_SECOND = 0
    EVERY_MINUTE = 1
    EVERY_HOUR = 2
    EVERY_DAY = 3
    EVERY_WEEK = 4
    EVERY_MONTH = 5


class AlarmMixin:
    def set_alarm(self,
                  when: int,
                  day: int | None = None,
                  hour: int | None = None,
                  minute: int | None = None,
                  second: int | None = None,
                  alarm_id: int = 1,
                  ):
        """
        Configure a recurring alarm.

        :param when: How often the alarm repeats, one of the constants of
            the class AlarmRepeat. The alarm occurs when the given part of
            the time matches, e.g. AlarmRepeat.EVERY_HOUR with minute=15 and
            second=0 occurs every hour at xx:15:00.
        :param day: Day of week (AlarmRepeat.EVERY_WEEK) or day of month
            (AlarmRepeat.EVERY_MONTH).
        :param hour: Hour (0–23), used from AlarmRepeat.EVERY_DAY.
        :param minute: Minute (0–59), used from AlarmRepeat.EVERY_HOUR.
        :param second: Second (0–59), used from AlarmRepeat.EVERY_MINUTE.
        :param alarm_id: Number of the alarm as in the documentation of the
            hardware (e.g. 1 or 2 for DS3231).
        :raises NotImplementedError: If not implemented by subclass.
        """
        raise NotImplementedError()

    def clear_alarm(self, alarm_id: int = 1):
        """
        Clear the flag of the alarm, which the device sets when the alarm
        occurs. The alarm output stays active until the flag is cleared.

        :param alarm_id: Number of the alarm as in the documentation of the
            hardware (e.g. 1 or 2 for DS3231).
        :raises NotImplementedError: If not implemented by subclass.
        """
        raise NotImplementedError()
