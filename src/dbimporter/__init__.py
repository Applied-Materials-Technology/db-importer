# ruff: noqa: F403
# Import the logging helpers explicitly. Importing `logger` via `*`
# would bind the Logger instance to `dbimporter.logger` and shadow the
# dbimporter.logger submodule, so it is deliberately excluded here.
from dbimporter.logger import change_logging_level, set_log_formatter
from dbimporter.restructure import *
from dbimporter.check_structure import *
from dbimporter.issuescheck import *
from dbimporter.fix_structure import *
from dbimporter.printing import Printer, bcolours

# The `*` imports above leak a `logger` name (the Logger instance) from
# check_structure/issuescheck into this namespace, shadowing the
# dbimporter.logger submodule. Re-bind the attribute to the real submodule
# so that `import dbimporter.logger` returns the module, not the Logger.
import sys

sys.modules[__name__].logger = sys.modules["dbimporter.logger"]
# from src.gui.gui import *
# from dbimporter.start_gui import *