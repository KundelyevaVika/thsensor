import time

# Уровни логирования (чем больше число, тем важнее сообщение)
DEBUG = 1
INFO = 2
WARNING = 3
ERROR = 4
CRITICAL = 5

# Глобальный уровень: сообщения ниже него не выводятся
LOG_LEVEL = DEBUG

_NAMES = {
    DEBUG: "DEBUG",
    INFO: "INFO",
    WARNING: "WARNING",
    ERROR: "ERROR",
    CRITICAL: "CRITICAL",
}


def _log(level, msg, *args):
    if level < LOG_LEVEL:
        return
    if args:
        msg = msg % args
    print("[%d] %s: %s" % (time.ticks_ms(), _NAMES[level], msg))


def debug(msg, *args):
    _log(DEBUG, msg, *args)


def info(msg, *args):
    _log(INFO, msg, *args)


def warning(msg, *args):
    _log(WARNING, msg, *args)


def error(msg, *args):
    _log(ERROR, msg, *args)


def critical(msg, *args):
    _log(CRITICAL, msg, *args)