"""Kaynak → AI girdisi İZİN KAYDI (M3.4). Eski `.env` onay bayrakları KALDIRILDI.

Neden bayrak yetmez: `.env` içinde bir bayrağı açmak, bir sağlayıcının şartlarının AI/üçüncü taraf kullanımına izin verdiği
anlamına GELMEZ; yalnızca "ben doğruladım" iddiasıdır ve denetlenemez. Bu yüzden izin, sürüm kontrolündeki bu kayıtta,
KANIT URL'si + doğrulama tarihi + kapsam ile tutulur ve testler eksik kanıtlı "verified" kaydını reddeder. Hukuki görüş değildir.

İki ayrı soru vardır:
  * YEREL işleme (mock, kendi makinenizdeki model): veri makineden çıkmaz → yalnızca `prohibited` olmayan kayıtlar.
  * HARİCİ AI sağlayıcısı (veri üçüncü tarafa gider): yalnızca `external_ai == "verified"` + kanıt + tarih + `ANALYSIS_EXTERNAL_ENABLED=true`.
    `ANALYSIS_EXTERNAL_ENABLED` yalnızca ikinci bir kilittir; tek başına izin DEĞİLDİR.
"""
from dataclasses import dataclass
from typing import Literal

from ..config import settings
from ..models import SourceArticle

Status = Literal["verified", "unverified", "prohibited"]


@dataclass(frozen=True)
class SourcePermission:
    provider: str
    external_ai: Status
    note: str
    evidence_url: str | None = None  # "verified" için zorunlu: izni gösteren resmî sayfa
    verified_on: str | None = None  # "verified" için zorunlu: ISO tarih
    scope: str = "yalnızca başlık+URL+yayıncı+tür+tarih (gövde/özet yok)"
    local_ok: bool = True  # yerel işleme (veri makineden çıkmaz)
    # M10.3: ham kayıttaki kısa yayıncı özeti alanı; YALNIZ yerel modele verilir (harici sağlayıcıya asla). None = özet verilmez.
    local_excerpt_key: str | None = None


# DİKKAT: şu an HİÇBİR kaynak harici AI için "verified" değildir. "verified" yapmak için: şartları okuyun, kanıt URL'sini ve
# tarihi yazın, docs/AI_PROVIDERS.md kontrol listesini uygulayın ve değişikliği gözden geçirtin.
PERMISSIONS: dict[str, SourcePermission] = {p.provider: p for p in [
    SourcePermission("sec_edgar", "unverified", "SEC bilgisi kamu bilgisi olarak belgelendi (DATA_SOURCES.md) ama kanıt URL'si/tarihi bu kayıtta tutulmuyor"),
    SourcePermission("eia", "unverified", "EIA verisi kamu verisi olarak belgelendi; kanıt URL'si/tarihi bu kayıtta tutulmuyor"),
    # M10.15 (2026-12-03): AMD and Google terms read (DATA_SOURCES.md, "M10.15"). Neither grants AI use, so this stays unverified.
    SourcePermission("official_rss", "unverified", "SEC/Fed kamu bilgisi; şirket akışlarında otomasyon/AI izni YOK: NVIDIA/Apple genel bot yasağı; AMD yalnız kişisel/bilgi amaçlı kullanım, ticari/kamusal amaçla iletme yasak; Google otomatik erişimi robots.txt'ye bağlıyor, AI kullanımı için izin yok"),
    SourcePermission("gdelt", "unverified", "Atıfla serbest kullanım belgelendi ama canlı veri alınamadı; AI kullanımı ayrıca doğrulanmadı"),
    SourcePermission("alpha_vantage", "unverified", "Ücretsiz anahtar kişisel/ticari olmayan; AI/türev kullanım için açık madde yok"),
    # M4: GNews (toplayıcı, `news_aggregated`; bağımsız teyit sayılmaz). Şartlar (gnews.io/legal/terms-of-service, 2026-10-18
    # sürümü, 2026-11-17'de okundu) ücretsiz planı kişisel/ticari olmayan kullanım olarak tanımlar; ancak YEREL AI ile işlemeyi
    # ayrıca ve açıkça ele ALMAZ. Bu nedenle local_ok=True hukuken doğrulanmış bir izin DEĞİLDİR: uygulamanın yalnızca kişisel ve
    # yerel kullanım (veri makineden çıkmaz) için benimsediği bir POLİTİKA YORUMUDUR. Harici AI/3. tarafa gönderim için de açık madde
    # doğrulanmadı → external_ai "unverified" kalır (kanıtsız "verified" yapılmaz).
    SourcePermission("gnews", "unverified", "Toplayıcı; şartlar ücretsiz planı kişisel/ticari olmayan kullanım olarak tanımlar ama yerel "
                     "AI işlemeyi ayrıca ele almaz. local_ok=True hukuki olarak doğrulanmış izin değil, kişisel YEREL kullanım için "
                     "uygulama politikası yorumudur; harici AI/3. taraf paylaşımı için şartlarda açık izin doğrulanmadı", local_ok=True),
    SourcePermission(
        "finnhub", "prohibited",
        "ToS: veri veya TÜREV SONUÇLAR Finnhub'ın yazılı onayı olmadan hiçbir 3. tarafla paylaşılamaz; harici AI sağlayıcısına göndermek bunu kapsar. "
        "Yazılı onay yoksa YASAK. Yerel işleme (veri makineden çıkmaz) ve kişisel kullanım serbest.",
        evidence_url="https://finnhub.io/terms-of-service", verified_on="2026-10-15"),
    SourcePermission(
        "alpaca", "prohibited",
        "Alpaca MSA §9(i): veriyi saklayabilen, eğitimde veya kendi amacıyla kullanabilen bir AI aracına vermek yasak; harici AI "
        "sağlayıcısına gönderim YASAK. Yerel model (veri makineden çıkmaz) ve kişisel, ticari olmayan kullanım serbest (§6(b)).",
        evidence_url="https://files.alpaca.markets/disclosures/library/Alpaca+-+Market+Data+-+Master+Services+Agreement.pdf",
        verified_on="2026-12-01",
        scope="başlık+URL+yayıncı+tür+tarih; YEREL modele ayrıca ≤280 karakterlik yayıncı özeti (tam metin yok)",
        local_excerpt_key="summary_excerpt"),
    # M10.29: NPR Content Feeds — kişisel, ticari olmayan kullanım; içerikle LLM/ML/YZ sistemi kurmak/eğitmek yasak.
    # Harici YZ sağlayıcısı veriyi saklayabilir/eğitimde kullanabilir → gönderim YASAK. Yerel model: kurul kararı (2026-12-06).
    SourcePermission(
        "npr", "prohibited",
        "NPR Terms of Use: Content Feeds yalnız kişisel site/uygulamada gösterilebilir ve alıntılanabilir; içerikle LLM/ML/YZ "
        "sistemi kurmak veya eğitmek yazılı izinsiz yasak → harici AI'ya gönderim YASAK. Yerel model (veri makineden çıkmaz) "
        "kurul kararıyla kişisel kullanımda serbest.",
        evidence_url="https://www.npr.org/about-npr/179876898/terms-of-use", verified_on="2026-12-06"),
]}


