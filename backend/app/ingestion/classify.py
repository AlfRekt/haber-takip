"""Duyuru/haber başlıklarının KURAL tabanlı, açıklanabilir sınıflandırması (M3.1 → M3.2).

İLKELER
  * EMİN DEĞİLSEK AÇIK BIRAK: hiçbir kural eşleşmezse veya birden fazla önemli kategori çakışırsa kayıt
    `unclassified` kalır ve NEDENİ kaydedilir (`Classification.reason`; olayda `classification_note`).
  * Tek bir genel kelimeye dayanarak önemli olay kategorisi ATANMAZ: içerik kuralları en az İKİ bağımsız sinyal
    (ör. eylem fiili + ürün/konu adı) ya da tek başına yeterince ÖZGÜL bir ifade (ör. "FOMC", "enforcement action")
    ister. Yalnızca genel kelime bulunursa gerekçede o kelimeler söylenir.
  * Rutin/takvim duyuruları (kazanç çağrısı ilanı, webcast, konferansa katılım, seminer) `kind="document"` olur:
    olay listesine girmez ve "önemli piyasa olayı" sayılmaz.
  * Kategori önem puanı DEĞİLDİR: puan ayrıca varlık, tutar vb. sinyallerden hesaplanır (watchlist.title_signals).
Yalnızca BAŞLIĞA bakılır (metin saklanmaz/okunmaz); bu yüzden yanlış sınıflandırma olabilir ve kural kimliği kaydedilir.
"""
import re
from dataclasses import dataclass, field

from .watchlist import forecast_amount

_I = re.I


def _p(pattern: str) -> re.Pattern:
    return re.compile(pattern, _I)


@dataclass(frozen=True)
class Rule:
    id: str
    event_type: str
    kind: str  # event | document
    all_of: tuple  # HEPSİ eşleşmeli: ≥2 öğe = bağımsız sinyaller; 1 öğe = tek başına özgül ifade
    none_of: tuple = ()
    description: str = ""


@dataclass(frozen=True)
class Classification:
    event_type: str  # "" = sınıflandırılmadı
    kind: str  # event | document
    rule: str  # eşleşen kural kimliği | "unclassified"
    reason: str  # insan okunur gerekçe (sınıflandırılmamışsa NEDEN)
    candidates: tuple = field(default_factory=tuple)  # çakışan olay türleri (belirsizlikte)

    @property
    def note(self) -> str:
        return f"{self.rule}: {self.reason}"


# ---------------- konu (topic) taksonomisi: olay türü -> kullanıcıya gösterilen kategori ----------------
TOPIC_LABELS = {
    "financial_results": "Finansal sonuçlar",
    "product_tech": "Ürün ve teknoloji",
    "m_and_a_investment": "Satın alma ve yatırım",
    "partnership_deal": "Ortaklık ve anlaşma",
    "legal_regulatory": "Dava ve düzenleyici gelişme",
    "restructuring_ops": "İşten çıkarma ve operasyon",
    "macro_policy": "Makroekonomi ve para politikası",
    "management_capital": "Yönetim değişikliği ve sermaye",
    "routine_calendar": "Rutin etkinlik ve takvim duyurusu",
    "routine_document": "Rutin belge ve gösterge",
    "market_research": "Pazar araştırması raporu",
    "us_china_tech": "ABD-Çin ticaret ve teknoloji gerilimi",
    "commentary": "Yorum ve analiz yazısı",
    "roundup": "Haftalık özet / derleme yazısı",
    "partner_pr": "İş ortağı / ekosistem duyurusu",
    "unclassified": "Sınıflandırılmamış",
}
_TYPE_TO_TOPIC = {
    "earnings": "financial_results", "impairment": "financial_results", "non_reliance": "financial_results",
    "product_tech": "product_tech",
    "m_and_a": "m_and_a_investment", "investment": "m_and_a_investment",
    "partnership_deal": "partnership_deal", "material_agreement": "partnership_deal",
    "legal_regulatory": "legal_regulatory", "bankruptcy": "legal_regulatory", "auditor_change": "legal_regulatory",
    "restructuring": "restructuring_ops", "cyber_incident": "restructuring_ops",
    "macro_policy": "macro_policy",
    "management_change": "management_capital", "dividend": "management_capital",
    "scheduled_event": "routine_calendar",
    "periodic_report": "routine_document", "exhibits_only": "routine_document",
    "foreign_issuer_report": "routine_document", "energy_data": "routine_document",
    "late_filing_notice": "routine_document",
    "market_research": "market_research",
    "export_control": "us_china_tech",
    "commentary": "commentary",
    "roundup": "roundup",
    "partner_pr": "partner_pr",
}


def topic_for(event_type: str) -> str:
    """Olay türünden konu kodu. Eski/belirsiz türler (`product_or_partnership`, `other_8k`, "") -> unclassified."""
    return _TYPE_TO_TOPIC.get(event_type or "", "unclassified")


# ---------------- kurallar ----------------
ROUTINE: list[Rule] = [
    Rule("routine.results_notice", "scheduled_event", "document",
         (_p(r"\bto\s+(announce|report|release|post|publish)\b"), _p(r"\b(results|earnings)\b")),
         description="sonuç/kazanç açıklama TARİHİ ilanı"),
    Rule("routine.call_or_webcast", "scheduled_event", "document",
         (_p(r"\b(conference call|earnings call|webcast|webinar)\b"),), description="çağrı/webcast duyurusu"),
    Rule("routine.attendance", "scheduled_event", "document",
         (_p(r"\bto\s+(host|hold|participate in|present at|attend|speak at|keynote)\b"),), description="etkinliğe katılım/ev sahipliği ilanı"),
    Rule("routine.investor_event", "scheduled_event", "document",
         (_p(r"\b(investor|analyst)\s+(day|conference|presentation|meeting)\b"),), description="yatırımcı/analist etkinliği"),
    Rule("routine.seminar", "scheduled_event", "document",
         (_p(r"\b(seminar|outreach|roundtable|office hours|town hall)\b"),), description="seminer/bilgilendirme etkinliği"),
    Rule("routine.open_meeting", "scheduled_event", "document",
         (_p(r"\b(open|public) (board |commission )?meeting\b|\bsunshine act\b"),), description="açık toplantı ilanı"),
    Rule("routine.date_notice", "scheduled_event", "document",
         (_p(r"\bannounces?\b.*\b(date|dates|schedule)\b"),), description="tarih/takvim duyurusu"),
    # M7.1: ücretli pazar araştırması bültenleri ("X Market to Reach $16B by 2030") şirket olayı değildir
    Rule("routine.market_research", "market_research", "document",
         (_p(r"\bmarket (size|report|to reach|to grow|forecast|outlook)\b|\bindustry report\b|\bbusiness report\b|\bmarket 20\d\d\b"
             r"|\$[\d.]+ ?(b|bn|billion) [\w ]{0,40}market\b"),  # M10.39
          _p(r"\bCAGR\b|\bby 20\d\d\b|\bforecast period\b|\b20\d\d\s?[-–]\s?20\d\d\b|\bforecast to 20\d\d\b|\b20\d\d edition\b|\bkey players\b")),
         description="pazar araştırması bülteni (pazar ifadesi + tahmin işareti)"),
]

