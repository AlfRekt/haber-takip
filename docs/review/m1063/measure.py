"""M10.63 ölçüm (salt okunur). Kullanım: python docs/review/m1063/measure.py <split.json|v_gold.json> <küme> <sonuç.jsonl>
Altın etiket: event / not_event. Karar = yüksek güvenli not_event → "belgeye döner"; gerisi olay kalır (önerilen eşik).
`--system`: uygun olmayan öğe (ön koşul/kural dışı) olay kalır; sistemin tamamı ölçülür (M10.63b).
Ayrıca ham etiketlere göre (her not_event) ölçü verilir. En pahalı hata (gerçek olaya "olay değil") tek tek listelenir."""
import json, math, sys


def wilson(k, n, z=1.96):
    if not n:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def pct(k, n):
    lo, hi = wilson(k, n)
    return f"{k}/{n} = %{100 * k / n:.0f} (GA %{100 * lo:.0f}–%{100 * hi:.0f})" if n else f"{k}/0"



if __name__ == "__main__":
    if "--system" in sys.argv:
        sys.argv.remove("--system")
        SYSTEM = True
    else:
        SYSTEM = False
    rows = {r["event_id"]: r for r in json.load(open(sys.argv[1], encoding="utf-8"))[sys.argv[2]]}
    res = {r["event_id"]: r for r in map(json.loads, open(sys.argv[3], encoding="utf-8")) if r["event_id"] in rows}
    for r in res.values():
        r["would_demote"] = r["would_demote"] and (r["eligible"] or not SYSTEM)
        r["label"] = r["label"] if (r["eligible"] or not SYSTEM) else "excluded"
    assert set(res) == set(rows), f"eksik sonuç: {set(rows) - set(res)}"
    for name, pred in (("eşik: yalnız yüksek güvenli not_event", lambda r: r["would_demote"]),
                       ("ham: her not_event", lambda r: r["label"] == "not_event")):
        tp = sum(pred(res[i]) and rows[i]["gold"] == "not_event" for i in rows)
        fp = [i for i in rows if pred(res[i]) and rows[i]["gold"] == "event"]
        pos = sum(rows[i]["gold"] == "not_event" for i in rows)
        ev = len(rows) - pos
        print(f"## {name}")
        print(f"  kesinlik (belgeye dönenlerin gerçekten olay olmaması): {pct(tp, tp + len(fp))}")
        print(f"  duyarlılık (olay olmayanları bulma): {pct(tp, pos)}")
        print(f"  gerçek olayı 'olay değil' deme: {pct(len(fp), ev)}")
        for i in fp:
            r = res[i]
            print(f"    #{i} {rows[i].get('iid', '')} [{r['label']}/{r['confidence']}] {r['title'][:90]} — {r['reason'][:100]}")
    n = len(rows)
    print(f"unsure: {pct(sum(r['label'] == 'unsure' for r in res.values()), n)}")
    print(f"süre: ortalama {sum(r['seconds'] for r in res.values()) / n:.2f} sn/öğe, en uzun {max(r['seconds'] for r in res.values()):.2f} sn")
    print("kaçan olay-değiller (olay kaldı):")
    for i in rows:
        if rows[i]["gold"] == "not_event" and not res[i]["would_demote"]:
            r = res[i]
            print(f"    #{i} [{r['label']}/{r['confidence']}] {r['title'][:90]}")
