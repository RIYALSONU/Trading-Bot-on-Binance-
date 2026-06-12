"""
logging_config.py
-----------------
Sets up structured logging for the trading bot.
- Logs go to BOTH the terminal (so you can see what's happening)
  AND a file (so you have a permanent record).
- The log file is stored in the /logs folder.
"""

import logging
import os
from datetime import datetime


def setup_logger(name: str = "trading_bot") -> logging.Logger:
    """
    Creates and returns a configured logger.

    Why two handlers?
    - StreamHandler  → prints to your terminal in real time
    - FileHandler    → writes every message to a .log file permanently

    Args:
        name: A label for this logger (appears in every log line).

    Returns:
        A fully configured Python Logger object.
    """

    # Build the path to the logs directory (one level up from /bot)
    logs_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")
    os.makedirs(logs_dir, exist_ok=True)  # Create /logs if it doesn't exist yet

    # Name the log file with today's date so old logs are never overwritten
    log_filename = os.path.join(logs_dir, f"trading_bot_{datetime.now().strftime('%Y%m%d')}.log")

    # The format of each log line:
    # [2024-01-15 10:30:00] [INFO] client.py:42 → Sending request to Binance...
    formatter = logging.Formatter(
        fmt="[%(asctime)s] [%(levelname)-8s] %(filename)s:%(lineno)d → %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)  # Capture ALL levels (DEBUG, INFO, WARNING, ERROR)

    # --- Terminal handler (what you see while the program runs) ---
    stream_handler = logging.StreamHandler()
    stream_handler.setLevel(logging.INFO)   # Only show INFO and above in terminal
    stream_handler.setFormatter(formatter)

    # --- File handler (permanent record saved to disk) ---
    file_handler = logging.FileHandler(log_filename, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)    # Save EVERYTHING to file, including DEBUG
    file_handler.setFormatter(formatter)

    # Avoid adding duplicate handlers if setup_logger is called more than once
    if not logger.handlers:
        logger.addHandler(stream_handler)
        logger.addHandler(file_handler)

    logger.info(f"Logger initialised. Log file → {log_filename}")
    return logger
