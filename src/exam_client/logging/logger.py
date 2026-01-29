import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

from ..constants import APP_DATA_DIR, LOG_DIR_NAME, LOG_FILE_NAME


def setup_logger(level: int = logging.INFO) -> None:
    log_dir: Path = APP_DATA_DIR / LOG_DIR_NAME
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / LOG_FILE_NAME

    logger = logging.getLogger()
    logger.setLevel(level)

    if logger.handlers:
        return

    fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")

    file_handler = RotatingFileHandler(log_file, maxBytes=2_000_000, backupCount=5, encoding="utf-8")
    file_handler.setFormatter(fmt)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(fmt)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
