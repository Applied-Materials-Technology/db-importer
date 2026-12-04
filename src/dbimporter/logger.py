import logging
import logging.handlers

from dbimporter.printing import bcolours, Printer

printer = Printer()

logger = logging.getLogger(__name__)

logger.setLevel(logging.DEBUG)

format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'


class CustomFormatter(logging.Formatter):

    def format(self, record: logging.LogRecord):

        start_style = {
            'DEBUG': bcolours.DEFAULT,
            'INFO': bcolours.INFO,
            'WARNING': bcolours.WARNING,
            'ERROR': bcolours.ERROR,
            'CRITICAL': bcolours.CRITICAL + bcolours.BOLD,
        }.get(record.levelname, bcolours.ENDC)

        end_style = bcolours.ENDC
        return printer.colour_logs(super().format(record), start_style)


formatter = CustomFormatter(format)


def _ensure_handlers():

    """
    Add the file and console handlers exactly once.

    Guards against re-import (and repeated calls to set_log_formatter)
    so handlers are never duplicated and the log file is not truncated
    on every import.
    """

    if logger.handlers:
        return

    file_handler = logging.handlers.RotatingFileHandler(
        f"{__name__}.details.log", mode='w', backupCount=5
    )
    console_handler = logging.StreamHandler()

    file_handler.setLevel(logging.DEBUG)
    console_handler.setLevel(logging.DEBUG)

    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)


_ensure_handlers()


def _console_and_file_handlers():

    """
    Return the (console_handler, file_handler) currently attached to the
    logger, looked up by type so the functions stay correct even if the
    module is reloaded.
    """

    console_handler = None
    file_handler = None
    for handler in logger.handlers:
        if isinstance(handler, logging.handlers.RotatingFileHandler):
            file_handler = handler
        elif isinstance(handler, logging.StreamHandler):
            console_handler = handler
    return console_handler, file_handler


def change_logging_level(console, outputfile):

    """
    Change the logging level to that specified when making Check object
    """

    console_handler, file_handler = _console_and_file_handlers()
    if console_handler is not None:
        console_handler.setLevel(console)
    if file_handler is not None:
        file_handler.setLevel(outputfile)


def set_log_formatter():

    """
    Reverts formatter with coloured logs to default colours
    if no_log_colour is True in Check object.

    Only updates the formatters on the already-added handlers; it does
    not re-add handlers, so calling it repeatedly cannot duplicate them.
    """

    plain_formatter = logging.Formatter(format)

    console_handler, file_handler = _console_and_file_handlers()
    if console_handler is not None:
        console_handler.setFormatter(plain_formatter)
    if file_handler is not None:
        file_handler.setFormatter(plain_formatter)
