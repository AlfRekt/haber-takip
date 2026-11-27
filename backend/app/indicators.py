"""Gösterge gözlemleri ve REVİZYON takibi (M2.7).

İlkeler
-------
- Aynı (sağlayıcı, seri, dönem) tekrar alındığında değer/birim karşılaştırılır:
    * aynı değer + aynı birim  -> revizyon YOK (yalnızca `last_checked_at` güncellenir),
    * farklı değer, aynı birim -> yeni revizyon (eski değer `IndicatorRevision`'da kalır),
    * farklı birim (değer aynı ya da değil) -> revizyon + `data_quality="unit_changed"`; fark HESAPLANMAZ
      (birim değişimi değer değişimi gibi gizlenmez),
    * kaynak değer vermiyor/geçersiz -> hiçbir şey ezilmez; yalnızca `last_check_issue` işaretlenir,
    * kaynak birim vermiyor -> hiçbir şey ezilmez, birim uydurulmaz; `last_check_issue="unit_missing"`.
- Sayısal karşılaştırma `Decimal` iledir (kaynak metni); "424134" ile "424134.0" aynı değerdir, sahte revizyon üretilmez.
- Hiçbir kayıt silinmez. Boş/hatalı API yanıtında bu modül hiç çağrılmaz (çağıran yalnızca gelen satırları verir).
- Tespit zamanı (`detected_at`) kaynağın revizyon YAYIN tarihi değildir; EIA bunu vermez.
"""
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal, InvalidOperation

from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import IndicatorObservation, IndicatorRevision, IngestionRun, RawRecord, SourceArticle


@dataclass
class ObservationInput:
    provider: str
    series_id: str
    period: datetime
    value_text: str | None
    units: str | None
    description: str | None = None
    source_ref: str | None = None


@dataclass
class ObservationResult:
    kind: str  # new | unchanged | revised | invalid | unit_missing
    change_kind: str | None = None  # revised ise: value | unit | value_and_unit


def to_decimal(v) -> Decimal | None:
    try:
        d = Decimal(str(v).strip())
        return d if d.is_finite() else None
    except (InvalidOperation, ValueError, TypeError):
        return None


def _clean(v) -> str | None:
    s = ("" if v is None else str(v)).strip()
    return s or None


def external_id(series_id: str, period: datetime) -> str:
    return f"{series_id}:{period:%Y-%m-%d}"  # EIA adaptörünün ham kayıt/kaynak kimliğiyle aynı biçim


def _link_event(db: Session, obs: IndicatorObservation) -> None:
    if obs.event_id is not None:
        return
    ev_id = db.scalar(
        select(SourceArticle.event_id).where(
            SourceArticle.provider == obs.provider,
            SourceArticle.external_id == external_id(obs.series_id, obs.period),
        )
    )
    if ev_id is not None:
        obs.event_id = ev_id


def _new_observation(db: Session, inp: ObservationInput, value: str, units: str | None, first_seen: datetime,
                     last_checked: datetime) -> IndicatorObservation:
    obs = IndicatorObservation(
        provider=inp.provider, series_id=inp.series_id, period=inp.period, value_text=value, units=units,
        description=inp.description, source_ref=inp.source_ref, first_seen_at=first_seen,
        last_checked_at=last_checked, last_changed_at=None, data_quality="ok",
        last_check_issue=None if units else "unit_missing",
    )
    obs.revisions.append(IndicatorRevision(
        seq=0, value_text=value, units=units, detected_at=first_seen, previous_value_text=None,
        previous_units=None, change_kind="initial", difference_text=None, data_quality="ok",
    ))
    db.add(obs)
    db.flush()
    _link_event(db, obs)
    return obs


def record_observation(db: Session, inp: ObservationInput, now: datetime,
                       first_seen_at: datetime | None = None) -> ObservationResult:
    value = _clean(inp.value_text)
    units = _clean(inp.units)
    dv = to_decimal(value) if value else None

    obs = db.scalar(select(IndicatorObservation).where(
        IndicatorObservation.provider == inp.provider,
        IndicatorObservation.series_id == inp.series_id,
        IndicatorObservation.period == inp.period,
    ))

    if dv is None:  # kaynak değer sağlamıyor veya sayısal değil: UYDURMA, ezme
        if obs is not None:
            obs.last_check_issue = "invalid_value"
        return ObservationResult("invalid")

    if obs is None:
        _new_observation(db, inp, value, units, first_seen_at or now, now)
        return ObservationResult("new")

    if units is None:  # birim yok: mevcut kaydı bozma, birim uydurma
        obs.last_check_issue = "unit_missing"
        return ObservationResult("unit_missing")

    obs.last_check_issue = None
    obs.last_checked_at = now
    if inp.source_ref and not obs.source_ref:
        obs.source_ref = inp.source_ref
    old_dv = to_decimal(obs.value_text)
    value_changed = old_dv is None or dv != old_dv
    unit_changed = obs.units != units
    if not value_changed and not unit_changed:
        return ObservationResult("unchanged")

    kind = "value_and_unit" if (value_changed and unit_changed) else ("unit" if unit_changed else "value")
    diff = None
    if kind == "value" and old_dv is not None:
        diff = f"{dv - old_dv:+}"  # birim aynı: türetilmiş fark
    next_seq = (max((r.seq for r in obs.revisions), default=-1)) + 1
    obs.revisions.append(IndicatorRevision(
        seq=next_seq, value_text=value, units=units, detected_at=now,
        previous_value_text=obs.value_text, previous_units=obs.units, change_kind=kind, difference_text=diff,
        data_quality="unit_changed" if unit_changed else "ok",
    ))
    if value_changed:
        obs.value_text = value
    obs.units = units
    obs.last_changed_at = now
    if unit_changed:
        obs.data_quality = "unit_changed"
    return ObservationResult("revised", kind)


