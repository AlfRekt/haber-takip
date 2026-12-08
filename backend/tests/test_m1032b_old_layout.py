"""M10.32b: eski House PTR biçimi (metin konumlarından ayrıştırma). Ağsız.

KURGUSAL DEMO: konumlu metin parçaları elle yazılmıştır; adlar, semboller, belge numaraları gerçek değildir. Biçim, canlı
örneklerde gözlenen özellikleri taklit eder: sütun x konumları başlıktan okunur, harfler rastgele büyük/küçük, varlık hücresi
tarih satırıyla aynı y'den başlar, alt alanlar ("F ILING S TATUS", "S UBHOLDING O F", "D ESCRIPTION") alt satırlarda."""
from datetime import date, datetime

import httpx
from sqlalchemy import func, select

from app.ingestion import house_ptr_old as o
from app.ingestion import house_ptr_pdf as p
from app.ingestion.http import HttpClient
from app.ingestion.runner import ProviderReport
from app.models import CongressFiling, CongressTrade
from app.tools import backfill_house_history as b

NOW = datetime(2026, 12, 8, 12, 0)
COLS = {"id": 26, "owner": 62, "asset": 100, "type": 247, "date": 312, "notif": 365, "amount": 430, "cap": 506}


def header(y):
    c = COLS
    return [(c["id"], y, "ID\n"), (c["owner"], y, "Owner "), (c["asset"], y, "Asset "), (c["type"], y, "Transaction "),
            (c["date"], y, "Date\n"), (c["notif"], y, "Notification "), (c["amount"], y, "Amount\n"), (c["cap"], y, "Cap. "),
            (c["type"], y - 11, "Type\n"), (c["notif"], y - 11, "Date\n"), (c["cap"], y - 11, "Gains >\n"), (c["cap"], y - 22, "$200?\n")]


def anchor(y, owner, asset, ttype, d1, d2, amount):
    c = COLS
    runs = [(c["asset"], y, asset), (c["type"], y, ttype), (c["date"], y, d1), (c["notif"], y, d2), (c["amount"], y, amount),
            (c["cap"] + 18, y - 4, "g\n")]
    return ([(c["owner"], y, owner)] if owner else []) + runs


def label(y, *parts):
    return [(COLS["asset"] + 5 * i, y, t) for i, t in enumerate(parts)]


PAGE1 = (
    [(50, 700, "P\n"), (60, 700, "erioDic  t ranSaction  r ePort ")] + header(500)
    + anchor(470, "jT\n", "Demo Widgets Holdings Ord American ", "S (partial)\n", "03/9/2018", "03/12/2018", "$15,001 - ")
    + [(COLS["asset"], 459, "Depositary Shares (dWgT)\n"), (COLS["amount"], 459, "$50,000\n"), (COLS["asset"] + 90, 449, " [sT] ")]
    + label(430, "F\n", "ILING ", " s ", "TATus ", ": ", "New ")
    + label(417, "S\n", "UBHOLdING ", " O ", "F ", ": ", "Demo Brokerage IRA - X1 ")
    + anchor(390, "", "Demo Municipal Bond 2030 ", "P\n", "04/01/2018", "04/02/2018", "$1,001 - $15,000 ")
    + label(373, "F\n", "ILING ", " s ", "TATus ", ": ", "New ")
    + anchor(350, "", "Demo Rail Corp (dRlC)  [ST] ", "s ", "04/03/2018", "04/05/2018", "$100,001 - ")
    + [(COLS["id"], 345, "2000012345\n")]  # amended filings: digits in the ID column do not end the table
)
PAGE2 = (
    header(700)
    + [(COLS["amount"], 670, "$250,000\n")]  # row 3 continues on page 2 (amount upper bound)
    + label(655, "F\n", "ILING ", " s ", "TATus ", ": ", "New ")
    + label(642, "d\n", "ESCRIPTION ", ": ", "Contribution of demo shares held in a long ")
    + [(COLS["date"], 630, "account to a demo fund")]  # full-width description: still the description
    + anchor(600, "SP\n", "Demo Exact Amount Co (DXAC) [ST] ", "P\n", "05/01/2018", "05/02/2018", "$67.61 ")
    + [(COLS["id"], 560, "* For the complete list of asset type abbreviations, pl\n"),
       (COLS["asset"], 540, "Demo text after the table (cert.) 01/01/2018 01/01/2018")]
)
TEXT = ("P\nerioDic  t ranSaction  r ePort\nMember State/District:\nzZ01 t\nranSactionS\nF\nILING  s TATus : New\n"
        "Filing ID #20099901\n")


def test_old_layout_is_detected_only_by_its_label():
    assert o.is_old_format(TEXT) and o.is_old_format("F\nIlINg  S TaTUS : New")
    assert not o.is_old_format("F\x00\x00 S\x00\x00: New\nS\x00\x00\x00 O\x00: Demo") and not o.is_old_format("F S: New")


