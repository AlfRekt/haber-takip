import json, re, sys, statistics as st
from collections import Counter, defaultdict
sys.stdout.reconfigure(encoding="utf-8")
R = json.load(open(sys.argv[1], encoding="utf-8"))
def cat(r):
    if r["layer"] == "prediction":
        m = r["reason"]
        if m.startswith("Kalite"):
            return "pred:kalite:" + ("çelişki" if "çelişiyor" in m else "liste" if "liste" in m else "yer adı" if "ülke" in m else "diğer")
        return "pred:" + ("dil" if "dil denetimi" in m else "kavram" if "kavram" in m else "özel isim" if "özel isim" in m else "sayı" if "sayı" in m else "varlık" if "varlık" in m else "gövde/diğer")
    return f"{r['layer']}:{r['code']}"
BAD = {"olası olarak": r"olas[ıi]\s+olarak", "sabit tut": r"sabit\s+tut", "niyet/amaç sözcüğü": r"amac[ıi]yla|hedefl|niyet|strateji"}
for p in ("old", "new"):
    rs = [r for r in R if r["prompt"] == p]; ok = [r for r in rs if "error" not in r]
    c = Counter(cat(x) for r in ok for x in r["removed"])
    raw = " ".join(t for r in ok for t in r["raw_interps"] + [d["rationale"] + " " + d["counter"] for d in r["raw_pred"]])
    print(f"== {p}: koşu {len(rs)}, hata {len(rs)-len(ok)} {[r['error'][:80] for r in rs if 'error' in r]}")
    print(f"  boş tahmin {sum(not r['kept_pred'] for r in ok)}/{len(ok)}  boş yorum {sum(not r['kept_interps'] for r in ok)}/{len(ok)}")
    print(f"  yorum ham/kalan {sum(len(r['raw_interps']) for r in ok)}/{sum(len(r['kept_interps']) for r in ok)}  tahmin ham/kalan {sum(len(r['raw_pred']) for r in ok)}/{sum(len(r['kept_pred']) for r in ok)}")
    print(f"  süre medyan {st.median(r['seconds'] for r in ok):.1f} sn, en uzun {max(r['seconds'] for r in ok):.1f}, toplam {sum(r['seconds'] for r in ok)/60:.1f} dk")
    print("  çıkarma nedenleri:", dict(c.most_common()))
    print("  ham metinde kalıplar:", {k: len(re.findall(b, raw, re.I)) for k, b in BAD.items()})
print("\n== olay bazında: P=tahmin kaldı, Yn=kalan yorum sayısı (seed0 | seed1)")
by = defaultdict(dict)
for r in R:
    by[r["event_id"]][(r["prompt"], r["seed"])] = "ERR" if "error" in r else f"{'P' if r['kept_pred'] else '-'}Y{len(r['kept_interps'])}"
for e, d in by.items():
    print(f"#{e}: eski {d.get(('old',0))} {d.get(('old',1))} | yeni {d.get(('new',0))} {d.get(('new',1))}")
