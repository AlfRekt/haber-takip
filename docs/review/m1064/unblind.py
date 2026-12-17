"""M10.64: kör notları (labels/ratings.md) anahtarla (key/key.json) birleştirir; oranlar + Wilson %95 GA.
Tekrar kuralı (M10.56 rubriği): gösterilen öğe başka bir GÖSTERİLEN öğenin açık tekrarıysa C, kısmi tekrarsa en iyi B."""
import json, math, re, sys
from collections import Counter
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).parent
key = json.loads((HERE / "key" / "key.json").read_text(encoding="utf-8"))
rows = {}
for line in (HERE / "labels" / "ratings.md").read_text(encoding="utf-8").splitlines():
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    if len(cells) >= 5 and re.fullmatch(r"L\d{3}", cells[0]):
        rows[cells[0]] = dict(grade=cells[1].strip("* ").upper()[:1], crit=cells[2], rep=cells[3], why=cells[4])
missing = sorted(set(key) - set(rows)); assert not missing, f"notsuz öğe: {missing}"

def final(iid):
    """Gösterilen öğede tekrar kuralını uygula; çıkarılan öğe için ham not."""
    g = rows[iid]["grade"]; k = key[iid]
    if k["status"] != "shown":
        return g
    for ref in re.findall(r"~?L\d{3}", rows[iid]["rep"]):
        other = key.get(ref.lstrip("~"))
        if other and other["status"] == "shown" and other["analysis_id"] == k["analysis_id"]:
            g = max(g, "B" if ref.startswith("~") else "C")  # 'A'<'B'<'C'
    return g

def wilson(x, n, z=1.96):
    if not n: return (0, 0)
    p = x / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0, c - h), min(1, c + h))

def table(name, ids, use_final=True):
    g = Counter(final(i) if use_final else rows[i]["grade"] for i in ids); n = len(ids)
    cells = []
    for x in "ABC":
        lo, hi = wilson(g[x], n)
        cells.append(f"{g[x]} (%{100*g[x]/n:.0f}; GA %{100*lo:.0f}–%{100*hi:.0f})" if n else "0")
    print(f"| {name} | {n} | " + " | ".join(cells) + " |")

NEWK = ("inference", "scenario_positive", "scenario_negative")
shown = [i for i in key if key[i]["status"] == "shown"]
removed = [i for i in key if key[i]["status"] == "removed"]
guarded = lambda i: key[i]["analysis_id"] >= 42  # #41 korumalardan önce (kayıttaki çıkarma gerekçeleri)
print("| Küme | n | A | B | C |\n|---|---|---|---|---|")
table("Gösterilen, çıkarım+senaryo (lab ile kıyas)", [i for i in shown if key[i]["kind"] in NEWK])
table("— korumalı (#42–#50)", [i for i in shown if key[i]["kind"] in NEWK and guarded(i)])
table("— korumasız (#41)", [i for i in shown if key[i]["kind"] in NEWK and not guarded(i)])
table("Gösterilen, diğer yorumlar (why/affected/mechanism)", [i for i in shown if key[i]["kind"] in ("why_it_matters", "affected", "mechanism")])
table("Gösterilen, tahmin gerekçesi", [i for i in shown if key[i]["kind"] == "prediction"])
table("Gösterilen, tümü", shown)
table("Çıkarılan (ham not, tekrar kuralı yok)", removed, use_final=False)

def guard(i):
    r = key[i].get("reason", "")
    for code, pat in (("similar", "büyük ölçüde aynı"), ("vague", "yalnız 'etkileyebilir'"), ("polarity", "senaryo")):
        if pat in r: return code
    return "eski (M10.53/55)"
print("\nÇıkarılanlar koruma türüne göre (ham not):")
for code in sorted({guard(i) for i in removed}):
    ids = [i for i in removed if guard(i) == code]
    print(f"- {code}: n={len(ids)} " + str(dict(Counter(rows[i]['grade'] for i in ids))))
print("\nYanlış çıkarılan adaylar (çıkarılan, not A/B; similar için tekrar sütunu da bakılmalı):")
for i in removed:
    if rows[i]["grade"] in "AB":
        print(f"- {i} #{key[i]['analysis_id']} [{guard(i)}] {rows[i]['grade']} tekrar={rows[i]['rep']} «{key[i]['text']}» — {rows[i]['why']}")
print("\nGösterilen C öğeleri (korumanın kaçırdıkları):")
for i in shown:
    if final(i) == "C":
        print(f"- {i} #{key[i]['analysis_id']} {key[i]['kind']} ölçüt={rows[i]['crit']} tekrar={rows[i]['rep']} «{key[i]['text'][:110]}» — {rows[i]['why']}")
print("\nC ölçüt dağılımı (gösterilen):", dict(Counter(c for i in shown if final(i) == "C" for c in re.findall(r"[1-5]", rows[i]["crit"]) or ["tekrar"])))
