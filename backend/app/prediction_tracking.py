"""M10.30: AI tahminlerinin sonradan fiyatla karşılaştırılması (tahmin takibi).

Kurallar (değiştirmeden önce docs/PROJECT_STATUS.md "M10.30"):
  * Kapsam: DEMO OLMAYAN analizlerin `prediction.items` öğeleri; kod şablonu (`generic`) öğeler hariç. Her analiz öğesi ayrı
    kayıttır (aynı olay için birden çok analiz varsa hepsi ayrı sayılır; ekranda bu belirtilir).
  * Sembol: varlık adı izleme listesindeki şirket adı/sembolüyle eşleşmeli; eşleşmezse `untrackable` (ör. "ABD").
  * Başlangıç: tahmin GÜNÜNDEN ÖNCEKİ son kapanış (tahmin anında bilinen fiyat; aynı günün kapanışı ileriye bakış olurdu).
  * Bitiş: tahmin günü + ufuk (1 hafta=7, 1 ay=30, 3 ay=90 takvim günü) tarihinde veya öncesindeki son kapanış; yalnız o tarih
    GEÇTİKTEN sonra çözülür.
  * Tuttu mu: getiri > 0 ve yön "up" ya da getiri < 0 ve yön "down". Getiri tam 0 ise tutmadı sayılır.
  * Kıyas: aynı dönemde SPY. `excess_hit`: hissenin SPY'ye göre farkı tahmin yönünde mi (yükselen piyasada "yükseliş" demek
    tek başına beceri değildir).
  * Çözülen kayıt bir daha hesaplanmaz. Fiyat bulunamazsa `no_data` (en çok günde bir yeniden denenir); fiyat UYDURULMAZ.
"""
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from .ingestion.watchlist import WATCHLIST
from .models import EventAnalysisRow, PredictionOutcome

HORIZON_DAYS = {"1 hafta": 7, "1 ay": 30, "3 ay": 90}
BENCHMARK = "SPY"
RETRY_NO_DATA_HOURS = 20
LOOKBACK_DAYS = 10  # başlangıç kapanışı için tahmin gününden geriye (hafta sonu/tatil payı)

Fetch = Callable[[list[str], date, date], dict[str, list[tuple[date, float]]]]


def resolve_ticker(entity: str) -> str | None:
    e = (entity or "").strip().casefold()
    if not e:
        return None
    for c in WATCHLIST.values():
        if e in (c.ticker.casefold(), c.name.casefold()) or e in c.aliases:
            return c.ticker
    return None


def close_before(rows: list[tuple[date, float]], d: date) -> tuple[date, float] | None:
    prior = [r for r in rows if r[0] < d]
    return prior[-1] if prior else None


def close_on_or_before(rows: list[tuple[date, float]], d: date) -> tuple[date, float] | None:
    prior = [r for r in rows if r[0] <= d]
    return prior[-1] if prior else None


def _pct(a: float, b: float) -> float:
    return round((b / a - 1) * 100, 2)


def new_items(db: Session, known: set[tuple[int, int]] | None = None) -> list[PredictionOutcome]:
    """Takip kaydı henüz olmayan tahmin öğeleri (oturuma EKLENMEMİŞ nesneler). `known` verilmezse tablodan okunur."""
    if known is None:
        known = {(r.analysis_id, r.item_index) for r in db.scalars(select(PredictionOutcome))}
    out = []
    for a in db.scalars(select(EventAnalysisRow).where(EventAnalysisRow.is_demo.is_(False)).order_by(EventAnalysisRow.id)):
        items = ((a.payload or {}).get("content") or {}).get("prediction") or {}
        for i, it in enumerate(items.get("items") or []):
            if (a.id, i) in known or it.get("generic") or it.get("horizon") not in HORIZON_DAYS:
                continue
            ticker = resolve_ticker(it.get("ticker_or_entity", ""))
            out.append(PredictionOutcome(
                analysis_id=a.id, item_index=i, event_id=a.event_id, entity=str(it.get("ticker_or_entity", ""))[:100],
                ticker=ticker, direction=it.get("direction", ""), horizon=it["horizon"], predicted_at=a.created_at,
                due_date=a.created_at.date() + timedelta(days=HORIZON_DAYS[it["horizon"]]),
                status="pending" if ticker else "untrackable",
                reason="" if ticker else "izleme listesinde borsa sembolü yok (ülke, sektör veya genel varlık)",
                price_source=""))
    return out


