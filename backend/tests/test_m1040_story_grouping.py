"""M10.40 (board: "Yes, fix grouping"): same story, different wording → one event.

Fictional company and headlines only. The "story" signal = ≥3 shared RARE title words (not company words) between the
new article and any title of the candidate event, measured against the candidate pool's titles.
"""
from datetime import datetime, timedelta

from app.grouping import (
    STORY_MIN_CORPUS,
    ArticleCandidate,
    EventProfile,
    TermStats,
    _stem,
    decide,
    match,
    shared_story_terms,
    types_compatible,
)

D = datetime(2026, 11, 20, 9, 0)
CO = "Kurgu Demo Holding"
OTHER = "Başka Kurgu Şirketi"

# Background pool: many unrelated headlines of another company, so the story words are "rare" (df ≤ 3%).
FILLER = [EventProfile(key=10_000 + i, title=f"Widget maker posts quarterly results number {i}", event_type="earnings",
                       event_date=D - timedelta(days=30), companies=(OTHER,), source_types=("news",))
          for i in range(STORY_MIN_CORPUS + 20)]


def prof(key, title, etype="legal_regulatory", date=D, stypes=("news",), titles=()):
    return EventProfile(key=key, title=title, event_type=etype, event_date=date, companies=(CO,),
                        text=title, source_types=stypes, titles=titles)


def art(title, etype="legal_regulatory", date=D + timedelta(hours=5), stype="news"):
    return ArticleCandidate(url=f"https://demo.example/{abs(hash(title))}", publisher="Demo Yayın", title=title,
                            published_at=date, source_type=stype, event_type=etype, companies=(CO,), event_date=date)


A_TITLE = "Prosecutors indict Zorblax executive over plot to divert Kurgu Demo processors"
B_TITLE = "Zorblax boss indicted in alleged scheme diverting Kurgu Demo chips to rival"  # Jaccard well below 0.5


def test_stem_folds_common_suffixes():
    assert _stem("indicted") == _stem("indicts") == _stem("indictment") == "indict"
    assert _stem("diverting") == _stem("diverted") == "divert"
    assert _stem("chips") == "chip"  # root keeps ≥4 letters
    assert _stem("news") == "news"


def test_story_signal_attaches_differently_worded_copy():
    out = decide(art(B_TITLE), [prof(1, A_TITLE), *FILLER], set())
    assert out.action == "attached" and out.event_key == 1
    assert any("aynı haber sinyali" in r for r in out.reasons)


def test_shared_terms_exclude_company_words():
    stats = TermStats.of([A_TITLE, B_TITLE] + [f.title for f in FILLER])
    terms = shared_story_terms(B_TITLE, (A_TITLE,), {CO}, stats)
    assert {"zorblax", "indict", "divert"} <= set(terms)
    assert "kurgu" not in terms and "demo" not in terms


def test_signal_off_with_small_corpus():
    out = decide(art(B_TITLE), [prof(1, A_TITLE)], set())  # 1 title: rarity cannot be measured
    assert out.action != "attached"


def test_two_shared_words_are_not_enough():
    out = decide(art("Zorblax indicted, says nothing changed for Kurgu Demo"), [prof(1, A_TITLE), *FILLER], set())
    assert out.action != "attached"


def test_common_words_do_not_count():
    # "quarterly results" occur in >3% of pool titles → not rare
    a = prof(1, "Kurgu Demo posts quarterly results, widget number up")
    out = decide(art("Kurgu Demo quarterly results: widget number beats", etype="earnings"), [a, *FILLER], set())
    assert not any("aynı haber sinyali" in r for r in out.reasons)


def test_unknown_type_needs_story_signal():
    assert decide(art(B_TITLE, etype=""), [prof(1, A_TITLE), *FILLER], set()).action == "attached"
    out = decide(art("Kurgu Demo shares slip in early trade", etype=""), [prof(1, A_TITLE), *FILLER], set())
    assert out.action != "attached"


def test_legal_and_export_control_compatible_only_with_story_signal():
    assert types_compatible("legal_regulatory", "export_control") and not types_compatible("legal_regulatory", "earnings")
    out = decide(art(B_TITLE, etype="export_control"), [prof(1, A_TITLE), *FILLER], set())
    assert out.action == "attached"
    r = match(art("Kurgu Demo faces new export curbs", etype="export_control"), prof(1, A_TITLE),
              TermStats.of([A_TITLE] + [f.title for f in FILLER]))
    assert r.decision == "separate"


def test_incompatible_types_stay_separate_even_with_story():
    r = match(art(B_TITLE, etype="earnings"), prof(1, A_TITLE), TermStats.of([A_TITLE] + [f.title for f in FILLER]))
    assert r.decision == "separate"


def test_company_own_announcements_do_not_use_story_signal():
    a = prof(1, "Kurgu Demo expands Zorblax quantum fusion mission partnership", etype="partnership_deal",
             stypes=("company_press_release",))
    out = decide(art("New lab joins Zorblax quantum fusion mission at Kurgu Demo Holding", etype="partnership_deal",
                     stype="company_press_release"), [a, *FILLER], set())
    assert out.action != "attached"


def test_story_signal_uses_all_source_titles_of_event():
    a = prof(1, "Kurgu Demo shares fall sharply", titles=("Kurgu Demo shares fall sharply", A_TITLE))
    assert decide(art(B_TITLE), [a, *FILLER], set()).action == "attached"


def test_weak_uncertain_candidate_no_longer_blocks():
    weak = prof(2, "Kurgu Demo hearing scheduled in parliament")  # same type/date/company, unrelated
    out = decide(art(B_TITLE), [prof(1, A_TITLE), weak, *FILLER], set())
    assert out.action == "attached" and out.event_key == 1
    assert any("[2]" in r for r in out.reasons)


def test_multiple_strong_candidates_pick_most_shared_terms():
    best = prof(1, "Zorblax boss indicted in alleged scheme diverting processors to rival")
    weaker = prof(2, "Zorblax executive charged; alleged scheme probed")
    out = decide(art(B_TITLE), [weaker, best, *FILLER], set())
    assert out.action == "attached" and out.event_key == 1


def test_date_window_still_mandatory():
    far = prof(1, A_TITLE, date=D - timedelta(days=5))
    assert decide(art(B_TITLE), [far, *FILLER], set()).action != "attached"


def test_tied_strong_candidates_stay_a_suggestion():
    same = "Zorblax boss indicted in alleged scheme diverting processors to rival"
    out = decide(art(B_TITLE), [prof(1, same), prof(2, same), *FILLER], set())
    assert out.action == "new_event_uncertain" and set(out.suggested_keys) >= {1, 2}
