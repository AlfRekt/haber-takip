"""M10.63b ön koşul denemesi (salt okunur; model çağrılmaz). Ayar kümesi = M10.63 dev + test + V (128 etiketli uygun öğe) ve
canlı kuru çalıştırma sonuçları. Kalıp başına: etiketli öğelerde (olay / olay değil) eşleşme, model kayıplarının korunup
korunmadığı, canlı 254 adaydan kaçı filtre dışına çıkar. Kullanım: python docs/review/m1063/exp_b.py"""
import json, re, sys
from pathlib import Path

sys.path.insert(0, "backend")
from app.ingestion.classify import PRICE_MOVE_HEADLINE, STATEMENT_HEADLINE, straighten_quotes

h = Path(__file__).parent
gold = {r["event_id"]: r["gold"] for s in ("dev", "test") for r in json.load(open(h / "split.json", encoding="utf-8"))[s]}
gold |= {r["event_id"]: r["gold"] for r in json.load(open(h / "v_gold.json", encoding="utf-8"))["blind"]}
res = {}
for f in ("dev_v1", "test_v1", "blind_v1"):
    for l in open(h / f"{f}.jsonl", encoding="utf-8"):
        r = json.loads(l)
        res[r["event_id"]] = r
live = [json.loads(l) for l in open(h / "live_dry.jsonl", encoding="utf-8")]
for name, pat in (("price_move", PRICE_MOVE_HEADLINE), ("statement", STATEMENT_HEADLINE)):
    hit = [i for i in gold if pat.search(straighten_quotes(res[i]["title"]))]
    ev = [i for i in hit if gold[i] == "event"]
    lost = [i for i in ev if res[i]["would_demote"]]
    ne_demoted = [i for i in hit if gold[i] == "not_event" and res[i]["would_demote"]]
    lv = [r for r in live if r["would_demote"] and pat.search(straighten_quotes(r["title"]))]
    print(f"## {name}: etiketli eşleşme {len(hit)} (olay {len(ev)}, olay değil {len(hit) - len(ev)}); korunan model kaybı "
          f"{len(lost)} {lost}; kaybedilen doğru belge {len(ne_demoted)}; canlı adaydan çıkan {len(lv)}")
    for i in hit:
        print(f"   {gold[i]:9} {res[i]['label']:9} #{i} {res[i]['title'][:95]}")
