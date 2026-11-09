# logging
DEBUG, INFO, WARNING, ERROR, CRITICAL = 10, 20, 30, 40, 50
LOG_LEVEL = INFO

_NAMES = {DEBUG: 'DEBUG', INFO: 'INFO', WARNING: 'WARNING',
          ERROR: 'ERROR', CRITICAL: 'CRITICAL'}


def _log(level, msg):
    if level >= LOG_LEVEL:
        print(f'[{_NAMES[level]}] {msg}')


def debug(msg):    _log(DEBUG, msg)
def info(msg):     _log(INFO, msg)
def warning(msg):  _log(WARNING, msg)
def error(msg):    _log(ERROR, msg)
def critical(msg): _log(CRITICAL, msg)
