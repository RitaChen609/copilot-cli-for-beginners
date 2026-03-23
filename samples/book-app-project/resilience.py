"""Lightweight retry-with-exponential-backoff helper.

Provides a single public function, retry_with_backoff(), that wraps any
zero-argument callable and re-invokes it on transient exceptions up to
MAX_RETRIES times before propagating the failure.

Tuning parameters (module-level constants)
-------------------------------------------
MAX_RETRIES    : int   = 3    -- retries after the first failure (0 = no retry)
BASE_DELAY     : float = 0.1  -- seconds before the first retry
BACKOFF_FACTOR : float = 2.0  -- multiplier applied on each successive retry

Default sequence: 0.1 s → 0.2 s → 0.4 s  (total wait ≤ 0.7 s for 3 retries)

To override per call-site::

    retry_with_backoff(func, max_retries=5, base_delay=0.5, backoff_factor=1.5)

Wall-clock deadline
-------------------
Pass ``deadline_s`` to cap total elapsed time across all attempts.  When the
time already elapsed plus the next sleep duration would meet or exceed the
deadline, a ``TimeoutError`` is raised instead of retrying::

    retry_with_backoff(func, deadline_s=5.0)

Rollback
--------
Remove the call to retry_with_backoff() from the caller and restore the
original direct call.  Delete this module when no callers remain.
No database migrations or data-file changes are required.

Test seams
----------
_SLEEP and _MONOTONIC are module-level references replaced by tests via
monkeypatch to avoid real delays and clock dependency::

    monkeypatch.setattr(resilience, "_SLEEP", lambda s: None)
    monkeypatch.setattr(resilience, "_MONOTONIC", lambda: 0.0)
"""

import json
import logging
import time
from collections.abc import Callable
from typing import TypeVar

T = TypeVar("T")

# ---------------------------------------------------------------------------
# Tuning parameters — override per call-site or monkeypatch in tests.
# ---------------------------------------------------------------------------
MAX_RETRIES: int = 3
BASE_DELAY: float = 0.1   # seconds
BACKOFF_FACTOR: float = 2.0

# ---------------------------------------------------------------------------
# Structured logger (book_app.resilience)
# Emits WARNING records when retry_with_backoff catches an exception and
# decides to retry.  Off by default (NullHandler) — activate via
# BOOK_LOG_LEVEL env var or by configuring the parent 'book_app' logger.
# ---------------------------------------------------------------------------
_logger = logging.getLogger("book_app.resilience")
_logger.addHandler(logging.NullHandler())

# Test seams: replaced by tests via monkeypatch to avoid real delays and clock
# dependency.  Production code must NOT import these directly from this module.
_SLEEP: Callable[[float], None] = time.sleep
_MONOTONIC: Callable[[], float] = time.monotonic


def retry_with_backoff(
    func: Callable[[], T],
    *,
    max_retries: int = MAX_RETRIES,
    base_delay: float = BASE_DELAY,
    backoff_factor: float = BACKOFF_FACTOR,
    exceptions: tuple[type[Exception], ...] = (OSError,),
    deadline_s: float | None = None,
) -> T:
    """Call func(); on an expected exception, retry with exponential backoff.

    Calls func() up to max_retries + 1 times total.  Between each attempt,
    waits base_delay * backoff_factor^(attempt) seconds.  Re-raises the
    caught exception unchanged when all retries are exhausted.

    When deadline_s is set, raises TimeoutError instead of retrying once the
    elapsed time plus the next sleep duration meets or exceeds the deadline.
    This prevents retries from running longer than the caller can tolerate.

    Args:
        func:           Zero-argument callable to execute.
        max_retries:    Number of additional attempts after the first failure.
                        0 means call once and propagate on failure immediately.
        base_delay:     Seconds to wait before the first retry.
        backoff_factor: Multiplier applied to the delay on each retry.
        exceptions:     Tuple of exception types to catch and retry on.
                        Exceptions not in this tuple propagate immediately.
        deadline_s:     Optional wall-clock timeout in seconds across all
                        attempts.  None (default) disables the deadline check.

    Returns:
        The return value of func() on the first successful call.

    Raises:
        TimeoutError: When deadline_s is set and elapsed + next delay >= deadline_s.
        The last caught exception (one of `exceptions`) after all retries
        are exhausted without a deadline violation.
    """
    _t_start = _MONOTONIC()
    delay = base_delay
    for attempt in range(max_retries + 1):
        try:
            return func()
        except exceptions as exc:  # noqa: PERF203 — try-except in loop is intentional; each retry attempt must catch its own exception
            if attempt == max_retries:
                raise
            if deadline_s is not None:
                elapsed = _MONOTONIC() - _t_start
                if elapsed + delay >= deadline_s:
                    raise TimeoutError(
                        f"retry_with_backoff: deadline of {deadline_s}s exceeded "
                        f"after {round(elapsed, 3)}s ({attempt + 1} attempt(s))"
                    ) from exc
            _logger.warning(json.dumps({
                "op": "retry",
                "attempt": attempt + 1,
                "max_retries": max_retries,
                "delay_s": round(delay, 3),
                "exc": type(exc).__name__,
            }))
            _SLEEP(delay)
            delay *= backoff_factor
    raise RuntimeError("retry_with_backoff: unreachable")  # pragma: no cover
