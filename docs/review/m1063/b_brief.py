"""HABA-106 brief'inden M10.63b (80 öğe) alt görev JSON'u üretir. stdin: HABA-106 issue JSON, stdout: yeni issue JSON."""
import json, sys

d = json.load(sys.stdin)["description"]
head, rest = d.split("Amaç:", 1)
head = ("**M10.63b alt görevi — türü boş olaylar: ikinci yeni kör etiketleme (80 öğe).** Üst görev: HABA-105. "
        "Kurulun sözleri (2026-12-17, HABA-105): \"Şimdi uygulama, bir tur iyileştir (Önerilen)\" — madde 3: \"Yeniden ölçüm "
        "**yeni, dokunulmamış** bir kör sette (Review Analyst'e yeni alt görev)\".\n\n")
rest = "Amaç:" + rest
for a, b in [
    ("`docs/review/m1063/blind_items.md` — 60 öğe (V001–V060)", "`docs/review/m1063/b/blind_items.md` — 80 öğe (W001–W080)"),
    ("`docs/review/m1063/key/`, `docs/review/m1063/population.json`, `docs/review/m1063/*.jsonl|*.txt`",
     "`docs/review/m1063/b/key/`, `docs/review/m1063/b/population.json`, `docs/review/m1063/` altındaki diğer tüm dosyalar (önceki etiketlerin dahil)"),
    ("`docs/review/m1063/labels/blind_labels.md` (git dışı) — tablo: `| Kimlik | Etiket | Güven | Sayfa | Gerekçe |`, 60 satır",
     "`docs/review/m1063/b/labels/blind_labels.md` (git dışı) — tablo: `| Kimlik | Etiket | Güven | Sayfa | Gerekçe |`, 80 satır"),
]:
    assert a in rest, a
    rest = rest.replace(a, b)
print(json.dumps({"title": "M10.63b: Türü boş olaylar — ikinci yeni kör etiketleme (80 öğe)", "description": head + rest,
                  "status": "todo", "priority": "medium", "assigneeAgentId": "6fddc87e-e57e-4475-9f86-7fbd1773ebb0",
                  "parentId": "30feee58-10cf-46db-aad4-f3baade8ba30", "projectId": "19b97cbd-22f1-43a2-bcb3-5a83458db839"},
                 ensure_ascii=False))
