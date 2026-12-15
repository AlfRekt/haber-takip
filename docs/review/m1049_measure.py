"""M10.49 measurement on the real DB, opened READ-ONLY (sqlite mode=ro). Run from backend/: PYTHONPATH=. ../.venv/Scripts/python ../docs/review/m1049_measure.py"""
from datetime import UTC, date, datetime, time, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from app.routers import events as R
from app.grouping import title_similarity

eng = create_engine("sqlite:///file:haber_takip.db?mode=ro&uri=true")
out = ["M10.49 — Haftalık rapor penceresi ölçümü (gerçek DB, salt okunur: sqlite mode=ro)",
       f"Ölçüm zamanı (UTC): {datetime.now(UTC):%Y-%m-%d %H:%M}. Kural: olay tarihi pencereden en fazla {R.CONTINUING_MAX_DAYS} gün önce + "
       "pencere içinde gerçek yayın zamanlı (published_at_estimated=False) ≥1 kaynak. Varsayılan rapor filtreleri (yalnız canlı, kind=event).", ""]
with Session(eng) as db:
    for end in (date(2026, 12, 15), date(2026, 12, 8)):
        start = end - timedelta(days=6)
        f = R.EventFilters(date_from=start, date_to=end, demo=False)
        before = R._query(db, f)
        cont = R._continuing(db, f)
        out.append(f"== Pencere {start} .. {end}")
        out.append(f"   Önce (yalnız olay tarihi): {len(before)} olay | Sonra: {len(before)} + {len(cont)} ayrı bölümde = {len(before)+len(cont)}")
        s0 = datetime.combine(start, time.min); s1 = datetime.combine(end + timedelta(days=1), time.min)
        for c in cont:
            e = db.get(R.Event, c.id)
            ins = [s for s in e.sources if not s.published_at_estimated and s0 <= s.published_at < s1]
            out.append(f"   + #{c.id} puan {c.importance_score:.0f} | olay tarihi {c.event_date:%Y-%m-%d} | dönemde {c.sources_in_period}/{len(e.sources)} kaynak "
                       f"| son {c.last_source_published_at:%Y-%m-%d %H:%M} | {e.title[:80]}")
            for s in ins:
                sim = title_similarity(e.title, s.title or "")
                flag = ""
                out.append(f"       {s.published_at:%Y-%m-%d %H:%M} {s.publisher[:22]:22} kural={int(s.attached_by_rule)} benzerlik={sim:.2f} | {(s.title or '')[:70]}{flag}")
        out.append("")
open("../docs/review/m1049_window.txt", "w", encoding="utf-8").write("\n".join(out) + "\n")
