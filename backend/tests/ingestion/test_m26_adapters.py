"""M2.6 P1: EIA sıralama bağımsızlığı, AV/GDELT şirket eşleştirme güvenliği."""
import random
from datetime import timedelta

import pytest

from app.ingestion.alpha_vantage import AlphaVantageAdapter
from app.ingestion.base import RawRecord, Window
from app.ingestion.eia import EiaAdapter
from app.ingestion.gdelt import GdeltAdapter
from app.ingestion.watchlist import match_companies

from .helpers import NOW, client, eia_body, json_resp

from app.ingestion.eia import ALL_SERIES as _ALL_EIA_SERIES

CRUDE_ONLY = [s for s in _ALL_EIA_SERIES if s.series_id == "WCESTUS1"]  # M10.14: these fixtures answer crude rows only

WIDE = Window(since=NOW - timedelta(days=90), until=NOW)
ROWS = [
    {"period": "2026-09-18", "value": "100", "units": "MBBL"},
    {"period": "2026-09-25", "value": "110", "units": "MBBL"},
    {"period": "2026-10-02", "value": "130", "units": "MBBL"},
]


def eia_for(rows):
    http, _ = client(lambda req: json_resp(eia_body(req.url.params["facets[series][]"], rows)), secrets=("K",))
    return EiaAdapter("K", http, series=CRUDE_ONLY, now=lambda: NOW)


def claims(rows):
    a = eia_for(rows)
    out = {}
    for r in a.fetch(WIDE):
        if r.payload["series_id"] == "WCESTUS1":
            n = a.normalize(r)
            if n is not None:  # sayısal değeri olmayan satır normalize edilmez
                out[r.payload["period"]] = n.claim
    return out


# ---------------- EIA (P1-6) ----------------
@pytest.mark.parametrize("order", ["asc", "desc", "shuffled"])
def test_eia_change_is_correct_regardless_of_response_order(order):
    rows = list(ROWS)
    if order == "desc":
        rows.reverse()
    elif order == "shuffled":
        random.Random(7).shuffle(rows)
    c = claims(rows)
    assert "130 − 110 = +20 MBBL" in c["2026-10-02"] and "− 2026-09-25 değeri" in c["2026-10-02"]
    assert "110 − 100 = +10 MBBL" in c["2026-09-25"] and "− 2026-09-18 değeri" in c["2026-09-25"]
    assert "Değişim" not in c["2026-09-18"]  # en eski satırın önceki dönemi yok -> değişim uydurulmaz


def test_eia_all_orders_give_identical_results():
    base = claims(ROWS)
    assert claims(list(reversed(ROWS))) == base


def test_eia_decrease_has_negative_sign():
    c = claims([{"period": "2026-09-25", "value": "130", "units": "MBBL"}, {"period": "2026-10-02", "value": "110", "units": "MBBL"}])
    assert "110 − 130 = -20 MBBL" in c["2026-10-02"]


def test_eia_previous_period_skips_rows_without_numeric_value():
    rows = [ROWS[0], {"period": "2026-09-25", "value": None, "units": "MBBL"}, ROWS[2]]
    c = claims(rows)
    assert "= +30 MBBL" in c["2026-10-02"] and "− 2026-09-18 değeri" in c["2026-10-02"]  # 09-25 atlandı


def test_eia_rows_with_bad_period_do_not_break_sorting():
    c = claims(ROWS + [{"period": "bozuk", "value": "5"}, {"period": None, "value": "5"}])
    assert "= +20 MBBL" in c["2026-10-02"]


def test_eia_candidates_are_indicators_without_score():
    a = eia_for(ROWS)
    cand = a.normalize(a.fetch(WIDE)[0])
    assert cand.kind == "indicator" and cand.score_inputs == {} and cand.published_at_estimated is True


# ---------------- Alpha Vantage eşleştirme (P1-9) ----------------
def av():
    http, _ = client(lambda req: json_resp({"feed": []}), secrets=("K",))
    return AlphaVantageAdapter("K", ["NVDA"], http, now=lambda: NOW)


def av_raw(**kw):
    p = {"title": "Bir haber", "url": "https://n.example/1", "time_published": "20261010T143000", "source": "Kaynak",
         "ticker_sentiment": [], "_requested_ticker": "NVDA"}
    p.update(kw)
    return RawRecord("alpha_vantage", p["url"], NOW, p)


def test_av_requested_ticker_alone_is_not_enough():
    a = av()
    assert a.normalize(av_raw(ticker_sentiment=[])) is None
    assert "belirsiz" in a.skip_reasons["https://n.example/1"]


def test_av_low_relevance_ticker_is_left_unmatched():
    a = av()
    assert a.normalize(av_raw(ticker_sentiment=[{"ticker": "NVDA", "relevance_score": "0.49"}])) is None
    assert "belirsiz" in a.skip_reasons["https://n.example/1"]