_PRODUCT_VERB = _p(r"\b(launch(es|ed|ing)?|introduc(es|ed|ing|e)|unveil(s|ed|ing)?|debut(s|ed)?|ships?|rolls? out|now available|available today|open[- ]sources?)\b")
# "announces" gibi GENEL fiil yalnızca ÖZGÜL ürün adıyla ürün sinyali sayılır ("data centers", "platform" gibi genel isimlerle değil)
_PRODUCT_GENERIC_VERB = _p(r"\bannounces?\b")
_PRODUCT_SPECIFIC_NOUN = _p(r"\b(chips?|gpus?|cpus?|processors?|iphone|ipad|macbook|homepod|rtx|ryzen|epyc|instinct|maia|helion|gemini|copilot|siri|xbox)\b")
_PRODUCT_NOUN = _p(r"\b(chips?|gpus?|cpus?|processors?|accelerators?|silicon|models?|llms?|ai|agent(ic|s)?|platforms?|apps?|devices?|iphone|ipad|macs?|macbook|watch|tv|homepod|cloud|software|services?|features?|api|sdk|robots?|laptops?|servers?|data ?centers?|racks?|networking|optics|interconnects?|gemini|copilot|azure|rtx|ryzen|epyc|instinct|helion|maia|siri|android|windows|xbox|accessor(y|ies)|lineup|architecture|computing)\b")
_PARTNER_VERB = _p(r"\b(announces?|signs?|forms?|expands?|extends?|enters?|inks?|strikes?|establish(es)?)\b")
_PARTNER_NOUN = _p(r"\b(partnership|collaboration|alliance|joint venture|agreement|contract|memorandum of understanding|mou|supply deal)\b")
_LEGAL_TERM = _p(r"\b(sues?|sued|lawsuit|charges?|charged|settle(s|ment)?|fined?|fines|penalty|penalties|probe|investigation|indict(s|ed|ment)|complaint|violat(es|ed|ions?)|alleg(es|ed|ing|ations?))\b")  # M10.45: "DOJ Alleges"
_LEGAL_AUTH = _p(r"\b(sec|doj|ftc|cftc|court|judge|regulators?|commission|department of justice|attorney general|justice department|prosecutors?)\b")
_REG_VERB = _p(r"\b(proposes?|proposal|adopts?|finalizes?|final rule|rulemaking|amend(s|ments)?|guidance|exemptive order|approves?)\b")
_REG_NOUN = _p(r"\b(sec|commission|regulation|rules?|securities|funds?|advisers?|banks?|capital requirements?|disclosure|crypto)\b")
_INVEST_VERB = _p(r"\b(invests?|to invest|investment of|raises?|funding round|takes? a stake|stake in)\b")
_AMOUNT = _p(r"\$\s?\d|\b\d+(\.\d+)?\s?(billion|million|bn|mn)\b")
_APPOINT_VERB = _p(r"\b(appoints?|names?|elects?|promotes?|announces? (the )?(retirement|departure|resignation|succession))\b")
_APPOINT_ROLE = _p(r"\b(ceo|cfo|coo|cto|chief|president|chair(man|woman)?|board of directors|director)\b")
_RESULT_VERB = _p(r"\b(announces?|reports?|releases?|delivers?|posts?|reported)\b")
_RESULT_PERIOD = _p(r"\b(financial|quarter(ly)?|fiscal|full[- ]year|annual|first[- ]quarter|second[- ]quarter|third[- ]quarter|fourth[- ]quarter|q[1-4])\b")
_RESULT_NOUN = _p(r"\b(results|earnings|revenue|profit)\b")
_COMPLIANCE_PROGRAM = _p(r"\bcompliance (programs?|programmes?)\b")
# M10.37: makro/enerji başlıkları
_MACRO_CENTRAL_BANK = _p(r"\b(fed|federal reserve|central banks?|ecb|european central bank|bank of (japan|england|canada)|boj|boe"
                         r"|pboc|people'?s bank of china|powell|rate[- ]setters|policymakers)\b")
_MACRO_RATE_MOVE = _p(r"\b(raises?|raised|hikes?|hiked|cuts?|lowers?|lowered|holds?|held|keeps?|kept|leaves?|left|pauses?|paused"
                      r"|trims?|trimmed)\b[^.]{0,30}\b(interest )?rates?\b|\brate (hikes?|cuts?|increases?|decisions?)\b"
                      r"|\binterest rates? (steady|unchanged|on hold)\b")
_MACRO_INDICATOR = _p(r"\b(inflation|consumer prices?|cpi|pce|producer prices?|ppi|jobs report|payrolls?|unemployment( rate)?"
                      r"|jobless (claims|rate)|gdp|gross domestic product|retail sales|consumer spending|consumer confidence"
                      r"|consumer sentiment|housing starts|home sales|factory orders|industrial production|manufacturing activity"
                      r"|trade deficit|economy|economic growth)\b")
_MACRO_DATA_MOVE = _p(r"\b(rises?|rose|rising|falls?|fell|falling|jumps?|jumped|surges?|surged|slows?|slowed|slowing|cools?|cooled"
                      r"|accelerates?|accelerated|eases?|eased|climbs?|climbed|drops?|dropped|declines?|declined|shrinks?|shrank"
                      r"|grows?|grew|contracts?|contracted|expands?|expanded|stalls?|stalled|hits?|unexpectedly|beats? expectations"
                      r"|misses? expectations|highest|lowest|added \d+|adds? \d+|lost \d+|loses \d+|percent)\b|\d+(\.\d+)? ?%")
_ENERGY_COMMODITY = _p(r"\b(oil|crude|brent|wti|natural gas|gasoline|gas prices|diesel|lng|opec\+?)\b")
_ENERGY_MOVE = _p(r"\b(prices? (jump|jumps|jumped|surge|surges|surged|soar|soars|soared|fall|falls|fell|drop|drops|dropped|slump|slumps"
                  r"|slumped|plunge|plunges|plunged|rise|rises|rose|climb|climbs|climbed|spike|spikes|spiked|tumble|tumbles|tumbled))\b"
                  r"|\b(cuts?|cut|boosts?|raises?|increases?|lowers?|curbs?|halts?) (its |their )?(output|production|supply|exports)\b"
                  r"|\b(output|production|supply) (cuts?|increases?|hikes?)\b|\b(shortages?|supply disruptions?|embargo)\b")
