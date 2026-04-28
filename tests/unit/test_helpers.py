"""
Unit tests for src/utils/helpers.py.

Run with:  pytest tests/unit/test_helpers.py -v
"""

import time

import pytest

from src.utils.helpers import chunk, flatten, retry, sha256_hex, slugify, timed, truncate


# ── slugify ───────────────────────────────────────────────────────────────────

class TestSlugify:
    def test_basic(self):
        assert slugify("Hello, World!") == "hello-world"

    def test_unicode(self):
        assert slugify("Ångström") == "angstrom"

    def test_custom_separator(self):
        assert slugify("Hello World", separator="_") == "hello_world"

    def test_extra_whitespace(self):
        assert slugify("  foo   bar  ") == "foo-bar"

    def test_numbers_preserved(self):
        assert slugify("Python 3.11") == "python-311"


# ── truncate ──────────────────────────────────────────────────────────────────

class TestTruncate:
    def test_no_truncation_needed(self):
        assert truncate("Hi", 10) == "Hi"

    def test_exact_length(self):
        assert truncate("Hello", 5) == "Hello"

    def test_truncates_with_suffix(self):
        result = truncate("Hello, World!", 8)
        assert len(result) == 8
        assert result.endswith("…")

    def test_custom_suffix(self):
        result = truncate("Hello, World!", 8, suffix="...")
        assert result.endswith("...")

    def test_invalid_max_length(self):
        with pytest.raises(ValueError, match="max_length"):
            truncate("Hello", 0)


# ── sha256_hex ────────────────────────────────────────────────────────────────

class TestSha256Hex:
    KNOWN = "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9820"

    def test_known_value(self):
        assert sha256_hex("hello") == self.KNOWN

    def test_bytes_input(self):
        assert sha256_hex(b"hello") == self.KNOWN

    def test_deterministic(self):
        assert sha256_hex("test") == sha256_hex("test")

    def test_different_inputs_differ(self):
        assert sha256_hex("a") != sha256_hex("b")


# ── chunk ─────────────────────────────────────────────────────────────────────

class TestChunk:
    def test_even_split(self):
        assert chunk(range(6), 2) == [[0, 1], [2, 3], [4, 5]]

    def test_uneven_split(self):
        result = chunk(range(7), 3)
        assert result == [[0, 1, 2], [3, 4, 5], [6]]

    def test_larger_than_list(self):
        assert chunk([1, 2], 10) == [[1, 2]]

    def test_empty_iterable(self):
        assert chunk([], 3) == []

    def test_invalid_size(self):
        with pytest.raises(ValueError, match="size"):
            chunk([1, 2, 3], 0)


# ── flatten ───────────────────────────────────────────────────────────────────

class TestFlatten:
    def test_basic(self):
        assert flatten([[1, 2], [3, 4]]) == [1, 2, 3, 4]

    def test_empty_sublists(self):
        assert flatten([[], [1], []]) == [1]

    def test_empty_outer(self):
        assert flatten([]) == []


# ── retry decorator ───────────────────────────────────────────────────────────

class TestRetry:
    def test_succeeds_on_first_try(self):
        calls = []

        @retry(max_attempts=3)
        def ok():
            calls.append(1)
            return "ok"

        assert ok() == "ok"
        assert len(calls) == 1

    def test_retries_on_failure(self):
        attempts = []

        @retry(max_attempts=3, delay=0, exceptions=(ValueError,))
        def flaky():
            attempts.append(1)
            if len(attempts) < 3:
                raise ValueError("not yet")
            return "done"

        assert flaky() == "done"
        assert len(attempts) == 3

    def test_raises_after_max_attempts(self):
        @retry(max_attempts=2, delay=0)
        def always_fails():
            raise RuntimeError("boom")

        with pytest.raises(RuntimeError, match="boom"):
            always_fails()


# ── timed decorator ───────────────────────────────────────────────────────────

class TestTimed:
    def test_returns_value(self):
        @timed
        def add(a: int, b: int) -> int:
            return a + b

        assert add(2, 3) == 5

    def test_does_not_slow_down_significantly(self):
        @timed
        def fast() -> str:
            return "fast"

        start = time.perf_counter()
        fast()
        elapsed = time.perf_counter() - start
        assert elapsed < 0.1  # decorator overhead < 100 ms
