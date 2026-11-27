"""Güvenli HTTP istemcisi: zaman aşımı, sınırlı yeniden deneme, 429 yönetimi, hız sınırlama, sır temizleme.

- İstekler SIRAYLA yapılır (paralel istek yok); `min_interval` ardışık istekler arasında bekler.
- Hata mesajları yalnızca `şema://host/yol` içerir; sorgu dizesi (API anahtarı) asla mesaja girmez.
- `httpx` logger'ı INFO'da tam URL yazdığı için burada WARNING'e çekilir (anahtar loga sızmasın).
"""
import logging
import re
import time
from collections.abc import Callable
from email.utils import parsedate_to_datetime

import httpx

from .errors import ProviderAuthError, ProviderError, RateLimited

logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)
log = logging.getLogger("ingestion.http")

_SECRET_QS = re.compile(
    r"(?i)(?<![A-Za-z0-9])(api[_-]?key|apikey|access[_-]?token|token|secret|password)=([^&\s\"')]+)"
)


def scrub(text: str) -> str:
    """Sorgu dizesindeki anahtar benzeri değerleri maskeler (savunma amaçlı son hat)."""
    return _SECRET_QS.sub(lambda m: f"{m.group(1)}=***", text)


class RedactingFilter(logging.Filter):
    """Bu paketin ve httpx'in log kayıtlarından anahtar benzeri sorgu parametrelerini temizler."""

    def filter(self, record: logging.LogRecord) -> bool:
        try:
            record.msg = scrub(record.getMessage())
            record.args = ()
        except Exception:  # pragma: no cover - log asla uygulamayı düşürmemeli
            pass
        return True


for _name in ("ingestion", "httpx", "httpcore"):
    logging.getLogger(_name).addFilter(RedactingFilter())

MAX_RETRY_AFTER_SECONDS = 30.0


def redact(text: str, secrets: tuple[str, ...]) -> str:
    for s in secrets:
        if s:
            text = text.replace(s, "***")
    return text


class HttpClient:
    def __init__(
        self,
        *,
        headers: dict[str, str] | None = None,
        timeout: float = 15.0,
        max_retries: int = 2,
        min_interval: float = 0.0,
        secrets: tuple[str, ...] = (),
        sleep: Callable[[float], None] = time.sleep,
        clock: Callable[[], float] = time.monotonic,
        transport: httpx.BaseTransport | None = None,
    ):
        self._client = httpx.Client(headers=headers, timeout=timeout, transport=transport)
        self.max_retries = max_retries
        self.min_interval = min_interval
        self.secrets = secrets
        self._sleep = sleep
        self._clock = clock
        self._last = None

    def _throttle(self) -> None:
        if self.min_interval and self._last is not None:
            wait = self.min_interval - (self._clock() - self._last)
            if wait > 0:
                self._sleep(wait)
        self._last = self._clock()

    @staticmethod
    def _where(url: str) -> str:
        u = httpx.URL(url)
        return f"{u.scheme}://{u.host}{u.path}"

    @staticmethod
    def _retry_after(resp: httpx.Response) -> float | None:
        raw = resp.headers.get("retry-after")
        if not raw:
            return None
        try:
            return float(raw)
        except ValueError:
            try:
                return max(0.0, parsedate_to_datetime(raw).timestamp() - time.time())
            except (TypeError, ValueError):
                return None

    @staticmethod
    def _read_capped(resp: httpx.Response, max_bytes: int, where: str) -> httpx.Response:
        """Reads a streamed body, aborting as soon as it exceeds max_bytes (counted after decompression)."""
        try:
            declared = resp.headers.get("content-length", "")
            if declared.isdigit() and int(declared) > max_bytes:
                raise ProviderError(f"{where}: yanıt boyut sınırını aşıyor ({declared} > {max_bytes} bayt)")
            body, size = [], 0
            for chunk in resp.iter_bytes():
                size += len(chunk)
                if size > max_bytes:
                    raise ProviderError(f"{where}: yanıt boyut sınırını aşıyor (> {max_bytes} bayt)")
                body.append(chunk)
        except httpx.HTTPError as exc:  # mid-body timeout/decoding error: raw text may contain the URL
            raise ProviderError(f"{where}: yanıt okunamadı ({type(exc).__name__})") from None
        finally:
            resp.close()
        headers = {k: v for k, v in resp.headers.items() if k.lower() not in ("content-encoding", "content-length")}
        return httpx.Response(resp.status_code, headers=headers, content=b"".join(body), request=resp.request)

    def get(self, url: str, params: dict | None = None, headers: dict | None = None,
            max_bytes: int | None = None) -> httpx.Response:
        """`max_bytes`: stream the body and stop reading once it is larger (no full download of oversized replies)."""
        where = self._where(url)
        for attempt in range(self.max_retries + 1):
            last_attempt = attempt == self.max_retries
            self._throttle()
            try:
                req = self._client.build_request("GET", url, params=params, headers=headers)
                resp = self._client.send(req, stream=max_bytes is not None)
            except (httpx.TimeoutException, httpx.TransportError) as exc:
                if last_attempt:
                    raise ProviderError(f"{where}: ağ hatası veya zaman aşımı ({type(exc).__name__})") from None
                self._sleep(2.0**attempt)
                continue
            except Exception as exc:  # InvalidURL, TooManyRedirects, DecodingError…: ham metin URL/anahtar içerebilir
                raise ProviderError(f"{where}: istek hatası ({type(exc).__name__})") from None

            code = resp.status_code
            if max_bytes is not None and code < 400:
                return self._read_capped(resp, max_bytes, where)
            if code >= 400:
                resp.close()  # streamed error reply: body is not used
            if code == 429:
                wait = self._retry_after(resp)
                if last_attempt or wait is None or wait > MAX_RETRY_AFTER_SECONDS:
                    raise RateLimited(f"{where}: istek sınırı aşıldı (HTTP 429)")
                self._sleep(wait)
                continue
            if code >= 500:
                if last_attempt:
                    raise ProviderError(f"{where}: sunucu hatası (HTTP {code})")
                self._sleep(2.0**attempt)
                continue
            if code in (401, 403):
                raise ProviderAuthError(f"{where}: erişim reddedildi (HTTP {code}); anahtar/kimlik bilgisini kontrol edin")
            if code >= 400:
                raise ProviderError(f"{where}: istek başarısız (HTTP {code})")
            return resp
        raise ProviderError(f"{where}: beklenmeyen durum")  # pragma: no cover

    def get_json(self, url: str, params: dict | None = None):
        resp = self.get(url, params)
        try:
            return resp.json()
        except ValueError:
            raise ProviderError(f"{self._where(url)}: yanıt JSON değil") from None

    def close(self) -> None:
        self._client.close()
