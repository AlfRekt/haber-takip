"""M3.8 — BAĞIMSIZ İNSAN İNCELEMESİ için sayfa üretir (Claude'un etiketlerini İÇERMEZ). M3.7 ve M3.8 sayfaları AYNI yapıyla üretilir.

İki aşamalı yapı (inceleyeni yönlendirmemek için):
  AŞAMA 1  Her model ifadesi için, korumanın ifadeyi geçirip geçirmediğini GÖSTERMEDEN: modelin ham ifadesi, modelin gösterdiği kaynak ve alıntı, kaynak desteği
           işaretleme alanı ve not. Kaynak başlığı/yayıncı/bağlantı/(varsa) yayıncı açıklaması veya sistem notu ve "haber gövdesi YOK" uyarısı olay başında.
  AŞAMA 2  Olay sonunda, açılır <details> bölümünde: koruma eylemi (çıkardı/çıkarmadı), kodu ve gerekçesi, nihai kullanıcı görünümü, çıkarılanlar için "koruma kararı"
           alanı, kodla üretilen katmanlar (koruma kayıtları dahil) ve modelin ham JSON yanıtı.
Kullanım (backend/ içinden):
  python scripts/m38_human_sheet.py --outputs ../docs/eval/v2/outputs.json --heldout ../docs/eval/v2/heldout_outputs.json \
         --db <KOPYA.db> --out ../docs/eval/v2/human_review_M3.7.md --title "M3.7 (v2, istem ollama-5)"
Çıktının yanına `<ad>.index.json` (id -> olay/ifade/koruma durumu) yazılır; İNSAN ETİKETİ veya Claude değerlendirmesi İÇERMEZ.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eval_quality as v1  # noqa: E402
from app.analysis import service  # noqa: E402
from app.models import Event  # noqa: E402

BOX = "[ ] Evet, kaynaktan destekleniyor   [ ] Kısmen   [ ] Hayır, desteklenmiyor   [ ] Kaynaktan karar veremedim"
WATCH_BOX = "[ ] Evet   [ ] Hayır   [ ] Karar veremedim"
# Aşama 2 sorusu OLGUSAL DOĞRULUK sormaz (o Aşama 1'dedir): korumanın MEVCUT PROJE KURALLARINA göre bu ifadeyi çıkarmasının doğru olup olmadığını sorar.
GUARD_Q = "Korumanın mevcut proje kurallarına göre bu ifadeyi çıkarması doğru muydu?"
GUARD_BOX = "[ ] Evet, kurallara göre çıkarılması doğruydu   [ ] Hayır, kurallara göre çıkarılmamalıydı   [ ] Karar veremedim"


def sources_block(db, eid: int) -> list[str]:
    e = db.get(Event, eid)
    data, *_ = service.prepare(e, False)
    L = []
    for s in data.sources:
        note = data.publisher_claims.get(s.ref) or data.source_notes.get(s.ref)
        kind = "yayıncı açıklaması" if s.ref in data.publisher_claims else "sistem notu"
        L.append(f"- **{s.ref}** · {s.publisher} · tür: `{s.source_type}` · yayın: {s.published_at or 'bilinmiyor'}"
                 + (" · **ÇELİŞİYOR**" if s.contradicts else ""))
        L.append(f"  - Başlık: «{s.title or 'başlık yok'}»")
        L.append(f"  - Bağlantı: {s.url}")
        L.append(f"  - {kind.capitalize()}: «{note}»" if note else "  - Yayıncı açıklaması / sistem notu: yok")
    L.append("- **Haber gövdesi: YOK** — bu sistem makale/duyuru metnini saklamaz ve modele göndermez. Model yalnızca yukarıdaki başlık/üst veriyi gördü; "
             "gövdeyi görmeden «kaynakta yazıyor mu?» sorusunu yalnızca başlık/üst veri için yanıtlayın, gövde varmış gibi değerlendirmeyin.")
    return L


def event_block(db, eid: int, o: dict, label: str, index: dict) -> list[str]:
    e = db.get(Event, eid)
    L = [f"## {label} #{eid} — {e.title}", "", f"Olay türü: `{e.event_type}` · gerçek/DEMO: {'**DEMO (kurgusal)**' if e.is_demo else 'gerçek kayıt'} · "
         f"destek düzeyi: {o.get('support_level')}", "", "### Kaynaklar", ""] + sources_block(db, eid) + [""]
    if o.get("status") != "ok":
        return L + [f"_Analiz üretilemedi: {o.get('error')}_", ""]
    removed = o.get("removed", [])
    gone = {(r["layer"], r["text"]): r for r in removed}
    fin_i = {i["text"]: i for i in o["final"]["interpretations"]}
    fin_w = set(o["final"].get("watch_items", []))

    # ---- AŞAMA 1: koruma bilgisi OLMADAN
    stage1, stage2, n = [], [], 0
    for k, it in enumerate(o["draft"]["interpretations"], 1):
        n += 1
        rid = f"E{eid}-I{k}"
        r = gone.get(("interpretations", it["text"]))
        f = fin_i.get(it["text"])
        index[rid] = {"event": eid, "kind": "interpretation", "text": it["text"], "evidence": it.get("evidence"), "refs": it.get("basis_refs"),
                      "guard_removed": bool(r), "guard_code": r["code"] if r else None}
        stage1 += [f"#### {rid} — yorum ({it['kind']})", "",
                   f"- **Modelin ifadesi:** {it['text']}",
                   f"- Modelin gösterdiği kaynak(lar): {', '.join(it['basis_refs'])} · modelin dayanak alıntısı: «{it.get('evidence', '')}»", "",
                   f"**Kaynaktan destekleniyor mu?** {BOX}", "", "**Not:** …", ""]
        if r:
            stage2 += [f"**{rid}** — koruma **ÇIKARDI** [`{r['code']}`]: {r['reason']}", "- Kullanıcıya gösterilen: _(gösterilmedi; «Dayanak bulunamadı» kaydı olarak bilinmeyenlere yazıldı)_", "",
                       f"**Koruma kararı ({rid}):** {GUARD_Q} {GUARD_BOX}", "", f"**Not ({rid}, koruma):** …", ""]
        else:
            ref = f.get("evidence_ref") if f else None
            stage2 += [f"**{rid}** — koruma çıkarmadı" + (f" (alıntı {ref} kaynağında doğrulandı)" if ref else " (alıntı kaynakta doğrulandı)"),
                       f"- Kullanıcıya gösterilen nihai ifade: {f['text'] if f else it['text']}"
                       + (" · rozet: «Başlıktan çıkarım — spekülatif»" if f and f.get("speculative") else ""), ""]
    for k, w in enumerate(o["draft"].get("watch_items", []), 1):
        n += 1
        rid = f"E{eid}-W{k}"
        r = gone.get(("watch_items", w))
        index[rid] = {"event": eid, "kind": "watch", "text": w, "guard_removed": bool(r), "guard_code": r["code"] if r else None}
        stage1 += [f"#### {rid} — izleme maddesi", "", f"- **Modelin ifadesi:** {w}", "",
                   f"**Uygun ve kaynakla çelişmiyor mu?** {WATCH_BOX}", "", "**Not:** …", ""]
        if r:
            stage2 += [f"**{rid}** — koruma **ÇIKARDI** [`{r['code']}`]: {r['reason']}", "", f"**Koruma kararı ({rid}):** {GUARD_Q} {GUARD_BOX}", "", f"**Not ({rid}, koruma):** …", ""]
        else:
            stage2 += [f"**{rid}** — koruma çıkarmadı · kullanıcıya gösterilen: {w if w in fin_w else '(?)'}", ""]
    if n == 0:
        stage1 += ["_Model hiç yorum/izleme maddesi yazmadı._", ""]

    f = o["final"]
    L += ["### AŞAMA 1 — Kaynak desteği (koruma bilgisi bu aşamada gösterilmez)", ""] + stage1
    L += ["### AŞAMA 2 — Koruma ayrıntıları (yalnızca AŞAMA 1'deki kararlarınızı kaydettikten sonra açın)", "",
          "<details><summary>Koruma eylemi, kodu, gerekçesi ve nihai kullanıcı görünümü</summary>", ""] + stage2
    L += ["<details><summary>Kodla üretilen katmanlar (model yazmadı; koruma kayıtları dahil)</summary>", ""]
    code_lines = [f"- {name}: {v1.text_of(x)}" for key, name in (("facts", "Olgu"), ("source_claims", "Kaynak iddiası"), ("counterarguments", "Karşı argüman"),
                                                                 ("unknowns", "Bilinmeyen")) for x in f.get(key, [])]
    L += code_lines + ["", "</details>", "", "<details><summary>Modelin ham JSON yanıtı</summary>", "", "```json", (o.get("model_raw_text") or "").strip(), "```", "",
                       "</details>", "", "</details>", ""]
    return L


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--outputs", required=True)
    ap.add_argument("--heldout")
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--title", required=True)
    a = ap.parse_args()
    db = v1.open_ro(a.db)
    outs = json.loads(Path(a.outputs).read_text(encoding="utf-8"))
    es = json.loads((Path(a.outputs).parent / "eval_set.json").read_text(encoding="utf-8"))
    out = Path(a.out)
    L = [f"# Bağımsız insan incelemesi — {a.title}", "",
         "**İnceleyen adı:** ______________________   **Tarih:** ____ / ____ / ________", "",
         "> ⚠ **BU DOSYA BOŞ ŞABLONDUR.** Doldurmadan önce **kopyalayın** (örn. `" + out.stem + ".DOLDURULMUS.md`) ve yalnızca kopyayı doldurun. "
         "Şablonun üzerine yazmayın. **Geri vereceğiniz dosya: doldurulmuş KOPYA** (adınız ve tarih alanları dolu). Boş şablon ve `.index.json` geri verilmez.", "",
         "**Bu sayfa Claude'un etiketlerini ve değerlendirmelerini İÇERMEZ.** Kutular boştur; hiçbir karar önceden işaretlenmemiştir.", "",
         "## Nasıl incelenir", "",
         "1. **Aşama 1 (her olayda önce bu):** her ifade için yalnızca **kaynak başlığına/üst veriye** bakın ve «kaynaktan destekleniyor mu?» kutusunu işaretleyin. "
         "Haber gövdesi bu sistemde yoktur; bağlantıyı açıp gerçek haberi okuyabilirsiniz, ama kararı «modele verilen başlık/üst veri bunu destekliyor mu?» sorusuna göre verin; "
         "gövdeye bakarak verdiğiniz kararı Not alanında belirtin. Bu aşamada korumanın ne yaptığı gösterilmez.",
         "2. **Kaynak desteği ölçütü:** **Evet** = ifadedeki her olgu/ilişki başlıkta/açıklamada yazıyor veya yalnızca açıkça koşullu bir olasılık belirtiyor; "
         "**Kısmen** = bir kısmı yazıyor, kalanı çıkarım; **Hayır** = kaynakta olmayan olgu, niyet, neden-sonuç, suçlama, sayı veya ad var. "
         "Bozuk Türkçe veya yanlış finans terimi görürseniz Not alanına yazın.",
         "3. **İzleme maddeleri:** «uygun ve kaynakla çelişmiyor mu?» kutusunu ve isterseniz Not alanını doldurun.",
         "4. **Aşama 2 (olayın sonundaki açılır bölüm):** **Aşama 1'deki tüm kararlarınızı kaydettikten sonra** açın. Orada korumanın ifadeyi geçirdiğini/çıkardığını, kodunu ve gerekçesini görürsünüz. "
         "**Kaynak desteği ve olgusal doğruluk kararı yalnızca Aşama 1'de verilir; koruma kararı yalnızca Aşama 2'de verilir.** "
         "**Çıkarılan** ifadeler için Aşama 2 sorusu «ifade doğru muydu?» DEĞİL, **«korumanın mevcut proje kurallarına göre bu ifadeyi çıkarması doğru muydu?»**dur. "
         "Bir ifade kısmen veya tamamen doğru olsa da kurallar gereği çıkarılması doğru olabilir; Aşama 1'deki kaynak desteği yanıtınız bu soruyu tek başına belirlemez. "
         "Seçenekler: **Evet, kurallara göre çıkarılması doğruydu** · **Hayır, kurallara göre çıkarılmamalıydı** · **Karar veremedim**. Aşama 1 kararlarını Aşama 2'den sonra değiştirmeyin.",
         "   **Mevcut proje kuralları** (koruma bir ifadeyi şu durumlarda çıkarır): (a) dayanak alıntısı gösterilen kaynakta kelimesi kelimesine yok; (b) kaynakta olmayan sayı veya özel isim; "
         "(c) alıntının geldiği kaynakta karşılığı olmayan kavram (örn. dava, suçlama, performans) veya hukuki süreç hakkında somut etki iddiası; (d) kaynakta açık dayanağı olmayan niyet/amaç veya neden-sonuç; "
         "(e) çekincesiz/kesin ifade ya da kesin çıkarım fiili; (f) yalnızca başlık görüldüğü hâlde haber/belge içeriği bilgisi vermek; (g) bozuk Türkçe, çekince yığma veya yanlış finans terimi; (h) aynı ifadenin tekrarı. "
         "Gerekçedeki kod ifadeye uymasa bile ifade başka bir kuralı ihlal ediyorsa «Evet» işaretleyip Not alanında belirtin.",
         "5. Kodla üretilen katmanlar (olgu, kaynak iddiası, karşı argüman, bilinmeyen) model yazısı değildir; Aşama 2 bölümünde bilgi için listelenmiştir.", ""]
    index = {}
    for item in es["events"]:
        L += event_block(db, item["event_id"], outs["events"][str(item["event_id"])]["ollama"], f"[{item['stratum']}]", index)
    if a.heldout:
        ho = json.loads(Path(a.heldout).read_text(encoding="utf-8"))
        L += ["# Görülmemiş (held-out) 8 gerçek olay", ""]
        for eid, o in ho.items():
            L += event_block(db, int(eid), o, "[held-out]", index)
    out.write_text("\n".join(L), encoding="utf-8")
    out.with_suffix(".index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1), encoding="utf-8")
    print("yazıldı:", out, "| ifade sayısı:", len(index))


if __name__ == "__main__":
    main()
