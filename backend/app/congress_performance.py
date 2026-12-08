"""M10.31: Kongre üyelerinin bildirilen hisse işlemlerinden SONRAKİ fiyat hareketi (kurul kararı 2026-12-07: "Post-trade price
move", "Use current data").

BU BİR KÂR HESABI DEĞİLDİR. Bildirimler yalnız tutar ARALIĞI verir (fiyat, adet, pozisyon ve tam portföy yok); tutar
hesaba HİÇ katılmaz ve uydurulmaz. Ölçülen: bildirilen işlemin yönü, sonraki fiyat hareketiyle uyuştu mu?

Kurallar (değiştirmeden önce docs/PROJECT_STATUS.md "M10.31"):
  * Kapsam: borsa sembolü belgede yazan HİSSE işlemleri (`asset_type_code == "ST"`), türü alış / satış / kısmi satış.
    Opsiyon, tahvil, fon vb. ve "exchange" hariç.
  * Başlangıç: işlem tarihinde (veya öncesindeki son işlem gününde) kapanış — işlem gün içinde bilinmeyen bir fiyattan yapıldı.
  * Bitiş: işlem tarihi + HORIZON_DAYS (takvim günü) tarihinde veya öncesindeki son kapanış; yalnız o tarih geçmişse.
  * Göreli hareket = hisse getirisi − aynı dönemde SPY getirisi. Puan: alışta göreli hareket, satışta tersi (satıştan sonra
    geride kalan hisse "doğru zamanda satış" sayılır).
  * Üye sıralaması: puanlanabilen en az MIN_TRADES işlem; ortalama puana göre (her işlem EŞİT ağırlık).
  * Fiyat yoksa işlem puanlanmaz; fiyat uydurulmaz.
"""
from bisect import bisect_right
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, timedelta

HORIZON_DAYS = 90
MIN_TRADES = 10
BENCHMARK = "SPY"
SCORED_TYPES = {"purchase": 1, "sale": -1, "partial_sale": -1}
STOCK_CODE = "ST"

Closes = dict[str, list[tuple[date, float]]]


def close_on_or_before(rows: list[tuple[date, float]], d: date) -> tuple[date, float] | None:
    i = bisect_right(rows, d, key=lambda r: r[0])  # artan tarih; 10 yıllık seride doğrusal arama çok yavaştı
    return rows[i - 1] if i else None


@dataclass(frozen=True)
class TradeMove:
    base_date: date
    end_date: date
    return_pct: float
    benchmark_return_pct: float
    relative_pct: float  # hisse − SPY
    score_pct: float  # alışta relative, satışta −relative


def trade_move(ticker: str | None, asset_type: str | None, tx_type: str, tx_date: date | None, closes: Closes, today: date,
               horizon_days: int = HORIZON_DAYS) -> TradeMove | None:
    sign = SCORED_TYPES.get(tx_type)
    if not (ticker and asset_type == STOCK_CODE and sign and tx_date):
        return None
    end_day = tx_date + timedelta(days=horizon_days)
    if today <= end_day:
        return None  # ufuk dolmadı
    rows, spy = closes.get(ticker.upper(), []), closes.get(BENCHMARK, [])
    b, e = close_on_or_before(rows, tx_date), close_on_or_before(rows, end_day)
    sb, se = close_on_or_before(spy, tx_date), close_on_or_before(spy, end_day)
    if not (b and e and sb and se) or e[0] <= b[0] or (tx_date - b[0]).days > 5 or sb[0] != b[0] or se[0] != e[0]:
        return None  # fiyat yok/eksik (ör. işlem tarihinden çok önceki tek kapanış): uydurulmaz
    ret, bret = (e[1] / b[1] - 1) * 100, (se[1] / sb[1] - 1) * 100
    rel = ret - bret
    return TradeMove(b[0], e[0], round(ret, 2), round(bret, 2), round(rel, 2), round(sign * rel, 2))


# M10.33: trade_move yalnız iki tarihin "o gün veya öncesindeki son kapanış"ına bakar. Bulunan kapanış o tarihten
# PRICE_WINDOW_DAYS günden eskiyse sonuç zaten reddedilir: başlangıçta (tx_date - b) > 5 kuralıyla; bitişte e, SPY'nin bitiş
# kapanışıyla (se) aynı gün olmak zorunda ve SPY her işlem günü kapanış verir (tatil boşluğu en çok birkaç gün). Bu yüzden
# fiyat tablosunun tamamı yerine yalnız bu pencereler yüklenir; SPY tamamen yüklenir. Sonuç tam yüklemeyle aynıdır.
PRICE_WINDOW_DAYS = 10


def price_windows(trades: Iterable[tuple[str | None, str | None, str, date | None]], today: date,
                  horizon_days: int = HORIZON_DAYS) -> set[tuple[str, date, date]]:
    """(ticker, asset_type, tx_type, tx_date) -> trade_move'un bakacağı (TICKER, ilk gün, son gün) pencereleri."""
    out: set[tuple[str, date, date]] = set()
    for ticker, asset_type, tx_type, tx_date in trades:
        if not (ticker and asset_type == STOCK_CODE and tx_type in SCORED_TYPES and tx_date):
            continue
        end_day = tx_date + timedelta(days=horizon_days)
        if today <= end_day:
            continue
        for d in (tx_date, end_day):
            out.add((ticker.upper(), d - timedelta(days=PRICE_WINDOW_DAYS), d))
    return out


@dataclass
class MemberScore:
    key: tuple
    scored: int
    avg_score_pct: float
    hit_rate: float  # puanı > 0 olan işlem oranı


def rank_members(scores: Iterable[tuple[tuple, float]], min_trades: int = MIN_TRADES, limit: int = 10) -> list[MemberScore]:
    """`scores`: (üye anahtarı, işlem puanı). Ortalama puana göre azalan; eşitlikte daha çok işlem önce."""
    by: dict[tuple, list[float]] = {}
    for k, s in scores:
        by.setdefault(k, []).append(s)
    out = [MemberScore(k, len(v), round(sum(v) / len(v), 2), round(sum(s > 0 for s in v) / len(v), 3))
           for k, v in by.items() if len(v) >= min_trades]
    out.sort(key=lambda m: (-m.avg_score_pct, -m.scored, m.key))
    return out[:limit]
