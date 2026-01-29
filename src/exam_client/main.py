import logging

from .logging.logger import setup_logger
from .config import load_config, ensure_default_config_exists
from .core.agent import ExamAgent


def main() -> None:
    setup_logger()
    logging.info("=== ExamClient starting ===")

    # DEV convenience
    try:
        ensure_default_config_exists()
    except Exception:
        pass

    config = load_config()
    logging.info("config loaded: serverBaseUrl=%s groupId=%s poll=%ss",
                 config.server_base_url, config.group_id, config.poll_interval_seconds)

    agent = ExamAgent(config=config)
    agent.run_forever()


if __name__ == "__main__":
    main()
