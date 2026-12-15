"""Yapılandırılmış olay analizi şeması (M3.3).

Dört ayrı katman KARIŞTIRILMAZ:
  facts            — kaynak metaverisinden (başlık, yayıncı, tarih, tür) doğrudan okunabilen olgular
  source_claims    — kaynağın ÖNE SÜRDÜĞÜ iddialar (doğrulanmış değildir; kime ait olduğu yazılır)
  interpretations  — YAPAY ZEKÂ YORUMU (neden önemli, etkilenenler, mekanizma, senaryolar); kesin tahmin değildir
  counterarguments — karşı argümanlar
  unknowns         — bilinmeyenler / desteklenmeyen ifadelerin çıkarıldığı yer
  prediction       — M10.0: YAPAY ZEKÂ'nın kesin yön tahmini (up/down). Yorum katmanıdır, `interpretations`'tan ayrı tutulur;
                     çekince kuralları yalnızca BURADA gevşer, kaynak atfı (≥1 geçerli S#) zorunludur, olasılık yüzdesi yoktur.
Her ifade kaynağa `S1`, `S2`… takma adlarıyla bağlanır; takma adlar analiz içindeki `sources` kopyasına işaret eder
(DB kimliği DEĞİL: demo seed kaynak kimliklerini yenileyebilir; kopya sayesinde önbellekli analiz bağlantılarını korur).
Kaynak metni çoğaltılmaz: kopyada yalnızca zaten saklanan başlık/URL/yayıncı/tür/tarih bulunur.
"""
from typing import Literal

from pydantic import BaseModel, Field, field_validator

from .strict import sentences  # 'Inc. ile' gibi kısaltmalar cümle sonu sayılmaz

SCHEMA_VERSION = "4"  # M10.0: AnalysisContent.prediction (eski kayıtlarda None); M3.9: Interpretation.effect_target/effect_direction/composed (varsayılanlı, eski kayıtlarla uyumlu); M3.8: evidence_ref/speculative, body_available

# M10.55: "inference" = işaretli yapay zekâ çıkarımı (kaynakta yazmayan niyet/neden/olasılık; çekinceli, kaynağa atfedilmeden). Eski kayıtlarda yok.
InterpretationKind = Literal["why_it_matters", "affected", "mechanism", "scenario_positive", "scenario_negative", "inference"]
SupportLevel = Literal["insufficient", "limited", "adequate"]


class SourceRef(BaseModel):
    ref: str  # "S1"
    source_id: int  # analiz anındaki DB kimliği (yalnızca kayıt; bağlantı için URL kullanılır)
    url: str
    publisher: str
    source_type: str
    title: str | None = None
    published_at: str | None = None  # ISO; yayın zamanı yoksa None (uydurulmaz)
    contradicts: bool = False  # bu kaynak diğer kaynaklarla ÇELİŞİYOR (M3.7: modele ve arayüze açıkça verilir)
    # M10.3: yayıncının kısa özeti (≤280 karakter; yalnız izinli sağlayıcı + YEREL model, ör. Alpaca `summary`). Haber gövdesi DEĞİLDİR.
    excerpt: str | None = None


class ClaimVerification(BaseModel):
    """M10.18: bu ifadenin YALNIZ atıf yaptığı kaynaklardan, olayla aynı kurallarla hesaplanan durum. Saklanmaz; okuma anında
    olayın güncel kaynaklarından üretilir (`claim_verification`)."""
    status: Literal["confirmed_by_primary_source", "corroborated", "single_source", "disputed", "unverified"]
    reason: str
    cited: int
    independent_sources: int
    scope: str
    # M10.19: yalnız atıf yapılan kaynağın saklanan metnine (başlık/kısa özet) karşı sayı ve ad kontrolü
    text_check: Literal["consistent", "names_missing", "numbers_missing", "no_text", "not_run"] = "not_run"
    missing: list[str] = []
    text_basis: str = ""


class _Cited(BaseModel):
    text: str = Field(min_length=1, max_length=600)
    source_refs: list[str] = []
    verification: ClaimVerification | None = None  # M10.18; modelden gelmez, kayıtta tutulmaz


