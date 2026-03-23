"""Unit tests for the resilience.retry_with_backoff helper.

Each test controls the _SLEEP seam via monkeypatch to avoid real delays.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest

import resilience
from resilience import retry_with_backoff

# ---------------------------------------------------------------------------
# Success paths
# ---------------------------------------------------------------------------

def test_retry_returns_result_on_immediate_success():
    """retry_with_backoff returns func()'s value when func() succeeds first try."""
    result = retry_with_backoff(lambda: 42)
    assert result == 42


def test_retry_succeeds_on_second_attempt(monkeypatch):
    """retry_with_backoff retries after one OSError and returns the result."""
    monkeypatch.setattr(resilience, "_SLEEP", lambda s: None)

    call_count = {"n": 0}

    def flaky():
        call_count["n"] += 1
        if call_count["n"] < 2:
            raise OSError("transient")
        return "ok"

    result = retry_with_backoff(flaky, max_retries=3)
    assert result == "ok"
    assert call_count["n"] == 2


# ---------------------------------------------------------------------------
# Failure paths
# ---------------------------------------------------------------------------

def test_retry_exhausts_and_reraises(monkeypatch):
    """retry_with_backoff re-raises the last exception when all retries fail."""
    monkeypatch.setattr(resilience, "_SLEEP", lambda s: None)

    def always_fail():
        raise OSError("permanent failure")

    with pytest.raises(OSError, match="permanent failure"):
        retry_with_backoff(always_fail, max_retries=3)


def test_retry_call_count_matches_max_retries_plus_one(monkeypatch):
    """func is called exactly max_retries + 1 times when it always fails."""
    monkeypatch.setattr(resilience, "_SLEEP", lambda s: None)

    call_count = {"n": 0}

    def always_fail():
        call_count["n"] += 1
        raise OSError("fail")

    with pytest.raises(OSError):
        retry_with_backoff(always_fail, max_retries=2)

    assert call_count["n"] == 3  # 1 initial + 2 retries


# ---------------------------------------------------------------------------
# Backoff timing
# ---------------------------------------------------------------------------

def test_retry_sleep_uses_exponential_backoff_and_skips_final(monkeypatch):
    """Sleep is called max_retries times with exponential delays.

    The sleep is NOT called after the final failing attempt — only between
    the N-1 retries.  Delays follow: base_delay * backoff_factor^attempt.
    """
    sleep_calls: list[float] = []
    monkeypatch.setattr(resilience, "_SLEEP", sleep_calls.append)

    def always_fail():
        raise OSError("fail")

    with pytest.raises(OSError):
        retry_with_backoff(always_fail, max_retries=2, base_delay=0.5, backoff_factor=2.0)

    # max_retries=2 → 3 total attempts → 2 sleeps (between 0→1 and 1→2; none after 2)
    assert len(sleep_calls) == 2
    assert sleep_calls[0] == pytest.approx(0.5)
    assert sleep_calls[1] == pytest.approx(1.0)


# ---------------------------------------------------------------------------
# Deadline guard  (Run Ex15)
# ---------------------------------------------------------------------------

def test_deadline_exceeded_raises_timeout_error(monkeypatch):
    """TimeoutError is raised when elapsed + next delay >= deadline_s.

    Mocks _MONOTONIC to return 0.0 (start) then 0.45 (elapsed check).
    With deadline_s=0.5 and base_delay=0.1: 0.45 + 0.1 = 0.55 >= 0.5 -> timeout.
    """
    monkeypatch.setattr(resilience, "_SLEEP", lambda s: None)
    time_values = iter([0.0, 0.45])
    monkeypatch.setattr(resilience, "_MONOTONIC", lambda: next(time_values))

    def always_fail() -> None:
        raise OSError("transient")

    with pytest.raises(TimeoutError, match="deadline"):
        retry_with_backoff(always_fail, max_retries=3, base_delay=0.1, deadline_s=0.5)


def test_deadline_not_exceeded_allows_retry(monkeypatch):
    """When elapsed + delay < deadline_s, retry proceeds normally.

    Mocks _MONOTONIC to return near-zero elapsed time so the deadline (100 s)
    is never reached; confirms the function retries and returns successfully.
    """
    monkeypatch.setattr(resilience, "_SLEEP", lambda s: None)
    time_values = iter([0.0, 0.001])
    monkeypatch.setattr(resilience, "_MONOTONIC", lambda: next(time_values))

    call_count = {"n": 0}

    def flaky() -> str:
        call_count["n"] += 1
        if call_count["n"] == 1:
            raise OSError("transient")
        return "ok"

    result = retry_with_backoff(flaky, max_retries=1, deadline_s=100.0)
    assert result == "ok"
    assert call_count["n"] == 2
