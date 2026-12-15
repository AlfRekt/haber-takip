"""M10.41a: Congress trade API returns the verbatim account (`subholding_of_raw`); empty -> null; no merging.

DEMO DATA: fictional member, assets and DocIDs. No network.
"""
from datetime import date

from app.models import CongressTrade

from .test_congress_m54 import filing, get


def add(db, f, idx, account):
    db.add(CongressTrade(filing_id=f.id, row_index=idx, owner="self", owner_inferred=True,
                         asset_name_raw="DEMO Asset (DWGT) [ST]", ticker="DWGT", ticker_source="document",
                         transaction_type_raw="P", transaction_type="purchase", transaction_date=date(2026, 3, 1),
                         amount_range_label="$1,001 - $15,000", extraction_confidence="high", subholding_of_raw=account))


def test_account_verbatim_empty_null_and_two_accounts_two_rows(api, db):
    f = filing(db, "20000041")
    add(db, f, 1, "Demo Brokerage > IRA")
    add(db, f, 2, "Demo Brokerage > Joint Account")  # same trade, other account
    add(db, f, 3, "")
    add(db, f, 4, None)
    db.commit()
    items = sorted(get(api)["items"], key=lambda i: i["id"])
    assert [i["subholding_of_raw"] for i in items] == ["Demo Brokerage > IRA", "Demo Brokerage > Joint Account", None, None]
    assert len({(i["ticker"], i["transaction_date"], i["amount_range_label"]) for i in items[:2]}) == 1  # not merged