# soru/açıklayıcı ve kişisel finans başlıkları: olay değil
_MACRO_EXPLAINER = _p(r"^\s*(how|why|what|when|where|should|can|could|will|is|are|do|does)\b|\?\s*$"
                      r"|\b(your (money|wallet|budget|savings|mortgage)|explained|explainer|what it means)\b"
                      # önizleme/beklenti, piyasa özeti ve yorum: henüz olmamış ya da olayın kendisi olmayan yazılar
                      r"|\b(in focus|due|ahead of|forecast to|expected to|set to|poised to|likely to|could|would|might"
                      r"|bets?|odds|concerns?|fears?|jitters|worries|agenda|futures|stock market today|live( coverage| updates)?"
                      r"|opinion|here'?s|buckle up|rundown|recap|week ahead|guaranteed|forecast for|predicts?)\b",
                      )

CONTENT: list[Rule] = [
    Rule("content.financial_results", "earnings", "event", (_RESULT_VERB, _RESULT_PERIOD, _RESULT_NOUN),
         description="eylem + dönem + sonuç (3 sinyal)"),
    Rule("content.financial_results_phrase", "earnings", "event",
         (_p(r"\bresults for (the )?(first|second|third|fourth) quarter\b"),), description="'results for the … quarter' ifadesi"),
    Rule("content.m_and_a", "m_and_a", "event",
         (_p(r"\bto acquire\b|\bacquires\b|\bacquired by\b|\bcompletes (its |the )?acquisition\b|\bagreement to (acquire|be acquired)\b|\bto (merge|combine) with\b|\bmerger agreement\b"),),
         description="özgül satın alma/birleşme ifadesi"),
    Rule("content.m_and_a_terminated", "m_and_a", "event",  # M10.37
         (_p(r"\b(calls? off|called off|scraps?|scrapped|abandons?|abandoned|terminates?|terminated|walks? away from)\b"
             r"|\b(end|ends|ended) (the |their |its )?(merger|acquisition|takeover|buyout|deal) talks\b"
             r"|\b(merger|acquisition|takeover|buyout|deal) talks (end|ends|ended|collapse|collapsed)\b"),
          _p(r"\b(merger|acquisition|takeover|buyout)\b")),
         description="birleşme/satın alma iptali (iptal fiili + birleşme/satın alma)"),
    Rule("content.investment", "investment", "event", (_INVEST_VERB, _AMOUNT), description="yatırım fiili + tutar"),
    Rule("content.partnership", "partnership_deal", "event", (_PARTNER_VERB, _PARTNER_NOUN), description="eylem + ortaklık/anlaşma adı"),
    Rule("content.deal_won", "partnership_deal", "event",  # M10.39: "AMD Lands $8.2 Billion AI Deal With …"
         (_p(r"\b(lands?|landed|wins?|won|secures?|secured)\b"), _p(r"\b(deal|contract|order)\b"), _AMOUNT),
         description="anlaşma/sözleşme kazanma fiili + deal/contract/order + tutar (3 sinyal)"),
    Rule("content.legal_phrase", "legal_regulatory", "event",
         (_p(r"\benforcement actions?\b|\bcease[- ]and[- ]desist\b|\bantitrust\b|\bfinal judgment\b|\bconsent order\b"
             r"|\bindict(s|ed|ment)\b|\b(smuggling|diversion|fraud|bribery) case\b"),),  # M10.39
         description="özgül dava/uygulama ifadesi (M10.39: iddianame, kaçakçılık/saptırma/dolandırıcılık davası)"),
    Rule("content.legal_authority", "legal_regulatory", "event", (_LEGAL_TERM, _LEGAL_AUTH), description="dava terimi + otorite"),
    Rule("content.regulatory_action", "legal_regulatory", "event", (_REG_VERB, _REG_NOUN), description="düzenleme eylemi + düzenleyici konu"),
    Rule("content.restructuring", "restructuring", "event",
         (_p(r"\blayoffs\b|\blay(s|ing)? off\b|\blaid off\b|\bjob cuts?\b|\bworkforce reduction\b|\bplant closures?\b|\brestructuring plan\b|(?<!not )(?<!n't )(?<!n’t )(?<!\bi )\brecalls?\b|\bproduction (halt|halted|stoppage)\b"),),
         description="özgül işten çıkarma/operasyon ifadesi (M10.29: 'do not/don't/I recall' hatırlama anlamıdır, geri çağırma değil)"),
    Rule("content.macro_policy", "macro_policy", "event",
         (_p(r"\bFOMC\b|\bfederal open market committee\b|\bmonetary policy\b|\bfederal funds rate\b|\bdiscount rate\b|\binterest rate decision\b"),),
         description="özgül para politikası ifadesi"),
    # ---- M10.37 (kurul: "evet makro başlıklar için de kural yazalım"): şirket anmayan makro/enerji başlıkları ----
    # Hepsi İKİ bağımsız sinyal ister (özne + hareket/karar). Soru/açıklayıcı başlıklar ("How…", "Why…", "…?") ve kişisel
    # finans yazıları olay sayılmaz. Tür `macro_policy` (konu: Makroekonomi ve para politikası); kural kimliği alt türü söyler.
    Rule("content.macro_rates", "macro_policy", "event",
         (_MACRO_CENTRAL_BANK, _MACRO_RATE_MOVE), none_of=(_MACRO_EXPLAINER,),
         description="merkez bankası + faiz kararı/hareketi"),
    Rule("content.macro_data", "macro_policy", "event",
         (_MACRO_INDICATOR, _MACRO_DATA_MOVE), none_of=(_MACRO_EXPLAINER,),
         description="ekonomik gösterge + veri hareketi/açıklaması"),
    Rule("content.energy_market", "macro_policy", "event",
         (_ENERGY_COMMODITY, _ENERGY_MOVE), none_of=(_MACRO_EXPLAINER,),
         description="enerji emtiası + fiyat/arz hareketi"),
    Rule("content.management_change", "management_change", "event", (_APPOINT_VERB, _APPOINT_ROLE), description="atama fiili + görev"),
    Rule("content.dividend", "dividend", "event",
         (_p(r"\b(declares?|raises?|increases?)\b.*\bdividend\b|\bshare (repurchase|buyback)\b|\bstock split\b"),), description="temettü/geri alım ifadesi"),
    Rule("content.product_tech", "product_tech", "event", (_PRODUCT_VERB, _PRODUCT_NOUN), description="ürün fiili + ürün/teknoloji adı"),
    # M10.60: şirket duyurularında yayına alınma ifadesi tek başına özgül ("Apple HomeView available today", "Introducing Lyria 4")
    Rule("content.product_available", "product_tech", "event",
         (_p(r"\b(now available|available (today|starting today)|out now)\b|^\s*(introducing|meet the new)\b"),),
         description="özgül yayına alınma ifadesi ('available today', 'out now', 'Introducing …', 'Meet the new …')"),
    Rule("content.product_announced", "product_tech", "event", (_PRODUCT_GENERIC_VERB, _PRODUCT_SPECIFIC_NOUN),
         description="'announces' + ÖZGÜL ürün adı"),
    # ---- M7.1: news_aggregated/company_pr sınıflandırılmamış başlıklarından çıkan kurallar ----
    # M10.6: şirketin kendi "export control compliance program" duyurusu bir kısıtlama OLAYI değildir (risk azaltan iç uyum adımı);
    # bu başlıklar export_control (olumsuz ton) almaz, sınıflandırılmamış kalır.
    Rule("content.export_control_phrase", "export_control", "event",
         (_p(r"\bexport (controls?|curbs?|restrictions?|bans?)\b"),), none_of=(_COMPLIANCE_PROGRAM,), description="özgül ihracat kontrolü ifadesi"),
    Rule("content.export_control", "export_control", "event",
         (_p(r"\b(china|chinese|beijing|hong kong|asia\w*)\b"),
          _p(r"\b(restrict\w*|curbs?|smuggl\w*|entity list|sanction\w*|bans?|banned|blacklist\w*)\b"),
          _p(r"\b(chips?|semiconductors?|gpus?|servers?|ai|tech|technology)\b")),
         none_of=(_COMPLIANCE_PROGRAM,), description="Çin/Asya + kısıtlama/kaçakçılık + çip/teknoloji (3 sinyal)"),
    Rule("content.management_return", "management_change", "event",
         (_p(r"\b(reinstat\w*|resign(s|ed|ation)?|steps? down|stepped down|ousts?|ousted)\b"), _APPOINT_ROLE),
         description="göreve iade/istifa fiili + görev"),
    Rule("content.congress_hearing", "legal_regulatory", "event",
         (_p(r"\b(testif\w*|testimon(y|ies)|hearings?|scrutiny|subpoena\w*|grill\w*|questioned|questioning|under oath|deposition"
             r"|queried|probing|answered questions|contradicted)\b"),  # M10.60
          _p(r"\b(congress(ional)?|senate|senators?|lawmakers?|capitol hill|house (committees?|panels?|intelligence|oversight)|by the house)\b")),
         description="ifade/oturum/denetim + Kongre (M10.29: testimony, questioned/questioning, under oath, congressional, House panel)"),
    Rule("content.layoff", "restructuring", "event",
         (_p(r"\b(fire[sd]|firing|cuts?|cutting|eliminat\w+|slash\w*)\b"),
          _p(r"\b(jobs|employees|staff|workers|workforce|team|positions|roles|headcount)\b")),
         none_of=(_p(r"\b(rates?|jobs report|payrolls?|fed|inflation|unemployment)\b"),),
         description="işten çıkarma fiili + çalışan/ekip (makro bağlam hariç)"),
    Rule("content.guidance", "earnings", "event",
         (_p(r"\b(raises?|lifts?|cuts?|lowers?|reaffirms?|maintains?|issues?|withdraws?|boosts?|trims?)\b"),
          _p(r"\b(guidance|full[- ]year outlook|(revenue|sales|earnings|profit) (forecast|outlook))\b")),
         none_of=(_p(r"\bmarket (size|report|to reach|to grow)\b|\bCAGR\b"),),
         description="şirket beklentisi (fiil + guidance/outlook)"),
]

