"""Toplama koşucusu: adaptörleri sırayla çalıştırır, ham kaydı saklar, normalize eder ve
MEVCUT gruplama/doğrulama katmanından (apply_grouping) geçirir. Olayı doğrudan oluşturmaz.

- Sağlayıcılar birbirinden yalıtılmıştır: biri hata verirse (veya yapılandırılmamışsa) diğerleri çalışır.
- İdempotent: (provider, provider_id) ham kaydı ve kimlik/URL tekrar kontrolü aynı kaydı iki kez üretmez.
- Kota nezaketi: bir sağlayıcı, son BAŞARILI çalışmasından `min_run_interval_minutes` dolmadan çalışmaz (force=False).
"""
import logging
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..grouping_service import apply_grouping
from ..models import IngestionRun, RawRecord as RawRow
from . import alpaca_news, alpha_vantage, eia, finnhub, gdelt, gnews, house_fd_index, house_ptr_pdf, npr_rss, official_rss, sec_edgar
from ..indicators import record_observations, summarize
from .base import SourceAdapter, Window
from .errors import ProviderError
from .http import HttpClient, redact, scrub
from .schedule import NON_ATTEMPT_STATUSES, SUCCESS_STATUSES

log = logging.getLogger("ingestion")


@dataclass
class ProviderReport:
    provider: str
    status: str
    message: str = ""
    fetched: int = 0
    new_raw: int = 0
    attached: int = 0
    new_events: int = 0
    duplicates: int = 0
    skipped: int = 0
    observation_stats: dict | None = None
    observation_note: str = ""


def make_http_factory(timeout: float):
    def factory(**kw) -> HttpClient:
        return HttpClient(timeout=timeout, **kw)

    return factory


def build_adapters(settings, http_factory=None) -> list[SourceAdapter]:
    """Sıra: birincil kaynaklar önce, haber keşfi sonra."""
    return [
        sec_edgar.build(settings, http_factory),
        eia.build(settings, http_factory),
        official_rss.build(settings, http_factory),
        finnhub.build(settings, http_factory),
        alpha_vantage.build(settings, http_factory),
        gdelt.build(settings, http_factory),
        gnews.build(settings, http_factory),
        alpaca_news.build(settings, http_factory),
        npr_rss.build(settings, http_factory),  # M10.29
        house_fd_index.build(settings, http_factory),
        house_ptr_pdf.build(settings, http_factory),  # after the index: works on the filings it wrote
    ]


def _now() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


def _recently_ok(db: Session, adapter: SourceAdapter, now: datetime) -> bool:
    last = db.scalar(
        select(IngestionRun.finished_at)
        .where(IngestionRun.provider == adapter.name, IngestionRun.status == "ok")
        .order_by(IngestionRun.finished_at.desc())
        .limit(1)
    )
    return last is not None and now - last < timedelta(minutes=adapter.min_run_interval_minutes)


def run_adapter(db: Session, adapter: SourceAdapter, window: Window, *, force: bool = False,
                now_fn=_now) -> ProviderReport:
    started = now_fn()
    report = ProviderReport(adapter.name, "ok")
    adapter.reset_run_state()
    try:
        if not adapter.is_configured():
            report.status, report.message = "disabled", adapter.config_hint
        elif not force and _recently_ok(db, adapter, started):
            report.status = "skipped_recent"
            report.message = f"Son başarılı çalışma {adapter.min_run_interval_minutes} dk içinde; kotayı korumak için atlandı."
        elif hasattr(adapter, "collect"):  # non-article sources (M5.2) write their own tables
            adapter.collect(db, report)
        else:
            _collect(db, adapter, window, report, started)
    except ProviderError as exc:
        db.rollback()
        report.status, report.message = exc.status, str(exc)
    except Exception as exc:  # bir sağlayıcının beklenmeyen hatası diğerlerini durdurmaz
        db.rollback()
        # Ham istisna metni/traceback URL veya anahtar içerebilir: yalnızca tür adı loglanır.
        log.error("Beklenmeyen sağlayıcı hatası: provider=%s tür=%s", adapter.name, type(exc).__name__)
        report.status, report.message = "error", f"Beklenmeyen hata ({type(exc).__name__})"
    if report.status == "ok" and adapter.failed:
        # Kısmi başarı: bazı birimler (şirket/seri) başarısız. Başarılı çalışma önbelleğini TETİKLEMEZ.
        report.status = "partial"
        report.message = f"{adapter.failed}/{adapter.attempted} birim başarısız: " + "; ".join(adapter.warnings)
    if report.observation_note and report.status in ("ok", "partial"):
        report.message = (report.message + " | " if report.message else "") + report.observation_note
    if report.status == "ok" and adapter.provider_notes and not report.message:
        report.message = "Sağlayıcı notu: " + "; ".join(adapter.provider_notes)[:300]
    secrets = tuple(getattr(getattr(adapter, "http", None), "secrets", ()) or ())
    report.message = scrub(redact(report.message, secrets))
    units = [{**u, "message": scrub(redact(u.get("message", ""), secrets))[:200]} for u in adapter.unit_results] or None

    db.add(IngestionRun(
        provider=adapter.name, started_at=started, finished_at=now_fn(), status=report.status,
        fetched=report.fetched, new_raw=report.new_raw, attached=report.attached, new_events=report.new_events,
        duplicates=report.duplicates, skipped=report.skipped, message=report.message[:500], units=units,
    ))
    db.commit()
    return report


