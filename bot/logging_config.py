"""Logging configuration for Binance Futures Trading Bot."""

import logging
from pathlib import Path

# Path configuration
BASE_DIR = Path(__file__).resolve().parent.parent
LOG_DIR = BASE_DIR / "logs"
LOG_FILE = LOG_DIR / "bot.log"

LOG_FORMAT = "%(asctime)s | %(levelname)s | %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


def setup_logging(log_file: Path = LOG_FILE, level: int = logging.INFO) -> logging.Logger:
    """
    Configures Python logging for the trading bot.
    Auto-creates the logs directory if it does not exist.
    Logs to both a log file (append mode) and optional console formatting.

    Args:
        log_file: Path to the log file.
        level: Logging level (default: logging.INFO).

    Returns:
        logging.Logger: Configured logger instance.
    """
    # Ensure logs directory exists
    log_file.parent.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("trading_bot")
    logger.setLevel(level)

    # Avoid duplicate handlers if setup_logging is called multiple times
    if logger.hasHandlers():
        logger.handlers.clear()

    # File Handler - Append mode
    file_handler = logging.FileHandler(log_file, mode="a", encoding="utf-8")
    file_handler.setLevel(level)
    formatter = logging.Formatter(fmt=LOG_FORMAT, datefmt=DATE_FORMAT)
    file_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    return logger


def get_logger() -> logging.Logger:
    """
    Retrieves the trading bot logger instance.

    Returns:
        logging.Logger: Logger instance.
    """
    logger = logging.getLogger("trading_bot")
    if not logger.hasHandlers():
        setup_logging()
    return logger