# yalnızca AÇIKLAMA için: tek başına kategori atamayan genel kelimeler
_WEAK = _p(r"\b(announces?|launch(es)?|introduc\w*|unveils?|new|partner\w*|expands?|acquir\w*|agreement|results|plan|report\w*|statement|update|investment|charges?|rules?)\b")


def _matches(rule: Rule, title: str) -> bool:
    return all(p.search(title) for p in rule.all_of) and not any(p.search(title) for p in rule.none_of)


def classify_title(title: str) -> Classification:
    t = title or ""
    for rule in ROUTINE:  # rutin kalıplar önce: önemli olay sayılmaz
        if _matches(rule, t):
            return Classification(rule.event_type, rule.kind, rule.id, f"rutin/takvim duyurusu ({rule.description}); olay listesine girmez")
    hits = [r for r in CONTENT if _matches(r, t)]
    types = sorted({r.event_type for r in hits})
    if len(types) == 1:
        r = hits[0]
        return Classification(r.event_type, r.kind, r.id, r.description + _forecast_suffix(t), tuple(types))
    if len(types) > 1:
        return Classification("", "event", "unclassified",
                              f"belirsiz: birden fazla kategori çakışıyor ({', '.join(types)}); otomatik atama yapılmadı"
                              + _forecast_suffix(t) + _unclassified_amount_suffix(t), tuple(types))
    weak = sorted({m.group(0).lower() for m in _WEAK.finditer(t)})
    if weak:
        return Classification("", "event", "unclassified",
                              f"yalnızca genel kelime(ler) bulundu ({', '.join(weak[:4])}); tek sinyalle kategori atanmadı"
                              + _forecast_suffix(t) + _unclassified_amount_suffix(t))
    return Classification("", "event", "unclassified", "hiçbir kural eşleşmedi" + _forecast_suffix(t) + _unclassified_amount_suffix(t))


# ---------------- M7.2: yorum/analiz yazıları (yalnız news_aggregated) ----------------
# M7.5: kip fiili "may" sinyaldir, ay adı "May" değil ("May 28", "May, 2026", "in/since/… May")
_MODAL_MAY = ("".join(rf"(?<!\b{w} )" for w in ("in", "since", "until", "by", "early", "late", "mid", "last", "next", "this", "of"))
              + r"(?<!mid-)\bmay\b(?!,? \d)")
