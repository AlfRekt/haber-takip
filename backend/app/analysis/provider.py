"""Değiştirilebilir AI sağlayıcı arayüzü (M3.3). Gerçek sağlayıcı BAĞLANMADI; yalnızca mock vardır."""
from dataclasses import dataclass, field
from typing import Protocol

from .schema import AnalysisContent, Fact, SourceRef, SupportLevel


@dataclass(frozen=True)
class AnalysisInput:
    """Sağlayıcıya verilen EN AZ girdi: olay üst verisi + kaynak üst verisi. Haber gövdesi/özet YOKTUR
    (zaten saklanmıyor); `source_notes` sistemimizin yazdığı kısa bağlam notudur."""
    event_id: int
    title: str
    event_type: str
    topic_label: str
    companies: tuple[str, ...]
    sectors: tuple[str, ...]
    countries: tuple[str, ...]
    event_date: str
    verification_status: str
    support_level: SupportLevel
    sources: tuple[SourceRef, ...]
    # ref -> SİSTEMİN türettiği not (ör. "akış yalnızca güncelleme zamanı veriyor"). Yayıncının iddiası DEĞİLDİR;
    # sağlayıcı bunu yayıncıya atfedemez (yalnızca bağlam/belirsizlik için).
    source_notes: dict[str, str] = field(default_factory=dict)
    # ref -> YAYINCININ iddiası (yalnızca sağlayıcısı olmayan/demo kayıtlarda `claim` yayıncı iddiasıdır; gerçek bağlayıcılarda `claim`
    # sistem notudur). Sağlayıcı bunu 'yayıncı iddiası' olarak, `source_notes`'u 'sistem notu' olarak ayırır.
    publisher_claims: dict[str, str] = field(default_factory=dict)


class AnalysisProvider(Protocol):
    name: str
    model: str
    prompt_version: str
    is_demo: bool  # True: çıktı gerçek AI analizi değildir; arayüzde DEMO etiketi
    external: bool  # True: kaynak üst verisi 3. tarafa (sağlayıcıya) gönderilir → izin kaydı + ikinci kilit zorunlu
    guards: bool  # True: model çıktısı sayı/özel isim korumasından geçer (mock hariç hepsi)
    secrets: tuple[str, ...]  # hata mesajlarında maskelenecek gizli değerler (API anahtarı vb.)

    def analyze(self, data: AnalysisInput) -> AnalysisContent:
        """Ham taslak döner; doğrulama/kaynak denetimi `service.ground()` içinde yapılır (sağlayıcıya güvenilmez)."""
        ...


def metadata_facts(data: AnalysisInput) -> list[Fact]:
    """OLGULAR modelden alınmaz: yalnızca kaynak üst verisinden (yayıncı, tarih, başlık) KODLA üretilir. Böylece 'olgu' katmanına
    bir kaynağın iddiası veya modelin bilgisi sızamaz; olgu = "şu yayıncı şu başlıklı kaydı yayımladı" ve başka bir şey değildir."""
    out = []
    for s in data.sources:
        when = f"{s.published_at[:10]} tarihli" if s.published_at else "yayın tarihi belirtilmemiş"
        out.append(Fact(text=f"{s.publisher} ({when}) «{s.title or 'başlıksız kayıt'}» kaydını yayımladı.", source_refs=[s.ref]))
    return out
