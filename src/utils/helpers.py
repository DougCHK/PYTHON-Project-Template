"""
General-purpose utility functions.

Guidelines for this module:
  - Pure functions only (no side-effects, no I/O).
  - Full type hints + docstrings on every public symbol.
  - Each function should do exactly one thing.
"""

from __future__ import annotations

import hashlib
import re
import time
import unicodedata
from collections.abc import Callable, Iterable
from functools import wraps
from typing import Any, TypeVar

import structlog

log = structlog.get_logger(__name__)

F = TypeVar("F", bound=Callable[..., Any])


# ── String utilities ──────────────────────────────────────────────────────────

def slugify(text: str, separator: str = "-") -> str:
    """
    Convert *text* into a URL-safe slug.

    Args:
        text:      Input string (may contain Unicode, spaces, punctuation).
        separator: Character(s) used to replace whitespace/punctuation.

    Returns:
        A lowercase ASCII slug.

    Example:
        >>> slugify("Hello, World!")
        'hello-world'
        >>> slugify("Ångström Unit", separator="_")
        'angstrom_unit'
    """
    # Normalise Unicode → ASCII
    text = unicodedata.normalize("NFKD", text)
    text = text.encode("ascii", "ignore").decode("ascii")
    text = text.lower()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_-]+", separator, text)
    return text.strip(separator)


def truncate(text: str, max_length: int, suffix: str = "…") -> str:
    """
    Truncate *text* to *max_length* characters, appending *suffix* if cut.

    Args:
        text:       The string to truncate.
        max_length: Maximum allowed length (including suffix).
        suffix:     Appended when truncation occurs.

    Returns:
        The original string if short enough, otherwise a truncated version.

    Raises:
        ValueError: If *max_length* is shorter than *suffix*.

    Example:
        >>> truncate("Hello, World!", 8)
        'Hello, …'
    """
    if max_length < len(suffix):
        raise ValueError(f"max_length ({max_length}) must be >= len(suffix) ({len(suffix)})")
    if len(text) <= max_length:
        return text
    return text[: max_length - len(suffix)] + suffix


# ── Hashing ───────────────────────────────────────────────────────────────────

def sha256_hex(data: str | bytes, *, encoding: str = "utf-8") -> str:
    """
    Return the SHA-256 hex digest of *data*.

    Args:
        data:     Input string or bytes.
        encoding: Used when *data* is a string.

    Returns:
        64-character lowercase hex string.

    Example:
        >>> sha256_hex("hello")
        '2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9820'
    """
    raw = data.encode(encoding) if isinstance(data, str) else data
    return hashlib.sha256(raw).hexdigest()


# ── Collection utilities ──────────────────────────────────────────────────────

def chunk(iterable: Iterable[Any], size: int) -> list[list[Any]]:
    """
    Split *iterable* into non-overlapping lists of *size*.

    Args:
        iterable: Any iterable (list, generator, …).
        size:     Maximum number of items per chunk.

    Returns:
        A list of lists.  The last chunk may be smaller than *size*.

    Raises:
        ValueError: If *size* is not a positive integer.

    Example:
        >>> chunk(range(7), 3)
        [[0, 1, 2], [3, 4, 5], [6]]
    """
    if size < 1:
        raise ValueError(f"size must be >= 1, got {size}")
    items = list(iterable)
    return [items[i : i + size] for i in range(0, len(items), size)]


def flatten(nested: Iterable[Iterable[Any]]) -> list[Any]:
    """
    Flatten one level of nesting.

    Example:
        >>> flatten([[1, 2], [3, 4], [5]])
        [1, 2, 3, 4, 5]
    """
    return [item for sublist in nested for item in sublist]


# ── Decorators ────────────────────────────────────────────────────────────────

def retry(
    max_attempts: int = 3,
    delay: float = 1.0,
    exceptions: tuple[type[Exception], ...] = (Exception,),
) -> Callable[[F], F]:
    """
    Decorator: retry *func* up to *max_attempts* times on *exceptions*.

    Args:
        max_attempts: Total number of tries (including the first).
        delay:        Seconds to wait between attempts.
        exceptions:   Exception types that trigger a retry.

    Example:
        @retry(max_attempts=3, delay=0.5, exceptions=(TimeoutError,))
        def fetch_data(url: str) -> dict: ...
    """
    def decorator(func: F) -> F:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_exc: Exception | None = None
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as exc:
                    last_exc = exc
                    log.warning(
                        "retry_attempt",
                        func=func.__qualname__,
                        attempt=attempt,
                        max_attempts=max_attempts,
                        error=str(exc),
                    )
                    if attempt < max_attempts:
                        time.sleep(delay)
            raise last_exc  # type: ignore[misc]
        return wrapper  # type: ignore[return-value]
    return decorator


def timed(func: F) -> F:
    """
    Decorator: log execution time of *func* at DEBUG level.

    Example:
        @timed
        def slow_query() -> list: ...
    """
    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        log.debug("function_timed", func=func.__qualname__, elapsed_ms=round(elapsed * 1000, 2))
        return result
    return wrapper  # type: ignore[return-value]
