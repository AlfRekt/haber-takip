"""M10.63: kuralların tür VERMEDİĞİ olaylar için yerel model ile "olay mı, değil mi" kararı. Varsayılan KAPALI.

* Girdi yalnız başlık + yayıncı + kaynak türü (haber gövdesi/özeti yok; zaten saklanmıyor).
* Çıktı: `event` / `not_event` / `unsure` + güven + kısa gerekçe. Model çıktısı güvenilmez: katı ayrıştırılır, şemaya uymayan
  her çıktı `unsure` sayılır (olay olarak kalır).
* Yalnız yüksek güvenli `not_event` belgeye dönmeye ADAYDIR (`should_demote`); gerisi olay kalır. Bu modül DB'ye yazmaz.
* Sağlayıcı değiştirilebilir: `EventFilter` arayüzü; şimdilik yalnız yerel Ollama (127.0.0.1'e kilitli `OllamaProvider` istemcisi).
"""
import json
from dataclasses import dataclass
from typing import Protocol

from .errors import InvalidProviderOutput
from .providers.ollama import THINK_RE, OllamaProvider

PROMPT_VERSION = "event-filter-1"
LABELS = ("event", "not_event", "unsure")
CONFIDENCES = ("high", "medium", "low")

SYSTEM = """You screen headlines for a weekly market-intelligence report (US and Chinese tech companies, US energy, macroeconomics,
geopolitics, regulation). Decide whether the headline reports a NEW, CONCRETE development that deserves its own line in the
report ("event"), or is something else ("not_event").

event = someone did or officially announced something concrete and new. Examples: lawsuit, investigation, court or regulatory
decision, fine, sanction, export control, tariff or trade measure, earnings or guidance, filing, merger or acquisition, large
investment, partnership or contract, product launch or product failure, outage, accident, cyber incident, layoffs, executive
change, dividend, central-bank or government policy decision, official economic data release, supply disruption.

not_event = everything else. Examples: opinion, analysis or explainer ("Is X a buy?", "What it means for X stock",
"3 stocks to watch", "Here's why", listicles); a story about a share-price move whose headline gives no new underlying fact;
analyst ratings or price targets; market wraps, previews, weekly calendars; company blog posts, feature stories, how-to,
customer stories, event recaps; personal finance; law-firm investor notices; interviews and profiles; a politician's or
executive's comments without an official action.

unsure = the headline alone cannot tell.

Rules: judge only from the given headline and metadata; do not use outside knowledge and do not assume facts not in the
headline. Use confidence "high" only when the headline pattern is unambiguous. Reason: one short sentence."""


@dataclass(frozen=True)
class FilterItem:
    title: str
    sources: tuple[tuple[str, str], ...]  # (yayıncı, kaynak türü); en çok ilk 3'ü gönderilir


@dataclass(frozen=True)
class Verdict:
    label: str  # event | not_event | unsure
    confidence: str  # high | medium | low
    reason: str


class EventFilter(Protocol):
    name: str
    model: str
    prompt_version: str

    def judge(self, item: FilterItem) -> Verdict:
        """Sağlayıcıya ulaşılamazsa ProviderUnavailable/ProviderModelNotFound yükseltir (çağıran durdurur; olay olduğu gibi kalır)."""
        ...


def should_demote(v: Verdict) -> bool:
    """Önerilen karar eşiği: yalnız yüksek güvenli `not_event` belgeye dönmeye aday."""
    return v.label == "not_event" and v.confidence == "high"


def user_message(item: FilterItem) -> str:
    lines = [f"Headline: {item.title.strip()[:300]}"]
    for pub, st in item.sources[:3]:
        lines.append(f"Source: {pub[:100]} ({st})")
    return "\n".join(lines)


SCHEMA = {
    "type": "object",
    "properties": {
        "reason": {"type": "string"},
        "label": {"type": "string", "enum": list(LABELS)},
        "confidence": {"type": "string", "enum": list(CONFIDENCES)},
    },
    "required": ["reason", "label", "confidence"],
}


def parse_verdict(text: str) -> Verdict:
    """Şemaya uymayan çıktı `unsure`/low olur: belirsizlikte olay olarak kalsın (en pahalı hata gerçek olayı kaybetmek)."""
    try:
        obj = json.loads(THINK_RE.sub("", text or "").strip())
        label, conf, reason = obj["label"], obj["confidence"], str(obj.get("reason") or "")
        if label in LABELS and conf in CONFIDENCES:
            return Verdict(label, conf, reason.strip()[:300])
    except (ValueError, TypeError, KeyError):
        pass
    return Verdict("unsure", "low", "model çıktısı şemaya uymadı")


class OllamaEventFilter:
    name = "ollama"

    def __init__(self, llm: OllamaProvider):
        # Aynı güvenlik kilitli istemci (yalnız 127.0.0.1, vekil yok, yönlendirme yok, yeniden deneme yok) yeniden kullanılır.
        self._llm = llm
        self.model = llm.model
        self.prompt_version = PROMPT_VERSION

    def judge(self, item: FilterItem) -> Verdict:
        try:
            return parse_verdict(self._llm._chat(SYSTEM, user_message(item), SCHEMA))
        except InvalidProviderOutput as exc:  # kesilmiş/bozuk yanıt → olay olarak kalır; ulaşılamayan sunucu yükselir
            return Verdict("unsure", "low", f"geçersiz çıktı: {str(exc)[:120]}")


def make_filter(settings) -> OllamaEventFilter:
    """Elle çalışan salt okunur ölçüm aracı içindir (bayraktan bağımsız). Otomatik yollar `filter_from_settings` kullanmalı."""
    return OllamaEventFilter(OllamaProvider(settings.ollama_base_url, settings.ollama_model, num_ctx=settings.ollama_num_ctx,
                                            num_predict=200, timeout=settings.ollama_timeout_seconds))


def filter_from_settings(settings) -> EventFilter | None:
    """`LLM_EVENT_FILTER_ENABLED=false` (varsayılan) ise None: hiçbir otomatik yol modeli çağırmaz."""
    return make_filter(settings) if settings.llm_event_filter_enabled else None
