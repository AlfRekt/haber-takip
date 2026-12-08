"""M10.32: Temsilciler Meclisi geçmiş yılları (varsayılan 2016–2025) — yıllık resmî indeks + PTR PDF ayrıştırma.

    python -m app.tools.backfill_house_history                          # kuru çalıştırma: salt okunur, ağ yok
    python -m app.tools.backfill_house_history --apply                  # yedek + indeksler + bekleyen tüm PTR PDF'leri
    python -m app.tools.backfill_house_history --apply --max-pdfs 200   # bu çalıştırmada en çok 200 PDF
    python -m app.tools.backfill_house_history --apply --skip-index     # yalnız bekleyen PDF'ler (kaldığı yerden devam)
    python -m app.tools.backfill_house_history --apply --skip-index --reparse-old   # M10.32b: eski biçimli PDF'leri yeniden işle
    python -m app.tools.backfill_house_history --apply --skip-index --reparse-split-over   # M10.35: bölünmüş "Over" tutarı

Kurul kararı (2026-12-07): "10 yıllık historical datayı da kullanalım". Mevcut adaptörler AYNEN kullanılır
(docs/DATA_SOURCES.md "House — Clerk FD/PTR" koşulları): genel User-Agent, istekler arası >=2 sn, paralel yok, her yıllık
ZIP bu çalıştırmada bir kez ve koşullu istekle, her PDF yalnız bir kez (ayrıştırılmış/taranmış olanlar yeniden indirilmez).
Taranmış PDF'lerde OCR yok: "elle kontrol gerekli" işaretlenir, satır uydurulmaz. PDF'ler diske/DB'ye yazılmaz (yalnız SHA-256).
Her PDF'den sonra commit edilir; kesilirse `--skip-index` ile kaldığı yerden sürer. Zamanlanmış görevin PDF adımı da aynı
kuyruğu (en yeni önce) zamanla işler; bu araç yalnız hızlandırır. Bildirimler gecikmelidir, portföyün tamamı değildir,
yatırım sinyali değildir.

M10.32b `--reparse-old`: yeni biçim ayrıştırıcısının kimlik kontrolünde reddettiği (eski biçimli) elektronik PTR'lerin
ayrıştırıcı sürümü boşaltılır; PDF'leri bir kez daha indirilir ve `house_ptr_old` ile (metin konumlarından) ayrıştırılır.
"""
import argparse
from datetime import UTC, datetime
from pathlib import Path

from sqlalchemy import create_engine, func, inspect, select, update
from sqlalchemy.orm import Session

from ..ingestion import house_fd_index, house_ptr_pdf
from ..ingestion.errors import ProviderAuthError, ProviderError, RateLimited
from ..ingestion.runner import ProviderReport
from ..models import CongressFiling, CongressIndexFile
from .backfill_event_tickers import DEFAULT_BACKUP_DIR, backup_sqlite

FIRST_YEAR, LAST_YEAR = 2016, 2025
OLD_LAYOUT_NOTE = "%belge kimliği indeksle eşleşmiyor%"  # M10.32'de yeni ayrıştırıcının eski biçime verdiği not


def _old_layout_filter():
    return (CongressFiling.chamber == "house", CongressFiling.document_format == "electronic_pdf",
            CongressFiling.parse_status == "needs_manual_review", CongressFiling.parse_notes.like(OLD_LAYOUT_NOTE),
            CongressFiling.parser_version == house_ptr_pdf.PARSER_VERSION)


def count_old_layout(db: Session) -> int:
    return db.scalar(select(func.count()).select_from(CongressFiling).where(*_old_layout_filter())) or 0


def reset_old_layout(db: Session) -> int:
    """Eski biçimli belgeleri yeniden işlenecek kuyruğa koyar (commit ETMEZ). Satırlara dokunmaz: yeniden ayrıştırma
    belgenin eski satırlarını zaten siler."""
    return db.execute(update(CongressFiling).where(*_old_layout_filter()).values(parser_version=None)).rowcount or 0


