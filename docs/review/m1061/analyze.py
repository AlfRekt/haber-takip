"""M10.61 analiz (salt okunur): kör etiketler + anahtar + mevcut classify_source.
Kullanım: python docs/review/m1061/analyze.py backend/haber_takip.db"""
import json, math, re, sqlite3, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, "backend")
from app.ingestion.classify import classify_source

d = Path(__file__).parent
key = json.loads((d / "key" / "blind_key.json").read_text(encoding="utf-8"))
pop = json.loads((d / "population.json").read_text(encoding="utf-8"))
labels = {}
for line in (d / "labels" / "blind_labels.md").read_text(encoding="utf-8").splitlines():
    m = re.match(r"\|\s*(U\d{3})\s*\|\s*`?([^|`]+?)`?\s*\|\s*([^|]+?)\s*\|", line)
    if m:
        labels[m[1]] = (m[2].strip(), m[3].strip())
assert set(labels) == set(key), (len(labels), set(key) - set(labels))

def wilson(k, n, z=1.96):
    if n == 0:
        return (0, 0)
    p = k / n; c = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    m = (p + z * z / (2 * n)) / (1 + z * z / n)
    return (max(0, m - c), min(1, m + c))

# Tabakalı oran tahmini (ağırlık = tabaka payı), Wilson ile basit GA + tabakalı SE.
W = {tuple(k.split("/")): v / pop["snapshot_count"] for k, v in pop["strata"].items()}
by = defaultdict(list)
for iid, k in key.items():
    by[(k["window"], k["stype"])].append(labels[iid][0])
N = pop["snapshot_count"]

def strat(pred):
    p = sum(W[s] * sum(map(pred, v)) / len(v) for s, v in by.items())
    var = sum(W[s] ** 2 * (lambda q: q * (1 - q))(sum(map(pred, v)) / len(v)) / max(len(v) - 1, 1) for s, v in by.items())
    k = sum(sum(map(pred, v)) for v in by.values())
    lo, hi = wilson(k, 100)
    return k, p, max(0, p - 1.96 * math.sqrt(var)), min(1, p + 1.96 * math.sqrt(var)), lo, hi

top = lambda l: l.split(":")[0]
rows = [("Gerçek olay (türlü + türsüz)", lambda l: top(l) in ("event", "event_no_type")),
        ("  türlü (event)", lambda l: top(l) == "event"), ("  türsüz (event_no_type)", lambda l: top(l) == "event_no_type"),
        ("Olay değil", lambda l: top(l) == "not_event"), ("Karar verilemez", lambda l: top(l) == "undecidable")]
print(f"N evren={N}")
for name, f in rows:
    k, p, lo, hi, wl, wh = strat(f)
    print(f"{name}: {k}/100 | tabakalı %{p*100:.1f} (GA %{lo*100:.1f}–%{hi*100:.1f}) ≈ {p*N:.0f} olay ({lo*N:.0f}–{hi*N:.0f}) | Wilson %{wl*100:.1f}–%{wh*100:.1f}")
print("etiket dağılımı:", Counter(l for l, _ in labels.values()).most_common())
print("not_event alt tür:", Counter(l.split(":")[1] for l, _ in labels.values() if top(l) == "not_event").most_common())
print("event tür:", Counter(l.split(":")[1] for l, _ in labels.values() if top(l) == "event").most_common())
print("event_no_type:", [l.split(":", 1)[1] for l, _ in labels.values() if top(l) == "event_no_type"])
print("güven:", Counter(c for _, c in labels.values()).most_common())
for s, v in sorted(by.items()):
    print("tabaka", s, len(v), Counter(map(top, v)).most_common())
for w in ("last7", "before"):
    v = [labels[i][0] for i, k in key.items() if k["window"] == w]
    print("pencere", w, len(v), Counter(map(top, v)).most_common())
# Mevcut kurallarla sınıflama
db = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True)
caught, missed = Counter(), defaultdict(list)
for iid, k in sorted(key.items()):
    eid = k["event_id"]
    title, cur = db.execute("select title,event_type from events where id=?", (eid,)).fetchone()
    ss = db.execute("select publisher,source_type from source_articles where event_id=?", (eid,)).fetchall()
    pubs, sts = {p for p, _ in ss}, {s for _, s in ss}
    cls = classify_source(title, pubs.pop() if len(pubs) == 1 else None, sts.pop() if len(sts) == 1 else None)
    lab = labels[iid][0]
    got = cls.event_type or ""
    caught[(top(lab), "rule:" + (got or "none"))] += 1
    if not got:
        missed[lab].append((iid, eid, cur, title[:90]))
    else:
        print("KURAL VERİYOR", iid, eid, "şu an:", repr(cur), "kural:", got, "etiket:", lab, title[:80])
print("etiket × kural:", sorted(caught.items()))
for lab, v in sorted(missed.items(), key=lambda x: -len(x[1])):
    print(f"\n# {lab} ({len(v)})")
    for x in v:
        print("  ", *x)
