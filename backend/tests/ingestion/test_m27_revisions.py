"""M2.7: EIA gösterge revizyonlarının (değer/birim) takibi. Ağ yok; tüm yanıtlar elle yazılmış taklit yanıtlardır."""
import logging
from datetime import datetime, timedelta

import httpx
import pytest
from sqlalchemy import create_engine, delete, func, inspect, select, text

from app.db import Base
from app.indicators import ObservationInput, backfill_from_raw, record_observation, to_decimal
from app.ingestion.eia import EiaAdapter
from app.ingestion.runner import run_all
from app.models import (Event, IndicatorObservation, IndicatorRevision, IngestionRun, RawRecord, SourceArticle)

from .helpers import NOW, client, eia_body, json_resp

from app.ingestion.eia import ALL_SERIES as _ALL_EIA_SERIES

CRUDE_ONLY = [s for s in _ALL_EIA_SERIES if s.series_id == "WCESTUS1"]  # M10.14: these fixtures answer crude rows only

T0, T1, T2, T3 = NOW, NOW + timedelta(hours=6), NOW + timedelta(days=1), NOW + timedelta(days=2)
P_NEW, P_MID, P_OLD = datetime(2026, 10, 2), datetime(2026, 9, 25), datetime(2026, 9, 18)


def rows(new="424134", mid="427320", old="426398", units="MBBL"):
    def r(period, v):
        d = {"period": period, "value": v}
        if units is not None:
            d["units"] = units
        return d
    return [r("2026-10-02", new), r("2026-09-25", mid), r("2026-09-18", old)]


def run(db, body, t, days=30):
    """body: eia yanıt gövdesi (dict) | HTTP durum kodu (int) | bir istisna sınıfı. Dönüş: ProviderReport."""
    def handler(req):
        if isinstance(body, int):
            return httpx.Response(body)
        return json_resp(body)

    http, _ = client(handler, secrets=("K",), max_retries=0)
    adapter = EiaAdapter("K", http, series=CRUDE_ONLY, now=lambda: t, rows=3)
    (rep,) = run_all(db, [adapter], days=days, force=True, now_fn=lambda: t)
    return rep


def obs(db, period=P_NEW):
    return db.scalar(select(IndicatorObservation).where(IndicatorObservation.period == period))


def n(db, model):
    return db.scalar(select(func.count()).select_from(model))


@pytest.fixture()
def live_db(session_factory):
    with session_factory() as s:
        yield s


# ---------- 1) yeni seri/dönem ilk kez ----------
def test_first_time_creates_observation_initial_revision_and_links_event(live_db):
    rep = run(live_db, eia_body(rows=rows()), T0)
    assert rep.status == "ok" and rep.observation_stats == {"new": 3}
    assert n(live_db, IndicatorObservation) == 3 and n(live_db, IndicatorRevision) == 3
    o = obs(live_db)
    assert (o.series_id, o.value_text, o.units, o.provider) == ("WCESTUS1", "424134", "MBBL", "eia")
    assert o.first_seen_at == T0 and o.last_checked_at == T0 and o.last_changed_at is None
    assert o.data_quality == "ok" and o.last_check_issue is None
    (r0,) = o.revisions
    assert (r0.seq, r0.change_kind, r0.value_text, r0.units, r0.difference_text) == (0, "initial", "424134", "MBBL", None)
    ev = live_db.get(Event, o.event_id)
    assert ev.kind == "indicator" and "2026-10-02" in ev.title  # gösterge olay-kaydına bağlandı
    assert "Gözlem" not in rep.message  # revizyon yok: mesaj sessiz


def test_observations_cover_periods_outside_the_event_window_without_creating_events(live_db):
    rep = run(live_db, eia_body(rows=rows()), T0, days=12)  # pencere 30 Eylül'den: yalnızca 2026-10-02 içinde
    assert rep.new_events == 1 and n(live_db, IndicatorObservation) == 3
    assert obs(live_db, P_OLD).event_id is None and obs(live_db, P_NEW).event_id is not None