# Tek başına yeterince ÖZGÜL kalıplar: yatırımcıya hitap / tavsiye dili. Yeni bir gelişme bildirmez.
COMMENTARY: list[Rule] = [
    Rule("commentary.should_you", "commentary", "document",
         (_p(r"\bshould (you|investors) (buy|sell|own|hold|watch)\b"),), description="'should you/investors buy/sell…'"),
    Rule("commentary.what_investors", "commentary", "document",
         (_p(r"\bwhat\b.*\binvestors should (know|watch)\b"),), description="'what … investors should know/watch'"),
    Rule("commentary.is_it_a_buy", "commentary", "document",
         (_p(r"\bis\b.*\b(stock )?a (buy|sell)(?![-\w])"),), description="'is … (stock) a buy/sell'"),  # 'a sell-off' değil
    Rule("commentary.stocks_to", "commentary", "document",
         (_p(r"\bstocks? to (buy|watch|own|hold)\b"),), description="'stock(s) to buy/watch'"),
    Rule("commentary.buy_sell_now", "commentary", "document",
         (_p(r"\b(buy|sell) (now|before|or sell|or buy)\b(?!,? pay later)"),), description="'buy/sell now/before'"),  # BNPL değil
    Rule("commentary.prediction", "commentary", "document", (_p(r"^prediction:"),), description="'Prediction:' başlığı"),
    # İKİ SİNYAL: 'here's why' haber başlıklarında da geçer ("Trump backs X's comeback. Here's why") -> yetmez
    Rule("commentary.heres_why", "commentary", "document",
         (_p(r"\bhere'?s why\b"), _p(r"\b(stock|stocks|shares|buy|buying|sell|selling|investors)\b")),
         description="'here's why' + hisse/tavsiye işareti (2 sinyal)"),
    Rule("commentary.n_reasons", "commentary", "document", (_p(r"\b\d+ reasons? (to|why)\b"),), description="'N reasons to/why'"),
    Rule("commentary.hype", "commentary", "document",
         (_p(r"\bunstoppable\b|\bmillionaire[- ]maker\b"),), description="'unstoppable'/'millionaire-maker'"),
    # '(better|best) … stock to buy' ayrı kural değil: `stocks_to` onu zaten kapsıyor
    # İKİ SİNYAL: 'why/how' tek başına olay açıklayan haberde de geçer ("Why Nvidia shares fell today") -> yetmez
    Rule("commentary.why_how_speculative", "commentary", "document",
         (_p(r"^\s*(why|how)\b|:\s*(why|how)\b"),
          _p(r"\b(could|might|would|should|differs?|vs\.?|versus|better than|worse than)(?!\w)|" + _MODAL_MAY)),
         description="'why/how' + spekülasyon/karşılaştırma işareti (2 sinyal)"),
    # ---- M7.5: yeni bir gelişme bildirmeyen tavsiye/yorum kalıpları ----
    Rule("commentary.hype2", "commentary", "document",
         (_p(r"\b(screaming buy|value trap|buying opportunity|no-brainer)\b"),),
         description="'screaming buy'/'value trap'/'buying opportunity'/'no-brainer'"),
    Rule("commentary.poised", "commentary", "document",
         (_p(r"\bstocks? (are )?(poised|set|primed|ready) to (soar|surge|double|skyrocket|rally)\b"),),
         description="'stocks poised/set to soar…'"),
    # yalnız başlık/cümle bölümü başında: "Acme, 3 other chip stocks fall" haberi yakalanmaz
    Rule("commentary.listicle", "commentary", "document",
         (_p(r"^(?:[^.:]*[.:]\s*)?(?:these |the )?\d+ (?:[\w-]+ ){0,3}stocks\b"),),
         description="başta sayılı hisse listesi ('5 AI Stocks …')"),
    Rule("commentary.dollar_invested", "commentary", "document",
         (_p(r"\$[\d,]+ invested\b|\bwhat \$[\d,]+ (invested )?(could|would|will) be worth\b"),),
         description="'$1,000 invested' / 'what $1,000 could be worth'"),
    Rule("commentary.not_x_this_is", "commentary", "document",
         (_p(r"^not [^.]+\.\s*(not [^.]+\.\s*)?this is the\b"),), description="'Not X. This Is the …'"),
    # İKİ SİNYAL: evet/hayır sorusu + hisse/yatırımcı işareti. 'why/how' soruları girmez (olay açıklayan haber)
    Rule("commentary.stock_question", "commentary", "document",
         (_p(r"^\s*(can|will|is|does|should|are)\b.*\?\s*$"), _p(r"\b(stock|stocks|shares|investors)\b")),  # 'buy' değil: "Will Acme buy Widgetco?" gerçek M&A
         description="'Can/Will/Is … ?' sorusu + hisse/yatırımcı işareti (2 sinyal)"),
    # ---- M10.39 (kurul: "Fix report filter"): 2026-12 haftasında rapor başını dolduran Finnhub/Yahoo yorum kalıpları ----
    Rule("commentary.opinion_label", "commentary", "document", (_p(r"^\s*opinion\s*:"),), description="'Opinion:' başlığı"),
    Rule("commentary.investor_portfolio", "commentary", "document",
         (_p(r"\b13f\b|\b(billionaire|hedge fund|cathie wood|ark invest|ark funds|investment team)\b"),
          _p(r"\b(13f|portfolio|stake|shares|stocks?|bought|buys|buying|sold|sells|selling|loaded up|loading up|trimm\w*|dump\w*"
             r"|opened|positions?|holdings?|purchased)\b")),
         description="ünlü yatırımcı/fon pozisyonu yazısı (yatırımcı/13F + pozisyon işareti; 2 sinyal)"),
    Rule("commentary.pundit", "commentary", "document",
         (_p(r"\b(jim cramer|cramer'?s?|dan ives|gary black|suze orman|scott galloway|george noble|anthony scaramucci|zacks|motley fool)\b"),),
         description="bilinen piyasa yorumcusu/öneri servisi adı"),
    Rule("commentary.personal_finance", "commentary", "document",
         (_p(r"\b\d{2}-year-old\b|\birs\b|\bkiddie tax\b|\bcapital gains tax\b|\byour \$[\d,]+|\byou'?d need\b"
             r"|\b(would|could) (your|my) investment be worth\b|\bwould be worth\b|\bmake you \$[\d,]+|\binvesting \$[\d,]+"),),
         description="kişisel finans/varsayımsal yatırım hesabı"),
    Rule("commentary.price_talk", "commentary", "document",
         (_p(r"\bprice prediction\b|\bwill hit \$\d|\bto go to \$\d|\btesting the \$\d|\bbreak (below|above)\b|\bexit above\b"
             r"|\bsize it\b|\b\d+% upside\b|\bundervalued\b|\bbargain\b|\btoo cheap\b|\bbetter buy\b|\bbuy right now\b"
             r"|\bwhat i think\b|\bi'?m (following|buying|selling)\b|\bhistory says\b|\bthe next enron\b|\bentry price\b"
             r"|\bkeep an eye on\b|^\s*(beyond|forget) [\w.' ]+:"),),
         description="fiyat hedefi/değerleme tartışması, tavsiye dili"),
    Rule("commentary.framing", "commentary", "document",
         (_p(r"\b(that's|here's)\b[^.]{0,40}\b(problem|news|question)\b|^\s*(bad|good|great) news for\b|\bis the real (loser|winner)\b"
             r"|\bshould (worry|be worried)\b|\bquestions that matter\b|\bstocks that explain\b|\bchart of the day\b|\bthat's \$[\d.,]+"),),
         # 'Here's what that means' / 'Experts weigh in' EKLENMEDİ: kuru denemede gerçek haberin (10-Q gecikmesi) kuyruğunda görüldü
         description="yorum çerçevesi ('That's a big problem for…', 'Bad news for…', 'Chart of the Day', 'That's $90 billion')"),
]

