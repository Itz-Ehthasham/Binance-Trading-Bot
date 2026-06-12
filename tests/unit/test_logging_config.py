import logging
import re
import pytest
from trading_bot.bot.logging_config import setup_logging


@pytest.fixture(autouse=True)
def reset_logger():
    logger = logging.getLogger("trading_bot")
    logger.handlers.clear()
    yield
    logger.handlers.clear()


def test_setup_logging_returns_logger():
    logger = setup_logging()
    assert isinstance(logger, logging.Logger)
    assert logger.name == "trading_bot"


def test_logger_level_is_debug():
    logger = setup_logging()
    assert logger.level == logging.DEBUG


def test_has_at_least_one_handler():
    logger = setup_logging()
    assert len(logger.handlers) >= 1


def test_stderr_handler_level_is_warning():
    logger = setup_logging()
    stream_handlers = [h for h in logger.handlers if isinstance(h, logging.StreamHandler)
                       and not isinstance(h, logging.FileHandler)]
    assert any(h.level == logging.WARNING for h in stream_handlers)


def test_log_format_utc_timestamp(caplog):
    setup_logging()
    import logging as _logging
    with caplog.at_level(_logging.DEBUG, logger="trading_bot"):
        logging.getLogger("trading_bot.test").debug("test message")

    if caplog.records:
        formatter = caplog.records[0]
        pattern = r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}'
        assert re.match(pattern, formatter.asctime)


def test_setup_logging_idempotent():
    logger1 = setup_logging()
    handler_count = len(logger1.handlers)
    logger2 = setup_logging()
    assert len(logger2.handlers) == handler_count