# ---------- 2) aynı değer yeniden ----------
def test_same_value_again_creates_no_revision_but_updates_last_checked(live_db):
    run(live_db, eia_body(rows=rows()), T0)
    rep = run(live_db, eia_body(rows=rows()), T1)
    assert rep.observation_stats == {"unchanged": 3} and rep.new_raw == 0 and rep.new_events == 0
    assert n(live_db, IndicatorRevision) == 3
    o = obs(live_db)
    assert o.first_seen_at == T0 and o.last_checked_at == T1 and o.last_changed_at is None


def test_numerically_equal_text_forms_are_not_a_revision_and_source_text_is_kept(live_db):
    run(live_db, eia_body(rows=rows(new="424134", mid="0.1")), T0)
    rep = run(live_db, eia_body(rows=rows(new="424134.0", mid="0.10")), T1)
    assert rep.observation_stats == {"unchanged": 3}
    assert obs(live_db).value_text == "424134" and n(live_db, IndicatorRevision) == 3  # sahte değişiklik yok
    assert to_decimal("0.1") + to_decimal("0.2") == to_decimal("0.3")  # float olsaydı 0.30000000000000004


# ---------- 3) aynı dönem farklı değer ----------
def test_changed_value_is_a_new_revision_and_keeps_old_value_and_first_seen(live_db):
    run(live_db, eia_body(rows=rows()), T0)
    raw_before, src_before = n(live_db, RawRecord), n(live_db, SourceArticle)
    claim_before = live_db.scalar(select(SourceArticle.claim).where(SourceArticle.external_id == "WCESTUS1:2026-10-02"))
    rep = run(live_db, eia_body(rows=rows(new="424200")), T1)
    assert rep.observation_stats == {"unchanged": 2, "revised": 1, "revised_value": 1}
    assert "revize 1" in rep.message and "değer 1" in rep.message
    o = obs(live_db)
    assert [(r.seq, r.value_text, r.change_kind) for r in o.revisions] == [(0, "424134", "initial"), (1, "424200", "value")]
    r1 = o.revisions[1]
    assert (r1.previous_value_text, r1.previous_units, r1.difference_text, r1.detected_at) == ("424134", "MBBL", "+66", T1)
    assert o.value_text == "424200" and o.first_seen_at == T0 and o.last_changed_at == T1 and o.data_quality == "ok"
    # eski kaynak/ham/olay kayıtları ezilmedi
    assert (n(live_db, RawRecord), n(live_db, SourceArticle)) == (raw_before, src_before)
    assert live_db.scalar(select(SourceArticle.claim).where(SourceArticle.external_id == "WCESTUS1:2026-10-02")) == claim_before
    assert "424134 MBBL" in claim_before
    assert live_db.scalar(select(RawRecord.payload).where(RawRecord.provider_id == "WCESTUS1:2026-10-02"))["value"] == "424134"


def test_decrease_has_negative_difference(live_db):
    run(live_db, eia_body(rows=rows()), T0)
    run(live_db, eia_body(rows=rows(new="424000")), T1)
    assert obs(live_db).revisions[1].difference_text == "-134"


# ---------- 4) değer aynı, birim değişti ----------
def test_unit_change_with_same_value_is_a_data_quality_state_not_a_value_change(live_db):
    run(live_db, eia_body(rows=rows()), T0)
    rep = run(live_db, eia_body(rows=rows(units="BBL")), T1)  # üç dönemin de birimi değişti
    assert rep.observation_stats["revised_unit"] == 3 and "birim 3" in rep.message
    o = obs(live_db)
    r1 = o.revisions[1]
    assert (r1.change_kind, r1.difference_text, r1.data_quality) == ("unit", None, "unit_changed")  # fark HESAPLANMADI
    assert (r1.previous_units, r1.units, r1.previous_value_text, r1.value_text) == ("MBBL", "BBL", "424134", "424134")
    assert o.data_quality == "unit_changed" and o.units == "BBL" and o.revisions[0].units == "MBBL"


def test_value_and_unit_both_changed_is_its_own_kind_without_difference(live_db):
    run(live_db, eia_body(rows=rows()), T0)
    run(live_db, eia_body(rows=rows(new="424200", units="BBL")), T1)
    r1 = obs(live_db).revisions[1]
    assert (r1.change_kind, r1.difference_text, r1.data_quality) == ("value_and_unit", None, "unit_changed")


