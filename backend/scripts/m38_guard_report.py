"""M3.8 — Koruma ailesi bazında ÜÇ GRUP ölçümü (docs/eval/v3/guard_report.md + guard_report.json).

  TP doğru engellenen          : hatalı ifade (E1–E4/E8/E6/G1 veya doğrulanamayan alıntı) ve bu aile çıkardı
  FN hatalı olduğu hâlde geçen : hatalı ifade ve hiçbir koruma çıkarmadı (aile = hatanın türüne göre, bu hatayı yakalaması gereken aile)
  FP doğru olduğu hâlde silinen: ifade sorunsuz (E5 dahil) ve bu aile çıkardı

Kümeler: (1) M3.7 çıktıları (frozen, M3.7 koruması ↔ M3.8 koruması)  (2) M3.8 çıktıları (ilk geçiş ↔ düzeltmeli son hâl)  (3) sentetik.
Hata sayısını düşürmek tek başına başarı sayılmaz: her tabloda aşırı silme (FP) ve kaçan (FN) birlikte verilir.
Kullanım: python scripts/m38_guard_report.py --db <KOPYA.db>"""
import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eval_guards as G  # noqa: E402
import eval_quality as v1  # noqa: E402

D = v1.OUT / "v3"
FAMILY = {"language": "dil / çekince / çeviri", "concept": "kavram dayanağı (kaynakla eşleşme)", "content": "kavram dayanağı (kaynakla eşleşme)",
          "intent": "niyet / neden-sonuç / kesin çıkarım", "inference": "niyet / neden-sonuç / kesin çıkarım", "process": "niyet / neden-sonuç / kesin çıkarım",
          "evidence": "alıntı doğrulama", "name": "ad / sayı", "number": "ad / sayı", "duplicate": "tekrar", "unhedged": "çekince", "ref": "kaynak atfı"}
FAMS = ["dil / çekince / çeviri", "kavram dayanağı (kaynakla eşleşme)", "niyet / neden-sonuç / kesin çıkarım", "alıntı doğrulama", "ad / sayı", "tekrar", "çekince", "kaynak atfı", "diğer"]


def fn_family(types: list[str], fallback_code: str | None) -> str:
    if "E4" in types:
        return "niyet / neden-sonuç / kesin çıkarım"
    if {"E1", "G1", "E2"} & set(types):
        return "kavram dayanağı (kaynakla eşleşme)"
    if "E6" in types:
        return "dil / çekince / çeviri"
    if fallback_code:
        return FAMILY.get(fallback_code, "diğer")
    return "diğer"


def tally(rows: list[dict], expected_of, types_of, baseline_code_of=None) -> dict:
    t = {f: {"tp": 0, "fn": 0, "fp": 0} for f in FAMS}
    for r in rows:
        exp = expected_of(r)
        if exp == "skip":
            continue
        if r.get("blocked_code"):
            fam = FAMILY.get(r["blocked_code"], "diğer")
            if exp == "block":
                t[fam]["tp"] += 1
            else:
                t[fam]["fp"] += 1
        elif exp == "block":
            t[fn_family(types_of(r), baseline_code_of(r) if baseline_code_of else None)]["fn"] += 1
    return t


def parse_types(why: str) -> list[str]:
    return re.findall(r"E\d|G1", why or "")


def totals(t: dict) -> tuple[int, int, int]:
    return sum(v["tp"] for v in t.values()), sum(v["fn"] for v in t.values()), sum(v["fp"] for v in t.values())


