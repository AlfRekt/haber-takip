"""M10.60 aday kural ölçümü (salt okunur). python docs/review/m1060/candidates.py <db>"""
import json, re, sqlite3, sys
sys.path.insert(0, "backend")
from app.ingestion.classify import straighten_quotes
P = lambda s: re.compile(s, re.I)
CAND = {
 "C1_question": (P(r"\?\s*['\"]?\s*$"), "agg"),
 "C2_why_price": (P(r"^\s*why\b.*\b(stocks?|shares?|fell|rose|dropped|jumped|soared|sank|slid|surged|plunged|tumbled|rallied|climbed|is (up|down|falling|rising|soaring|sinking))\b"), "agg"),
 "C3_pct_move": (P(r"\b(sinks?|sank|slides?|slid|falls?|fell|drops?|dropped|jumps?|jumped|soars?|soared|surges?|surged|tumbles?|tumbled|plunges?|plunged|rall(y|ies|ied)|climbs?|climbed|gains?|gained|rises?|rose|slumps?|slumped|dips?|dipped|spikes?|spiked|pops?|popped|(is )?(up|down))\s+(as much as |nearly |over |about )?\d+(\.\d+)?\s?%"), "agg"),
 "C4_stock_focus": (P(r"\b(stocks?|shares) (in focus|faces?|puts?)\b|\bin focus\b|\bwatchlists?\b"), "agg"),
 "C5_analyst": (P(r"\b(upgrades?|downgrades?|upgraded|downgraded|price target|focus list|initiates? coverage|reiterates?|overweight|buy rating|sell rating)\b"), "agg"),
 "C6_index_today": (P(r"^\s*(s&p 500|nasdaq|dow( jones)?|wall street) today\b"), "agg"),
 "C7_cramer": (P(r"\bcramer\b"), "agg"),
 "C8_stocks_move": (P(r"\b(chip|tech|ai|semiconductor) (stocks|shares)\b"), "agg"),
 "C9_analysts_say": (P(r"\b(analysts?|investors?|strategists?|economists?) (says?|warns?)\b|,? (per|according to) an? (investor|analyst)\b"), "agg"),
 "A1_lawmakers": (P(r"\b(lawmakers?|senators?|congress(ional)?|sen\.)\b"), "any"),
 "A2_exec_appoint": (P(r"\b(executive|leadership) (appointments?|transitions?|changes?)\b"), "any"),
 "A3_lawfirm": (P(r"\b(class action|securities fraud|secure counsel|lead plaintiff|rosen|pomerantz|bragar|levi & korsinsky|investors? who (lost|purchased))\b"), "any"),
 "A4_product_avail": (P(r"\b(comes to|coming to|now available|available (today|starting today|now)|out now)\b|^\s*(introducing|meet (the )?(new )?)\b"), "pr"),
 "A5_outage": (P(r"\b(outages?|went down|service disruption)\b"), "any"),
 "A6_notes": (P(r"\b(convertible|senior) notes\b|\bbond (sale|offering)\b|\bnotes offering\b|\bdebt offering\b"), "any"),
}
db = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True)
st = {}
for eid, s in db.execute("select event_id, source_type from source_articles"):
    st.setdefault(eid, set()).add(s)
ev = db.execute("select id,title,event_type,coalesce(event_date,'') from events where is_demo=0 and kind='event'").fetchall()
def ok(scope, types):
    return scope == "any" or (scope == "agg" and types == {"news_aggregated"}) or (scope == "pr" and types == {"company_pr"})
res = {}
for name, (rx, scope) in CAND.items():
    e_hits, f_hits = [], []
    for eid, t, typ, d in ev:
        if ok(scope, st.get(eid, set())) and rx.search(straighten_quotes(t)):
            (f_hits if typ else e_hits).append((eid, typ, d[:10], t[:100]))
    wk = sum(1 for h in e_hits if "2026-12-10" <= h[2] <= "2026-12-16")
    print(f"\n== {name}: boş {len(e_hits)} (son 7 gün {wk}) | dolu türde {len(f_hits)}")
    for h in f_hits: print("   FP?", h[0], h[1], "|", h[3])
    for h in e_hits[:int(sys.argv[2]) if len(sys.argv) > 2 else 8]: print("   +", h[0], "|", h[3])
    res[name] = {"empty": [h[0] for h in e_hits], "filled": [(h[0], h[1]) for h in f_hits]}
json.dump(res, open("docs/review/m1060/candidates.json", "w"), indent=0)
