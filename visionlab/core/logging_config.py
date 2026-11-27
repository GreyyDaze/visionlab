"""Structured logging setup. Call once at process entry."""

from __future__ import annotations

import logging
import os
import sys


def setup_logging(name: str = "visionlab") -> logging.Logger:
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger
    level = getattr(logging, os.getenv("VISIONLAB_LOG_LEVEL", "INFO").upper(), logging.INFO)
    logger.setLevel(level)
    handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(
        logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")
    )
    logger.addHandler(handler)
    return logger


logger = setup_logging()