def test_av_relevance_threshold_boundary_and_ordering():
    a = av()
    c = a.normalize(av_raw(ticker_sentiment=[{"ticker": "MSFT", "relevance_score": "0.5"},
                                             {"ticker": "NVDA", "relevance_score": "0.9"},
                                             {"ticker": "XOM", "relevance_score": "0.1"}]))
    assert c.companies == ("NVIDIA Corp.", "Microsoft Corp.")  # ilgiye göre sıralı; XOM alınmadı
    assert c.category == "us_tech"


def test_av_unwatched_ticker_and_garbage_relevance_are_ignored():
    a = av()
    assert a.normalize(av_raw(ticker_sentiment=[{"ticker": "TSLA", "relevance_score": "0.99"},
                                                {"ticker": "NVDA", "relevance_score": "yüksek"}])) is None


# ---------------- GDELT eşleştirme (P1-9) ----------------
def gd():
    return GdeltAdapter(True, None, 25, now=lambda: NOW)


def gd_raw(title, i=1):
    url = f"https://s.example/{i}"
    return RawRecord("gdelt", url, NOW, {"url": url, "title": title, "seendate": "20261011T083000Z", "domain": "s.example"})


def test_gdelt_single_whole_word_company_is_matched_including_possessive():
    a = gd()
    c = a.normalize(gd_raw("Nvidia's new chip draws interest"))
    assert c.companies == ("NVIDIA Corp.",) and c.category == "us_tech"
    assert gd().normalize(gd_raw("ExxonMobil restarts unit")).companies == ("Exxon Mobil Corp.",)
    assert gd().normalize(gd_raw("Exxon Mobil restarts unit")).companies == ("Exxon Mobil Corp.",)


def test_gdelt_two_companies_in_title_is_ambiguous_and_not_linked():
    a = gd()
    assert a.normalize(gd_raw("Microsoft and Nvidia expand partnership")) is None
    assert "birden fazla" in a.skip_reasons["https://s.example/1"]


def test_gdelt_substring_inside_other_word_is_not_a_match():
    a = gd()
    assert a.normalize(gd_raw("Nvidiaesque graphics for sale")) is None
    assert a.normalize(gd_raw("Superchevron cleaning products", 2)) is None
    assert "izleme listesinden şirket yok" in a.skip_reasons["https://s.example/1"]


def test_gdelt_no_company_is_unmatched():
    a = gd()
    assert a.normalize(gd_raw("Local team wins championship")) is None


def test_match_companies_helper_word_boundaries():
    assert [c.ticker for c in match_companies("Alibaba-backed startup")] == ["BABA"]  # tire sınırdır
    assert match_companies("Chevrons on the road") == []


# ---------------- EIA canlı doğrulama sonrası sertleştirme ----------------
def test_default_series_are_only_live_verified_ones():
    from app.ingestion.eia import ALL_SERIES, SERIES

    # M10.14: gasoline, distillate and natural gas storage verified live on 2026-12-03 (crude since 2026-10-12).
    ids = ["WCESTUS1", "WGTSTUS1", "WDISTUS1", "NW2_EPG0_SWO_R48_BCF"]
    assert [s.series_id for s in SERIES] == ids
    assert SERIES == [s for s in ALL_SERIES if s.verified]
    assert all(s.official_name for s in SERIES)  # copied from the API's series-description, never invented
    assert [s.series_id for s in EiaAdapter("K", None).series] == ids


def test_request_asks_for_at_most_configured_rows_and_one_series():
    seen = []
    http, _ = client(lambda req: (seen.append(dict(req.url.params)), json_resp(eia_body(rows=ROWS)))[1], secrets=("K",))
    EiaAdapter("K", http, series=CRUDE_ONLY, now=lambda: NOW, rows=3).fetch(WIDE)
    assert len(seen) == 1 and seen[0]["length"] == "3" and seen[0]["facets[series][]"] == "WCESTUS1"
    assert seen[0]["frequency"] == "weekly" and seen[0]["data[0]"] == "value"


def test_request_row_count_is_bounded():
    assert EiaAdapter("K", None, rows=1000).rows == 50 and EiaAdapter("K", None, rows=0).rows == 2


def test_missing_units_are_not_invented_and_no_change_is_computed():
    c = claims([{"period": "2026-09-25", "value": "110"}, {"period": "2026-10-02", "value": "130"}])
    assert "birim kaynak yanıtında belirtilmemiş" in c["2026-10-02"]
    assert "MBBL" not in c["2026-10-02"] and "Değişim" not in c["2026-10-02"]


def test_unit_mismatch_between_periods_suppresses_change():
    c = claims([{"period": "2026-09-25", "value": "110", "units": "MBBL"}, {"period": "2026-10-02", "value": "130", "units": "BBL"}])
    assert "Değişim" not in c["2026-10-02"]


def test_change_uses_exact_decimal_arithmetic_with_source_strings():
    c = claims([{"period": "2026-09-25", "value": "0.1", "units": "MBBL"}, {"period": "2026-10-02", "value": "0.3", "units": "MBBL"}])
    assert "0.3 − 0.1 = +0.2 MBBL" in c["2026-10-02"]  # float olsaydı 0.19999999999999998
    assert "2026-10-02 dönemi değeri: 0.3 MBBL" in c["2026-10-02"]  # kaynak metni aynen


