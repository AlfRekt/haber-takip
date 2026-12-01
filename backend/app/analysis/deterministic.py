"""KODLA üretilen katmanlar (M3.7): kaynak iddiaları, bilinmeyenler, karşı argümanlar. Modelin tahminine BIRAKILMAZ.

Hepsi yalnızca AnalysisInput'tan (kaynak üst verisi + destek düzeyi + çelişki bayrağı) türetilir; her ifade "yalnızca incelenen
kaynaklarda" çerçevesindedir (evrensel olarak bilinmediği iddia edilmez). Metinlerin doğruluğu birim testlerle üst veriye karşı
doğrulanır (örn. 'tek yayıncı' denildiğinde gerçekten tek yayıncı var).
"""
import re

from ..ingestion.watchlist import amount_usd
from ..verification import NOT_INDEPENDENT
from .concepts import fold
from .provider import AnalysisInput
from .schema import Counterargument, SourceClaim, SourceRef, Unknown

SCOPE = ("İncelenen kaynakların üst verisinde (başlık, yayıncı, tarih, tür, sistem notu) bu bilgi yok; "
         "bu, bilginin başka kaynaklarda bulunmadığı anlamına gelmez.")
PRICE_UNKNOWN = ("Bu sistemde fiyat verisi yok; yön tahmini 'Tahmin' bölümünde gerekçesiyle verilir, "
                 "gerçekleşen fiyat tepkisi bilinmiyor.")


def _label(s: SourceRef) -> str:
    return f"{s.publisher} ({s.ref})"


def _says(data: AnalysisInput, s: SourceRef) -> str:
    """Kaynağın söylediği: yayıncı iddiası (demo/sağlayıcısız) > başlık. Sistem notları iddia sayılmaz."""
    return data.publisher_claims.get(s.ref) or (s.title or "")


def claims_from_sources(data: AnalysisInput) -> list[SourceClaim]:
    out = []
    for s in data.sources:
        pc = data.publisher_claims.get(s.ref)
        if pc:
            out.append(SourceClaim(text=pc, attributed_to=s.publisher, source_refs=[s.ref]))
        elif s.title:
            out.append(SourceClaim(text=f"Başlığa göre: «{s.title}»", attributed_to=s.publisher, source_refs=[s.ref]))
    return out


def counterarguments_for(data: AnalysisInput) -> list[Counterargument]:
    """P2: her karşı argüman (a) kaynaklar arası çelişkiye ya da (b) açıkça yazılı bir mantıksal sınırlamaya dayanır; karşıt kanıt
    yoksa bölümü doldurmak için argüman UYDURULMAZ, 'karşıt kanıt bulunamadı' denir."""
    out: list[Counterargument] = []
    contra = [s for s in data.sources if s.contradicts]
    plain = [s for s in data.sources if not s.contradicts]
    if contra and plain:
        for c in contra[:2]:
            n = plain[0]
            out.append(Counterargument(
                text=(f"Kaynaklar birbiriyle ÇELİŞİYOR: {_label(n)} «{_says(data, n)}» diyor; {_label(c)} «{_says(data, c)}» diyor. "
                      "Hangi tarafın doğru olduğu bu kaynaklardan belirlenemiyor."),
                source_refs=[n.ref, c.ref], basis="source_contradiction"))
        return out
    publishers = {s.publisher for s in data.sources}
    refs = [s.ref for s in data.sources]
    if len(publishers) == 1 or data.support_level != "adequate":
        out.append(Counterargument(
            text=("İncelenen kaynaklar arasında bağımsız bir doğrulama yok: " + (f"yalnızca tek yayıncı ({_label(data.sources[0])}) var" if len(publishers) == 1
                  else f"{len(publishers)} yayıncı var ama bağımsız teyit ölçütü sağlanmıyor") + "; gelişmenin boyutu veya doğruluğu sınanmadı."),
            source_refs=refs, basis="logical_limit"))
    s = next((s for s in data.sources if s.source_type in NOT_INDEPENDENT), None)
    if s:
        out.append(Counterargument(
            text=f"{_label(s)} şirketin KENDİ açıklamasıdır; şirket kendi gelişmesini olumlu çerçeveleyebilir ve bu çerçeve bağımsız bir kaynakla sınanmadı.",
            source_refs=[s.ref], basis="logical_limit"))
    if all(not s.title for s in data.sources):
        out.append(Counterargument(text="Kaynaklarda başlık yok; yalnızca yayıncı iddiası/sistem notu incelendi, içeriğin tamamı bilinmiyor.",
                                   source_refs=refs, basis="logical_limit"))
    elif not any(data.publisher_claims.values()):
        out.append(Counterargument(text="Yalnızca başlık incelendi; başlığın haber/duyuru içeriğinin tamamını yansıtıp yansıtmadığı bilinmiyor.",
                                   source_refs=refs, basis="logical_limit"))
    out.append(Counterargument(text="İncelenen kaynaklarda bu gelişmeye karşıt bir kanıt bulunamadı.", source_refs=refs, basis="no_counter_evidence"))
    return out


def unknowns_for(data: AnalysisInput) -> list[Unknown]:
    """P1: eksik bilgiler kaynak üst verisinden ve olay türünden kodla çıkarılır."""
    def u(q: str, why: str = SCOPE) -> Unknown:
        return Unknown(question=q, reason=why, origin="code")

    out = [u("Olayın içeriği ve ayrıntıları nelerdir?",
             "Analiz yalnızca başlık ve üst veriye dayanıyor; haber/duyuru metni bu sistemde saklanmıyor ve incelenmedi.")]
    if any(not s.published_at for s in data.sources):
        out.append(u("Kaynağın gerçek yayın tarihi nedir?", "Bir veya daha fazla kaynakta yayın tarihi yok (uydurulmadı)."))
    topic = fold(data.topic_label or "")
    texts = " ".join([data.title] + [(_says(data, s)) for s in data.sources])
    if any(k in topic for k in ("satın alma", "finansal sonuç", "işten çıkarma", "ortaklık")) and amount_usd(texts) is None:
        out.append(u("Gelişmenin finansal büyüklüğü (tutar) nedir?", "İncelenen başlıklarda/üst veride açık bir tutar yok; bu, tutarın başka kaynaklarda açıklanmadığı anlamına gelmez."))
    if "dava" in topic or "düzenleyici" in topic or data.event_type in {"lawsuit", "legal_regulatory", "regulation"}:
        out.append(u("Sürecin aşaması, sonucu ve ilgili ayrıntılar nelerdir?", SCOPE))
    if "makro" in topic:
        out.append(u("Kararın/verinin ayrıntıları ve piyasa beklentisiyle farkı nedir?", SCOPE))
    if any(s.contradicts for s in data.sources):
        out.append(u("Çelişen kaynaklardan hangisi doğru?", "Kaynaklar birbiriyle çelişiyor; bu kaynaklardan hangisinin doğru olduğu belirlenemiyor."))
    if data.support_level != "adequate":
        out.append(u("Gelişme bağımsız bir kaynakla doğrulandı mı?", "İncelenen kaynaklar arasında bağımsız teyit ölçütünü sağlayan yok."))
    out.append(u("Gerçekleşen piyasa/fiyat tepkisi nedir?", PRICE_UNKNOWN))
    return out
