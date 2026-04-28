"""
Structured logging configuration using structlog.

Call `configure_logging()` once at application startup (in main.py).
Then get a logger anywhere with:

    import structlog
    log = structlog.get_logger(__name__)
    log.info("user_created", user_id=42, email="alice@example.com")
"""

import logging
import sys

import structlog

from src.core.config import settings


def configure_logging() -> None:
    """
    Set up structlog with:
      - JSON output in production
      - Pretty console output in development
      - Timestamps, log level, and module name on every record
    """
    log_level = getattr(logging, settings.log_level.upper(), logging.INFO)

    shared_processors: list[structlog.types.Processor] = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
    ]

    if settings.is_production:
        # Machine-readable JSON — ideal for log aggregators (Datadog, Loki …)
        renderer: structlog.types.Processor = structlog.processors.JSONRenderer()
    else:
        # Human-readable, coloured output for local development
        renderer = structlog.dev.ConsoleRenderer(colors=True)

    structlog.configure(
        processors=[
            *shared_processors,
            structlog.stdlib.ProcessorFormatter.wrap_for_formatter,
        ],
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )

    formatter = structlog.stdlib.ProcessorFormatter(
        foreign_pre_chain=shared_processors,
        processors=[
            structlog.stdlib.ProcessorFormatter.remove_processors_meta,
            renderer,
        ],
    )

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)

    root_logger = logging.getLogger()
    root_logger.handlers.clear()
    root_logger.addHandler(handler)
    root_logger.setLevel(log_level)