# M10.35: yeni biçim ayrıştırıcısı satır sonunda bölünen "Spouse/DC Over" / "Over" tutarını reddediyordu. Düzeltme
# PARSER_VERSION'ı DEĞİŞTİRMEZ (değiştirmek ~5 bin ayrıştırılmış PDF'i yeniden indirtir); yalnız bu notu taşıyan belgeler
# yeniden kuyruğa alınır.
SPLIT_OVER_NOTE = "%tanınmadı ('%Over')%"


def _split_over_filter():
    return (CongressFiling.chamber == "house", CongressFiling.document_format == "electronic_pdf",
            CongressFiling.parse_notes.like(SPLIT_OVER_NOTE), CongressFiling.parser_version == house_ptr_pdf.PARSER_VERSION)


def count_split_over(db: Session) -> int:
    return db.scalar(select(func.count()).select_from(CongressFiling).where(*_split_over_filter())) or 0


def reset_split_over(db: Session) -> int:
    """Bölünmüş "Over" tutarı nedeniyle satır kaybeden belgeleri yeniden kuyruğa alır (commit ETMEZ)."""
    return db.execute(update(CongressFiling).where(*_split_over_filter()).values(parser_version=None)).rowcount or 0


def years(start: int, end: int) -> list[int]:
    if not (2008 <= start <= end <= datetime.now(UTC).year):  # Clerk sayfası 2008'den itibaren ZIP listeliyor
        raise SystemExit(f"Geçersiz yıl aralığı: {start}–{end}")
    return list(range(end, start - 1, -1))  # en yeni yıl önce


def run_indexes(db: Session, http, year_list: list[int], log=print) -> None:
    for y in year_list:
        rep = ProviderReport(f"house_fd_index:{y}", "ok")
        house_fd_index.HouseFdIndexAdapter(True, http, year=y).collect(db, rep)
        db.commit()
        log(f"  {rep.message}")


def run_pdfs(db: Session, http, max_pdfs: int | None, log=print, text_fn=house_ptr_pdf.extract_text,
             runs_fn=None) -> dict[str, int]:
    """Bekleyen PTR'leri HARD_MAX_PER_RUN'lık partilerle işler. Yetki/kota hatasında veya bir partinin tamamı başarısız
    olursa durur (site kesintisi belgeleri 'failing' yapmasın diye adaptör kuralı korunur)."""
    totals = {"pdf": 0, "parsed": 0, "manual": 0, "failed": 0}
    while max_pdfs is None or totals["pdf"] < max_pdfs:
        batch = house_ptr_pdf.HARD_MAX_PER_RUN if max_pdfs is None else min(house_ptr_pdf.HARD_MAX_PER_RUN, max_pdfs - totals["pdf"])
        adapter = house_ptr_pdf.HousePtrPdfAdapter(True, http, max_per_run=batch, text_fn=text_fn, runs_fn=runs_fn)
        if not adapter.pending(db):
            break
        rep = ProviderReport("house_fd_pdf", "ok")
        try:
            adapter.collect(db, rep)
        except (RateLimited, ProviderAuthError, ProviderError) as exc:
            db.rollback()
            log(f"  Durduruldu: {exc}")
            totals["pdf"] += adapter.attempted
            totals["failed"] += adapter.failed
            break
        totals["pdf"] += adapter.attempted
        totals["parsed"] += rep.new_raw
        totals["manual"] += rep.skipped
        totals["failed"] += adapter.failed
        log(f"  {rep.message} | toplam PDF={totals['pdf']}")
    return totals


def summary(db: Session, year_list: list[int]) -> list[str]:
    out = []
    for y in sorted(year_list):
        rows = dict(db.execute(select(CongressFiling.parse_status, func.count()).where(
            CongressFiling.chamber == "house", CongressFiling.filing_year == y).group_by(CongressFiling.parse_status)).all())
        out.append(f"  {y}: PTR={sum(rows.values())} " + " ".join(f"{k}={v}" for k, v in sorted(rows.items())))
    return out