class Fact(_Cited):
    """Kaynak metaverisinden okunan olgu. En az bir kaynak zorunlu (doğrulayıcı aksi hâlde `unknowns`a taşır)."""


class SourceClaim(_Cited):
    attributed_to: str = Field(min_length=1, max_length=200)  # iddiayı yapan yayıncı
    verified: bool = False  # bu sürümde hiçbir iddia otomatik doğrulanmış sayılmaz


class Interpretation(BaseModel):
    kind: InterpretationKind
    text: str = Field(min_length=1, max_length=600)
    basis_refs: list[str] = []  # yorumun dayandığı kaynaklar; boşsa yorum kabul edilmez
    # "high" hâlâ yok (M10.0 kararı): yorumlar çekinceli kalır; kesin yön yalnızca `prediction` bölümünde, kendi gerekçesi ve
    # en güçlü karşı argümanıyla verilir. Yorum güveninin artırılması kesin tahmini yorum katmanına sızdırırdı.
    confidence: Literal["low", "medium"] = "low"
    # Yorumda geçen ama kaynak üst verisinde BULUNMAYAN özel isimler (modelin kendi bilgisi). Yorum kalır ama işaretlenir.
    ungrounded_terms: list[str] = []
    # M3.7: yorumun dayandığı, kaynak başlığından/notundan KELİMESİ KELİMESİNE alınmış ve kod tarafından doğrulanmış alıntı
    evidence: str = ""
    # M3.8: alıntının GERÇEKTEN geçtiği kaynak ("S2"); kavram doğrulaması yalnızca bu kaynağın metnine karşı yapılır
    evidence_ref: str = ""
    # M3.8: True = yalnızca BAŞLIK/üst veri görüldü; yorum başlıktan çıkarımdır, kaynak bu ilişkiyi açıkça yazmıyor (spekülatif).
    speculative: bool = False
    # True: kod şablonu (model yorumu değil, olaya özgü analiz değil) — arayüzde 'genel şablon' olarak gösterilir
    generic: bool = False
    # M3.9: modelin döndürdüğü kontrollü alanlar (kayıt amaçlı; doğrulanmadan hiçbir şey üretmez). Eski kayıtlarda boştur.
    effect_target: str = Field(default="", max_length=100)
    effect_direction: Literal["", "increase", "decrease", "change", "unclear"] = ""
    # M3.9: True = `text` modelin serbest metni DEĞİL, doğrulanmış hedef/yön/alıntıdan KOD tarafından kurulmuş cümledir (compose.py)
    composed: bool = False

    @field_validator("text")
    @classmethod
    def _no_certainty(cls, v: str) -> str:
        # Yalnızca YORUM katmanı için; kesin yön ifadesi `PredictionItem`'da serbesttir (M10.0).
        low = v.casefold()
        for bad in ("kesinlikle yüksel", "kesinlikle düş", "mutlaka yüksel", "mutlaka düş", "will surely", "guaranteed"):
            if bad in low:
                raise ValueError("Kesin fiyat tahmini içeren ifade kabul edilmez")
        return v


class Counterargument(_Cited):
    # M3.7: dayanak türü — source_contradiction (kaynak çelişkisi) | logical_limit (mantıksal sınırlama) | no_counter_evidence | '' (eski)
    basis: str = ""
    ungrounded_terms: list[str] = []  # kaynakta geçmeyen özel isimler (modelin kendi bilgisi); karşı argüman işaretlenir


class Unknown(BaseModel):
    question: str = Field(min_length=1, max_length=400)
    reason: str = Field(min_length=1, max_length=400)
    origin: str = ""  # code (kodla üretilen eksik bilgi) | guard (koruma çıkardı) | '' (eski)
    # M10.27: korumanın çıkardığı ifadenin TAMAMI (soru metninde yalnız ilk 120 karakter var). Eski analizlerde yok.
    removed_text: str | None = Field(default=None, max_length=2000)
    # M10.53: koruma kaydının ait olduğu bölüm (interpretations | prediction | watch_items | facts | …). Eski kayıtlarda okuma anında
    # soru etiketinden çıkarılır (service._guard_layer); çıkarılamazsa ''.
    layer: str = ""