def _collect(db: Session, adapter: SourceAdapter, window: Window, report: ProviderReport, now: datetime) -> None:
    raws = adapter.fetch(window)
    report.fetched = len(raws)
    if adapter.attempted and adapter.failed >= adapter.attempted:
        # Hiçbir birim başarılı olmadı: bu "ok" değil, başarısızlıktır.
        raise ProviderError(f"Tüm istekler başarısız ({adapter.failed}/{adapter.attempted}): " + "; ".join(adapter.warnings))

    candidates = []
    for raw in raws:
        exists = db.scalar(select(RawRow.id).where(RawRow.provider == raw.provider, RawRow.provider_id == raw.provider_id))
        if exists is not None:
            report.duplicates += 1
            continue
        item = adapter.normalize(raw)
        db.add(RawRow(provider=raw.provider, provider_id=raw.provider_id, fetched_at=raw.fetched_at,
                      payload=raw.payload, normalized=item is not None,
                      note=None if item else adapter.skip_reasons.get(raw.provider_id, "normalize edilemedi veya kapsam dışı")))
        db.flush()
        report.new_raw += 1
        if item is None:
            report.skipped += 1
        else:
            candidates.append(item)

    for _, outcome in apply_grouping(db, candidates):  # gruplama + doğrulama; commit burada
        if outcome.action == "attached":
            report.attached += 1
        elif outcome.action.startswith("new_event"):
            report.new_events += 1
        else:
            report.duplicates += 1

    if adapter.observations:  # M2.7: seri/dönem gözlemleri ve revizyon tespiti (boş/hatalı yanıtta liste boştur)
        report.observation_stats = record_observations(db, adapter.observations, now)
        report.observation_note = summarize(report.observation_stats)


def run_all(db: Session, adapters: list[SourceAdapter], *, days: int = 14, force: bool = False,
            only: set[str] | None = None, now_fn=_now) -> list[ProviderReport]:
    until = now_fn()
    window = Window(since=until - timedelta(days=days), until=until)
    return [run_adapter(db, a, window, force=force, now_fn=now_fn)
            for a in adapters if not only or a.name in only]


def _is_due(db: Session, adapter: SourceAdapter, now: datetime) -> bool:
    """Due = no real attempt (success OR failure) within the interval. Counting failures too means a
    rate-limited/erroring source is not hammered on every scheduler tick."""
    last = db.scalar(
        select(IngestionRun.finished_at)
        .where(IngestionRun.provider == adapter.name, IngestionRun.status.not_in(NON_ATTEMPT_STATUSES))
        .order_by(IngestionRun.finished_at.desc())
        .limit(1)
    )
    return last is None or now - last >= timedelta(minutes=adapter.min_run_interval_minutes)


def run_due(db: Session, adapters: list[SourceAdapter], *, days: int = 14,
            now_fn=_now) -> list[ProviderReport]:
    """Scheduled mode (M4.3): runs only configured sources whose interval has elapsed. Disabled and
    not-due sources are reported but NOT written to ingestion_runs (a 15-min tick would flood the table)."""
    until = now_fn()
    window = Window(since=until - timedelta(days=days), until=until)
    reports = []
    for a in adapters:
        if not a.is_configured():
            reports.append(ProviderReport(a.name, "disabled", a.config_hint))
        elif not _is_due(db, a, until):
            reports.append(ProviderReport(a.name, "not_due", f"aralık {a.min_run_interval_minutes} dk dolmadı"))
        else:
            reports.append(run_adapter(db, a, window, now_fn=now_fn))
    return reports


def failures(reports: list[ProviderReport]) -> list[ProviderReport]:
    return [r for r in reports if r.status not in SUCCESS_STATUSES + NON_ATTEMPT_STATUSES + ("not_due",)]