def sync(db: Session) -> list[PredictionOutcome]:
    """Takip kaydı olmayan tahmin öğeleri için kayıt ekler (commit ETMEZ). Dönüş: eklenenler."""
    added = new_items(db)
    db.add_all(added)
    return added


@dataclass
class UpdateReport:
    added: int = 0
    baselines: int = 0
    resolved: int = 0
    no_data: int = 0
    fetched_symbols: list[str] = field(default_factory=list)
    error: str = ""


def _needs_work(r: PredictionOutcome, today: date, now: datetime) -> bool:
    if r.ticker is None or r.status in ("resolved", "untrackable"):
        return False
    if r.status == "no_data" and r.checked_at and now - r.checked_at < timedelta(hours=RETRY_NO_DATA_HOURS):
        return False
    return r.baseline_close is None or today > r.due_date


def update(db: Session, fetch: Fetch | None, now: datetime, source_label: str = "") -> UpdateReport:
    """Yeni tahminleri kaydeder, başlangıç fiyatlarını yazar, vadesi geçenleri çözer. Commit ETMEZ (çağıran karar verir)."""
    rep = UpdateReport(added=len(sync(db)))
    db.flush()
    today = now.date()
    todo = [r for r in db.scalars(select(PredictionOutcome).order_by(PredictionOutcome.id)) if _needs_work(r, today, now)]
    if not todo or fetch is None:
        return rep
    symbols = sorted({r.ticker for r in todo} | {BENCHMARK})
    start = min(r.predicted_at.date() for r in todo) - timedelta(days=LOOKBACK_DAYS)
    end = today - timedelta(days=1)  # bugünün çubuğu henüz kapanmamış olabilir
    try:
        closes = fetch(symbols, start, end)
    except Exception as exc:  # ağ/yetki hatası: hiçbir kayıt değişmez
        rep.error = str(exc)[:300]
        return rep
    rep.fetched_symbols = symbols
    bench = closes.get(BENCHMARK, [])
    for r in todo:
        rows = closes.get(r.ticker, [])
        r.checked_at = now
        if r.baseline_close is None:
            b, sb = close_before(rows, r.predicted_at.date()), close_before(bench, r.predicted_at.date())
            if b is None or sb is None or sb[0] != b[0]:
                r.status, r.reason = "no_data", "başlangıç kapanışı bulunamadı (fiyat uydurulmadı)"
                rep.no_data += 1
                continue
            r.baseline_date, r.baseline_close, r.benchmark_baseline_close = b[0], b[1], sb[1]
            r.status, r.reason, r.price_source = "pending", "", source_label
            rep.baselines += 1
        if today <= r.due_date:
            continue
        e, se = close_on_or_before(rows, r.due_date), close_on_or_before(bench, r.due_date)
        if e is None or se is None or e[0] <= r.baseline_date or se[0] != e[0]:
            r.status, r.reason = "no_data", "bitiş kapanışı bulunamadı (fiyat uydurulmadı)"
            rep.no_data += 1
            continue
        ret, bret = _pct(r.baseline_close, e[1]), _pct(r.benchmark_baseline_close, se[1])
        up = r.direction == "up"
        r.end_date, r.end_close, r.benchmark_end_close = e[0], e[1], se[1]
        r.return_pct, r.benchmark_return_pct = ret, bret
        r.hit = (ret > 0) if up else (ret < 0)
        r.excess_hit = (ret - bret > 0) if up else (ret - bret < 0)
        r.status, r.reason, r.price_source = "resolved", "", source_label
        rep.resolved += 1
    return rep


def summarize(rows: list[PredictionOutcome]) -> dict:
    resolved = [r for r in rows if r.status == "resolved"]
    by_h: dict[str, dict] = {}
    for h in HORIZON_DAYS:
        rs = [r for r in resolved if r.horizon == h]
        by_h[h] = {"resolved": len(rs), "hits": sum(bool(r.hit) for r in rs), "excess_hits": sum(bool(r.excess_hit) for r in rs)}
    return {
        "total": len(rows),
        "pending": sum(r.status == "pending" for r in rows),
        "resolved": len(resolved),
        "untrackable": sum(r.status == "untrackable" for r in rows),
        "no_data": sum(r.status == "no_data" for r in rows),
        "hits": sum(bool(r.hit) for r in resolved),
        "excess_hits": sum(bool(r.excess_hit) for r in resolved),
        "by_horizon": by_h,
    }
