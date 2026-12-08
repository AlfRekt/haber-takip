"""M10.31: Kongre hisse işlemlerinin sembolleri (+ SPY) için Alpaca günlük kapanışlarını `daily_closes` önbelleğine yazar.

    python -m app.tools.fetch_congress_prices                 # kuru çalıştırma (varsayılan): salt okunur, ağ yok
    python -m app.tools.fetch_congress_prices --apply         # SQLite yedeği + Alpaca istekleri + yazma
    python -m app.tools.fetch_congress_prices --apply --no-backup   # zamanlanmış görev için
    python -m app.tools.fetch_congress_prices --db PATH       # başka bir SQLite dosyası
    python -m app.tools.fetch_congress_prices --apply --no-backup --once-per-hours 20   # scripts/collect-due.cmd (günde bir)
    python -m app.tools.fetch_congress_prices --apply --full  # tüm sembollerin tüm geçmişini yeniden al (ör. eski yıllar eklendi)

Yalnız EKSİK (sembol, gün) satırları eklenir; tekrar çalıştırmak güvenlidir. Artımlı (M10.31b): fiyatı kayıtlı semboller yalnız
son kayıtlı günden OVERLAP_DAYS önce başlayarak istenir; yeni semboller tüm dönemi alır. Fiyatlar bölünmeye göre düzeltildiği
için örtüşen günlerde kayıtlı kapanıştan %0,5'ten fazla sapan sembolün (ör. hisse bölünmesi) tüm geçmişi yeniden alınır ve
eski satırları SİLİNİP yenileriyle değiştirilir. `--once-per-hours N`: `fetch_congress_prices.stamp` son N saatteyse çıkar. Bir sembol grubu reddedilirse (ör. Alpaca'nın
tanımadığı bir sembol) grup tek tek denenir; tanınmayan semboller raporlanır, fiyat uydurulmaz. Anahtarlar yalnız
`backend/.env` içinden okunur, yazdırılmaz. Fiyatlar Git'e ve harici YZ'ye girmez.

M10.32: fiyatlar SIP (konsolide) beslemesinden alınır; IEX geçmişi 2020'den eskiye gitmiyor. Kaynağı farklı (ör. eski IEX)
satırı olan sembol "yeni" sayılır: tüm geçmişi SIP'ten alınır ve veri gelirse eski satırları silinip değiştirilir.
Kayıtlı bir sembol için sonradan daha ESKİ bir işlem eklenirse (ör. geçmiş yıl bildirimi) artımlı güncelleme o boşluğu
doldurmaz: `--full` ile bir kez tüm geçmiş yeniden alınır.
"""
import argparse
import re
import time
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

from sqlalchemy import create_engine, delete, func, inspect, select
from sqlalchemy.orm import Session

from ..congress_performance import BENCHMARK, STOCK_CODE
from ..ingestion import alpaca_bars
from ..ingestion.errors import ProviderAuthError, ProviderError, RateLimited
from ..models import CongressTrade, DailyClose
from .backfill_event_tickers import DEFAULT_BACKUP_DIR, backup_sqlite

SYMBOL = re.compile(r"^[A-Z]{1,5}(\.[A-Z])?$")  # Alpaca hisse sembolü biçimi (ör. BRK.B); tercihli hisse vb. hariç
CHUNK = 20
LOOKBACK_DAYS = 10
PAGES_PER_CHUNK = 20
OVERLAP_DAYS = 10
ADJUST_TOLERANCE = 0.005  # örtüşen günde kayıtlı kapanıştan bu orandan fazla sapma → geçmiş yeniden alınır


def wanted(db: Session) -> tuple[list[str], date | None]:
    rows = db.execute(select(func.upper(CongressTrade.ticker), func.min(CongressTrade.transaction_date))
                      .where(CongressTrade.asset_type_code == STOCK_CODE, CongressTrade.ticker.is_not(None))
                      .group_by(func.upper(CongressTrade.ticker))).all()
    symbols = sorted({t for t, _ in rows if t and SYMBOL.match(t)})
    first = min((d for t, d in rows if d and t in symbols), default=None)
    return ([BENCHMARK] + [s for s in symbols if s != BENCHMARK]) if symbols else [], first