def test_rows_from_positions():
    res = o.parse_runs([PAGE1, PAGE2], TEXT)
    assert res.filing_ids == {"20099901"} and res.state_district == "ZZ01"
    first, rail = res.rows
    assert first["owner_code_raw"] == "JT" and first["owner"] == "joint" and not first["owner_inferred"]
    assert first["asset_name_raw"] == "Demo Widgets Holdings Ord American Depositary Shares (dWgT) [sT]"  # metin olduğu gibi
    assert (first["ticker"], first["asset_type_code"]) == ("DWGT", "ST")  # yalnız harf büyüklüğü düzeltildi
    assert first["transaction_type"] == "partial_sale" and first["transaction_date"] == date(2018, 3, 9)
    assert first["notified_date"] == date(2018, 3, 12) and first["amount_range_label"] == "$15,001 - $50,000"
    assert first["subholding_of_raw"] == "Demo Brokerage IRA - X1" and first["description_raw"] is None
    assert rail["row_index"] == 3 and rail["ticker"] == "DRLC" and rail["transaction_type"] == "sale"
    assert rail["owner"] == "self" and rail["owner_inferred"] and rail["amount_range_label"] == "$100,001 - $250,000"
    assert rail["description_raw"] == "Contribution of demo shares held in a long account to a demo fund"
    assert res.issues == ["satır 4: tutar biçimi tanınmadı ('$67.61')",  # kesin tutar yazılmış: aralık uydurulmaz
                          "1 satırda varlık türü kodu ([ST] vb.) yok; kurul kararıyla alınmadı"]


def test_missing_header_is_an_issue_not_a_guess():
    res = o.parse_runs([[(100, 400, "Demo Co (DMO) [ST] P 01/02/2018 01/03/2018 $1,001 - $15,000")]], TEXT)
    assert res.rows == [] and "başlığı bulunamadı" in res.issues[0]


def _filing(db, doc="20099901", state="ZZ01", version=None, notes=None, status="not_parsed", fmt=None):
    f = CongressFiling(chamber="house", source_doc_id=doc, filing_type_code="P", filing_type="ptr", member_first_name="Test",
                       member_last_name="Demo", state_district=state, filing_year=2018, filed_date=date(2018, 5, 1),
                       index_file="2018FD.zip", document_url=f"{p.PDF_URL_PREFIX}2018/{doc}.pdf", retrieved_at=NOW,
                       parser_version=version, parse_notes=notes, parse_status=status, document_format=fmt)
    db.add(f)
    db.commit()
    return f


def test_adapter_uses_old_parser_and_versions_stay_out_of_the_queue(session_factory):
    http = HttpClient(transport=httpx.MockTransport(lambda req: httpx.Response(200, content=b"%PDF-1.4 demo")), max_retries=0,
                      sleep=lambda s: None)
    with session_factory() as db:
        f = _filing(db)
        a = p.HousePtrPdfAdapter(True, http, 10, now_fn=lambda: NOW, text_fn=lambda c: TEXT, runs_fn=lambda c: [PAGE1, PAGE2])
        a.collect(db, ProviderReport("house_fd_pdf", "ok"))
        db.refresh(f)
        assert f.parser_version == o.OLD_PARSER_VERSION and f.document_format == "electronic_pdf"
        assert f.parse_status == "needs_manual_review" and "kurul kararıyla alınmadı" in f.parse_notes
        trades = db.scalars(select(CongressTrade).order_by(CongressTrade.row_index)).all()
        assert [(t.ticker, t.amount_min, t.amount_max) for t in trades] == [("DWGT", 15_001, 50_000), ("DRLC", 100_001, 250_000)]
        assert all(t.extraction_confidence == "medium" for t in trades)
        assert p.HousePtrPdfAdapter(True, http, 10).pending(db) == []  # eski biçim sürümü de "güncel" sayılır


def test_identity_mismatch_stores_nothing(session_factory):
    http = HttpClient(transport=httpx.MockTransport(lambda req: httpx.Response(200, content=b"%PDF-1.4 demo")), max_retries=0,
                      sleep=lambda s: None)
    with session_factory() as db:
        f = _filing(db, state="ZZ02")
        p.HousePtrPdfAdapter(True, http, 10, now_fn=lambda: NOW, text_fn=lambda c: TEXT,
                             runs_fn=lambda c: [PAGE1, PAGE2]).collect(db, ProviderReport("house_fd_pdf", "ok"))
        db.refresh(f)
        assert "indeksle eşleşmiyor" in f.parse_notes and db.scalar(select(func.count()).select_from(CongressTrade)) == 0


def test_reparse_old_requeues_only_old_layout_rejections(session_factory):
    note = "0 satır ayrıştırıldı; elle kontrol: belge kimliği indeksle eşleşmiyor (Filing ID [], State/District None)"
    with session_factory() as db:
        target = _filing(db, "20099902", version=p.PARSER_VERSION, notes=note, status="needs_manual_review", fmt="electronic_pdf")
        _filing(db, "20099903", version=p.PARSER_VERSION, notes="1 satır; elle kontrol: tutar", status="needs_manual_review",
                fmt="electronic_pdf")
        _filing(db, "9099904", version=p.PARSER_VERSION, notes="Metin katmanı yok", status="needs_manual_review", fmt="scanned_pdf")
        _filing(db, "20099905", version=o.OLD_PARSER_VERSION, notes=note, status="needs_manual_review", fmt="electronic_pdf")
        assert b.count_old_layout(db) == 1 and b.reset_old_layout(db) == 1
        db.commit()
        assert [x.source_doc_id for x in p.HousePtrPdfAdapter(True, None, 10).pending(db)] == [target.source_doc_id]