Horizon = Literal["1 hafta", "1 ay", "3 ay"]
NO_PREDICTION = "Bu olay için kaynaklarla desteklenen bir tahmin üretilemedi"


def _max_sentences(v: str, n: int) -> str:
    if len(sentences(v)) > n:
        raise ValueError(f"En fazla {n} cümle")
    return v


class PredictionItem(BaseModel):
    """M10.0: kesin yön tahmini. `direction` yalnızca up/down (yönsüz/belirsiz değer YOK: yön verilemiyorsa öğe yazılmaz).
    Olasılık yüzdesi alanı kasıtlı yok."""
    ticker_or_entity: str = Field(min_length=1, max_length=100)
    direction: Literal["up", "down"]
    horizon: Horizon
    rationale: str = Field(min_length=1, max_length=600)  # 1–3 cümle
    evidence_refs: list[str] = Field(min_length=1)
    strongest_counter: str = Field(min_length=1, max_length=300)  # 1 cümle
    generic: bool = False  # True: kod şablonu (DEMO), model tahmini değil

    @field_validator("rationale")
    @classmethod
    def _rationale_len(cls, v: str) -> str:
        return _max_sentences(v, 3)

    @field_validator("strongest_counter")
    @classmethod
    def _counter_len(cls, v: str) -> str:
        return _max_sentences(v, 1)


class Prediction(BaseModel):
    items: list[PredictionItem] = []
    unknown: str = ""  # öğe yoksa nedeni (ör. NO_PREDICTION); öğe varsa boş


class AnalysisContent(BaseModel):
    facts: list[Fact] = []
    source_claims: list[SourceClaim] = []
    interpretations: list[Interpretation] = []
    counterarguments: list[Counterargument] = []
    unknowns: list[Unknown] = []
    watch_items: list[str] = []
    prediction: Prediction | None = None  # None: M10.0 öncesi önbellek kaydı (tahmin üretilmemişti)


class AnalysisMeta(BaseModel):
    analysis_id: int | None = None
    event_id: int
    provider: str
    model: str
    is_demo: bool  # mock/demo çıktı: arayüzde açıkça etiketlenir
    external: bool = False  # True: kaynak üst verisi bu sağlayıcıya (3. taraf) gönderildi
    schema_version: str = SCHEMA_VERSION
    prompt_version: str
    input_hash: str
    source_ids: list[int]  # kullanılan kaynak kayıt kimlikleri
    support_level: SupportLevel
    support_reason: str
    created_at: str
    cached: bool = False
    duration_seconds: float | None = None  # sağlayıcı çağrısının süresi (yerel model için bilgi)
    stale: bool = False  # kaynaklar/olay bilgisi analizden sonra değişti; yeniden üretim gerekir
    dropped_statements: int = 0  # doğrulayıcının kaynaksız/geçersiz olduğu için çıkardığı ifade sayısı
    excluded_sources: list[str] = []  # veri politikası nedeniyle AI girdisine alınmayan kaynaklar (neden ile)
    # M3.8: haber/duyuru GÖVDESİ bu sistemde saklanmıyor ve sağlayıcıya gönderilmiyor; analiz yalnızca başlık + üst veriye dayanır.
    body_available: bool = False
    excerpt_available: bool = False  # M10.3: en az bir kaynağın kısa yayıncı özeti modele verildi (gövde yine yok)


class ProviderInfo(BaseModel):
    """Arayüzün sağlayıcı seçimi için: hangi sağlayıcı, hangi model, yerel mi, DEMO mu, erişilebilir mi."""
    name: str
    label: str
    model: str
    is_demo: bool
    external: bool
    default: bool = False
    available: bool = True
    detail: str | None = None


class EventAnalysis(BaseModel):
    meta: AnalysisMeta
    sources: list[SourceRef]
    content: AnalysisContent
    disclaimer: str = ("Yorumlar yapay zekâ çıktısıdır. Tahmin yapay zekâ çıktısıdır ve gerekçeleri aşağıdadır; yatırım tavsiyesi değildir. "
                       "Olgular yalnızca saklanan kaynak metaverisine dayanır; kaynak iddiaları doğrulanmış sayılmaz.")
