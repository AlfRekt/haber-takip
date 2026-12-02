"""M10.8: iş ortağı / ekosistem basın bültenleri (izlenen şirket yalnız platform/rozet olarak geçer) belge sayılır.
Tüm başlıklar KURGUSAL DEMO başlıklardır; kalıplar gerçek DB'de görülen başlıklardan alındı."""
import pytest

from app.ingestion.classify import TOPIC_LABELS, classify_source, topic_for

AGG = "news_aggregated"


@pytest.mark.parametrize("title,rule", [
    ("DEMO Widgetly Launches Chatbox 2.1 for Microsoft Teams", "ecosystem.platform"),
    ("DEMO MedCo Launches ScanAssist for Dragon Copilot on Microsoft Marketplace", "ecosystem.platform"),
    ("DEMO CodeHelper Integrates AgentX with Microsoft Dragon Copilot", "ecosystem.platform"),
    ("DEMO Expenso Launches Native Integration with Microsoft Dynamics 365 Business Central", "ecosystem.platform"),
    ("DEMO RoboFirm and ShopCo Launch NVIDIA-Powered Robotics for Returns", "ecosystem.powered"),
    ("DEMO Visionary Unveils Camera Powered by NVIDIA Jetson", "ecosystem.powered"),
    ("DEMO HostCo Earns Microsoft Azure Expert Managed Services Provider Designation", "ecosystem.badge"),
    ("DEMO The Motoring Club Deploys Microsoft Dynamics 365 and Azure for Digital Workflow", "ecosystem.deploys"),
])
def test_partner_press_releases_become_documents(title, rule):
    c = classify_source(title, "Demo Wire", AGG)
    assert (c.event_type, c.kind, c.rule) == ("partner_pr", "document", rule)
    assert "olay listesine girmez" in c.reason
    assert TOPIC_LABELS[topic_for("partner_pr")] == "İş ortağı / ekosistem duyurusu"


@pytest.mark.parametrize("title", [
    "Microsoft Launches New Features for Microsoft Teams (DEMO)",  # özne izlenen şirket (kural başlığın BAŞINA bakar)
    "NVIDIA and Kioxia Announce Collaboration on NVIDIA DGX Memory (DEMO)",  # özne izlenen şirket
    "DEMO Serve Bots Expands Collaboration with NVIDIA",                  # gerçek ortaklık, platform adı yok
    "DEMO Amazon Unveils Productivity Apps to Compete with Microsoft Office",  # rakip haberi
    "DEMO Corsair and NVIDIA Collaborate on Enterprise XR Infrastructure",
    "Market Chatter: Hackers Breach US Air Force Cloud Platform Powered by Microsoft Azure",  # olay sözcüğü
    "DEMO Outage on Microsoft Azure Marketplace Disrupts Customers",
    "DEMO Regulators probe vendor using Microsoft Copilot",
])
def test_real_events_are_not_partner_pr(title):
    assert classify_source(title, "Demo Wire", AGG).event_type != "partner_pr"


def test_partner_pr_rule_only_for_aggregated_news():
    title = "DEMO Widgetly Launches Chatbox 2.1 for Microsoft Teams"
    assert classify_source(title, "Widgetly", "company_pr").event_type != "partner_pr"