def record_observations(db: Session, inputs: list[ObservationInput], now: datetime) -> dict[str, int]:
    """Bir toplamadan gelen gözlemleri işler. Ham kaydı olan (daha önce alınmış) dönemlerin ilk alınma zamanı
    korunur. Dönüş: sonuç türü -> adet (+ revize türleri)."""
    stats: dict[str, int] = {}
    for inp in inputs:
        first_seen = db.scalar(select(RawRecord.fetched_at).where(
            RawRecord.provider == inp.provider, RawRecord.provider_id == external_id(inp.series_id, inp.period)))
        res = record_observation(db, inp, now, first_seen_at=first_seen)
        stats[res.kind] = stats.get(res.kind, 0) + 1
        if res.change_kind:
            stats[f"revised_{res.change_kind}"] = stats.get(f"revised_{res.change_kind}", 0) + 1
        # olay bağlantısı grouping'den sonra kurulabilir
        obs = db.scalar(select(IndicatorObservation).where(
            IndicatorObservation.provider == inp.provider, IndicatorObservation.series_id == inp.series_id,
            IndicatorObservation.period == inp.period))
        if obs is not None:
            _link_event(db, obs)
    db.commit()
    return stats


def summarize(stats: dict[str, int]) -> str:
    """Çalışma mesajı için kısa özet; yalnızca dikkat çeken durumlar varsa metin döner."""
    revised = stats.get("revised", 0)
    issues = stats.get("invalid", 0) + stats.get("unit_missing", 0)
    if not (revised or issues):
        return ""
    parts = [f"revize {revised} (değer {stats.get('revised_value', 0)}, birim {stats.get('revised_unit', 0)}, "
             f"değer+birim {stats.get('revised_value_and_unit', 0)})"]
    if issues:
        parts.append(f"veri kalitesi uyarısı {issues} (geçersiz değer {stats.get('invalid', 0)}, eksik birim {stats.get('unit_missing', 0)})")
    return "Gözlem: " + ", ".join(parts)


def backfill_from_raw(db: Session, provider: str = "eia") -> int:
    """M2.7 öncesi alınmış ham kayıtlardan gözlem + ilk revizyon (seq=0) oluşturur. Ağsız ve idempotent.
    İlk alınma zamanı = ham kaydın alınma zamanı; son kontrol = son başarılı sağlayıcı çalışması (yoksa ham alınma)."""
    from .ingestion.eia import ALL_SERIES, reference_for  # döngüsel içe aktarmayı önler

    refs = {s.series_id: reference_for(s) for s in ALL_SERIES}
    last_ok = db.scalar(select(IngestionRun.finished_at).where(
        IngestionRun.provider == provider, IngestionRun.status.in_(["ok", "partial"]))
        .order_by(IngestionRun.finished_at.desc()).limit(1))
    created = 0
    for raw in db.scalars(select(RawRecord).where(RawRecord.provider == provider)):
        p = raw.payload or {}
        try:
            period = datetime.strptime(str(p.get("period")), "%Y-%m-%d")
        except ValueError:
            continue
        value, units = _clean(p.get("value")), _clean(p.get("units"))
        if not p.get("series_id") or to_decimal(value) is None:
            continue
        exists = db.scalar(select(IndicatorObservation.id).where(
            IndicatorObservation.provider == provider, IndicatorObservation.series_id == p["series_id"],
            IndicatorObservation.period == period))
        if exists is not None:
            continue
        inp = ObservationInput(provider, p["series_id"], period, value, units, p.get("description"), refs.get(p["series_id"]))
        _new_observation(db, inp, value, units, raw.fetched_at, max(raw.fetched_at, last_ok or raw.fetched_at))
        created += 1
    db.commit()
    return created
