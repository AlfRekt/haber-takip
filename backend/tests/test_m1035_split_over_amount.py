"""M10.35: satır sonunda bölünen "Spouse/DC Over" / "Over" tutar etiketi (yeni House PTR biçimi). Ağsız.

KURGUSAL DEMO: metin, gerçek elektronik PTR'lerden pypdf'in ürettiği biçim taklit edilerek elle yazıldı; adlar, semboller,
belge numaraları gerçek değildir."""
from datetime import date, datetime

from app.ingestion import house_ptr_pdf as p
from app.models import CongressFiling
from app.tools import backfill_house_history as b

HEAD = "State/District: ZZ01\nID Owner Asset Transaction\nType\nDate Notification\nDate\nAmount Cap.\nGains >\n$200?\n"


def parse(body: str):
    return p.parse_ptr_text(HEAD + body + "Filing ID #20099990\n")


def test_split_spouse_over_label_is_joined_verbatim():
    res = parse("SP Demo Widgets Inc. (DWGT) [ST] S 03/02/2026 03/20/2026 Spouse/DC Over\n$1,000,000\nF S: New\n"
                "Demo Rail Corp (DRLC) [ST] P 03/03/2026 03/20/2026 Over\n$50,000,000\nF S: New\n")
    assert res.issues == []
    assert [r["amount_range_label"] for r in res.rows] == ["Spouse/DC Over $1,000,000", "Over $50,000,000"]
    assert [p.label_range(r["amount_range_label"]) for r in res.rows] == [(None, None), (None, None)]  # "Over": aralık uydurulmaz
    assert res.rows[0]["owner"] == "spouse" and res.rows[0]["ticker"] == "DWGT"


def test_unfinished_over_label_is_an_issue_and_words_are_not_labels():
    res = parse("Demo Rail Corp (DRLC) [ST] P 03/03/2026 03/20/2026 Spouse/DC Over\nF S: New\n"
                "Demo Bank (DBNK) [ST] S 03/04/2026 03/20/2026 Overseas $1,001\n")
    assert res.rows == []
    assert res.issues == ["satır 1: tutar aralığı eksik ('Spouse/DC Over')",
                          "satır 2: tutar biçimi tanınmadı ('Overseas $1,001')"]


def test_one_line_labels_still_work():
    res = parse("Demo Rail Corp (DRLC) [ST] P 03/03/2026 03/20/2026 Spouse/DC Over $1,000,000\nF S: New\n")
    assert res.issues == [] and res.rows[0]["amount_range_label"] == "Spouse/DC Over $1,000,000"


def _filing(db, doc, notes, version=p.PARSER_VERSION):
    db.add(CongressFiling(chamber="house", source_doc_id=doc, filing_type_code="P", filing_type="ptr", member_first_name="Test",
                          member_last_name="Demo", state_district="ZZ01", filing_year=2026, filed_date=date(2026, 4, 1),
                          index_file="2026FD.zip", document_url=f"{p.PDF_URL_PREFIX}2026/{doc}.pdf",
                          retrieved_at=datetime(2026, 12, 8), parser_version=version, parse_notes=notes,
                          parse_status="needs_manual_review", document_format="electronic_pdf"))


def test_reparse_split_over_requeues_only_those_filings(session_factory):
    with session_factory() as db:
        _filing(db, "20099991", "8 satır ayrıştırıldı; elle kontrol: satır 4: tutar biçimi tanınmadı ('Spouse/DC Over')")
        _filing(db, "20099992", "0 satır ayrıştırıldı; elle kontrol: satır 1: tutar biçimi tanınmadı ('Over')")
        _filing(db, "20099993", "1 satır ayrıştırıldı; elle kontrol: satır 2: tutar biçimi tanınmadı ('$67.61')")
        _filing(db, "20099994", "elle kontrol: tutar biçimi tanınmadı ('Over')", version="m10.32-old-1")
        db.commit()
        assert b.count_split_over(db) == 2 and b.reset_split_over(db) == 2
        db.commit()
        assert sorted(f.source_doc_id for f in p.HousePtrPdfAdapter(True, None, 10).pending(db)) == ["20099991", "20099992"]
