"""Tests for centralized Cascadia logging configuration."""

import logging

from src.data.integration import logger as integration_logger
from src.data.processing import logger as processing_logger
from src.utils import config as config_module
from src.utils.config import logger as cascadia_logger
from src.visualization.dashboard import logger as dashboard_logger
from src.visualization.layers import logger as layers_logger


def test_module_loggers_are_children_of_cascadia_logger():
    for module_logger in (
        processing_logger,
        integration_logger,
        layers_logger,
        dashboard_logger,
    ):
        assert module_logger.name.startswith("cascadia.")
        assert module_logger.hasHandlers()
        assert module_logger.getEffectiveLevel() == logging.INFO


def test_setup_logging_is_idempotent():
    config_module.setup_logging()
    config_module.setup_logging()

    assert len(cascadia_logger.handlers) == 1


def test_module_logger_emits_through_cascadia_handler_once():
    records = []

    class RecordingHandler(logging.Handler):
        def emit(self, record):
            records.append(record)

    handler = RecordingHandler()
    cascadia_logger.addHandler(handler)
    try:
        processing_logger.info("logging probe")
    finally:
        cascadia_logger.removeHandler(handler)

    assert [record.getMessage() for record in records] == ["logging probe"]