def main(argv=None) -> int:
    from ..config import settings
    from ..db import engine as default_engine
    from ..ingestion.runner import make_http_factory

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--from-year", type=int, default=FIRST_YEAR)
    ap.add_argument("--to-year", type=int, default=LAST_YEAR)
    ap.add_argument("--apply", action="store_true", help="indeksleri ve PDF'leri indir, yaz")
    ap.add_argument("--no-backup", action="store_true")
    ap.add_argument("--skip-index", action="store_true", help="yıllık indeksleri isteme; yalnız bekleyen PDF'ler")
    ap.add_argument("--max-pdfs", type=int, help="bu çalıştırmada en çok N PDF (varsayılan: bekleyenlerin tümü)")
    ap.add_argument("--reparse-old", action="store_true", help="eski biçimli (reddedilmiş) PDF'leri yeniden işle")
    ap.add_argument("--reparse-split-over", action="store_true",
                    help="bölünmüş 'Spouse/DC Over' tutarı yüzünden satır kaybeden PDF'leri yeniden işle (M10.35)")
    ap.add_argument("--db", help="başka bir SQLite dosyası")
    args = ap.parse_args(argv)
    year_list = years(args.from_year, args.to_year)
    path = args.db or default_engine.url.database
    if default_engine.url.get_backend_name() != "sqlite" and not args.db:
        raise SystemExit("Yalnız SQLite desteklenir.")

    if not args.apply:
        engine = create_engine(f"sqlite:///file:{Path(path).as_posix()}?mode=ro&uri=true")
        with Session(engine) as db:
            have = set(db.scalars(select(CongressIndexFile.index_file).where(CongressIndexFile.chamber == "house")))
            counter = house_ptr_pdf.HousePtrPdfAdapter(True, None)
            counter.limit = 10**6  # yalnız saymak için; indirme sınırı değil
            pending = len(counter.pending(db)) if inspect(engine).has_table(CongressFiling.__tablename__) else 0
            print(f"Yıllar: {year_list[-1]}–{year_list[0]}; alınmış indeks: {sorted(f for f in have if f[:4].isdigit())}")
            print(f"Şu an bekleyen PTR PDF (tüm yıllar): {pending}")
            if inspect(engine).has_table(CongressFiling.__tablename__):
                print(f"Eski biçim nedeniyle reddedilmiş elektronik PTR (--reparse-old ile yeniden işlenir): {count_old_layout(db)}")
                print(f"Bölünmüş 'Over' tutarlı PTR (--reparse-split-over ile yeniden işlenir): {count_split_over(db)}")
            print("\n".join(summary(db, year_list)))
        print("\nKuru çalıştırma: hiçbir şey yazılmadı, ağ isteği yapılmadı (--apply ile yazılır).")
        return 0

    if not args.no_backup:
        print("Yedek:", backup_sqlite(path, DEFAULT_BACKUP_DIR, "pre-house-history"))
    http = make_http_factory(settings.http_timeout_seconds)(min_interval=2.0, max_retries=2)
    engine = create_engine(f"sqlite:///{Path(path).as_posix()}")
    with Session(engine) as db:
        if not args.skip_index:
            print("Yıllık indeksler:")
            try:
                run_indexes(db, http, year_list)
            except ProviderError as exc:
                db.rollback()
                print(f"İndeks alınamadı, durduruldu: {exc}")
                return 1
        if args.reparse_old:
            n = reset_old_layout(db)
            db.commit()
            print(f"Eski biçimli PTR yeniden işleme kuyruğuna alındı: {n}")
        if args.reparse_split_over:
            n = reset_split_over(db)
            db.commit()
            print(f"Bölünmüş 'Over' tutarlı PTR yeniden işleme kuyruğuna alındı: {n}")
        print("PTR PDF'leri (en yeni önce):")
        t = run_pdfs(db, http, args.max_pdfs)
        print(f"PDF={t['pdf']} ayrıştırılan={t['parsed']} elle_kontrol={t['manual']} başarısız={t['failed']}")
        print("\n".join(summary(db, year_list)))
    print("Sonra fiyatlar: python -m app.tools.fetch_congress_prices --apply --full")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
