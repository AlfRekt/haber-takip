"""M10.63b seçenek karşılaştırması, AYAR kümesinde (dev + test + V = 128; nihai sayı DEĞİL). Salt okunur.
Kullanım: python docs/review/m1063/compare_b.py   (depo kökünden; tune_p2.jsonl gerekir)
Seçenekler: v1 / v2 istem × fiyat hareketi ön koşulu (zorunlu, kurul) × açıklama ön koşulu."""
import json, sys
from pathlib import Path

sys.path.insert(0, "backend")
sys.path.insert(0, str(Path(__file__).parent))
from app.ingestion.classify import PRICE_MOVE_HEADLINE, STATEMENT_HEADLINE, straighten_quotes
from measure import pct

h = Path(__file__).parent
gold = {r["event_id"]: r["gold"] for s in ("dev", "test") for r in json.load(open(h / "split.json", encoding="utf-8"))[s]}
gold |= {r["event_id"]: r["gold"] for r in json.load(open(h / "v_gold.json", encoding="utf-8"))["blind"]}


def load(*files):
    out = {}
    for f in files:
        for l in open(h / f, encoding="utf-8"):
            r = json.loads(l)
            out[r["event_id"]] = r
    return out


v1, v2 = load("dev_v1.jsonl", "test_v1.jsonl", "blind_v1.jsonl"), load("tune_p2.jsonl")
for name, res, stmt in (("A: v1 + fiyat + açıklama ön koşulu", v1, True), ("B: v2 istem + fiyat ön koşulu", v2, False),
                        ("C: v1 + yalnız fiyat ön koşulu", v1, False), ("D: v2 + fiyat + açıklama ön koşulu", v2, True)):
    def demoted(i):
        t = straighten_quotes(res[i]["title"])
        return (res[i]["would_demote"] and not PRICE_MOVE_HEADLINE.search(t) and not (stmt and STATEMENT_HEADLINE.search(t)))
    d = [i for i in gold if demoted(i)]
    tp = sum(gold[i] == "not_event" for i in d)
    lost = [i for i in d if gold[i] == "event"]
    ne, ev = sum(g == "not_event" for g in gold.values()), sum(g == "event" for g in gold.values())
    print(f"## {name}\n  kesinlik {pct(tp, len(d))}\n  duyarlılık {pct(tp, ne)}\n  gerçek olay kaybı {pct(len(lost), ev)}")
    for i in lost:
        print(f"    #{i} {res[i]['title'][:100]}")
