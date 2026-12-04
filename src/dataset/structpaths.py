from enum import Enum
from pathlib import Path

from dbimporter.logger import logger

_PACKAGE_ROOT = Path(__file__).resolve().parent.parent

class Jsonfile(Enum):
    BADDATA = _PACKAGE_ROOT / "formatopts" / "baddatatest.json"
    TENSILEDATA = _PACKAGE_ROOT / "formatopts" / "tensiledata.json"
    CRYOTENSILE = _PACKAGE_ROOT / "formatopts" / "cryo_tensile.json"
    TEMPDATA = _PACKAGE_ROOT / "formatopts" / "temp_data.json"
    HIGHTEMPTENSILE = _PACKAGE_ROOT / "formatopts" / "hightemp_tensile.json"


def set_json(file_type):

    if file_type == None:
        logger.warning(f"file structure not set, defaulting to option baddata")
        filename = Jsonfile.BADDATA.value
    elif file_type == "baddata":
        logger.info(f"file structure type set to baddata")
        filename = Jsonfile.BADDATA.value
    elif file_type == "tensiledata":
        logger.info(f"file structure type set to tensiledata")
        filename = Jsonfile.TENSILEDATA.value
    elif file_type == "cryotensile":
        logger.info(f"file structure type set to cryotensile")
        filename = Jsonfile.CRYOTENSILE.value
    elif file_type == "tempdata":
        logger.info(f"file structure type set to tempdata")
        filename = Jsonfile.TEMPDATA.value
    elif file_type == "hightemptensile":
        logger.info(f"file structure type set to hightemptensile")
        filename = Jsonfile.HIGHTEMPTENSILE.value
    else:
        logger.warning(f"file structure could not be determined, defaulting to option BADDATA")
        filename = Jsonfile.BADDATA.value

    return filename