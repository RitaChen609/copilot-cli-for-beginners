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

Rollback
--------
Remove the call to retry_with_backoff() from the caller and restore the
original direct call.  Delete this module when no callers remain.
No database migrations or data-file changes are required.

Test seam
---------
_SLEEP is a module-level reference to time.sleep.  Tests replace it via
monkeypatch to avoid real delays::

    monkeypatch.setattr(resilience, "_SLEEP", lambda s: None)
"""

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

# Test seam: replaced by tests via monkeypatch so unit tests run without
# sleeping. Production code must NOT import _SLEEP directly from this module.
_SLEEP: Callable[[float], None] = time.sleep


def retry_with_backoff(
    func: Callable[[], T],
    *,
    max_retries: int = MAX_RETRIES,
    base_delay: float = BASE_DELAY,
    backoff_factor: float = BACKOFF_FACTOR,
    exceptions: tuple[type[Exception], ...] = (OSError,),
) -> T:
    """Call func(); on an expected exception, retry with exponential backoff.

    Calls func() up to max_retries + 1 times total.  Between each attempt,
    waits base_delay * backoff_factor^(attempt) seconds.  Re-raises the
    caught exception unchanged when all retries are exhausted.

    Args:
        func:           Zero-argument callable to execute.
        max_retries:    Number of additional attempts after the first failure.
                        0 means call once and propagate on failure immediately.
        base_delay:     Seconds to wait before the first retry.
        backoff_factor: Multiplier applied to the delay on each retry.
        exceptions:     Tuple of exception types to catch and retry on.
                        Exceptions not in this tuple propagate immediately.

    Returns:
        The return value of func() on the first successful call.

    Raises:
        The last caught exception (one of `exceptions`) after all retries
        are exhausted.
    """
    delay = base_delay
    for attempt in range(max_retries + 1):
        try:
            return func()
        except exceptions:
            if attempt == max_retries:
                raise
            _SLEEP(delay)
            delay *= backoff_factor
