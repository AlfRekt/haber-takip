"""M10.6: şirketin kendi ihracat kontrolü UYUM PROGRAMI duyurusu bir kısıtlama olayı (export_control, olumsuz ton) değildir.
Tüm başlıklar KURGUSAL DEMO başlıklardır (gerçek haber değildir); kalıplar gerçek DB'de görülen başlıklardan (#244, #250, #320) alındı."""
import pytest

from app.ingestion.classify import classify_title


@pytest.mark.parametrize("title", [
    "DEMO Acme Announces Expanded National Security and Export Controls Compliance Programs",
    "DEMO Acme Expands National Security and Export Control Compliance Program",
    "DEMO Acme launches export control compliance programme for Asia chip sales restrictions",
])
def test_compliance_program_announcements_are_not_export_control_events(title):
    c = classify_title(title)
    assert c.event_type != "export_control" and c.rule not in {"content.export_control", "content.export_control_phrase"}


@pytest.mark.parametrize("title,rule", [
    ("DEMO Acme faces new U.S. export controls on advanced chips", "content.export_control_phrase"),
    ("DEMO US tightens restrictions on China AI chip sales", "content.export_control"),
    ("DEMO Acme fined over export control violations despite compliance efforts", "content.export_control_phrase"),
])
def test_real_restrictions_stay_export_control(title, rule):
    # "compliance efforts" program değildir; yalnız "compliance program(s)/programme(s)" istisnadır
    c = classify_title(title)
    assert (c.event_type, c.rule) == ("export_control", rule)
