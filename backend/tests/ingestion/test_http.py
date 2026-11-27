import httpx
import pytest

from app.ingestion.errors import ProviderAuthError, ProviderError, RateLimited
from app.ingestion.http import HttpClient, redact

from .helpers import client, json_resp


def test_retries_5xx_then_succeeds():
    calls = []

    def handler(req):
        calls.append(1)
        return json_resp({"ok": True}) if len(calls) == 3 else httpx.Response(503)

    http, sleeps = client(handler)
    assert http.get_json("https://x.example/a") == {"ok": True}
    assert len(calls) == 3 and sleeps == [1.0, 2.0]  # üstel geri çekilme


def test_gives_up_after_max_retries_on_5xx():
    http, _ = client(lambda r: httpx.Response(500), max_retries=1)
    with pytest.raises(ProviderError, match="HTTP 500"):
        http.get("https://x.example/a")


def test_429_honors_retry_after_once_then_succeeds():
    seen = []

    def handler(req):
        seen.append(1)
        return httpx.Response(429, headers={"Retry-After": "2"}) if len(seen) == 1 else json_resp({"ok": 1})

    http, sleeps = client(handler)
    assert http.get_json("https://x.example/a") == {"ok": 1}
    assert sleeps == [2.0]


def test_429_without_retry_after_raises_rate_limited_without_hammering():
    n = []
    http, _ = client(lambda r: (n.append(1), httpx.Response(429))[1])
    with pytest.raises(RateLimited):
        http.get("https://x.example/a")
    assert len(n) == 1  # tekrar denenmedi


def test_429_with_huge_retry_after_not_waited():
    http, sleeps = client(lambda r: httpx.Response(429, headers={"Retry-After": "3600"}))
    with pytest.raises(RateLimited):
        http.get("https://x.example/a")
    assert sleeps == []


def test_timeout_becomes_provider_error_after_retries():
    def handler(req):
        raise httpx.ReadTimeout("zaman aşımı", request=req)

    http, sleeps = client(handler)
    with pytest.raises(ProviderError, match="zaman aşımı"):
        http.get("https://x.example/a")
    assert len(sleeps) == 2


def test_auth_error_not_retried():
    n = []
    http, _ = client(lambda r: (n.append(1), httpx.Response(403))[1])
    with pytest.raises(ProviderAuthError):
        http.get("https://x.example/a")
    assert len(n) == 1


def test_non_json_body_is_clean_error():
    http, _ = client(lambda r: httpx.Response(200, text="<html>hata</html>"))
    with pytest.raises(ProviderError, match="JSON değil"):
        http.get_json("https://x.example/a")


def test_errors_never_contain_query_string_or_secret():
    secret = "SUPER-SECRET-KEY"
    for status in (500, 429, 403, 400):
        http, _ = client(lambda r, s=status: httpx.Response(s), secrets=(secret,))
        with pytest.raises(ProviderError) as exc:
            http.get("https://api.example/v2/data", {"api_key": secret, "x": "1"})
        assert secret not in str(exc.value) and "api_key" not in str(exc.value)


def test_min_interval_throttles_sequential_requests():
    t = [100.0]
    sleeps = []
    http = HttpClient(transport=httpx.MockTransport(lambda r: json_resp({})), min_interval=5.0,
                      sleep=sleeps.append, clock=lambda: t[0])
    http.get("https://x.example/1")
    t[0] += 1.0
    http.get("https://x.example/2")
    assert sleeps == [pytest.approx(4.0)]


def test_redact_helper():
    assert redact("abc KEY def", ("KEY",)) == "abc *** def"
    assert redact("abc", ("",)) == "abc"