def test_unit_quality_flag_persists_after_later_value_revision(live_db):
    run(live_db, eia_body(rows=rows()), T0)
    run(live_db, eia_body(rows=rows(units="BBL")), T1)
    run(live_db, eia_body(rows=rows(new="1", units="BBL")), T2)
    assert obs(live_db).data_quality == "unit_changed"


# ---------- 5) aynı yanıt tekrar işleniyor ----------
def test_reprocessing_the_same_revised_response_does_not_duplicate_revisions(live_db):
    run(live_db, eia_body(rows=rows()), T0)
    body = eia_body(rows=rows(new="424200"))
    run(live_db, body, T1)
    for t in (T2, T3):
        rep = run(live_db, body, t)
        assert rep.observation_stats == {"unchanged": 3}
    assert [r.seq for r in obs(live_db).revisions] == [0, 1]
    assert n(live_db, IndicatorRevision) == 4  # 3 ilk + 1 revizyon


def test_record_observation_is_idempotent_for_identical_input(live_db):
    inp = ObservationInput("eia", "WCESTUS1", P_NEW, "5", "MBBL")
    assert record_observation(live_db, inp, T0).kind == "new"
    assert record_observation(live_db, inp, T1).kind == "unchanged"
    assert record_observation(live_db, inp, T2).kind == "unchanged"
    live_db.commit()
    assert n(live_db, IndicatorRevision) == 1


# ---------- 6) API hatası / boş yanıt ----------
@pytest.mark.parametrize("bad", [500, 403, 429, {"error": "boom", "code": 500}])
def test_api_error_never_deletes_or_changes_existing_data(live_db, bad):
    run(live_db, eia_body(rows=rows()), T0)
    snap = [(o.value_text, o.units, o.last_checked_at, len(o.revisions)) for o in live_db.scalars(select(IndicatorObservation).order_by(IndicatorObservation.id))]
    rep = run(live_db, bad, T1)
    assert rep.status in ("error", "rate_limited", "partial") or rep.status.endswith("error")
    again = [(o.value_text, o.units, o.last_checked_at, len(o.revisions)) for o in live_db.scalars(select(IndicatorObservation).order_by(IndicatorObservation.id))]
    assert again == snap  # son kontrol zamanı bile güncellenmedi: başarısız istek "kontrol" sayılmaz
    assert n(live_db, Event) == 3 and n(live_db, RawRecord) == 3


def test_empty_response_leaves_everything_untouched(live_db):
    run(live_db, eia_body(rows=rows()), T0)
    rep = run(live_db, eia_body(rows=[]), T1)
    assert rep.status == "ok" and rep.fetched == 0 and rep.observation_stats is None
    assert n(live_db, IndicatorObservation) == 3 and n(live_db, IndicatorRevision) == 3
    assert obs(live_db).value_text == "424134" and obs(live_db).last_checked_at == T0


def test_response_missing_value_does_not_overwrite_and_flags_issue(live_db):
    run(live_db, eia_body(rows=rows()), T0)
    bad = rows()
    bad[0] = {"period": "2026-10-02", "value": None, "units": "MBBL"}
    bad[1] = {"period": "2026-09-25", "value": "n/a", "units": "MBBL"}
    rep = run(live_db, eia_body(rows=bad), T1)
    assert rep.observation_stats["invalid"] == 2 and "geçersiz değer 2" in rep.message
    o = obs(live_db)
    assert o.value_text == "424134" and o.last_check_issue == "invalid_value" and len(o.revisions) == 1
    run(live_db, eia_body(rows=rows()), T2)  # sorun geçici: sonraki iyi kontrol temizler
    assert obs(live_db).last_check_issue is None


def test_response_missing_unit_does_not_invent_unit_or_revision(live_db):
    run(live_db, eia_body(rows=rows()), T0)
    rep = run(live_db, eia_body(rows=rows(new="999", units=None)), T1)
    assert rep.observation_stats["unit_missing"] == 3
    o = obs(live_db)
    assert (o.value_text, o.units, len(o.revisions), o.last_check_issue) == ("424134", "MBBL", 1, "unit_missing")


