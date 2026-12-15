"""M10.55 özet: m1055_eval.py çıktılarını karşılaştırır. Kullanım (backend/ içinden): python summ.py <a.json> <b.json> ..."""
import collections, json, re, statistics, sys

HEDGE_PRED = re.compile(r"\w*(?:a|e)bil(?:ir|ecek)\w*|olabilir|olası|muhtemel")
for path in sys.argv[1:]:
    d = json.load(open(path, encoding="utf-8"))
    ok = [r for r in d if "draft" in r]
    raw_k, kept_k, codes = collections.Counter(), collections.Counter(), collections.Counter()
    for r in ok:
        raw_k.update(i["kind"] for i in r["draft"]["interpretations"])
        kept_k.update(i["kind"] for i in r["kept_interps"])
        codes.update(f"{x['layer']}:{x['code']}" for x in r["removed"])
    secs = [r["seconds"] for r in ok]
    raw_pred = sum(len((r["draft"].get("prediction") or {}).get("items", [])) for r in ok)
    print(f"== {path}  (prompt {ok[0]['prompt_version'] if ok else '?'})")
    print(f" errors {len(d) - len(ok)}; empty interp {sum(not r['kept_interps'] for r in ok)}/{len(ok)}; empty pred {sum(not r['kept_pred'] for r in ok)}/{len(ok)}")
    print(f" interps raw {sum(raw_k.values())} -> kept {sum(kept_k.values())}; pred raw {raw_pred} -> kept {sum(len(r['kept_pred']) for r in ok)}")
    print(f" hedged kept pred rationale {sum(bool(HEDGE_PRED.search(p['rationale'])) for r in ok for p in r['kept_pred'])}")
    print(f" kinds raw {dict(raw_k)}\n kinds kept {dict(kept_k)}")
    print(f" removed {dict(sorted(codes.items()))}")
    print(f" seconds median {statistics.median(secs):.1f} max {max(secs):.1f}")
    print(" per event:", " ".join(f"#{r['event_id']}:{'P' if r['kept_pred'] else '-'}Y{len(r['kept_interps'])}" for r in ok))
