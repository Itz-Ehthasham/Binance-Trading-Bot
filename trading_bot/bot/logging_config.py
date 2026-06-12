import logging
import logging.handlers
import sys
import time

_LOG_FILE = "trading_bot.log"
_MAX_BYTES = 5 * 1024 * 1024
_BACKUP_COUNT = 3

_FMT = "%(asctime)s.%(msecs)03dZ  %(levelname)-8s  %(name)s  %(message)s"
_DATEFMT = "%Y-%m-%dT%H:%M:%S"


def setup_logging() -> logging.Logger:
    logger = logging.getLogger("trading_bot")
    logger.setLevel(logging.DEBUG)

    if logger.handlers:
        return logger

    formatter = logging.Formatter(fmt=_FMT, datefmt=_DATEFMT)
    formatter.converter = time.gmtime  # type: ignore[assignment]

    stderr_handler = logging.StreamHandler(sys.stderr)
    stderr_handler.setLevel(logging.WARNING)
    stderr_handler.setFormatter(formatter)

    try:
        file_handler = logging.handlers.RotatingFileHandler(
            _LOG_FILE,
            maxBytes=_MAX_BYTES,
            backupCount=_BACKUP_COUNT,
        )
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    except OSError as exc:
        stderr_handler.setLevel(logging.DEBUG)
        logger.addHandler(stderr_handler)
        logger.warning("Could not open %s: %s. Falling back to stderr-only logging.", _LOG_FILE, exc)
        return logger

    logger.addHandler(stderr_handler)
    return logger