def last_closed_day(now_utc: datetime) -> date:
    """İstenecek son gün. Alpaca yalnız tarih verilen `end`'i ABD (New York) günü sonuna kadar sayar; Basic plan son
    15 dakikanın SIP verisini istemeye izin vermez (HTTP 403). Canlı gözlem 2026-12-08 02:04 UTC: end=2026-12-07 -> 403,
    end=2026-12-06 -> 200. Bu yüzden UTC'den 6 saat (EST/EDT farkı + pay) geri gidilir, bir gün daha çıkarılır."""
    return (now_utc - timedelta(hours=6)).date() - timedelta(days=1)


def fetch_all(fetch, symbols: list[str], start: date, end: date) -> tuple[dict[str, list[tuple[date, float]]], list[str]]:
    """Grup grup ister; reddedilen grubu tek tek dener. Dönüş: (fiyatlar, alınamayan semboller)."""
    got: dict[str, list[tuple[date, float]]] = {}
    failed: list[str] = []
    for i in range(0, len(symbols), CHUNK):
        chunk = symbols[i:i + CHUNK]
        try:
            got.update(fetch(chunk, start, end))
            continue
        except (ProviderAuthError, RateLimited):
            raise  # yetki/kota sorunu: tek tek denemek de başarısız olur
        except ProviderError:
            pass
        for s in chunk:
            try:
                got.update(fetch([s], start, end))
            except (ProviderAuthError, RateLimited):
                raise
            except ProviderError:
                failed.append(s)
    return got, failed


def store(db: Session, closes: dict[str, list[tuple[date, float]]], source: str, now: datetime) -> int:
    days = [d for rows in closes.values() for d, _ in rows]
    if not days:
        return 0
    have = set(db.execute(select(DailyClose.ticker, DailyClose.day)
                          .where(DailyClose.ticker.in_(list(closes)), DailyClose.day >= min(days))).all())
    new = [DailyClose(ticker=t, day=d, close=c, source=source, fetched_at=now)
           for t, rows in closes.items() for d, c in rows if (t, d) not in have]
    db.add_all(new)
    return len(new)


@dataclass
class RefreshReport:
    added: int = 0
    replaced: list[str] = field(default_factory=list)
    failed: list[str] = field(default_factory=list)
    empty: list[str] = field(default_factory=list)


def refresh(db: Session, fetch, symbols: list[str], first: date, end: date, now: datetime, source: str,
            full: bool = False) -> RefreshReport:
    """Artımlı güncelleme (commit ETMEZ). Hata (yetki/kota) yükseltilir; çağıran geri alır. `full`: herkes tüm dönemi alır."""
    rep = RefreshReport()
    last = dict(db.execute(select(DailyClose.ticker, func.max(DailyClose.day)).group_by(DailyClose.ticker)).all())
    other_source = set(db.scalars(select(DailyClose.ticker).where(DailyClose.source != source).distinct()))
    full_start = first - timedelta(days=LOOKBACK_DAYS)
    known = [] if full else [s for s in symbols if s in last and s not in other_source]
    new = [s for s in symbols if s not in known]
    closes: dict[str, list[tuple[date, float]]] = {}
    if new:
        got, failed = fetch_all(fetch, new, full_start, end)
        rep.failed += failed
        for s in new:
            if s in last and got.get(s):  # kayıtlı geçmiş (eski kaynak / --full) yenisiyle değiştirilir
                db.execute(delete(DailyClose).where(DailyClose.ticker == s))
                rep.replaced.append(s)
            elif s in last:
                got.pop(s, None)  # yeniden alınamadı: eski satırlar kalır
        closes.update(got)
    if known:
        since = max(last[s] for s in known) - timedelta(days=OVERLAP_DAYS)  # en yeni gün: işlem görmeyen eski sembol başlangıcı geriye çekmez
        got, failed = fetch_all(fetch, known, max(since, full_start), end)
        rep.failed += failed
        stored = {(t, d): c for t, d, c in db.execute(
            select(DailyClose.ticker, DailyClose.day, DailyClose.close).where(DailyClose.ticker.in_(known), DailyClose.day >= since))}
        stale = sorted(s for s, rows in got.items()
                       if any((s, d) in stored and abs(c / stored[(s, d)] - 1) > ADJUST_TOLERANCE for d, c in rows))
        if stale:  # bölünme vb.: kayıtlı geçmiş artık yeni düzeltmeyle uyuşmuyor
            full, failed = fetch_all(fetch, stale, full_start, end)
            rep.failed += failed
            for s in stale:
                if full.get(s):
                    db.execute(delete(DailyClose).where(DailyClose.ticker == s))
                    got[s] = full[s]
                    rep.replaced.append(s)
                else:
                    got.pop(s, None)  # yeniden alınamadı: eski satırlar kalır, yeni satır eklenmez
        closes.update(got)
    db.flush()
    rep.added = store(db, closes, source, now)
    rep.empty = sorted(s for s in new if s not in rep.failed and s not in last and not closes.get(s))
    return rep


