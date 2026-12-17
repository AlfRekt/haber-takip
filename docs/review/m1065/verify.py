import json,sys,urllib.request,re,sqlite3
sys.stdout.reconfigure(encoding="utf-8")
A="http://127.0.0.1:8000/api"
g=lambda p: json.load(urllib.request.urlopen(A+p))
for i in (577,597,756,598,595,762):
  d=g(f"/events/{i}")
  print(i,"->",d["id"],d.get("redirected_from"),d["importance_score"],d["verification_status"],len(d.get("sources",[])))
c=sqlite3.connect('file:haber_takip.db?mode=ro',uri=True)
print(c.execute("select id,event_id,other_event_id,status from merge_suggestions where id in (250,284,283)").fetchall())
print(c.execute("select status,count(*) from merge_suggestions group by status").fetchall())
print(c.execute("select kind,count(*) from events where id in (578,576,598,599,614,595,636,762,775) group by kind").fetchall())
pat=re.compile(r"10-?Q|Q-10|filing|material weak|quarterly report|SEC report|deadline",re.I)
for a,b in [("2026-12-01","2026-12-07"),("2026-12-08","2026-12-14")]:
  d=g(f"/report/weekly?date_from={a}&date_to={b}"); evs=d["events"]
  print("==",a,b,"total",len(evs))
  for r,e in enumerate(evs,1):
    if pat.search(e["title"]) and "nvidia" in e["title"].lower(): print(" ",r,e["id"],e["importance_score"],e["title"][:70])
