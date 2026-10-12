from datetime import datetime, timedelta

from sqlalchemy import func, select

from app.grouping import ArticleCandidate
from app.grouping_service import apply_grouping
from app.models import Event, MergeSuggestion, SourceArticle
from app.seed import seed_demo


def candidate(db, slug, **kw):
    ev = db.scalar(select(Event).where(Event.slug == slug))
    base = dict(url="https://haber.example/x", publisher="Yeni Yayıncı", title=ev.title,
                published_at=ev.event_date + timedelta(hours=2), event_type=ev.event_type,
                companies=tuple(ev.companies), source_type="news", category=ev.category, is_demo=False)
    base.update(kw)
    return ArticleCandidate(**base)


def counts(db):
    return (db.scalar(select(func.count()).select_from(Event)),
            db.scalar(select(func.count()).select_from(SourceArticle)),
            db.scalar(select(func.count()).select_from(MergeSuggestion)))


def test_attach_keeps_article_as_separate_source_and_updates_verification(db):
    ev = db.scalar(select(Event).where(Event.slug == "demo-bulut-isten-cikarma"))
    assert ev.verification_status == "single_source"
    before_sources = len(ev.sources)
    event_date = ev.event_date
    a = candidate(db, ev.slug, publisher="Bağımsız Gazete", url="https://bagimsiz.example/1")
    ((_, out),) = apply_grouping(db, [a])
    assert out.action == "attached"
    db.refresh(ev)
    assert len(ev.sources) == before_sources + 1
    new = next(s for s in ev.sources if s.url == a.url)  # kaynaklar yayın tarihine göre sıralı
    assert (new.url, new.publisher, new.title) == (a.url, "Bağımsız Gazete", ev.title)
    assert new.published_at == a.published_at
    assert ev.verification_status == "corroborated"  # ikinci bağımsız köken
    assert ev.event_date == event_date  # olay tarihi korunur


def test_idempotent_rerun(db):
    a = candidate(db, "demo-cip-dava", url="https://x.example/dava")
    apply_grouping(db, [a])
    snapshot = counts(db)
    ((_, out),) = apply_grouping(db, [a])
    assert out.action == "duplicate" and counts(db) == snapshot


def test_new_event_created_once_and_batch_peers_group_together(db):
    base = dict(event_type="layoff", companies=("Yepyeni Şirket",), category="us_tech",
                title="Yepyeni Şirket 500 kişiyi işten çıkarıyor", published_at=datetime(2026, 1, 5, 9, 0))
    a1 = ArticleCandidate(url="https://a.example/1", publisher="A", **base)
    a2 = ArticleCandidate(url="https://b.example/2", publisher="B", **base)
    r = apply_grouping(db, [a1, a2])
    assert [o.action for _, o in r] == ["new_event", "attached"]
    created = [e for e in db.scalars(select(Event)) if "Yepyeni Şirket" in e.companies]
    assert len(created) == 1 and len(created[0].sources) == 2
    snapshot = counts(db)
    apply_grouping(db, [a1, a2])
    assert counts(db) == snapshot


def test_uncertain_kept_separate_with_single_suggestion(db):
    ev = db.scalar(select(Event).where(Event.slug == "demo-rafineri-ariza"))
    a = candidate(db, ev.slug, url="https://u.example/1", title="Teksas tesisinde sorun")
    before = counts(db)
    ((_, out),) = apply_grouping(db, [a])
    assert out.action == "new_event_uncertain"
    assert counts(db)[0] == before[0] + 1  # ayrı olay olarak tutuldu
    sug = list(db.scalars(select(MergeSuggestion)))
    assert len(sug) == 1 and sug[0].other_event_id == ev.id and sug[0].reasons
    apply_grouping(db, [a])
    assert len(list(db.scalars(select(MergeSuggestion)))) == 1


def test_different_event_not_merged(db):
    a = candidate(db, "demo-cip-dava", url="https://d.example/1", event_type="layoff",
                  title="Demo Çip A.Ş. işten çıkarma")
    ((_, out),) = apply_grouping(db, [a])
    assert out.action == "new_event"


def test_reseed_does_not_delete_attached_articles(db):
    ev = db.scalar(select(Event).where(Event.slug == "demo-bulut-isten-cikarma"))
    apply_grouping(db, [candidate(db, ev.slug, url="https://keep.example/1", publisher="Z")])
    seed_demo(db)
    db.refresh(ev)
    assert any(s.url == "https://keep.example/1" for s in ev.sources)


def test_suggestions_endpoint(api, db):
    ev = db.scalar(select(Event).where(Event.slug == "demo-rafineri-ariza"))
    apply_grouping(db, [candidate(db, ev.slug, url="https://u.example/9", title="Teksas tesisinde sorun")])
    r = api.get("/api/grouping/suggestions").json()
    assert len(r) == 1 and r[0]["other_event_id"] == ev.id