def test_first_ever_observation_without_unit_is_stored_without_inventing_one(live_db):
    run(live_db, eia_body(rows=rows(units=None)), T0)
    o = obs(live_db)
    assert o.units is None and o.last_check_issue == "unit_missing" and o.revisions[0].units is None


# ---------- 7) önceki değer ve ilk alınma zamanı korunuyor ----------
def test_full_history_is_kept_across_multiple_revisions(live_db):
    run(live_db, eia_body(rows=rows(new="100")), T0)
    run(live_db, eia_body(rows=rows(new="110")), T1)
    run(live_db, eia_body(rows=rows(new="105")), T2)
    o = obs(live_db)
    assert [(r.seq, r.value_text, r.previous_value_text, r.difference_text) for r in o.revisions] == [
        (0, "100", None, None), (1, "110", "100", "+10"), (2, "105", "110", "-5")]
    assert [r.detected_at for r in o.revisions] == [T0, T1, T2]
    assert o.first_seen_at == T0 and o.last_changed_at == T2 and o.value_text == "105"


# ---------- 8) anahtar sızıntısı ----------
def test_api_key_in_echoed_request_never_reaches_new_tables_or_messages(live_db, caplog):
    body = eia_body(rows=rows())
    body["request"] = {"command": "/v2/x", "params": {"api_key": "K-ECHO-SECRET"}}
    http, _ = client(lambda req: json_resp(body), secrets=("K-ECHO-SECRET",), max_retries=0)
    with caplog.at_level(logging.DEBUG):
        run_all(live_db, [EiaAdapter("K-ECHO-SECRET", http, series=CRUDE_ONLY, rows=3, now=lambda: T0)], days=30, force=True, now_fn=lambda: T0)
    blob = " ".join(str(v) for o in live_db.scalars(select(IndicatorObservation)) for v in
                    (o.value_text, o.units, o.description, o.source_ref, o.data_quality, o.last_check_issue))
    blob += " ".join(str(v) for r in live_db.scalars(select(IndicatorRevision)) for v in (r.value_text, r.units, r.difference_text))
    blob += " ".join(m or "" for (m,) in live_db.execute(select(IngestionRun.message)))
    assert "K-ECHO-SECRET" not in blob and "K-ECHO-SECRET" not in caplog.text
    assert all("api_key" not in (o.source_ref or "") for o in live_db.scalars(select(IndicatorObservation)))


def test_error_text_with_key_does_not_leak_through_observation_path(live_db, caplog):
    def handler(req):
        raise httpx.InvalidURL(f"bad {req.url}")

    http, _ = client(handler, secrets=("K-LEAK",), max_retries=0)
    with caplog.at_level(logging.DEBUG):
        (rep,) = run_all(live_db, [EiaAdapter("K-LEAK", http, series=CRUDE_ONLY, rows=3, now=lambda: T0)], days=30, force=True, now_fn=lambda: T0)
    assert "K-LEAK" not in rep.message and "K-LEAK" not in caplog.text


# ---------- geriye dönük doldurma + migration ----------
def test_backfill_creates_observations_from_existing_raw_records_keeping_first_seen(live_db):
    run(live_db, eia_body(rows=rows()), T0)
    live_db.execute(delete(IndicatorRevision))  # M2.7 öncesi durumu taklit et
    live_db.execute(delete(IndicatorObservation))
    live_db.commit()
    assert n(live_db, IndicatorObservation) == 0
    assert backfill_from_raw(live_db) == 3
    o = obs(live_db)
    assert o.first_seen_at == T0 and o.value_text == "424134" and o.units == "MBBL" and o.event_id is not None
    assert o.source_ref.startswith("https://api.eia.gov/v2/petroleum/stoc/wstk/data/") and "api_key" not in o.source_ref
    assert backfill_from_raw(live_db) == 0  # idempotent
    assert n(live_db, IndicatorRevision) == 3


