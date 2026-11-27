from datetime import datetime, timedelta

from app.grouping import (
    ArticleCandidate, EventProfile, canonical_url, decide, match, numbers_in, title_similarity,
)

T0 = datetime(2026, 3, 10, 12, 0)


def event(**kw):
    base = dict(key=1, title="Demo Çip A.Ş.'ye 2 milyar dolarlık rekabet davası açıldı", event_type="lawsuit",
                event_date=T0, companies=("Demo Çip A.Ş.",), text="Demo Çip A.Ş. 2 milyar dolar rekabet davası")
    base.update(kw)
    return EventProfile(**base)


def art(**kw):
    base = dict(url="https://haber.example/a", publisher="P", title="Rekabet davası: Demo Çip A.Ş. 2 milyar dolar",
                published_at=T0 + timedelta(hours=3), event_type="lawsuit", companies=("demo çip a.ş.",))
    base.update(kw)
    return ArticleCandidate(**base)


def test_merge_with_number_and_title_support():
    r = match(art(), event())
    assert r.decision == "merge"
    assert any("Ortak sayısal" in x for x in r.reasons)


def test_similar_title_alone_is_never_enough():
    # Başlık aynı ama şirket farklı -> birleşmez
    r = match(art(companies=("Başka Şirket",), title=event().title), event())
    assert r.decision == "separate" and "Ortak şirket" in r.reasons[0]


def test_different_event_type_separate_even_same_company_and_date():
    assert match(art(event_type="layoff"), event()).decision == "separate"


def test_date_window_separate():
    r = match(art(published_at=T0 + timedelta(days=9)), event())
    assert r.decision == "separate" and "gün arayla" in r.reasons[-1]


def test_explicit_event_date_overrides_published_at():
    a = art(published_at=T0 + timedelta(days=30), event_date=T0 + timedelta(hours=5))
    assert match(a, event()).decision == "merge"


def test_conflicting_numbers_separate():
    r = match(art(title="Demo Çip A.Ş. hakkında 5 milyar dolarlık dava"), event())
    assert r.decision == "separate" and "çelişiyor" in r.reasons[-1]


def test_uncertain_when_only_mandatory_conditions_hold():
    r = match(art(title="Yarı iletken devi mahkemede"), event(text="Demo Çip", title="Demo Çip davası"))
    assert r.decision == "uncertain"


def test_helpers():
    assert numbers_in("2,5 milyar ve 1.200 kişi") == {"25", "1200"}
    assert title_similarity("", "x") == 0.0
    assert canonical_url("https://www.X.com/a/b/?utm_source=1#f") == canonical_url("http://x.com/a/b")


def test_decide_duplicate_url():
    out = decide(art(url="https://www.haber.example/a/"), [event()], {canonical_url("https://haber.example/a")})
    assert out.action == "duplicate"


def test_decide_attach_new_and_uncertain():
    assert decide(art(), [event()], set()).action == "attached"
    assert decide(art(companies=("X",)), [event()], set()).action == "new_event"
    u = decide(art(title="Yarı iletken devi mahkemede"), [event(text="Demo", title="Demo Çip davası")], set())
    assert u.action == "new_event_uncertain" and u.suggested_keys == [1]


def test_decide_ambiguous_multiple_matches_not_merged():
    out = decide(art(), [event(key=1), event(key=2)], set())
    assert out.action == "new_event_uncertain" and out.suggested_keys == [1, 2]


def test_timestamps_and_machine_claims_are_not_numeric_support_for_merging():
    """M3.1 regresyonu: iki FARKLI duyuru, `claim` içindeki ortak zaman damgası rakamlarıyla birleşmemeli."""
    from app.grouping import numbers_in
    assert numbers_in("güncelleme 2026-10-13T12:58:10.680Z ve 3 kişi") == {"3"}
    ev = event(key=9, title="Apple unveils the new Apple TV 4K", event_type="product_or_partnership",
               companies=("Apple Inc.",), event_date=T0,
               text="Apple unveils the new Apple TV 4K Kaynak akışı yalnızca güncelleme zamanı (updated): 2026-10-13T12:58:10.680Z; yayın tarihi akışta yok.")
    other = art(title="Introducing Apple Home Collection, a new lineup of smart home accessories", event_type="product_or_partnership",
                companies=("Apple Inc.",), published_at=T0 + timedelta(minutes=2),
                claim="Kaynak akışı yalnızca güncelleme zamanı (updated): 2026-10-13T12:56:12.276Z; yayın tarihi akışta yok.")
    assert match(other, ev).decision == "uncertain"  # destek yok -> birleşmez (eskiden sahte "ortak sayı" ile merge)
