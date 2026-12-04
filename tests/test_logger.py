import logging

import dbimporter
import dbimporter.logger as logger_module


def test_logger_submodule_is_module_not_logger_instance():
    """import dbimporter.logger must return the module, not the Logger instance."""
    assert hasattr(logger_module, "set_log_formatter")
    assert hasattr(logger_module, "change_logging_level")
    assert hasattr(logger_module, "logger")
    assert not isinstance(logger_module, logging.Logger)


def test_dbimporter_logger_attribute_is_the_module():
    """dbimporter.logger attribute must be the submodule (no namespace shadowing)."""
    assert dbimporter.logger is logger_module


def test_set_log_formatter_does_not_duplicate_handlers():
    """Calling set_log_formatter repeatedly must not add duplicate handlers."""
    target = logging.getLogger("dbimporter.logger")
    before = len(target.handlers)

    dbimporter.set_log_formatter()
    dbimporter.set_log_formatter()
    dbimporter.set_log_formatter()

    assert len(target.handlers) == before


def test_handlers_have_exactly_one_console_and_one_file():
    """There must be exactly one StreamHandler and one RotatingFileHandler."""
    target = logging.getLogger("dbimporter.logger")
    consoles = [
        h for h in target.handlers
        if isinstance(h, logging.StreamHandler)
        and not isinstance(h, logging.handlers.RotatingFileHandler)
    ]
    files = [
        h for h in target.handlers
        if isinstance(h, logging.handlers.RotatingFileHandler)
    ]
    assert len(consoles) == 1
    assert len(files) == 1


def test_change_logging_level_updates_handlers():
    """change_logging_level must set console and file handler levels."""
    dbimporter.change_logging_level(logging.WARNING, logging.ERROR)
    target = logging.getLogger("dbimporter.logger")
    levels = {h.level for h in target.handlers}
    assert logging.WARNING in levels
    assert logging.ERROR in levels

    # reset to a benign level so other tests are unaffected
    dbimporter.change_logging_level(logging.DEBUG, logging.DEBUG)


def test_set_log_formatter_changes_formatter_type():
    """set_log_formatter must replace CustomFormatter with a plain Formatter."""
    target = logging.getLogger("dbimporter.logger")
    handler_count_before = len(target.handlers)

    dbimporter.set_log_formatter()

    after_types = {type(h.formatter).__name__ for h in target.handlers}
    assert "CustomFormatter" not in after_types
    assert "Formatter" in after_types
    # handler count unchanged (no duplication)
    assert len(target.handlers) == handler_count_before
