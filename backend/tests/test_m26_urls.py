"""M2.6 P0-1: URL tekrar kontrolü sorgu parametrelerini körlemesine silmemeli."""
from datetime import datetime

from sqlalchemy import func, select

from app.grouping import ArticleCandidate, canonical_url
from app.grouping_service import apply_grouping
from app.models import Event

T = datetime(2026, 3, 10, 12, 0)


def test_unknown_query_params_are_kept_so_different_documents_differ():
    assert canonical_url("https://haber.example/read?id=1") != canonical_url("https://haber.example/read?id=2")
    assert canonical_url("https://haber.example/a?p=1") != canonical_url("https://haber.example/a")
    assert canonical_url("https://haber.example/a?id=") != canonical_url("https://haber.example/a")  # boş değer de korunur


def test_unknown_param_that_looks_like_tracking_is_not_dropped():
    # "ref" gibi belirsiz adlar izleme sayılmaz (sayfa kimliği olabilir)
    assert canonical_url("https://x.example/a?ref=home") != canonical_url("https://x.example/a")
    assert canonical_url("https://x.example/a?utm=1") != canonical_url("https://x.example/a")  # utm_ öneki değil


def test_known_tracking_params_are_removed():
    clean = canonical_url("https://x.example/a?id=7")
    dirty = "https://x.example/a?utm_source=tw&utm_medium=s&fbclid=zz&gclid=1&mc_cid=2&id=7&_ga=3"
    assert canonical_url(dirty) == clean
    assert canonical_url("https://x.example/a?UTM_Campaign=x") == canonical_url("https://x.example/a")


def test_harmless_variants_are_equal():
    base = canonical_url("https://x.example/a/b?a=1&b=2")
    assert canonical_url("http://www.X.example/a/b/?b=2&a=1#bolum") == base  # şema, www, /, sıra, fragment


def test_path_case_is_preserved():
    assert canonical_url("https://x.example/Report/A") != canonical_url("https://x.example/report/a")


def _cand(url, **kw):
    base = dict(url=url, publisher="P", title=f"Başlık {url}", published_at=T, event_type="lawsuit",
                companies=("Şirket X",), category="us_tech")
    base.update(kw)
    return ArticleCandidate(**base)


def test_articles_differing_only_by_id_are_both_stored_and_tracking_variant_is_duplicate(db):
    before = db.scalar(select(func.count()).select_from(Event))
    r = apply_grouping(db, [_cand("https://n.example/read?id=1"), _cand("https://n.example/read?id=2")])
    assert [o.action for _, o in r][0] == "new_event"
    assert db.scalar(select(func.count()).select_from(Event)) >= before + 1
    from app.models import SourceArticle
    urls = {u for (u,) in db.execute(select(SourceArticle.url).where(SourceArticle.url.like("https://n.example/%")))}
    assert urls == {"https://n.example/read?id=1", "https://n.example/read?id=2"}  # ikisi de saklandı
    (_, out), = apply_grouping(db, [_cand("https://www.n.example/read?id=1&utm_source=x")])
    assert out.action == "duplicate"
