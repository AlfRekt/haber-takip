"""M10.63b istem denemesi (salt okunur DB; model çağrılır, auto_analyze.lock tutulur). Ayar kümesi: dev + test + V (128).
Kullanım (backend/ içinden): python ../docs/review/m1063/exp_prompt.py <çıktı.jsonl>
Aday istem = event-filter-1 + resmî açıklama kuralı. Kazanırsa event_filter.SYSTEM'e taşınır (bu betik yalnız deneme)."""
import json, sys
from pathlib import Path

from app.analysis import event_filter
from app.tools import llm_event_filter

EXTRA = """

Statements: a statement BY a named official, government, regulator, court, lawmaker or the company itself about a concrete
matter (investigation status, testimony, a decision, a policy, an export or trade step, a company action) IS an event, also
when reported as "reportedly". Opinions, predictions or reactions BY commentators, analysts, investors, experts or media
personalities are NOT events."""
event_filter.SYSTEM = event_filter.SYSTEM + EXTRA
event_filter.PROMPT_VERSION = "event-filter-2-candidate"

h = Path(__file__).parent
ids = [r["event_id"] for s in ("dev", "test") for r in json.load(open(h / "split.json", encoding="utf-8"))[s]]
ids += [r["event_id"] for r in json.load(open(h / "v_gold.json", encoding="utf-8"))["blind"]]
sys.exit(llm_event_filter.main(["--ids", ",".join(map(str, ids)), "--out", sys.argv[1]]))
