from pathlib import Path

APP_NAME = "ExamClient"
APP_VERSION = "1.0.0"

APP_DATA_DIR = Path(r"C:\ProgramData\ExamClient")

CONFIG_FILE = "client_config.json"
STATE_FILE = "state.json"

LOG_DIR_NAME = "logs"
LOG_FILE_NAME = "client.log"

DEFAULT_POLL_SECONDS = 10
MIN_POLL_SECONDS = 2
MAX_POLL_SECONDS = 60
