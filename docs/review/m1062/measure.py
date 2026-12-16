"""M10.62 ölçüm (salt okunur). Kullanım: python docs/review/m1062/measure.py backend/haber_takip.db
1) M10.61 kör etiketleriyle kural başına kesinlik, 2) dolu türlü olaylarda eşleşme (tür değişmemeli),
3) son 30 günün türü dolu company_pr basın bültenlerinde blog kuralı eşleşmesi (0 olmalı)."""
import json, re, sqlite3, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, "backend")
from app.ingestion.classify import (COMMENTARY_FALLBACK, ROUNDUP_FALLBACK, _matches, classify_source, is_company_blog,
                                    straighten_quotes)

NEW = {"commentary.company_blog", "commentary.analyst_rating", "commentary.bank_view", "roundup.wire_column", "roundup.multi_index"}
m1061 = Path("docs/review/m1061")
key = json.loads((m1061 / "key" / "blind_key.json").read_text(encoding="utf-8"))
labels = {}
for line in (m1061 / "labels" / "blind_labels.md").read_text(encoding="utf-8").splitlines():
    m = re.match(r"\|\s*(U\d{3})\s*\|\s*`?([^|`]+?)`?\s*\|\s*([^|]+?)\s*\|", line)
    if m:
        labels[m[1]] = m[2].strip()
db = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True)
src = defaultdict(list)
for eid, pub, st, url, t in db.execute("select event_id,publisher,source_type,url,title from source_articles"):
    src[eid].append((pub, st, url, t))


def cls_of(eid, title):  # reclassify ile aynı girdi seçimi
    ss = src[eid]
    pubs, sts = {s[0] for s in ss}, {s[1] for s in ss}
    return classify_source(title, pubs.pop() if len(pubs) == 1 else None, sts.pop() if len(sts) == 1 else None,
                           ss[0][2] if len(ss) == 1 else None)


print("# 1) Kör etiketler (M10.61, 100 öğe)")
per = defaultdict(Counter)
for iid, k in sorted(key.items()):
    title, = db.execute("select title from events where id=?", (k["event_id"],)).fetchone()
    c = cls_of(k["event_id"], title)
    if c.rule in NEW:
        lab = labels[iid]
        per[c.rule][lab.split(":")[0]] += 1
        print(f"  {iid} #{k['event_id']} {c.rule} | etiket {lab} | {title[:80]}")
for r, cnt in sorted(per.items()):
    print(f"  {r}: {dict(cnt)}")
print(f"  toplam: {sum(sum(c.values()) for c in per.values())} öğe, "
      f"gerçek olay {sum(c['event'] + c['event_no_type'] for c in per.values())}")

print("\n# 2) Dolu türlü canlı olaylarda yeni kalıp eşleşmesi (tür DEĞİŞMEMELİ)")
rows = db.execute("select id,title,event_type from events where is_demo=0 and kind='event' and event_type<>''").fetchall()
new_rules = [r for r in COMMENTARY_FALLBACK + ROUNDUP_FALLBACK if r.id in NEW]
hits = changed = 0
for eid, title, et in rows:
    t = straighten_quotes(title)
    ss = src[eid]
    m = [r.id for r in new_rules if _matches(r, t)] + (["commentary.company_blog"] if any(
        s[1] == "company_pr" and is_company_blog(title, s[2]) for s in ss) else [])
    if m:
        hits += 1
        after = cls_of(eid, title).event_type
        changed += after != et
        print(f"  #{eid} {et} -> {after or '-'} | {m} | {title[:80]}")
print(f"  {len(rows)} dolu türlü olay; {hits} kalıp eşleşmesi; tür değişen {changed}")

print("\n# 3) Son 30 gün, türü dolu company_pr basın bültenleri: blog kuralı eşleşmesi (0 olmalı)")
pr = db.execute("""select distinct e.id,e.title,e.event_type,s.url from events e join source_articles s on s.event_id=e.id
                   where e.is_demo=0 and s.source_type='company_pr' and e.event_type<>''
                   and coalesce(e.event_date,e.published_at) >= date('now','-30 day')""").fetchall()
bad = [(eid, et, t) for eid, t, et, url in pr if is_company_blog(t, url)]
print(f"  {len(pr)} bülten kaynağı; blog kalıbı eşleşen {len(bad)}")
for b in bad:
    print("   ", *b)
# Ek kontrol: aynı kümede yalnız URL kanalı eşleşenler (bülten sözcüğü koruması olmasaydı)
url_only = [(eid, et, t[:70]) for eid, t, et, url in pr if url and is_company_blog("x", url)]
print(f"  (bilgi) yalnız URL kanalı blog olan türü dolu bülten: {len(url_only)}")
for b in url_only:
    print("   ", *b)
