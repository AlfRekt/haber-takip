"""Mock AI sağlayıcısı (M3.3): ağ/dış servis YOK, deterministik, şablon tabanlı. Çıktı GERÇEK AI ANALİZİ DEĞİLDİR.

Yalnızca saklanan kaynak üst verisinden (başlık, yayıncı, tür, tarih) cümle kurar; hiçbir yeni olgu/tutar/tarih/alıntı
uydurmaz. Yorum cümleleri "[ŞABLON]" ön ekiyle açıkça şablon olarak işaretlenir.
"""
from .provider import AnalysisInput, metadata_facts
from .schema import AnalysisContent, Counterargument, Interpretation, SourceClaim, Unknown

TOPIC_MECHANISM = {
    "Finansal sonuçlar": "Beklenti ile gerçekleşen sonuç arasındaki fark gelir/kâr beklentilerini ve değerlemeyi etkileyebilir.",
    "Ürün ve teknoloji": "Ürün veya teknoloji duyurusu talep, rekabet konumu ve tedarik zinciri beklentilerini etkileyebilir.",
    "Satın alma ve yatırım": "Satın alma veya yatırım şirketin sermaye dağılımını ve rekabet alanını değiştirebilir.",
    "Ortaklık ve anlaşma": "Anlaşma gelir görünürlüğünü ve iş ortaklarının beklentilerini etkileyebilir.",
    "Dava ve düzenleyici gelişme": "Düzenleyici veya hukuki süreç maliyet, faaliyet kısıtı ve sektör geneli emsal riski yaratabilir.",
    "İşten çıkarma ve operasyon": "Operasyonel değişiklik maliyet yapısını ve talep/üretim beklentilerini etkileyebilir.",
    "Makroekonomi ve para politikası": "Faiz ve enflasyon beklentileri finansman maliyeti ve risk iştahı üzerinden geniş piyasayı etkileyebilir.",
}
DEFAULT_MECHANISM = "Olay türü kesin sınıflandırılamadığı için etki mekanizması bu şablonda tanımlanamaz."


class MockProvider:
    name = "mock"
    model = "mock-template-1"
    prompt_version = "mock-1"
    is_demo = True
    external = False
    guards = False  # şablon metni kendi kodumuz üretir (model çıktısı değil); sayı/özel isim korumaları gerçek modeller içindir
    secrets: tuple[str, ...] = ()

    def analyze(self, data: AnalysisInput) -> AnalysisContent:
        refs = [s.ref for s in data.sources]
        facts, claims = metadata_facts(data), []
        for s in data.sources:
            if s.title and s.source_type in {"company_pr", "press_release_wire", "news", "wire", "news_aggregated"}:
                claims.append(SourceClaim(text=f"Başlığa göre: «{s.title}»", attributed_to=s.publisher, source_refs=[s.ref]))

        mechanism = TOPIC_MECHANISM.get(data.topic_label, DEFAULT_MECHANISM)
        who = ", ".join(data.companies) or "belirli bir izleme listesi şirketi saptanmadı"
        interps = [
            Interpretation(generic=True, kind="why_it_matters", basis_refs=refs[:1],
                           text=f"[ŞABLON] Konu: {data.topic_label}. Önemi, kaynakta yazan bilgiye bağlıdır; bu şablon ek olgu üretmez."),
            Interpretation(generic=True, kind="affected", basis_refs=refs[:1], text=f"[ŞABLON] Kayıtta anılan varlıklar: {who}. Dolaylı etkilenenler bu şablonda belirlenmez."),
            Interpretation(generic=True, kind="mechanism", basis_refs=refs[:1], text=f"[ŞABLON] {mechanism}"),
            Interpretation(generic=True, kind="scenario_positive", basis_refs=refs[:1],
                           text="[ŞABLON] Olumlu senaryo: gelişmenin kaynakta yazan yönde ve beklenenden olumlu sonuçlanması. Gerçekleşeceği iddia edilmez."),
            Interpretation(generic=True, kind="scenario_negative", basis_refs=refs[:1],
                           text="[ŞABLON] Olumsuz senaryo: gelişmenin beklenenden zayıf veya ters yönde sonuçlanması. Gerçekleşeceği iddia edilmez."),
        ]
        counters = [Counterargument(text="Bu kayıt tek bir kaynak kümesine dayanıyor; bağımsız teyit yoksa gelişmenin boyutu abartılmış olabilir.", source_refs=refs[:1])]
        unknowns = [
            Unknown(question="Gelişmenin finansal büyüklüğü nedir?", reason="Saklanan kaynak üst verisinde (başlık) açık bir tutar olmayabilir; uydurulmadı."),
            Unknown(question="Piyasa fiyatları nasıl tepki verecek?", reason="Fiyat verisi bu sistemde yok; kesin etki tahmini yapılmaz."),
        ]
        for ref in data.source_notes:  # sistem notları yayıncıya atfedilmez; yalnızca belirsizlik olarak anılır
            unknowns.append(Unknown(question=f"[{ref}] kaydı için sistem notu var: tarih/içerik sınırlı olabilir mi?",
                                    reason="Kaynak akışından türetilen not (ör. yayın tarihi akışta yok); yayıncının iddiası değildir."))
        if data.support_level != "adequate":
            unknowns.insert(0, Unknown(question="Olay bağımsız kaynaklarla teyit edildi mi?",
                                       reason="Bağımsız kaynak sayısı yetersiz; yorumların güven düzeyi düşük tutuldu."))
        return AnalysisContent(
            facts=facts, source_claims=claims, interpretations=interps, counterarguments=counters, unknowns=unknowns,
            watch_items=["Bağımsız bir haber kaynağında teyit", "Varsa ilgili resmî bildirim (SEC/EDGAR vb.)", "Şirketin sonraki açıklamaları"],
        )