def test_claim_keeps_source_series_description_unit_note_and_formula():
    a = eia_for([{**ROWS[1], "series-description": "U.S. Ending Stocks excluding SPR of Crude Oil (Thousand Barrels)"}, ROWS[2]])
    raw = next(r for r in a.fetch(WIDE) if r.payload["period"] == "2026-10-02")
    claim = a.normalize(raw).claim
    assert "WCESTUS1" in claim and "Thousand Barrels" in claim
    assert "MBBL = bin varil" in claim and "birim dönüşümü yapılmadı" in claim
    assert "uygulama tarafından hesaplandı, kaynak alanı değildir" in claim


def test_api_echoed_request_with_key_never_reaches_raw_records_or_candidates():
    body = eia_body(rows=ROWS)
    body["request"] = {"command": "/v2/x", "params": {"api_key": "K-SECRET-ECHO", "facets": {"series": ["WCESTUS1"]}}}
    http, _ = client(lambda req: json_resp(body), secrets=("K-SECRET-ECHO",))
    a = EiaAdapter("K-SECRET-ECHO", http, series=CRUDE_ONLY, now=lambda: NOW)
    raws = a.fetch(WIDE)
    assert raws and all("K-SECRET-ECHO" not in str(r.payload) for r in raws)
    assert all("K-SECRET-ECHO" not in repr(a.normalize(r)) for r in raws)


def test_provider_warnings_key_is_captured_masked_and_not_a_failure():
    body = eia_body(rows=ROWS)
    body["warnings"] = [{"warning": "incomplete return", "description": "see api_key=K-SECRET-NOTE for more"}]
    http, _ = client(lambda req: json_resp(body), secrets=("K-SECRET-NOTE",))
    a = EiaAdapter("K-SECRET-NOTE", http, series=CRUDE_ONLY, now=lambda: NOW)
    a.fetch(WIDE)
    assert a.provider_notes and "K-SECRET-NOTE" not in a.provider_notes[0] and a.failed == 0


def test_unexpected_date_format_or_frequency_is_a_failure_not_silent_misparse():
    body = eia_body(rows=ROWS)
    body["response"]["dateFormat"] = "YYYY-MM"
    http, _ = client(lambda req: json_resp(body), secrets=("K",))
    a = EiaAdapter("K", http, series=CRUDE_ONLY, now=lambda: NOW)
    assert a.fetch(WIDE) == [] and a.failed == a.attempted == 1 and "dateFormat=YYYY-MM" in a.warnings[0]


def test_runner_surfaces_provider_note_on_ok_run(session_factory):
    from app.ingestion.runner import run_all

    body = eia_body(rows=ROWS)
    body["warnings"] = ["bilgi notu"]
    http, _ = client(lambda req: json_resp(body), secrets=("K",))
    with session_factory() as db:
        (r,) = run_all(db, [EiaAdapter("K", http, series=CRUDE_ONLY, now=lambda: NOW)], days=90, now_fn=lambda: NOW)
    assert r.status == "ok" and r.new_events == 3 and "Sağlayıcı notu" in r.message


def test_boilerplate_row_cap_warning_is_ignored_for_small_responses_but_real_notes_are_kept():
    boiler = [{"warning": "incomplete return", "description": "The API can only return 5000 rows in JSON format. Please consider constraining your request."}]
    body = eia_body(rows=ROWS)
    body["warnings"] = boiler
    http, _ = client(lambda req: json_resp(body), secrets=("K",))
    a = EiaAdapter("K", http, series=CRUDE_ONLY, now=lambda: NOW)
    a.fetch(WIDE)
    assert a.provider_notes == []  # 3 satır < 5000: uyarı geçersiz (canlıda her yanıtta görüldü)

    body["warnings"] = boiler + [{"warning": "başka not", "description": "ayrıntı"}]
    a2 = EiaAdapter("K", client(lambda req: json_resp(body), secrets=("K",))[0], series=CRUDE_ONLY, now=lambda: NOW)
    a2.fetch(WIDE)
    assert len(a2.provider_notes) == 1 and "başka not: ayrıntı" in a2.provider_notes[0]


def test_natural_gas_unit_is_explained_but_not_converted():
    # M10.14: BCF is explained like MBBL; the value stays as the source text.
    from app.ingestion.base import RawRecord
    from app.ingestion.eia import ALL_SERIES, EiaAdapter
    ng = next(s for s in ALL_SERIES if s.series_id == "NW2_EPG0_SWO_R48_BCF")
    a = EiaAdapter("K", None, series=[ng], now=lambda: NOW)
    c = a.normalize(RawRecord("eia", "NW2_EPG0_SWO_R48_BCF:2026-11-20", NOW, {
        "series_key": ng.key, "series_id": ng.series_id, "period": "2026-11-20", "value": "3858", "units": "BCF",
        "prev_value": "3882", "prev_units": "BCF", "prev_period": "2026-11-13", "description": ng.official_name}))
    assert "3858 BCF" in c.claim and "BCF = milyar fit küp" in c.claim and "= -24 BCF" in c.claim
