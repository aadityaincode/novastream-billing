"""Shared logging setup.

All service loggers hang off the ``novastream`` root so the log shipper can
route them to the central aggregator with a single include rule.
"""

import logging
import sys

LOG_FORMAT = "%(asctime)s %(levelname)s [%(name)s] %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S,%03d"


def configure_logging(level: int = logging.INFO) -> None:
    """Install the standard stdout handler on the novastream root logger."""
    root = logging.getLogger("novastream")
    if root.handlers:
        return
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter(LOG_FORMAT))
    root.addHandler(handler)
    root.setLevel(level)


def get_logger(component: str) -> logging.Logger:
    """Return the logger for a service component, e.g. ``payments``."""
    return logging.getLogger(f"novastream.{component}")
