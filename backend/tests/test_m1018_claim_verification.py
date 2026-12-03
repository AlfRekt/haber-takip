"""M10.18: iddia düzeyi doğrulama — her olgu / kaynak iddiası yalnız atıf yaptığı kaynaklarla, olayla aynı kurallarla
değerlendirilir. Ağsız; MockProvider ve doğrudan fonksiyon çağrıları."""
from datetime import datetime
from types import SimpleNamespace as NS

from app.analysis import service
from app.analysis.mock import MockProvider
from app.claim_verification import CAVEAT, claim_status, resolve_sources
from app.models import Event, SourceArticle

T = datetime(2026, 10, 10, 12, 0)


def src(publisher, stype="news", wire=None, contradicts=False, title=None, by_rule=False):
    return NS(publisher=publisher, source_type=stype, wire_origin=wire, contradicts=contradicts,
              title=title or f"{publisher} unique headline", attached_by_rule=by_rule)


def test_no_resolvable_citation_is_unverified():
    for refs in ([], ["S9"]):
        c = claim_status(refs, {"S1": src("Reuters")}, False)
        assert c.status == "unverified" and c.cited == 0 and "atıf yapmıyor" in c.reason


def test_only_cited_sources_count_not_the_whole_event():
    by_ref = {"S1": src("Reuters"), "S2": src("AP"), "S3": src("Bloomberg")}
    assert claim_status(["S1", "S2"], by_ref, False).status == "corroborated"
    one = claim_status(["S3"], by_ref, False)  # olay 3 kaynakla teyitli olsa da bu ifade tek kaynağa dayanıyor
    assert one.status == "single_source" and one.cited == 1
    assert one.reason.startswith("Yalnız bu ifadenin atıf yaptığı 1 kaynağa göre:") and one.reason.endswith(CAVEAT)


def test_duplicate_refs_count_once_and_wire_copies_are_not_independent():
    by_ref = {"S1": src("Yahoo", wire="AP"), "S2": src("MSN", wire="AP")}
    c = claim_status(["S1", "S1", "S2"], by_ref, False)
    assert c.cited == 2 and c.status == "single_source" and c.independent_sources == 1


def test_company_statement_is_not_independent_and_primary_is_document_scope():
    pr = claim_status(["S1"], {"S1": src("NVIDIA", "company_pr")}, False)
    assert pr.status != "corroborated" and pr.independent_sources == 0
    doc = claim_status(["S1"], {"S1": src("SEC EDGAR", "primary_filing")}, False)
    assert doc.status == "confirmed_by_primary_source" and doc.scope == "document"
    assert "VARLIĞINI" in doc.reason  # belge varlığı, içerikteki beyanları doğrulamaz


def test_contradiction_cited_is_disputed_uncited_is_noted_but_not_upgraded_or_downgraded():
    by_ref = {"S1": src("Reuters"), "S2": src("AP"), "S3": src("FT", contradicts=True)}
    assert claim_status(["S1", "S3"], by_ref, True).status == "disputed"
    c = claim_status(["S1", "S2"], by_ref, True)
    assert c.status == "corroborated" and "çelişen başka bir kaynak var" in c.reason


def test_resolve_prefers_live_source_and_falls_back_to_snapshot():
    live = NS(id=10, publisher="Reuters", source_type="news", wire_origin="Reuters", contradicts=False, title="t", attached_by_rule=False)
    refs = [NS(ref="S1", source_id=10, publisher="x", source_type="news", contradicts=False, title="t"),
            NS(ref="S2", source_id=99, publisher="Gone", source_type="regulator", contradicts=False, title="g")]
    m = resolve_sources(refs, [live])
    assert m["S1"] is live
    assert m["S2"].publisher == "Gone" and m["S2"].wire_origin is None and m["S2"].attached_by_rule is False


def _event(db, n=2):
    e = Event(slug="cv1", title="NVIDIA unveils new RTX chip", summary="x", category="us_tech", event_type="product_tech",
              event_date=T, published_at=T, companies=["NVIDIA Corp."], sectors=[], countries=[], why_it_matters="",
              market_impact="", kind="event", verification_status="single_source")
    for i in range(n):
        e.sources.append(SourceArticle(url=f"https://x.example/cv/{i}", title=f"Headline number {i} about chips", publisher=f"Pub{i}",
                                       published_at=T, ingested_at=T, source_type="company_pr" if i == 0 else "news",
                                       provider="official_rss"))
    db.add(e)
    db.commit()
    return e.id


def test_generate_and_latest_attach_status_to_every_fact_and_claim_without_storing_it(session_factory):
    with session_factory() as db:
        eid = _event(db)
        a = service.generate(db, eid, MockProvider())
        items = [*a.content.facts, *a.content.source_claims]
        assert items and all(i.verification is not None for i in items)
        assert all(i.verification.cited == len(set(i.source_refs) & {s.ref for s in a.sources}) for i in items)
        row_payload = db.get(service.EventAnalysisRow, a.meta.analysis_id).payload
        assert all(f.get("verification") is None for f in row_payload["content"]["facts"])  # kayıtta tutulmaz
        again = service.latest(db, eid, MockProvider())
        assert all(i.verification is not None for i in [*again.content.facts, *again.content.source_claims])
        assert all(not c.verified for c in again.content.source_claims)  # eski bayrak değişmedi


def test_status_follows_current_sources_after_a_contradicting_source_is_added(session_factory):
    with session_factory() as db:
        eid = _event(db)
        service.generate(db, eid, MockProvider())
        e = db.get(Event, eid)
        e.sources.append(SourceArticle(url="https://x.example/cv/c", title="Denial headline", publisher="Critic", published_at=T,
                                       ingested_at=T, source_type="news", provider="official_rss", contradicts=True))
        db.commit()
        a = service.latest(db, eid, MockProvider())
    assert a.meta.stale  # yeni kaynak eski analizi bayatlatır
    assert all("çelişen başka bir kaynak var" in i.verification.reason for i in a.content.facts)


def test_api_returns_verification_per_statement(api, session_factory):
    with session_factory() as db:
        eid = _event(db)
    body = api.post(f"/api/events/{eid}/analysis").json()
    v = body["content"]["facts"][0]["verification"]
    assert set(v) == {"status", "reason", "cited", "independent_sources", "scope"}
    assert body["content"]["source_claims"][0]["verification"]["status"] in {
        "confirmed_by_primary_source", "corroborated", "single_source", "disputed", "unverified"}