def local_excerpt_key(provider: str | None, external: bool) -> str | None:
    """M10.3: bu kaynağın kısa özeti modele verilebilir mi? Yalnız yerel sağlayıcı + kayıtta açıkça tanımlı alan."""
    if external or provider is None:
        return None
    perm = PERMISSIONS.get(provider)
    return perm.local_excerpt_key if perm and perm.local_ok else None


def validate_registry() -> list[str]:
    """Kayıt tutarlılığı (testte çağrılır): 'verified' kayıtlar kanıt URL'si ve tarih taşımalı."""
    problems = []
    for p in PERMISSIONS.values():
        if p.external_ai == "verified" and not (p.evidence_url and p.verified_on):
            problems.append(f"{p.provider}: 'verified' ama kanıt URL'si/tarihi yok")
        if p.external_ai == "prohibited" and not (p.evidence_url and p.verified_on):
            problems.append(f"{p.provider}: 'prohibited' ama kanıt URL'si/tarihi yok")
    return problems


def exclusion_reason(s: SourceArticle, external: bool) -> str | None:
    """None: bu kaynak, verilen türde bir AI sağlayıcısının (harici/yerel) girdisi olabilir. Aksi hâlde nedeni."""
    if s.provider is None:  # demo/seed kayıtları (kurgusal)
        return None
    perm = PERMISSIONS.get(s.provider)
    if perm is None:
        return "bilinmeyen sağlayıcı: kullanım şartları incelenmedi, izin kaydı yok"
    if not external:
        return None if perm.local_ok else f"yerel işlemeye de kapalı: {perm.note}"
    if perm.external_ai == "prohibited":
        return f"harici AI için YASAK: {perm.note}"
    if perm.external_ai != "verified":
        return f"harici AI için izin doğrulanmadı: {perm.note}"
    if not (perm.evidence_url and perm.verified_on):
        return "izin kaydı kanıtsız (evidence_url/verified_on yok)"
    if not settings.analysis_external_enabled:
        return "ANALYSIS_EXTERNAL_ENABLED kapalı (ikinci kilit)"
    return None
