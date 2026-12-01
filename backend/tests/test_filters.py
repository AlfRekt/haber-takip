from datetime import UTC, datetime, timedelta


def today():
    return datetime.now(UTC).date()


def test_company_filter_case_insensitive_substring(api):
    r = api.get("/api/events?company=demo çip")
    assert r.status_code == 200
    assert all("Demo Çip A.Ş." in e["companies"] for e in r.json())
    assert len(r.json()) == 2  # dava + ihracat iddiası


def test_company_filter_no_match_returns_empty_list(api):
    r = api.get("/api/events?company=olmayan şirket")
    assert r.status_code == 200 and r.json() == []


def test_level_filter_boundaries(api):
    high = api.get("/api/events?level=high").json()
    medium = api.get("/api/events?level=medium").json()
    low = api.get("/api/events?level=low").json()
    # M10.5: seviye = YUVARLANMIŞ puan (arayüz renk ölçeğiyle aynı): Yüksek ≥55, Orta 40–54, Düşük <40.
    # JS Math.round gibi yarımı yukarı (Python round() banker yuvarlaması yapar: round(54.5) == 54)
    import math

    def r(e):
        return math.floor(e["importance_score"] + 0.5)
    assert high and all(r(e) >= 55 for e in high)
    assert medium and all(40 <= r(e) < 55 for e in medium)
    assert all(r(e) < 40 for e in low)
    assert len(high) + len(medium) + len(low) == 5


def test_level_boundaries_follow_the_rounded_score_like_the_colour_scale():
    from app.routers.events import LEVELS

    def level(score):
        return next(k for k, (lo, hi) in LEVELS.items() if (lo is None or score >= lo) and (hi is None or score < hi))
    # JS Math.round yarımı yukarı yuvarlar: 54.5 → 55 (Yüksek), 39.5 → 40 (Orta)
    assert [level(s) for s in (39.4, 39.5, 54.4, 54.5, 64.0, 70.0)] == ["low", "medium", "medium", "high", "high", "high"]


def test_backend_levels_match_frontend_labels_ts():
    import re
    from pathlib import Path

    from app.routers.events import IMPORTANCE_HIGH_MIN, IMPORTANCE_MEDIUM_MIN
    labels = (Path(__file__).resolve().parents[2] / "frontend" / "src" / "labels.ts").read_text(encoding="utf-8")
    assert int(re.search(r"IMPORTANCE_MEDIUM_MIN = (\d+)", labels).group(1)) == IMPORTANCE_MEDIUM_MIN
    assert int(re.search(r"IMPORTANCE_HIGH_MIN = (\d+)", labels).group(1)) == IMPORTANCE_HIGH_MIN
    assert f"Yüksek (≥{IMPORTANCE_HIGH_MIN})" in labels and f"Orta ({IMPORTANCE_MEDIUM_MIN}–{IMPORTANCE_HIGH_MIN - 1})" in labels


def test_invalid_level_422(api):
    assert api.get("/api/events?level=ultra").status_code == 422


def test_date_range_inclusive(api):
    start = today() - timedelta(days=2)
    r = api.get(f"/api/events?date_from={start}&date_to={today()}")
    assert len(r.json()) == 2  # 2 ve 1 gün önceki olaylar; 3+ gün öncekiler dışarıda


def test_single_day_range_includes_whole_day(api):
    d = today() - timedelta(days=1)
    r = api.get(f"/api/events?date_from={d}&date_to={d}")
    assert len(r.json()) == 1


def test_inverted_date_range_422_with_clear_message(api):
    r = api.get("/api/events?date_from=2026-02-10&date_to=2026-02-01")
    assert r.status_code == 422
    assert "tarih aralığı" in r.json()["detail"]


def test_malformed_date_422(api):
    assert api.get("/api/events?date_from=dün").status_code == 422


def test_combined_filters(api):
    d = today() - timedelta(days=5)
    r = api.get(f"/api/events?company=demo çip&level=high&category=us_tech&date_from={d}")
    assert [e["category"] for e in r.json()] == ["us_tech"]
    # çelişen kombinasyon -> boş liste, hata değil
    assert api.get("/api/events?company=demo çip&category=macro").json() == []


def test_weekly_report_uses_same_filters_and_is_consistent(api):
    q = "company=demo çip&level=high"
    events = api.get(f"/api/events?{q}").json()
    report = api.get(f"/api/report/weekly?{q}").json()
    assert [e["id"] for e in report["events"]] == [e["id"] for e in events]
    assert report["filters_applied"] is True
    assert "filtrelenmiş" in report["executive_summary"]


def test_weekly_report_empty_result_message_and_demo_flag(api):
    r = api.get("/api/report/weekly?company=yok").json()
    assert r["events"] == []
    assert "filtrelere uyan olay bulunamadı" in r["executive_summary"]
    assert r["is_demo"] is True and r["executive_summary"].startswith("DEMO")
    assert "Demo Çip A.Ş." in r["available_companies"]  # seçenekler filtreden bağımsız


def test_unfiltered_report_contract_unchanged(api):
    r = api.get("/api/report/weekly").json()
    assert r["filters_applied"] is False and len(r["events"]) == 5
    assert {"is_demo", "generated_at", "executive_summary", "events"} <= set(r)
