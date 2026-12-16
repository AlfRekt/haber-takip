"""Analiz servisi (M3.3): girdi hazırlama → politika → (önbellek) → sağlayıcı → KAYNAK DENETİMİ → kayıt.

Sağlayıcı çıktısına güvenilmez: `ground()` her ifadeyi kaynak takma adlarına karşı denetler; kaynaksız/geçersiz ifade
tahmin olarak SUNULMAZ, `unknowns` içine "desteklenmeyen ifade çıkarıldı" olarak taşınır. Analiz sayfa açılışında OTOMATİK
üretilmez; kullanıcı eylemiyle üretilir ve önbelleğe alınır.
"""
import dataclasses
import hashlib
import json
import logging
import re
import time
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session, object_session

from ..ingestion.classify import TOPIC_LABELS, topic_for
from ..config import settings
from ..models import Event, EventAnalysisRow, RawRecord
from ..verification import verify
from ..claim_verification import claim_status, resolve_sources, source_texts
from .errors import (InvalidProviderOutput, ProviderAuthFailed, ProviderError, ProviderModelNotFound, ProviderQuotaExceeded,
                     ProviderUnavailable, redact)
from .concepts import fold, process_concepts_in, ungrounded_concepts
from .glossary import language_problem
from .guards import TOKEN_RE, Corpus, unhedged_sentences, ungrounded_numbers, ungrounded_terms
from .strict import (content_claim_problem, evidence_ref, fabricated_outcome, inference_problem, intent_cause_problem, near_duplicate,
                     process_effect_problem, scenario_polarity_problem, vague_effect_problem,
                     unqualified_sentences)
from .permissions import exclusion_reason, local_excerpt_key
from .predcheck import prediction_problem
from .provider import AnalysisInput, AnalysisProvider
from .compose import compose_effect
from .schema import (NO_PREDICTION, SCHEMA_VERSION, AnalysisContent, ClaimVerification, AnalysisMeta, Counterargument, EventAnalysis, Fact,
                     Interpretation, Prediction, SourceClaim, SourceRef, SupportLevel, Unknown)


log = logging.getLogger(__name__)


class AnalysisError(Exception):
    pass


class NotAnalyzable(AnalysisError):
    """Olay türü analiz edilemez (belge/gösterge) veya uygun kaynak yok."""


def _iso(dt) -> str | None:
    return dt.isoformat() if dt else None


def prepare(event: Event, external: bool = False) -> tuple[AnalysisInput, list, list[str], str]:
    """(girdi, uygun kaynak nesneleri, hariç tutulanların nedenleri, destek gerekçesi)"""
    eligible, excluded = [], []
    for s in event.sources:
        why = exclusion_reason(s, external)
        if why is None:
            eligible.append(s)
        else:
            excluded.append(f"{s.publisher} ({s.provider}): {why}")
    # Kimlikten bağımsız kararlı sıra: yayın zamanı, sonra URL
    eligible.sort(key=lambda s: (s.published_at, s.url))
    excerpts = _excerpts(event, eligible, external)
    refs = [SourceRef(ref=f"S{i}", source_id=s.id, url=s.url, publisher=s.publisher, source_type=s.source_type, title=s.title,
                      published_at=None if s.published_at_estimated else _iso(s.published_at), contradicts=bool(s.contradicts),
                      excerpt=excerpts.get(s.id))
            for i, s in enumerate(eligible, 1)]
    if not eligible:
        level, reason = "insufficient", "AI girdisine alınabilecek kaynak yok"
    else:
        v = verify(eligible)
        level = "adequate" if v.independent_sources >= 2 else "limited"
        reason = f"Bağımsız kaynak sayısı: {v.independent_sources}. {v.reason}"
    topic = TOPIC_LABELS.get(topic_for(event.event_type), "Sınıflandırılmamış")
    data = AnalysisInput(
        event_id=event.id, title=event.title, event_type=event.event_type, topic_label=topic,
        companies=tuple(event.companies or ()), sectors=tuple(event.sectors or ()), countries=tuple(event.countries or ()),
        event_date=_iso(event.event_date) or "", verification_status=event.verification_status, support_level=level,
        sources=tuple(refs), source_notes={r.ref: s.claim for r, s in zip(refs, eligible) if s.claim},
        publisher_claims={r.ref: s.claim for r, s in zip(refs, eligible) if s.claim and s.provider is None},
    )
    return data, eligible, excluded, reason


