"""Server-side error logging helpers.

User-facing messages stay generic. Full exception details, including tracebacks,
are written to the application logs only so they never reach the browser.
"""

import logging

logger = logging.getLogger("prophub")


def log_exception(message: str, exc: BaseException | None = None) -> None:
    """Log an exception with its traceback for server-side diagnostics.

    Call this inside an ``except`` block, or pass the stored exception via
    ``exc`` when logging outside one.
    """
    if exc is None:
        logger.exception(message)
    else:
        logger.error("%s: %s", message, exc, exc_info=exc)
