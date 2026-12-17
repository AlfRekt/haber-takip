"""M10.63: yerel model "olay mı?" filtresi — sahte HTTP taşıyıcısı (httpx.MockTransport), gerçek model YOK."""
import json
from datetime import datetime
from types import SimpleNamespace

import httpx
import pytest

from app.analysis.errors import ProviderUnavailable
from app.analysis.event_filter import (FilterItem, OllamaEventFilter, Verdict, filter_from_settings, parse_verdict,
                                       should_demote, user_message)
from app.analysis.providers.ollama import OllamaProvider
from app.config import Settings
from app.ingestion.reclassify import llm_filter_eligible
from app.models import Event, SourceArticle

ITEM = FilterItem("Is Nvidia stock a buy now?", (("Motley Fool", "news_aggregated"),))


def flt(content=None, status=200, exc=None, seen=None):
    def handler(req):
        if exc:
            raise exc
        if seen is not None:
            seen.append(json.loads(req.content))
        return httpx.Response(status, json={"message": {"content": content}, "done_reason": "stop"})
    return OllamaEventFilter(OllamaProvider(transport=httpx.MockTransport(handler), num_predict=200))


def test_disabled_by_default_and_no_model_call():
    assert Settings(_env_file=None).llm_event_filter_enabled is False
    assert filter_from_settings(SimpleNamespace(llm_event_filter_enabled=False)) is None


def test_request_is_local_deterministic_and_carries_only_title_and_metadata():
    seen = []
    v = flt(json.dumps({"reason": "opinion", "label": "not_event", "confidence": "high"}), seen=seen).judge(ITEM)
    assert v == Verdict("not_event", "high", "opinion") and should_demote(v)
    body = seen[0]
    assert body["options"]["temperature"] == 0 and body["format"]["properties"]["label"]["enum"] == ["event", "not_event", "unsure"]
    assert body["messages"][1]["content"] == "Headline: Is Nvidia stock a buy now?\nSource: Motley Fool (news_aggregated)"


@pytest.mark.parametrize("text", ["", "not json", '{"label": "drop", "confidence": "high"}', '{"label": "not_event"}', "[1]"])
def test_malformed_output_keeps_the_event(text):
    v = parse_verdict(text)
    assert v.label == "unsure" and not should_demote(v)


def test_only_high_confidence_not_event_is_demoted():
    assert not should_demote(Verdict("not_event", "medium", ""))
    assert not should_demote(Verdict("event", "high", ""))
    assert not should_demote(Verdict("unsure", "high", ""))


def test_truncated_output_is_unsure_and_unreachable_server_raises():
    def cut(req):
        return httpx.Response(200, json={"message": {"content": "{"}, "done_reason": "length"})
    f = OllamaEventFilter(OllamaProvider(transport=httpx.MockTransport(cut)))
    assert f.judge(ITEM).label == "unsure"
    with pytest.raises(ProviderUnavailable):
        flt(exc=httpx.ConnectError("refused")).judge(ITEM)
    with pytest.raises(ProviderUnavailable):
        flt(exc=httpx.ReadTimeout("slow")).judge(ITEM)


def test_user_message_sends_at_most_three_sources():
    item = FilterItem("t", tuple((f"P{i}", "news_aggregated") for i in range(5)))
    assert user_message(item).count("Source:") == 3


def _event(title, event_type="", kind="event", url="https://example.com/a", source_type="news_aggregated", demo=False):
    T = datetime(2026, 12, 1)
    e = Event(slug=url, title=title, summary=title, category="us_tech", event_type=event_type, event_date=T, published_at=T,
              companies=[], sectors=[], countries=[], why_it_matters="", market_impact="", kind=kind, is_demo=demo,
              verification_status="single_source")
    e.sources.append(SourceArticle(url=url, publisher="Yahoo", title=title, source_type=source_type, provider="gnews",
                                   published_at=T, ingested_at=T, is_demo=demo))
    return e


def test_eligibility_only_untyped_live_events_the_rules_leave_alone():
    t = "Microsoft sounds the alarm over a mysterious new AI language"  # canlı veride kuralların dokunmadığı başlık
    assert llm_filter_eligible(_event(t))
    assert not llm_filter_eligible(_event(t, event_type="earnings"))  # dolu tür asla
    assert not llm_filter_eligible(_event(t, demo=True))
    assert not llm_filter_eligible(_event(t, kind="document"))
    assert not llm_filter_eligible(_event("Nvidia reports fourth-quarter results"))  # kural tür veriyor
    assert not llm_filter_eligible(_event("MORNING BID: stocks wobble"))  # kural belge yapıyor
    kept = "https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-decision-2/"
    assert not llm_filter_eligible(_event("Gemini Decision 2: A frontier decision model", url=kept, source_type="company_pr"))


@pytest.mark.parametrize("title", [
    "Why Advanced Micro Devices Stock Is Down Today",  # M7.2 kurul kararı: olay kalır
    "Acme, 3 other chip stocks fall after export rule",  # M7.5
    "NVDA, AVGO, MU, AMD Jump Overnight: China Reportedly Says Trump Is Open To More Chip Exports",
    "JD Vance Says US Told Nvidia CEO Jensen Huang He Is Not Under Investigation",  # M10.63 kaybı
    "Trump claimed Nvidia's Jensen Huang was 'exonerated'",
    "Nvidia, Microsoft Reportedly Rally Big Tech to Fight Washington's Potential Open-Weight AI Crackdown",
    "Nvidia’s Huang tells House panels he did not believe woman was a spy",  # kıvrık kesme işareti
])
def test_price_move_and_statement_headlines_never_reach_the_filter(title):
    assert not llm_filter_eligible(_event(title))


@pytest.mark.parametrize("title", [
    "Still looking to pick a hot stock? Let Nvidia be your wake-up call",  # 'wake-up' fiyat hareketi değil
    "Nvidia CEO Jensen Huang Forfeited Up to $189 Million in Stock Awards and Takes $1 Salary",
    "Microsoft sounds the alarm over a mysterious new AI language",
])
def test_ordinary_headlines_stay_eligible(title):
    assert llm_filter_eligible(_event(title))


def test_statement_in_any_source_title_excludes_merged_event():
    e = _event("Microsoft sounds the alarm over a mysterious new AI language")
    e.sources[0].title = "Microsoft president warns of a mysterious new AI language"
    assert not llm_filter_eligible(e)