# ---------------- M10.60: yalnız TÜRÜ BOŞ kalan news_aggregated başlıklar için yorum/fiyat hareketi kalıpları ----------------
# İçerik kuralı bir tür verdiyse UYGULANMAZ (dolu tür hiçbir zaman değişmez): "TSMC Stocks Slide 2.62% as China Curbs…"
# export_control kalır. Ölçüm: docs/review/m1060_empty_types.md (dolu türlü olaylarda eşleşen başlıklar orada).
# M7.2/M7.5 kararları korunur: 'Why … shares fell today', 'Acme, 3 other chip stocks fall after …', 'Will Acme buy Widgetco?',
# 'Is Acme under investigation?' olay kalır (soru kuralı why/how ile başlayanları ve M&A/dava sözcüklü soruları almaz).
_STOCK_MOVE = (r"(sinks?|sank|slides?|slid|falls?|fell|drops?|dropped|jumps?|jumped|soars?|soared|surges?|surged|tumbles?|tumbled"
               r"|plunges?|plunged|rall(y|ies|ied)|climbs?|climbed|gains?|gained|rises?|rose|slumps?|slumped|dips?|dipped|spikes?"
               r"|spiked|pops?|popped|(is )?(up|down))")
# M10.63b: yerel model olay filtresine HİÇ girmeyen başlıklar (kurul kararı 2026-12-17). Bunlar kural değil ön koşuldur:
# tür/kind vermez, yalnız `reclassify.llm_filter_eligible`'ı kapatır. (1) Fiyat hareketi haberleri M7.2/M7.5/M10.60 kararıyla
# olay kalır: "Why … stock fell", "chip stocks fall after …", "NVDA, AVGO, MU Jump …" (3+ büyük harfli sembol listesi).
PRICE_MOVE_HEADLINE = re.compile(
    rf"(?i:^\s*why\b.*\b(stocks?|shares)\b|\b(stocks?|shares)\b.{{0,60}}(?<!-)\b{_STOCK_MOVE}\b(?!-))"  # 'wake-up' değil
    r"|\b[A-Z]{2,5}(?:, [A-Z]{2,5}){2,}\b")
# (2) Resmî kişi/kurum açıklaması ("X says/tells/warns/denies …", ifade, "reportedly"): M10.63 kayıplarının (#669, #837, #1319,
# #1116) ortak kalıbı. Ölçüm: docs/review/m1063_llm_event_filter.md bölüm 6.
STATEMENT_HEADLINE = _p(r"\b(says?|said|tells?|told|warns?|warned|testif(y|ies|ied)|testimony|admits?|admitted|denies|denied"
                        r"|confirms?|confirmed|acknowledg\w*|claims?|claimed|urges?|urged|vows?|vowed|reportedly)\b")
COMMENTARY_FALLBACK: list[Rule] = [
    Rule("commentary.question_title", "commentary", "document", (_p(r"\?\s*['\"]?\s*$"),),
         none_of=(_p(r"^\s*(why|how)\b|\b(acquir\w*|merg\w*|takeover|investigat\w*|probe|sued?|lawsuit|charged|indict\w*)\b"
                     r"|\bbuys? (?!the dip\b|now\b|or\b)\w"),),
         description="soru ile biten başlık (analiz/yorum yazısı; why/how ile başlayan ve M&A/dava sorusu hariç)"),
    Rule("commentary.stock_price_move", "commentary", "document",
         (_p(r"\b(stocks?|shares)\b"), _p(rf"\b{_STOCK_MOVE}\s+(as much as |nearly |over |about |up to )?\d+(\.\d+)?\s?%")),
         description="hisse + yüzde fiyat hareketi ('Microsoft Stocks Fall 2.9% as …')"),
    Rule("commentary.stock_in_focus", "commentary", "document",
         (_p(r"\b(stocks?|shares) (in focus|faces?|puts?)\b|\bin focus\b|\bwatchlists?\b"),),
         description="'… Stock In Focus' / 'Stock Faces …' / 'watchlist'"),
    Rule("commentary.analyst_action", "commentary", "document",
         (_p(r"\b(upgrades?|downgrades?|upgraded|downgraded|price target|focus list|initiates? coverage|reiterates?|overweight"
             r"|buy rating|sell rating)\b"),),
         description="analist notu (hedef fiyat, not artırma/indirme, odak listesi)"),
    Rule("commentary.analyst_says", "commentary", "document",
         (_p(r"\banalysts? says?\b|\b(per|according to) an? (investor|analyst)\b"),),
         description="'Analysts Say' / 'per an Investor/Analyst'"),
    # M10.62: analist notu kalıpları genişletildi (docs/review/m1062_rules.md)
    Rule("commentary.analyst_rating", "commentary", "document",
         (_p(r"\b(kept|keeps|maintains?|maintained|reiterated) (its |a |the )?(buy|sell|hold|outperform|neutral|overweight"
             r"|underweight) ?(rating)?\b|\b(stock|share) targets?\b"),),
         description="analist notu ('kept its Buy', 'stock target')"),
    Rule("commentary.bank_view", "commentary", "document",
         (_p(r"\b(goldman( sachs)?|morgan stanley|jpmorgan|bofa|bank of america|citi|ubs|barclays|wedbush|bernstein|jefferies"
             r"|wells fargo|evercore|mizuho|deutsche bank|hsbc)('s)?\b"),
          _p(r"\b(tone|view|stance|bullish|bearish|target|rating)\b")),
         description="banka/aracı kurum adı + görüş/hedef/not (2 sinyal; 'Goldman's tone on Nvidia shifted')"),
]

# M10.62: yalnız TÜRÜ BOŞ news_aggregated başlıklar için piyasa özeti kalıpları (ajans köşe adları, çok endeksli başlık)
ROUNDUP_FALLBACK: list[Rule] = [
    Rule("roundup.wire_column", "roundup", "document",
         (_p(r"^\s*morning bid\b|^\s*global markets\s*-|\basia (stocks|shares|markets)\b|\b(us|u\.s\.) (equity|stock) investors\b"),),
         description="ajans piyasa köşesi ('MORNING BID', 'GLOBAL MARKETS-', 'Asia stocks …', 'US Equity Investors to Focus on …')"),
    Rule("roundup.multi_index", "roundup", "document",
         (_p(r"\b(nasdaq|dow|s&p 500)\b.*\b(?!\1\b)(nasdaq|dow|s&p 500)\b"),),
         description="iki farklı endeks adı ('Nasdaq Snaps …; Dow Extends …')"),
]

# ---------------- M10.62: şirket blog/özellik yazıları (yalnız company_pr, yalnız TÜRÜ BOŞ) ----------------
# Sinyal yayın kanalıdır (URL), başlık değil: aynı akış (Microsoft Source, NVIDIA Newsroom) hem blog hem basın bülteni yayımlar.
# Blog sayılan kanallar: Google blog akışının tamamı (blog.google), blogs.nvidia.com, blogs.microsoft.com, blogs.windows.com,
# LinkedIn yönetici paylaşımları, news.microsoft.com/source/…/features, microsoft.com/…/(research|education|security|
# microsoft-cloud)/…, commandline/quantum/techcommunity.microsoft.com, microsoft.github.io.
# Blog SAYILMAYAN (basın bülteni) kanallar: nvidianews.nvidia.com, ir.amd.com, apple.com/newsroom, news.microsoft.com/source/<yıl>/…,
# news.microsoft.com/<duyuru>, microsoft.ai/news, news.xbox.com.
_COMPANY_BLOG_URL = _p(r"^https?://(?:www\.)?(?:blog\.google|blogs\.nvidia\.com|blogs\.microsoft\.com|blogs\.windows\.com|linkedin\.com"
                       r"|commandline\.microsoft\.com|quantum\.microsoft\.com|techcommunity\.microsoft\.com|microsoft\.github\.io"
                       r"|microsoft\.com/[a-z]{2}-[a-z]{2}/(?:research|education|security|microsoft-cloud)"
                       r"|news\.microsoft\.com/source/(?:[a-z]+/)?features)/")