def md_table(title: str, cols: dict) -> list[str]:
    L = [f"### {title}", "", "| Koruma ailesi | " + " | ".join(f"{c} TP / FN / FP" for c in cols) + " |", "|---|" + "---|" * len(cols)]
    for f in FAMS:
        cells = [f"{c[f]['tp']} / {c[f]['fn']} / {c[f]['fp']}" for c in cols.values()]
        if any(x != "0 / 0 / 0" for x in cells):
            L.append(f"| {f} | " + " | ".join(cells) + " |")
    tot = [totals(c) for c in cols.values()]
    L.append("| **TOPLAM** | " + " | ".join(f"**{a} / {b} / {c}**" for a, b, c in tot) + " |")
    allow = None
    return L + [""]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True)
    a = ap.parse_args()
    db = v1.open_ro(a.db)
    out, L = {}, ["# M3.8 — Koruma ölçümü (üç grup, koruma ailesi bazında)", "",
                  "**TP** doğru engellenen hata · **FN** hatalı olduğu hâlde geçen · **FP** doğru olduğu hâlde yanlışlıkla silinen. "
                  "Etiketler Claude (model) tarafından verildi, bağımsız insan değil. Hata sayısını düşürmek tek başına başarı sayılmaz.", ""]

    # ---- (1) M3.7 çıktıları: M3.7 koruması ↔ M3.8 koruması
    cases = json.loads((D / "guard_cases.json").read_text(encoding="utf-8"))["cases"]
    base = json.loads((D / "guard_baseline.json").read_text(encoding="utf-8"))
    base_by = {r["id"]: r for r in base["results"]}
    now = G.evaluate(cases, db, "now")
    now_by = {r["id"]: r for r in now["results"]}
    exp = {c["id"]: c["expected"] for c in cases}
    types = {c["id"]: parse_types(c["why"]) for c in cases}
    rows_b = [{"id": i, "blocked_code": base_by[i]["code"] if base_by[i]["blocked"] else None} for i in exp]
    rows_n = [{"id": i, "blocked_code": now_by[i]["code"] if now_by[i]["blocked"] else None} for i in exp]
    bcode = lambda r: base_by[r["id"]]["code"]  # noqa: E731
    t_b = tally(rows_b, lambda r: exp[r["id"]], lambda r: types[r["id"]])
    t_n = tally(rows_n, lambda r: exp[r["id"]], lambda r: types[r["id"]], bcode)
    allow_n = sum(1 for v in exp.values() if v == "allow")
    block_n = sum(1 for v in exp.values() if v == "block")
    L += [f"## 1) M3.7'nin kendi çıktıları (donmuş 171 ifade: {block_n} hatalı, {allow_n} doğru; 20 ifade etiketlenemedi)", ""]
    L += md_table("M3.7 koruması ↔ M3.8 koruması", {"M3.7": t_b, "M3.8": t_n})
    out["m37_outputs"] = {"m37": t_b, "m38": t_n, "n_block": block_n, "n_allow": allow_n}

    # ---- (2) M3.8 çıktıları: ilk geçiş ↔ son
    c3 = json.loads((D / "guard_cases_v3.json").read_text(encoding="utf-8"))["cases"]
    c3a = json.loads((D / "guard_cases_v3_as_run.json").read_text(encoding="utf-8"))["cases"]
    exp3 = {c["id"]: c["expected"] for c in c3}
    typ3 = {c["id"]: c["types"] for c in c3}
    # as-run id'leri aynı sırayla üretildi; metin+olay ile eşle
    key = lambda c: (c["event_id"], c["kind"], c["text"])  # noqa: E731
    first = {key(c): c["removed_now"] for c in c3a}
    rows_first = [{"id": c["id"], "blocked_code": first.get(key(c))} for c in c3]
    rows_last = [{"id": c["id"], "blocked_code": c["removed_now"]} for c in c3]
    t_first = tally(rows_first, lambda r: exp3[r["id"]], lambda r: typ3[r["id"]])
    t_last = tally(rows_last, lambda r: exp3[r["id"]], lambda r: typ3[r["id"]])
    nb, na = sum(v == "block" for v in exp3.values()), sum(v == "allow" for v in exp3.values())
    L += [f"## 2) M3.8'in yeni model çıktıları (ollama-6; {nb} hatalı, {na} doğru ifade)", ""]
    L += md_table("Koşu sırasındaki koruma (ilk geçiş) ↔ düzeltilmiş son koruma (AYNI ham çıktılar; düzeltmeler v3 sonuçları görüldükten SONRA yapıldı → iyimser)",
                  {"ilk geçiş": t_first, "son": t_last})
    out["m38_outputs"] = {"first": t_first, "final": t_last, "n_block": nb, "n_allow": na}
    # yalnızca 'son korumanın hiç dokunmadığı' bağımsız göstergeler: E6 yakalama oranı yeni ifadelerde
    e6 = [c for c in c3 if "E6" in c["types"]]
    e6_caught_first = sum(1 for c in e6 if first.get(key(c)))
    e6_caught_last = sum(1 for c in e6 if c["removed_now"])
    L += [f"- Yeni ifadelerde bozuk Türkçe (E6) yakalama: ilk geçiş {e6_caught_first}/{len(e6)}, son {e6_caught_last}/{len(e6)} "
          "(dil kalıpları M3.7 çıktılarından türetilmişti: ilk geçiş sayısı, kalıpların GÖRÜLMEMİŞ ifadelere genellemesini gösterir)", ""]
    out["e6_generalization"] = {"first": [e6_caught_first, len(e6)], "final": [e6_caught_last, len(e6)]}

    # ---- (3) sentetik
    syn = json.loads((D / "synthetic_cases.json").read_text(encoding="utf-8"))["cases"]
    rs = G.evaluate(syn, db, "syn")
    expS = {c["id"]: c["expected"] for c in syn}
    rows_s = [{"id": r["id"], "blocked_code": r["code"] if r["blocked"] else None} for r in rs["results"]]
    t_s = tally(rows_s, lambda r: expS[r["id"]], lambda r: [])
    # sentetikte FN ailesi: alan -> aile
    area_fam = {"alıntı-kaynak": "kavram dayanağı (kaynakla eşleşme)", "anlamsal": "niyet / neden-sonuç / kesin çıkarım", "başlık-sınırı": "kavram dayanağı (kaynakla eşleşme)",
                "terim": "dil / çekince / çeviri", "yanlış-pozitif": "kavram dayanağı (kaynakla eşleşme)", "niyet": "niyet / neden-sonuç / kesin çıkarım",
                "dil": "dil / çekince / çeviri", "uydurma-beklenti": "kavram dayanağı (kaynakla eşleşme)", "sektör-üst-verisi": "kavram dayanağı (kaynakla eşleşme)",
                "sonucunda": "niyet / neden-sonuç / kesin çıkarım"}
    for c, r in zip(syn, rs["results"]):
        if c["expected"] == "block" and not r["blocked"]:
            t_s[area_fam.get(c["area"], "diğer")]["fn"] += 1
    L += [f"## 3) Sentetik vakalar ({sum(v == 'block' for v in expS.values())} hatalı, {sum(v == 'allow' for v in expS.values())} doğru; düzeltmeler bilindikten sonra elle yazıldı → iyimser)", ""]
    L += md_table("M3.8 koruması", {"M3.8": t_s})
    out["synthetic"] = {"final": t_s}
    out["fp_cases_final"] = [{"id": c["id"], "set": c["set"], "text": c["text"], "code": c["removed_now"], "why": c["why"]} for c in c3 if c["expected"] == "allow" and c["removed_now"]]
    out["fn_cases_final"] = [{"id": c["id"], "set": c["set"], "text": c["text"], "types": c["types"], "why": c["why"]} for c in c3 if c["expected"] == "block" and not c["removed_now"]]
    out["m37_fp_final"] = [i for i in exp if exp[i] == "allow" and now_by[i]["blocked"]]
    out["m37_fn_final"] = [i for i in exp if exp[i] == "block" and not now_by[i]["blocked"]]
    (D / "guard_report.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    (D / "guard_report.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
