import logging
import sys


def configure_logging(level: str = "INFO") -> None:
    """Configure application-wide structured logging."""
    log_level = getattr(logging, level.upper(), logging.INFO)
    logging.basicConfig(
        level=log_level,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S",
        stream=sys.stdout,
        force=True,
    )
    # Quiet noisy third-party loggers unless debugging
    if log_level > logging.DEBUG:
        logging.getLogger("snowflake.connector").setLevel(logging.WARNING)
        logging.getLogger("urllib3").setLevel(logging.WARNING)