def main(argv=None) -> int:
    from ..config import settings
    from ..db import engine as default_engine
    from ..ingestion.runner import make_http_factory

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--apply", action="store_true", help="fiyatları çek ve yaz")
    ap.add_argument("--no-backup", action="store_true", help="--apply ile yedek alma (zamanlanmış görev)")
    ap.add_argument("--db", help="başka bir SQLite dosyası")
    ap.add_argument("--once-per-hours", type=float, help="--apply ile: son N saatte çalıştıysa atla (damga dosyası)")
    ap.add_argument("--full", action="store_true", help="--apply ile: tüm sembollerin tüm geçmişini yeniden al")
    args = ap.parse_args(argv)
    path = args.db or default_engine.url.database
    if default_engine.url.get_backend_name() != "sqlite" and not args.db:
        raise SystemExit("Yalnız SQLite desteklenir.")
    now = datetime.now(UTC).replace(tzinfo=None)
    end = last_closed_day(now)

    if not args.apply:
        engine = create_engine(f"sqlite:///file:{Path(path).as_posix()}?mode=ro&uri=true")
        with Session(engine) as db:
            symbols, first = wanted(db)
            stored = (db.scalar(select(func.count()).select_from(DailyClose))
                      if inspect(engine).has_table(DailyClose.__tablename__) else None)
        print(f"Sembol (SPY dahil): {len(symbols)}; ilk işlem tarihi: {first}; dönem: {first and first - timedelta(days=LOOKBACK_DAYS)} – {end}")
        print("daily_closes tablosu yok: --apply ile oluşturulur." if stored is None else f"Kayıtlı kapanış satırı: {stored}")
        print("\nKuru çalıştırma: hiçbir şey yazılmadı, fiyat istenmedi (--apply ile yazılır).")
        return 0

    stamp = Path(path).resolve().parent / "fetch_congress_prices.stamp"
    if args.once_per_hours and stamp.exists() and time.time() - stamp.stat().st_mtime < args.once_per_hours * 3600:
        print(f"Kongre fiyat güncellemesi atlandı: son {args.once_per_hours:g} saat içinde çalıştı ({stamp.name}).")
        return 0
    http = alpaca_bars.build_http(settings, make_http_factory(settings.http_timeout_seconds))
    if http is None:
        print("ALPACA_API_KEY_ID / ALPACA_API_SECRET_KEY yok: fiyat istenmedi, hiçbir şey yazılmadı.")
        return 1
    if not args.no_backup:
        print("Yedek:", backup_sqlite(path, DEFAULT_BACKUP_DIR, "pre-congress-prices"))
    engine = create_engine(f"sqlite:///{Path(path).as_posix()}")
    DailyClose.__table__.create(engine, checkfirst=True)
    with Session(engine) as db:
        symbols, first = wanted(db)
        if not symbols or first is None:
            print("Fiyat istenecek hisse işlemi yok.")
            return 0
        fetch = lambda syms, s, e: alpaca_bars.fetch_daily_closes(http, syms, s, e, max_pages=PAGES_PER_CHUNK,  # noqa: E731
                                                                     feed=alpaca_bars.SIP_FEED)
        if args.once_per_hours:
            stamp.touch()  # hata olsa da: kalıcı bir yetki hatası 15 dakikada bir istek göndermesin
        try:
            rep = refresh(db, fetch, symbols, first, end, now, alpaca_bars.SIP_SOURCE_LABEL, full=args.full)
        except ProviderError as exc:
            db.rollback()
            print(f"Fiyat alınamadı, hiçbir şey yazılmadı: {exc}")
            return 1
        db.commit()
    print(f"İstenen sembol: {len(symbols)}; yeni kapanış satırı: {rep.added}; geçmişi yenilenen: {len(rep.replaced)}; "
          f"reddedilen: {len(rep.failed)}; veri gelmeyen: {len(rep.empty)}")
    for label, xs in (("Geçmişi yenilenen", rep.replaced), ("Reddedilen", rep.failed), ("Veri gelmeyen", rep.empty)):
        if xs:
            print(f"  {label}:", ", ".join(xs))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
