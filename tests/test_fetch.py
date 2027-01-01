import httpx
import pytest

from app.ingest.fetch import FetchResult, HealthRegistry, fetch_page

URL = "https://acme.example/careers"


def client_returning(*responses):
    """A client whose calls return the given responses in order, then the last one."""
    calls = {"n": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        index = min(calls["n"], len(responses) - 1)
        calls["n"] += 1
        return responses[index]

    return httpx.Client(transport=httpx.MockTransport(handler)), calls


def ok(text="<html>jobs</html>"):
    return httpx.Response(200, text=text)


def status(code):
    return httpx.Response(code, text=f"status {code}")


def test_successful_fetch_returns_the_page():
    client, calls = client_returning(ok("<html>two openings</html>"))

    result = fetch_page(URL, source_id="acme-careers", client=client, sleep=lambda _: None)

    assert result.ok is True
    assert result.status_code == 200
    assert "two openings" in result.text
    assert result.attempts == 1
    assert calls["n"] == 1


def test_transient_failure_is_retried_then_succeeds():
    client, calls = client_returning(status(503), ok("<html>back</html>"))
    sleeps = []

    result = fetch_page(
        URL, source_id="acme-careers", client=client, sleep=sleeps.append, backoff_seconds=0.5
    )

    assert result.ok is True
    assert result.attempts == 2
    assert calls["n"] == 2
    assert sleeps == [0.5]


def test_backoff_doubles_between_attempts():
    client, _ = client_returning(status(500))
    sleeps = []

    result = fetch_page(
        URL,
        source_id="acme-careers",
        client=client,
        max_attempts=3,
        backoff_seconds=0.5,
        sleep=sleeps.append,
    )

    assert result.ok is False
    assert result.attempts == 3
    assert sleeps == [0.5, 1.0]


def test_a_missing_page_is_not_retried():
    client, calls = client_returning(status(404))

    result = fetch_page(URL, source_id="acme-careers", client=client, sleep=lambda _: None)

    assert result.ok is False
    assert result.status_code == 404
    assert result.error == "HTTP 404"
    assert calls["n"] == 1


def test_network_errors_are_retried_and_reported():
    attempts = {"n": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        attempts["n"] += 1
        raise httpx.ConnectError("connection refused", request=request)

    client = httpx.Client(transport=httpx.MockTransport(handler))

    result = fetch_page(
        URL,
        source_id="acme-careers",
        client=client,
        max_attempts=2,
        sleep=lambda _: None,
    )

    assert result.ok is False
    assert result.status_code is None
    assert "ConnectError" in (result.error or "")
    assert attempts["n"] == 2


def test_max_attempts_must_be_positive():
    with pytest.raises(ValueError):
        fetch_page(URL, max_attempts=0)


def test_health_counts_a_failure_streak_and_resets_on_success():
    registry = HealthRegistry()
    registry.record(FetchResult(url=URL, ok=False, source_id="acme", error="HTTP 500"))
    registry.record(FetchResult(url=URL, ok=False, source_id="acme", error="HTTP 500"))

    assert registry.get("acme").consecutive_failures == 2
    assert registry.get("acme").last_error == "HTTP 500"

    registry.record(FetchResult(url=URL, ok=True, source_id="acme", status_code=200))

    health = registry.get("acme")
    assert health.consecutive_failures == 0
    assert health.total_successes == 1
    assert health.last_success_at is not None
    assert health.is_failing is False


def test_failing_sources_are_listed_after_three_misses():
    registry = HealthRegistry()
    for _ in range(3):
        registry.record(FetchResult(url=URL, ok=False, source_id="acme", error="HTTP 503"))
    registry.record(FetchResult(url=URL, ok=False, source_id="other", error="HTTP 500"))

    assert [h.source_id for h in registry.failing(at_least=3)] == ["acme"]
    assert len(registry.failing()) == 2
