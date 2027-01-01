"""Fetching a source page, with retries and a per-source health record.

A source that is down, throttling or throwing 500s should not take the whole run
with it: each fetch returns a result the caller can inspect, and the health
record keeps the streak so a source that has failed repeatedly can be backed off
or flagged.
"""

from __future__ import annotations

import time
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime

import httpx

USER_AGENT = "RoundOneBot/0.1 (+https://github.com/preetvardhan10/roundone)"
RETRYABLE_STATUS = frozenset({408, 425, 429, 500, 502, 503, 504})


@dataclass(frozen=True)
class FetchResult:
    """What one fetch of one source produced."""

    url: str
    ok: bool
    source_id: str = ""
    status_code: int | None = None
    text: str = ""
    error: str | None = None
    attempts: int = 1
    fetched_at: datetime = field(default_factory=lambda: datetime.now(UTC))


def fetch_page(
    url: str,
    *,
    source_id: str = "",
    client: httpx.Client | None = None,
    timeout: float = 10.0,
    max_attempts: int = 3,
    backoff_seconds: float = 0.5,
    sleep: Callable[[float], None] = time.sleep,
) -> FetchResult:
    """Fetch ``url``, retrying transient failures with exponential backoff.

    A 4xx that is not a throttling response is not retried: the page is gone or
    the URL is wrong, and trying again only annoys the server. Client errors and
    timeouts are retried up to ``max_attempts``.
    """
    if max_attempts < 1:
        raise ValueError("max_attempts must be at least 1")

    if client is None:
        with httpx.Client(headers={"User-Agent": USER_AGENT}, follow_redirects=True) as own:
            return _fetch(own, url, source_id, timeout, max_attempts, backoff_seconds, sleep)
    return _fetch(client, url, source_id, timeout, max_attempts, backoff_seconds, sleep)


def _fetch(
    client: httpx.Client,
    url: str,
    source_id: str,
    timeout: float,
    max_attempts: int,
    backoff_seconds: float,
    sleep: Callable[[float], None],
) -> FetchResult:
    last_error = "no attempt was made"
    status_code: int | None = None

    for attempt in range(1, max_attempts + 1):
        try:
            response = client.get(url, timeout=timeout)
        except httpx.HTTPError as exc:
            last_error = f"{type(exc).__name__}: {exc}"
        else:
            status_code = response.status_code
            if response.is_success:
                return FetchResult(
                    url=url,
                    ok=True,
                    source_id=source_id,
                    status_code=status_code,
                    text=response.text,
                    attempts=attempt,
                )
            last_error = f"HTTP {status_code}"
            if status_code not in RETRYABLE_STATUS:
                break

        if attempt < max_attempts:
            sleep(backoff_seconds * (2 ** (attempt - 1)))

    return FetchResult(
        url=url,
        ok=False,
        source_id=source_id,
        status_code=status_code,
        error=last_error,
        attempts=attempt,
    )


@dataclass
class SourceHealth:
    """A source's recent fetch history, kept in memory for one run."""

    source_id: str
    consecutive_failures: int = 0
    total_successes: int = 0
    last_success_at: datetime | None = None
    last_error: str | None = None

    def record(self, result: FetchResult) -> None:
        if result.ok:
            self.consecutive_failures = 0
            self.total_successes += 1
            self.last_success_at = result.fetched_at
            self.last_error = None
        else:
            self.consecutive_failures += 1
            self.last_error = result.error

    @property
    def is_failing(self) -> bool:
        return self.consecutive_failures > 0


class HealthRegistry:
    """One ``SourceHealth`` per source id."""

    def __init__(self) -> None:
        self._sources: dict[str, SourceHealth] = {}

    def record(self, result: FetchResult) -> SourceHealth:
        health = self._sources.setdefault(result.source_id, SourceHealth(result.source_id))
        health.record(result)
        return health

    def get(self, source_id: str) -> SourceHealth:
        return self._sources.setdefault(source_id, SourceHealth(source_id))

    def failing(self, at_least: int = 1) -> list[SourceHealth]:
        """Sources whose current failure streak has reached ``at_least``."""
        return [
            health
            for health in self._sources.values()
            if health.consecutive_failures >= at_least
        ]