# Blog kanalında da bülten sözcüğü taşıyan başlık olay kalır ("NVIDIA Announces Model Risk Bench", "… comes to Google Pics")
_PRESS_RELEASE_WORD = _p(r"\b(announc\w*|launch\w*|unveil\w*|introduc\w*|availab\w*|acquir\w*|acquisition|merger|dividends?|results"
                         r"|earnings|appoint\w*|comes? to|out now|meet the new|expand\w*)\b")  # 'Microsoft to expand Maia chip'
COMPANY_BLOG_SOURCE_TYPE = "company_pr"
# M10.62 kurul kararı (2026-12-17, "9 olası olay hariç"): blog kanalında ama olay olarak KALAN yazılar. Kimlik yerine kaynak
# URL'si: DB yeniden kurulsa da geçerli; toplama ve `reclassify` aynı listeyi görür. Yalnız blog kuralını kapatır (tür vermez).
KEEP_AS_EVENT_URLS = frozenset({
    "https://blogs.nvidia.com/blog/ocp-global-summit-vera-rubin-scale-ai-factories/",  # #28
    "https://www.linkedin.com/feed/update/urn:li:activity:7528885100705402880/",  # #103
    "https://blogs.nvidia.com/blog/us-quantum-groq-3-lpx-error-correction/",  # #310
    "https://blog.google/innovation-and-ai/models-and-research/quantum-computing/google-quantum-computer-mit/",  # #880
    "https://blog.google/company-news/inside-google/message-ceo/gemini-agent-expansion/",  # #896
    "https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-transcribe-1/",  # #980
    "https://quantum.microsoft.com/en-us/insights/blogs/new-mexico-chooses-microsoft-as-quantum-software-provider",  # #1287
    "https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-decision-2/",  # #1297
    "https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-titanium-frontier-cyber-defense/",  # #1346
})


def is_company_blog(title: str, url: str | None) -> bool:
    """Ürün fiili (`_PRODUCT_VERB`: ships, open-source, rolls out…) de bülten işaretidir: son 30 günün türü dolu
    bültenlerinde (#91, #311, #1188) blog kalıbı 0 eşleşsin diye (docs/review/m1062_rules.md)."""
    t = straighten_quotes(title)
    return (bool(url and _COMPANY_BLOG_URL.match(url)) and url not in KEEP_AS_EVENT_URLS
            and not (_PRESS_RELEASE_WORD.search(t) or _PRODUCT_VERB.search(t)))

# ---------------- M7.4: haftalık özet/derleme yazıları (yalnız news_aggregated) ----------------
# Birden çok habere değinir; başlıktaki tutar/şirket tek bir olaya ait değildir. Yalnız ÖZGÜL başlık kalıpları:
# "this week" tek başına sinyal DEĞİL ("shares fell this week", "this weekend").
ROUNDUP: list[Rule] = [
    Rule("roundup.this_week_prefix", "roundup", "document",
         (_p(r"^\s*(?:[\w'&.-]+\s+){0,3}this week\s*:|^\s*this week in\b"),),
         description="'<0–3 kelime> This Week:' / 'This Week in …' başlığı"),
    Rule("roundup.what_to_watch", "roundup", "document",
         (_p(r"\bwhat to watch (this|next) week\b"),), description="'what to watch this/next week'"),
    Rule("roundup.week_review", "roundup", "document",
         (_p(r"\bweek ahead\b|\bweek in review\b|\bweek that was\b"),), description="'week ahead/in review/that was'"),
    Rule("roundup.voices_this_week", "roundup", "document",
         (_p(r"\bvoices this week\b"),), description="'voices this week'"),
    Rule("roundup.periodic_digest", "roundup", "document",
         (_p(r"\bweekly (recap|roundup|round-up|wrap|digest)\b|\b(morning|evening|daily) (brief|briefing|wrap)\b"),),
         description="'weekly recap/roundup…' / 'morning/daily brief…'"),
    Rule("roundup.label", "roundup", "document",  # 'Apple recaps…' değil: tam kelime + başta ya da ':' öncesinde
         (_p(r"^\s*(roundup|round-up|recap|digest)\b|^[^:]*\b(roundup|round-up|recap|digest)\b[^:]*:"),),
         description="'roundup/recap/digest' başta veya ':' öncesinde"),
    # M10.39: günlük piyasa özeti / gün içi akış. Birden çok hisseye değinir; başlıktaki şirket tek bir olayın öznesi değildir.
    Rule("roundup.market_wrap", "roundup", "document",
         (_p(r"^\s*stock market (today|midday|close)\b|\blive coverage\b|\bdow jones futures\b|^\s*(dow|s&p 500|nasdaq)[\w ,&]* futures\b"
             r"|^\s*update:\s*(us )?equit|\b(asian|european) (stocks|shares)\b|\bwallstreetbets\b|^\s*social buzz\b"
             r"|\bwhat'?s moving (the )?markets\b"  # M10.58: Investing.com günlük bülteni (#778)
             r"|^\s*(s&p 500|nasdaq|dow( jones)?|wall street) today\b"),),  # M10.60
         description="günlük piyasa özeti ('Stock Market Today', 'Dow Jones Futures', 'Live Coverage', 'Asian stocks…', "
                     "'What's moving markets')"),
]