EXCERPT_MAX = 280
_WS = re.compile(r"\s+")


def _excerpts(event: Event, eligible: list, external: bool) -> dict[int, str]:
    """M10.3: izin kaydında `local_excerpt_key` tanımlı kaynakların ham kaydındaki kısa yayıncı özeti (source_id -> metin).
    Yalnız YEREL sağlayıcı için; harici sağlayıcıya özet hiç okunmaz. Özet yoksa/okunamazsa kaynak yalnız başlıkla kalır."""
    keys = {s.id: k for s in eligible if s.external_id and (k := local_excerpt_key(s.provider, external))}
    db = object_session(event)
    if not keys or db is None:
        return {}
    by_src = {(s.provider, s.external_id): s.id for s in eligible if s.id in keys}
    out = {}
    for raw in db.scalars(select(RawRecord).where(RawRecord.provider.in_({p for p, _ in by_src}),
                                                   RawRecord.provider_id.in_({x for _, x in by_src}))):
        sid = by_src.get((raw.provider, raw.provider_id))
        val = (raw.payload or {}).get(keys.get(sid, "")) if sid else None
        if isinstance(val, str) and (text := _WS.sub(" ", val).strip()[:EXCERPT_MAX]):
            out[sid] = text
    return out


def input_hash(data: AnalysisInput, provider: AnalysisProvider) -> str:
    """Kaynak DB kimliklerinden (event_id, source_id) bağımsız: modele/korumalara görünen TÜM içerik alanları + sürümler.
    Not ve yayıncı iddiası kaynak takma adıyla (S1…) birlikte hesaplanır: aynı not başka kaynağa taşınırsa hash değişir."""
    blob = {
        "event": [data.title, data.event_type, sorted(data.companies), list(data.sectors), list(data.countries), data.topic_label,
                  data.verification_status, data.event_date, data.support_level],
        "sources": [[s.ref, s.url, s.title, s.publisher, s.source_type, s.published_at, s.contradicts] for s in data.sources],
        "notes": sorted(data.source_notes.items()), "pub_claims": sorted(data.publisher_claims.items()),
        "v": [SCHEMA_VERSION, provider.name, provider.model, provider.prompt_version],
    }
    if any(s.excerpt for s in data.sources):  # M10.3: özet modele gider → anahtara girer (özetsiz kayıtların anahtarı DEĞİŞMEZ)
        blob["excerpts"] = [[s.ref, s.excerpt] for s in data.sources if s.excerpt]
    if settings.analysis_compose_enabled:  # M3.9: composer açıkken çıktı farklıdır → önbellek anahtarı ayrılır (kapalıyken anahtar DEĞİŞMEZ)
        blob["compose"] = True
    return hashlib.sha256(json.dumps(blob, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def build_corpus(data: AnalysisInput) -> Corpus:
    """Korumalar için girdide gerçekten geçen metinler (olay üst verisi + kaynak üst verisi + sistem notları + yayıncı iddiaları)."""
    texts = [data.title, data.event_date, *data.companies, *data.sectors, *data.countries]
    for s in data.sources:
        texts += [s.title or "", s.publisher, s.published_at or "", s.source_type, s.excerpt or ""]
    texts += list(data.source_notes.values()) + list(data.publisher_claims.values())
    base = Corpus.build(texts)
    # M10.3: kısa yayıncı özeti o kaynağın metnidir (alıntı/kavram dayanağı olabilir; başka kaynağa sayılmaz)
    ref_texts = {s.ref: fold(" ".join(x for x in (s.title, s.excerpt, data.publisher_claims.get(s.ref), data.source_notes.get(s.ref)) if x))
                 for s in data.sources}
    concept_text = " ".join([data.title, *data.companies, *data.sectors, *data.countries, *ref_texts.values()])
    # Şirket, SEKTÖR ve ÜLKE adları olayın kendi üst verisidir (modele girdi olarak verildi): ifadede geçmeleri kavram denetimini tetiklemez
    # ('Yazılım ve bulut' sektörü, 'Örnek Bulut Ltd.' şirketi). Bu, v3 ilk geçişinde gözlenen 4 yanlış pozitifin düzeltmesidir.
    names = tuple(n for n in (*data.companies, *data.sectors, *data.countries) if n)
    return dataclasses.replace(base, ref_texts=ref_texts, concept_text=concept_text, names=names)


def scrub_names(text: str, names) -> str:
    """Şirket adlarını ifadeden çıkarır (kavram denetimi için): adın içindeki 'Bulut', 'Çip' gibi sözcükler kavram sayılmasın."""
    for n in sorted(names, key=len, reverse=True):
        text = re.sub(re.escape(n.strip()), " ", text, flags=re.I)
    return text


def ground(content: AnalysisContent, valid_refs: set[str], level: SupportLevel, corpus: Corpus | None = None,
           compose: bool | None = None) -> tuple[AnalysisContent, int]:
    """`ground_detailed` ile aynı; yalnızca (içerik, çıkarılan ifade sayısı) döner."""
    out, removed = ground_detailed(content, valid_refs, level, corpus, compose)
    return out, len(removed)


LABELS = {"duplicate": "Tekrar eden yorum", "ref": "Dayanak bulunamadı", "evidence": "Dayanak bulunamadı (alıntı kaynakta yok)", "number": "Kaynakta olmayan sayı",
          "name": "Kaynakta olmayan özel isim", "concept": "Kaynakta dayanağı olmayan kavram", "intent": "Dayanaksız niyet/neden-sonuç ifadesi",
          "unhedged": "Çekincesiz ifade", "language": "Terminoloji/dil denetimi", "inference": "Kesin çıkarım fiili",
          "process": "Dayanaksız süreç-etki iddiası", "content": "Haber içeriği bilgisi (gövde yok)",
          "outcome": "Kaynakta olmayan karar/sonuç", "polarity": "Senaryo yönü çelişkili", "vague": "Yönsüz/genel ifade",
          "similar": "Yoruma çok benzeyen çıkarım/senaryo", "other": "Çıkarıldı"}


def ground_detailed(content: AnalysisContent, valid_refs: set[str], level: SupportLevel,
                    corpus: Corpus | None = None, compose: bool | None = None) -> tuple[AnalysisContent, list[dict]]:
    """Kaynaksız/geçersiz/dayanaksız ifadeleri çıkarıp `unknowns`a ("Dayanak bulunamadı …") taşır.
    Dönüş: (temiz içerik, çıkarılan ifadelerin AYRINTISI: [{layer, text, code, reason}]).

    `corpus` verilirse (gerçek modeller) sayı/özel isim denetimi uygulanır; `corpus.ref_texts` doluysa (varsayılan) ek olarak M3.7 KATI
    yorum denetimleri (alıntı doğrulama, kavram dayanağı, niyet/neden-sonuç, çekince, dil) uygulanır."""
    unknowns = list(content.unknowns)
    removed: list[dict] = []
    strict = corpus is not None and bool(corpus.ref_texts)

    def keep(refs: list[str]) -> list[str]:
        return [r for r in dict.fromkeys(refs) if r in valid_refs]

    def drop(layer: str, text: str, code: str, reason: str, label: str | None = None):
        removed.append({"layer": layer, "text": text, "code": code, "reason": reason})
        unknowns.append(Unknown(question=f"{label or LABELS.get(code, LABELS['other'])}: «{text[:120]}»", reason=reason, origin="guard",
                                removed_text=text[:2000] or None, layer=layer))

    NOREF = "Geçerli bir kaynağa dayandırılamadığı için çıkarıldı; tahmin olarak sunulmadı."

    def numbers_names(text: str, names_too: bool) -> tuple[str | None, str | None, list[str]]:
        """(sayı nedeni, isim nedeni, işaretlenecek terimler)"""
        if corpus is None:
            return None, None, []
        nums = ungrounded_numbers(text, corpus)
        if nums:
            return (f"Kaynak başlıklarında/üst verisinde bulunmayan sayı içerdiği için çıkarıldı ({', '.join(nums[:3])}); "
                    "model bilgisi olgu olarak sunulmaz."), None, []
        terms = ungrounded_terms(text, corpus)
        if terms and names_too:
            return None, (f"Kaynak başlıklarında/üst verisinde bulunmayan özel isim içerdiği için çıkarıldı ({', '.join(terms[:3])}); "
                          "model bilgisi olgu olarak sunulmaz."), []
        return None, None, ([] if names_too else terms[:5])

    facts = []
    for f in content.facts:
        refs = keep(f.source_refs)
        if not refs:
            drop("facts", f.text, "ref", NOREF, "Desteklenmeyen olgu")
            continue
        n, nm, _ = numbers_names(f.text, True)
        if n or nm:
            drop("facts", f.text, "number" if n else "name", n or nm, "Kaynakta olmayan olgu")
        else:
            facts.append(Fact(text=f.text, source_refs=refs))
    claims = []
    for c in content.source_claims:
        refs = keep(c.source_refs)
        if not refs:
            drop("source_claims", c.text, "ref", NOREF, "Desteklenmeyen kaynak iddiası")
            continue
        n, nm, _ = numbers_names(c.text, True)
        if n or nm:
            drop("source_claims", c.text, "number" if n else "name", n or nm, "Kaynakta olmayan iddia")
        else:
            claims.append(SourceClaim(text=c.text, attributed_to=c.attributed_to, source_refs=refs, verified=False))

    interps = []
    seen_texts: set[str] = set()
    for i in content.interpretations:
        refs = keep(i.basis_refs)
        if not refs:
            drop("interpretations", i.text, "ref", NOREF, "Desteklenmeyen yorum")
            continue
        if strict:
            ev_ref = evidence_ref(i.evidence, refs, corpus.ref_texts)
            if ev_ref is None:
                drop("interpretations", i.text, "evidence",
                     "Yorumun dayanak olarak gösterdiği alıntı (veya alıntı yok) gösterilen kaynakta kelimesi kelimesine bulunamadı; "
                     "kaynakla desteklenemediği için çıkarıldı.")
                continue
            lang = language_problem(i.text, corpus.names)
            if lang:
                drop("interpretations", i.text, "language", f"Terminoloji/dil denetimi: {lang}.")
                continue
            n, nm, _ = numbers_names(i.text, True)
            if n or nm:
                drop("interpretations", i.text, "number" if n else "name", n or nm)
                continue
            # M3.8: kavram dayanağı, alıntının GERÇEKTEN geçtiği kaynağın metnine karşı aranır (başka bir kaynakta geçmesi yetmez)
            bad = [(name, w) for name, w in ungrounded_concepts(scrub_names(i.text, corpus.names), corpus.ref_texts[ev_ref])]
            if bad:
                drop("interpretations", i.text, "concept",
                     f"Alıntının geldiği kaynakta ({ev_ref}) karşılığı olmayan kavram içeriyor ({', '.join(b[0] for b in bad[:3])}); "
                     "bu kavram başka bir kaynakta geçse bile bu kaynakla desteklenmediği için çıkarıldı.")
                continue
            why = fabricated_outcome(i.text, corpus.ref_texts[ev_ref])  # M10.55
            if why:
                drop("interpretations", i.text, "outcome", f"{why}; kaynakta olmayan bir olay/sonuç olmuş gibi yazılamaz, çıkarıldı.")
                continue
            why = process_effect_problem(i.text, i.evidence, process_concepts_in(i.text))
            if why:
                drop("interpretations", i.text, "process", f"{why}; kaynakta açık dayanak olmadığı için çıkarıldı.")
                continue
            why = intent_cause_problem(i.text, i.evidence, i.kind)
            if why:
                drop("interpretations", i.text, "intent", f"{why}; kaynakta açık dayanak olmadığı için çıkarıldı.")
                continue
            why = inference_problem(i.text)
            if why:
                drop("interpretations", i.text, "inference", f"{why}; yorumlar 'olabilir/olası' gibi çekinceli olmalı.")
                continue
            why = content_claim_problem(i.text, i.evidence)
            if why:
                drop("interpretations", i.text, "content", f"{why}; kaynakta açık dayanak olmadığı için çıkarıldı.")
                continue
            bad_sents = unqualified_sentences(i.text)
            if bad_sents:
                drop("interpretations", i.text, "unhedged",
                     f"Çekincesiz/genelleyici ifade içeriyor («{bad_sents[0][:80]}»); yorumlar 'olabilir/olası/eğer' gibi çekinceli olmalı.",
                     "Çekincesiz kesin yargı içeren yorum")
                continue
            # M10.56: çıkarım/senaryo kalite korumaları (yalnız inference/scenario_* türleri; diğer türlerde None döner)
            why, code = scenario_polarity_problem(i.kind, i.text), "polarity"
            if not why:
                why, code = vague_effect_problem(i.kind, i.text), "vague"
            if not why and i.kind in ("inference", "scenario_positive", "scenario_negative"):
                # olumlu/olumsuz senaryo çifti bilerek ayna cümledir ("kaldırılırsa … artabilir" / "artarsa … azalabilir"): birbirine karşı denetlenmez
                why, code = near_duplicate(i.text, [k.text for k in interps if not (i.kind.startswith("scenario") and k.kind.startswith("scenario"))]), "similar"
            if why:
                drop("interpretations", i.text, code, f"{why}; gösterilmedi.")
                continue
            # M3.9: tüm mevcut denetimleri GEÇEN yorumda hedef/yön doğrulanırsa cümleyi kod kurar (dar grup; doğrulanamazsa model metni aynen kalır)
            # Varsayılan KAPALI (`settings.analysis_compose_enabled`; `compose` verilirse o geçerli): kapalıyken model metni aynen kalır, composed=False
            out_text = (compose_effect(kind=i.kind, target=i.effect_target, direction=i.effect_direction, evidence=i.evidence)
                        if (settings.analysis_compose_enabled if compose is None else compose) else None)
            if fold(out_text or i.text) in seen_texts:
                drop("interpretations", i.text, "duplicate", "Aynı metin başka bir yorumda zaten var; tekrar gösterilmedi.")
                continue
            seen_texts.add(fold(out_text or i.text))
            interps.append(Interpretation(kind=i.kind, text=out_text or i.text, basis_refs=refs, confidence="low", evidence=i.evidence,
                                          evidence_ref=ev_ref, speculative=True, effect_target=i.effect_target,
                                          effect_direction=i.effect_direction, composed=out_text is not None))
            continue
        # ---- eski (M3.5/M3.6) yol: yalnızca sayı/isim + 'definitive' çekince ----
        n, nm, terms = numbers_names(i.text, False)
        if n:
            drop("interpretations", i.text, "number", n, "Kaynakta olmayan sayı içeren yorum")
            continue
        if corpus is not None and (flat := unhedged_sentences(i.text)):
            drop("interpretations", i.text, "unhedged",
                 f"Niyet/sonuç bir olgu gibi çekincesiz yazıldığı için çıkarıldı («{flat[0][:80]}»); yorumlar 'olabilir/olası' gibi çekinceli olmalı.",
                 "Çekincesiz kesin yargı içeren yorum")
            continue
        conf = i.confidence if level == "adequate" and not terms else "low"  # teyit yok / kaynakta olmayan terim → düşük güven
        interps.append(Interpretation(kind=i.kind, text=i.text, basis_refs=refs, confidence=conf, ungrounded_terms=terms, evidence=i.evidence,
                                      generic=i.generic))
    counters = []
    for c in content.counterarguments:
        refs = keep(c.source_refs)
        if not refs:
            drop("counterarguments", c.text, "ref", NOREF, "Desteklenmeyen karşı argüman")
            continue
        n, _, terms = numbers_names(c.text, False)
        if n:
            drop("counterarguments", c.text, "number", n, "Kaynakta olmayan sayı içeren karşı argüman")
        else:
            counters.append(Counterargument(text=c.text, source_refs=refs, ungrounded_terms=terms, basis=c.basis))
    watch = []
    for w in content.watch_items:
        if strict:
            n, nm, _ = numbers_names(w, True)
            if n or nm:
                drop("watch_items", w, "number" if n else "name", n or nm, "Çıkarıldı (izleme maddesi)")
                continue
            bad = ungrounded_concepts(scrub_names(w, corpus.names), corpus.concept_text)
            lang = language_problem(w, corpus.names)
            if bad or lang:
                drop("watch_items", w, "concept" if bad else "language",
                     (f"Kaynakta karşılığı olmayan kavram ({', '.join(b[0] for b in bad[:3])})" if bad else f"Terminoloji/dil denetimi: {lang}") + "; çıkarıldı.",
                     "Çıkarıldı (izleme maddesi)")
                continue
        watch.append(w)
    prediction = _ground_prediction(content.prediction, valid_refs, corpus, drop)
    if strict and not interps:
        unknowns.append(Unknown(question="Yapay zekâ yorumu var mı?", origin="guard",
                                reason="Model yorum üretmedi veya ürettiği yorumların tümü denetimde çıkarıldı (bkz. 'Dayanak bulunamadı' kayıtları)."))
    if not facts:
        unknowns.append(Unknown(question="Kaynaklı hangi olgular var?", reason="Hiçbir olgu geçerli kaynakla desteklenemedi.", origin="guard"))
    return AnalysisContent(facts=facts, source_claims=claims, interpretations=interps, counterarguments=counters,
                           unknowns=unknowns, watch_items=watch, prediction=prediction), removed


def _ground_prediction(pred: Prediction | None, valid_refs: set[str], corpus: Corpus | None, drop) -> Prediction:
    """M10.0: tahmin bölümü denetimi. Çekince kuralları (HEDGE_RE / 'unhedged' / kesin çıkarım fiili / niyet-neden) BURADA UYGULANMAZ:
    kesin yön tahmini istenen davranıştır. UYGULANANLAR: her atıf geçerli S# olmalı (geçersiz/eksik atıf → öğe kaydedilmez) ve
    gerçek modellerde (corpus) uydurma koruması: kaynakta olmayan sayı/özel isim/kavram, gövde iddiası, dil denetimi, kaynakta geçmeyen varlık."""
    items = []
    for it in (pred.items if pred else []):
        label = f"Tahmin ({it.ticker_or_entity})"
        if any(fold(x.ticker_or_entity) == fold(it.ticker_or_entity) for x in items):  # aynı varlığa ikinci (çelişebilecek) yön gösterilmez
            drop("prediction", it.rationale, "duplicate", "Aynı varlık için tahmin zaten var; ikinci tahmin gösterilmedi.", label)
            continue
        if any(r not in valid_refs for r in it.evidence_refs):
            drop("prediction", it.rationale, "ref", "Tahmin geçerli bir kaynağa (S#) dayandırılamadığı için kaydedilmedi.", label)
            continue
        if corpus is not None:
            text = f"{it.rationale} {it.strongest_counter}"
            entity_ok = all(w.casefold() in corpus.words for w in TOKEN_RE.findall(it.ticker_or_entity))
            nums, terms = ungrounded_numbers(text, corpus), ungrounded_terms(text, corpus)
            cited = " ".join(corpus.ref_texts.get(r, "") for r in it.evidence_refs)
            bad = ungrounded_concepts(scrub_names(text, corpus.names), cited) if corpus.ref_texts else []
            lang = language_problem(text, corpus.names)
            why = (("tahmin edilen varlık kaynaklarda/olay üst verisinde geçmiyor" if not entity_ok else None)
                   or (f"kaynakta olmayan sayı ({', '.join(nums[:3])})" if nums else None)
                   or (f"kaynakta olmayan özel isim ({', '.join(terms[:3])})" if terms else None)
                   or (f"atıf yapılan kaynakta karşılığı olmayan kavram ({', '.join(b[0] for b in bad[:3])})" if bad else None)
                   or fabricated_outcome(text, cited)  # M10.55: tahmin gerekçesinde/karşı argümanda uydurma faiz kararı
                   or content_claim_problem(text, "") or (f"Terminoloji/dil denetimi: {lang}" if lang else None))
            if why:
                drop("prediction", it.rationale, "other", f"{why}; model bilgisi kaynaklı tahmin gibi sunulmaz, tahmin kaydedilmedi.", label)
                continue
            # M10.4: çelişki / İngilizce yer adı / mekanizma listesi (şirket adları çıkarılarak: 'Korean Air' yer adı sayılmaz)
            if why := prediction_problem(scrub_names(it.rationale, corpus.names), it.direction):
                drop("prediction", it.rationale, "quality", f"Kalite denetimi: {why}; tahmin gösterilmedi.", label)
                continue
        items.append(it)
    return Prediction(items=items, unknown="" if items else ((pred.unknown if pred and not pred.items else "") or NO_PREDICTION))


def _with_claim_status(a: EventAnalysis, event: Event) -> EventAnalysis:
    """M10.18: her olgu ve kaynak iddiasına, yalnız atıf yaptığı kaynaklardan hesaplanan doğrulama durumu ekler (okuma anında)."""
    by_ref = resolve_sources(a.sources, event.sources)
    texts = source_texts(a.sources, by_ref)
    names = tuple(n for n in (*(event.companies or []), *(event.sectors or []), *(event.countries or [])) if n)
    contra = any(s.contradicts for s in event.sources)
    for item in [*a.content.facts, *a.content.source_claims]:
        c = claim_status(item.source_refs, by_ref, contra, item.text, texts, names)
        item.verification = ClaimVerification(**dataclasses.asdict(c))
    return a


def _to_analysis(row: EventAnalysisRow, cached: bool, stale: bool, event: Event | None = None) -> EventAnalysis:
    a = _build_analysis(row, cached, stale)
    return _with_claim_status(a, event) if event is not None else a


def _build_analysis(row: EventAnalysisRow, cached: bool, stale: bool) -> EventAnalysis:
    p = row.payload
    meta = AnalysisMeta(
        analysis_id=row.id, event_id=row.event_id, provider=row.provider, model=row.model, is_demo=row.is_demo,
        schema_version=row.schema_version, prompt_version=row.prompt_version, input_hash=row.input_hash,
        source_ids=list(row.source_ids or []), support_level=row.support_level, support_reason=p.get("support_reason", ""),
        created_at=row.created_at.isoformat(), cached=cached, stale=stale, dropped_statements=p.get("dropped_statements", 0),
        excluded_sources=p.get("excluded_sources", []), external=p.get("external", False),
        duration_seconds=p.get("duration_seconds"), body_available=p.get("body_available", False),
        excerpt_available=any(s.get("excerpt") for s in p["sources"]),
    )
    content = AnalysisContent(**p["content"])
    for u in content.unknowns:
        if u.origin == "guard" and not u.layer:
            u.layer = _guard_layer(u.question)
    return EventAnalysis(meta=meta, sources=[SourceRef(**s) for s in p["sources"]], content=content)


# M10.53: M10.53 öncesi koruma kayıtlarında bölüm yok; `drop()` etiketlerinden (soru metninin «'den önceki kısmı) çıkarılır.
_INTERP_LABELS = {*LABELS.values(), "Desteklenmeyen yorum", "Kaynakta olmayan sayı içeren yorum", "Çekincesiz kesin yargı içeren yorum"}


def _guard_layer(question: str) -> str:
    label = question.split(": «", 1)[0] if ": «" in question else ""
    if label.startswith("Tahmin ("):
        return "prediction"
    if label.startswith("Çıkarıldı (izleme"):
        return "watch_items"
    return "interpretations" if label in _INTERP_LABELS else ""


class AnalysisProviderFailure(AnalysisError):
    """Sağlayıcı çağrısı başarısız. `kind`: quota | auth | model_not_found | unavailable | invalid_output | unexpected. Mesaj maskelenmiştir."""

    def __init__(self, kind: str, message: str):
        super().__init__(message)
        self.kind, self.message = kind, message


def _call_provider(provider: AnalysisProvider, data: AnalysisInput) -> AnalysisContent:
    """Sağlayıcıyı BİR KEZ çağırır (otomatik yeniden deneme yok). Hatalar sınıflandırılır, sırlar maskelenir; başarısız sonuç
    önbelleğe/veritabanına yazılmaz."""
    secrets = tuple(getattr(provider, "secrets", ()) or ())
    try:
        out = provider.analyze(data)
    except ProviderError as exc:
        kind = ("quota" if isinstance(exc, ProviderQuotaExceeded) else "auth" if isinstance(exc, ProviderAuthFailed)
                else "model_not_found" if isinstance(exc, ProviderModelNotFound) else "unavailable" if isinstance(exc, ProviderUnavailable) else "invalid_output" if isinstance(exc, InvalidProviderOutput) else "unexpected")
        msg = redact(str(exc), secrets)
    except Exception as exc:  # noqa: BLE001 — sağlayıcı kodu güvenilmez; tür adı + maskelenmiş mesaj
        kind, msg = "unexpected", f"{type(exc).__name__}: {redact(str(exc), secrets)}"[:300]
    else:
        if not isinstance(out, AnalysisContent):
            raise AnalysisProviderFailure("invalid_output", "Sağlayıcı beklenen şemada çıktı döndürmedi.")
        return out
    log.warning("AI sağlayıcı hatası (%s/%s): %s", provider.name, kind, msg)
    raise AnalysisProviderFailure(kind, msg[:300])


def _load_event(db: Session, event_id: int) -> Event:
    e = db.get(Event, event_id)
    if e is None:
        raise LookupError("Olay bulunamadı")
    if e.kind != "event":
        raise NotAnalyzable("Yalnızca piyasa olayları analiz edilir; belge/gösterge kayıtları analiz edilmez.")
    return e


def latest(db: Session, event_id: int, provider: AnalysisProvider) -> EventAnalysis | None:
    """En yeni kayıtlı analiz (varsa) ve güncel girdiye göre bayat olup olmadığı. Sağlayıcı ÇAĞRILMAZ."""
    e = _load_event(db, event_id)
    row = db.scalar(select(EventAnalysisRow).where(EventAnalysisRow.event_id == event_id, EventAnalysisRow.provider == provider.name).order_by(EventAnalysisRow.created_at.desc(), EventAnalysisRow.id.desc()).limit(1))
    if row is None:
        return None
    data = prepare(e, provider.external)[0]
    return _to_analysis(row, cached=True, stale=row.input_hash != input_hash(data, provider), event=e)


def generate(db: Session, event_id: int, provider: AnalysisProvider, now: datetime | None = None) -> EventAnalysis:
    e = _load_event(db, event_id)
    data, eligible, excluded, reason = prepare(e, provider.external)
    if data.support_level == "insufficient":
        raise NotAnalyzable("Analiz için kullanılabilir kaynak yok" + (f" ({'; '.join(excluded)})" if excluded else "") + ".")
    h = input_hash(data, provider)
    row = db.scalar(select(EventAnalysisRow).where(EventAnalysisRow.event_id == event_id, EventAnalysisRow.input_hash == h))
    if row is not None:  # önbellek isabeti: sağlayıcı çağrılmaz
        return _to_analysis(row, cached=True, stale=False, event=e)
    t0 = time.monotonic()
    draft = _call_provider(provider, data)
    duration = round(time.monotonic() - t0, 2)
    corpus = build_corpus(data) if getattr(provider, "guards", True) else None
    content, dropped = ground(draft, {r.ref for r in data.sources}, data.support_level, corpus)
    row = EventAnalysisRow(
        event_id=event_id, input_hash=h, provider=provider.name, model=provider.model, prompt_version=provider.prompt_version,
        schema_version=SCHEMA_VERSION, is_demo=provider.is_demo, support_level=data.support_level,
        source_ids=[s.id for s in eligible],
        payload={"sources": [r.model_dump() for r in data.sources], "content": content.model_dump(), "support_reason": reason,
                 "dropped_statements": dropped, "excluded_sources": excluded, "external": provider.external,
                 "duration_seconds": duration},
        created_at=now or datetime.now(UTC).replace(tzinfo=None),
    )
    db.add(row)
    db.commit()
    return _to_analysis(row, cached=False, stale=False, event=e)
