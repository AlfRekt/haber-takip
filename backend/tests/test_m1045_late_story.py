"""M10.45: "<authority> alleges" is a legal event; a late republication of the same story is only SUGGESTED, never merged.

Fictional company and headlines only.
"""
from datetime import timedelta

from app.grouping import DATE_WINDOW_DAYS, LATE_STORY_WINDOW_DAYS, decide, match, TermStats
from app.ingestion.classify import classify_title

from .test_m1040_story_grouping import A_TITLE, B_TITLE, D, FILLER, art, prof


def test_authority_alleges_is_legal():
    c = classify_title("Zorblax Ally Worked to Divert Kurgu Chips Abroad, DOJ Alleges")
    assert c.event_type == "legal_regulatory" and c.kind == "event"


def test_alleged_without_authority_stays_unclassified():
    assert classify_title("Kurgu lawyer saw no red flags at firm where alleged spy worked").event_type == ""


def _late(days):
    stats = TermStats.of([A_TITLE, B_TITLE] + [f.title for f in FILLER])
    return match(art(B_TITLE, date=D + timedelta(days=days)), prof(1, A_TITLE), stats)


def test_late_same_story_is_suggestion_only():
    r = _late(DATE_WINDOW_DAYS + 2)
    assert r.decision == "uncertain"
    assert any("Geç yeniden yayın" in x for x in r.reasons)
    out = decide(art(B_TITLE, date=D + timedelta(days=DATE_WINDOW_DAYS + 2)), [prof(1, A_TITLE), *FILLER], set())
    assert out.action == "new_event_uncertain" and out.suggested_keys == [1]


def test_beyond_late_window_is_separate():
    assert _late(LATE_STORY_WINDOW_DAYS + 1).decision == "separate"


def test_late_without_story_signal_is_separate():
    stats = TermStats.of([A_TITLE] + [f.title for f in FILLER])
    r = match(art("Kurgu Demo opens new office", date=D + timedelta(days=4)), prof(1, A_TITLE), stats)
    assert r.decision == "separate"