# ---------------- M10.8: iş ortağı / ekosistem basın bültenleri (yalnız news_aggregated) ----------------
# Başka bir şirketin duyurusu; izlenen şirket yalnız PLATFORM, pazar yeri, rozet ya da "X-powered" olarak geçer
# ("AnywhereNow Launches Tendfor 3.21 for Microsoft Teams"). İzlenen şirket için olay değildir.
# Kapsam DIŞI: başlık izlenen şirketle başlıyorsa (özne odur), gerçek ortaklık ("Collaboration with NVIDIA" — ürün adı yok),
# rakip haberi ("to Compete with Microsoft Office" — Office listede yok).
_WATCHED = r"(?:microsoft|nvidia|apple|amazon|aws|google|alphabet|amd|alibaba)"
_ECO_PRODUCT = r"(?:teams|azure|dynamics(?:\s+365)?|marketplace|365|(?:dragon\s+)?copilot|fabric|omniverse|dgx|jetson|cuda|app\s+store|vertex(?:\s+ai)?)"
_WATCHED_SUBJECT = _p(rf"^\s*(?:the\s+)?{_WATCHED}\b")
# Olay sözcüğü varsa ekosistem duyurusu değildir: izlenen şirketin platformundaki ihlal/kesinti/dava İLGİLİ haberdir
# (kuru çalıştırmada "Hackers Breach US Air Force Cloud Platform Powered by …" yanlış yakalanmıştı).
_INCIDENT = _p(r"\b(?:hack\w*|breach\w*|outages?|vulnerab\w*|exploit\w*|attacks?|flaws?|leak\w*|lawsuits?|sues?|sued|ban(?:s|ned)?|fines?|fined|probe|recall\w*)\b")
ECOSYSTEM: list[Rule] = [
    Rule("ecosystem.platform", "partner_pr", "document",
         (_p(rf"\b(?:for|on|with|into|via|using|in)\s+(?:the\s+)?{_WATCHED}\s+{_ECO_PRODUCT}\b"),), none_of=(_WATCHED_SUBJECT, _INCIDENT),
         description="'for/on/with <izlenen şirket> <platform>' (ör. 'for Microsoft Teams', 'on Microsoft Marketplace')"),
    Rule("ecosystem.powered", "partner_pr", "document",
         (_p(rf"\b{_WATCHED}[-\s]powered\b|\bpowered by {_WATCHED}\b"),), none_of=(_WATCHED_SUBJECT, _INCIDENT),
         description="'<izlenen şirket>-powered' / 'powered by <izlenen şirket>'"),
    Rule("ecosystem.badge", "partner_pr", "document",
         (_p(r"\b(?:earns?|achieves?|receives?|awarded|attains?)\b"), _p(rf"\b{_WATCHED}\b"),
          _p(r"\b(?:designation|certification|competency|specialization|partner of the year|expert msp)\b")), none_of=(_WATCHED_SUBJECT, _INCIDENT),
         description="iş ortağı rozeti/sertifikası (fiil + izlenen şirket + designation/certification)"),
    Rule("ecosystem.deploys", "partner_pr", "document",
         (_p(rf"\b(?:deploys?|adopts?|selects?|implements?|migrates? to|rolls? out)\s+(?:the\s+)?{_WATCHED}\s+{_ECO_PRODUCT}\b"),),
         none_of=(_WATCHED_SUBJECT, _INCIDENT), description="müşteri '<izlenen şirket> <platform>' kullanmaya başladı"),
]

_QUOTES = str.maketrans({"’": "'", "‘": "'", "“": '"', "”": '"'})


def straighten_quotes(title: str) -> str:
    """Kıvrık tırnakları düzleştirir (yalnız eşleştirme için; saklanan başlık/not değişmez)."""
    return (title or "").translate(_QUOTES)


# Yapılandırılmış yayıncı sinyali:bilinen görüş/analiz platformları (yayıncı alanından, başlıktan değil).
# Yalnız canlı DB'de görülen yayıncılar eklenir. `Yahoo` EKLENMEZ: yeniden yayımlayıcıdır, haber de taşır.
OPINION_PUBLISHERS = {"seekingalpha"}

COMMENTARY_SOURCE_TYPE = "news_aggregated"  # şirket duyurusu (company_pr) / resmî RSS hiçbir zaman commentary değil


def classify_source(title: str, publisher: str | None, source_type: str | None, url: str | None = None) -> Classification:
    """`classify_title` + M7.4 derleme + M7.2 yorum kuralları. Bunlar yalnız `news_aggregated` kaynaklara ve içerik
    kurallarından ÖNCE uygulanır (rutin kurallar yine önce gelir). Eşleştirme kıvrık tırnaklar düzleştirilerek yapılır.
    M10.62: `company_pr` + blog kanalı (`url`) + içerik kuralı tür vermedi -> belge."""
    base = classify_title(title)
    if (source_type == COMPANY_BLOG_SOURCE_TYPE and not base.event_type and base.kind == "event"
            and is_company_blog(title, url)):
        return Classification("commentary", "document", "commentary.company_blog",
                              "şirket blog/özellik yazısı (blog kanalı; içerik kuralı tür vermedi); olay listesine girmez")
    if source_type != COMMENTARY_SOURCE_TYPE or base.rule.startswith("routine."):
        return base
    t = straighten_quotes(title)
    for rule in ROUNDUP:
        if _matches(rule, t):
            return Classification("roundup", "document", rule.id,
                                  f"haftalık özet/derleme yazısı ({rule.description}); olay listesine girmez")
    for rule in ECOSYSTEM:
        if _matches(rule, t):
            return Classification("partner_pr", "document", rule.id,
                                  f"iş ortağı/ekosistem duyurusu ({rule.description}); izlenen şirket yalnız platform/iş ortağı olarak "
                                  "geçiyor; olay listesine girmez")
    pub = (publisher or "").strip()
    if pub.casefold().replace(" ", "") in OPINION_PUBLISHERS:
        return Classification("commentary", "document", "commentary.publisher",
                              f"yayıncı görüş platformu: {pub}; olay listesine girmez")
    for rule in COMMENTARY + (COMMENTARY_FALLBACK if not base.event_type else []):
        if _matches(rule, t):
            return Classification("commentary", "document", rule.id,
                                  f"yorum/analiz yazısı ({rule.description}); olay listesine girmez")
    # M10.62: yorum kurallarından SONRA: zaten yorum belgesi olan başlık (#270 'Asia shares … in focus') roundup'a geçmez
    for rule in ROUNDUP_FALLBACK if not base.event_type else []:
        if _matches(rule, t):
            return Classification("roundup", "document", rule.id,
                                  f"piyasa özeti ({rule.description}); olay listesine girmez")
    return base


def _unclassified_amount_suffix(title: str) -> str:
    """M10.39: tür belirsizken başlıktaki büyük tutarın puana katkısı sınırlıdır; açıklama notuna yazılır."""
    from .watchlist import UNCLASSIFIED_MAGNITUDE_CAP, amount_usd, magnitude_from_amount
    if forecast_amount(title):
        return ""
    amount = amount_usd(title)
    if amount is None or magnitude_from_amount(amount) <= UNCLASSIFIED_MAGNITUDE_CAP:
        return ""
    return (f"; tür belirsiz olduğu için başlıktaki tutar olaya ait sayılmadı: finansal büyüklük en çok "
            f"{UNCLASSIFIED_MAGNITUDE_CAP} (M10.39)")


def _forecast_suffix(title: str) -> str:
    """Olay kayıtlarında puan açıklaması: tahmin tutarı finansal büyüklük sayılmaz (bkz. watchlist.provisional_inputs_for_title)."""
    return "; başlıktaki tutar tahmin/projeksiyon, finansal büyüklük sayılmadı" if forecast_amount(title) else ""