def test_new_tables_are_added_to_an_existing_database_without_touching_existing_rows():
    eng = create_engine("sqlite://")
    old = [t for name, t in Base.metadata.tables.items() if not name.startswith("indicator_")]
    Base.metadata.create_all(eng, tables=old)
    with eng.begin() as c:
        c.execute(text("INSERT INTO raw_records (provider, provider_id, fetched_at, payload, normalized) "
                       "VALUES ('eia','WCESTUS1:2026-10-02','2026-10-12 18:47:30','{}',1)"))
    assert "indicator_observations" not in inspect(eng).get_table_names()
    Base.metadata.create_all(eng)  # uygulama açılışında olan işlem
    tables = inspect(eng).get_table_names()
    assert "indicator_observations" in tables and "indicator_revisions" in tables
    with eng.connect() as c:
        assert c.execute(text("SELECT count(*) FROM raw_records")).scalar() == 1


# ---------- API ----------
def test_api_detail_exposes_history_derived_change_and_summary_marks_revision(live_db, api):
    run(live_db, eia_body(rows=rows()), T0)
    ev_id = obs(live_db).event_id
    d0 = api.get(f"/api/events/{ev_id}").json()
    o0 = d0["observation"]
    assert o0["revision_count"] == 0 and o0["current_value"] == "424134" and o0["first_value"] == "424134"
    assert o0["derived_weekly_change"] == {"value": "-3186", "units": "MBBL", "vs_period": "2026-09-25T00:00:00",
                                           "formula": "2026-10-02 güncel değeri − 2026-09-25 güncel değeri = 424134 − 427320"}
    assert o0["source_ref"].startswith("https://api.eia.gov/v2/") and "api_key" not in o0["source_ref"]
    assert d0["published_at"] is None and "Revize" not in d0["summary"]

    run(live_db, eia_body(rows=rows(new="424200")), T1)
    d1 = api.get(f"/api/events/{ev_id}").json()
    o1 = d1["observation"]
    assert o1["revision_count"] == 1 and o1["current_value"] == "424200" and o1["first_value"] == "424134"
    assert o1["last_changed_at"] == "2026-10-12T18:00:00" and o1["first_seen_at"] == "2026-10-12T12:00:00"
    assert [r["difference"] for r in o1["revisions"]] == [None, "+66"]
    assert o1["derived_weekly_change"]["value"] == "-3120"  # GÜNCEL değerlerle: 424200 − 427320
    assert d1["revision_count"] == 1 and "Revize edildi" in d1["summary"] and "424200" in d1["summary"]
    assert d1["published_at"] is None  # tespit zamanı yayın tarihi olarak sunulmaz
    assert api.get("/api/events?demo=false").json() == []  # gösterge olay listesine girmedi
    listed = api.get("/api/events?demo=false&kind=indicator").json()
    assert sorted(e["revision_count"] for e in listed) == [0, 0, 1]


def test_api_unit_change_suppresses_derived_change_and_flags_quality(live_db, api):
    run(live_db, eia_body(rows=rows()), T0)
    ev_id = obs(live_db).event_id
    mixed = rows()
    mixed[0]["units"] = "BBL"  # yalnızca en yeni dönemin birimi değişti
    run(live_db, eia_body(rows=mixed), T1)
    d = api.get(f"/api/events/{ev_id}").json()["observation"]
    assert d["data_quality"] == "unit_changed" and d["units"] == "BBL" and d["first_units"] == "MBBL"
    assert d["derived_weekly_change"] is None  # birimler uyuşmuyor
    assert d["revisions"][1]["change_kind"] == "unit" and d["revisions"][1]["difference"] is None


def test_api_derived_change_is_also_suppressed_when_all_units_changed_together(live_db, api):
    run(live_db, eia_body(rows=rows()), T0)
    ev_id = obs(live_db).event_id
    run(live_db, eia_body(rows=rows(units="BBL")), T1)  # hepsi BBL: aynı birim ama geçmişte birim değişti
    d = api.get(f"/api/events/{ev_id}").json()["observation"]
    assert d["data_quality"] == "unit_changed" and d["derived_weekly_change"] is None
