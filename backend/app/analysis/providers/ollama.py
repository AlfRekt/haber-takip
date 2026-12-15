"""Yerel model sağlayıcısı: Ollama (M3.5). Veri YALNIZCA bu bilgisayarın 127.0.0.1 adresine gider.

Güvenlik tasarımı:
  * `base_url` yalnızca `http://127.0.0.1:<port>` olabilir (kullanıcı bilgisi, yol, sorgu, başka ana makine, https, localhost,
    IPv6 reddedilir). Aksi hâlde sağlayıcı OLUŞMAZ → `external=False` iddiası her zaman doğrudur.
  * Yönlendirmeler izlenmez; ortam vekil ayarları (HTTP_PROXY vb.) YOK SAYILIR (yerel istek vekile sızmasın).
  * Girdi: yalnızca `AnalysisInput` (başlık/yayıncı/tür/tarih + sistem notu). Gövde/özet/anahtar yok.
  * Yeniden deneme YOK; başarısız çağrı servis katmanında önbelleğe yazılmaz.
  * Çıktı Ollama'nın JSON-şema (`format`) kısıtıyla üretilir, ama güvenilmez: burada katı ayrıştırılır, sonra `ground()` ve
    `guards` ile denetlenir.
"""
import json
import re
from urllib.parse import urlsplit

import httpx
from pydantic import ValidationError

from ..errors import InvalidProviderOutput, ProviderModelNotFound, ProviderUnavailable
from ..prompts import (PREDICTION_SYSTEM, PROMPT_VERSION, SYSTEM, build_prediction_message, build_user_message, prediction_schema,
                       response_schema)
from ..provider import AnalysisInput, metadata_facts
from ..deterministic import claims_from_sources, counterarguments_for, unknowns_for
from ..schema import AnalysisContent, Interpretation, Prediction, PredictionItem

REQUIRED_KEYS = ("interpretations", "watch_items")  # modelin yazdığı katmanlar; diğerleri kodla üretilir
MODEL_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/\-]{0,79}$")
THINK_RE = re.compile(r"<think>.*?</think>", re.DOTALL | re.IGNORECASE)
FENCE_RE = re.compile(r"^\s*```(?:json)?\s*(.*?)\s*```\s*$", re.DOTALL | re.IGNORECASE)


def validate_base_url(url: str) -> str:
    """Yalnızca http://127.0.0.1:<port>. Normalleştirilmiş kök adresi döner; aksi hâlde ValueError."""
    try:
        p = urlsplit(url.strip())
        port = p.port
    except ValueError as exc:
        raise ValueError(f"Geçersiz OLLAMA_BASE_URL: {exc}") from None
    if (p.scheme != "http" or p.hostname != "127.0.0.1" or port is None or p.username or p.password
            or p.path not in ("", "/") or p.query or p.fragment):
        raise ValueError("OLLAMA_BASE_URL yalnızca http://127.0.0.1:<port> olabilir (yerel makine dışındaki adresler reddedilir).")
    return f"http://127.0.0.1:{port}"


def _clip(s: str, n: int = 600) -> str:
    s = (s or "").strip()
    return s if len(s) <= n else s[: n - 1] + "…"


def _direction(v) -> str:
    """M3.9: yalnızca kontrollü değerler kabul edilir; eksik/tanınmayan değer '' olur (eski/uyumsuz çıktı reddedilmez, yalnızca composer'a girmez)."""
    return v if v in ("increase", "decrease", "change", "unclear") else ""


def _list(obj: dict, key: str) -> list[dict]:
    v = obj.get(key, [])
    if v is None:
        return []
    if not isinstance(v, list) or any(not isinstance(i, dict) for i in v):
        raise InvalidProviderOutput(f"'{key}' alanı nesne listesi olmalı.")
    return v


def _prediction(v) -> Prediction:
    """M10.0: `prediction` alanı. Eksikse boş tahmin (servis 'tahmin üretilemedi' yazar). Şemaya uymayan ÖĞE (yön up/down dışı,
    atıfsız, 3+ cümle…) analizin tamamını düşürmez, yalnızca o öğe atlanır: tahmin geçersiz diye olgu/yorum katmanı kaybolmasın."""
    raw = v.get("items", []) if isinstance(v, dict) else []
    items = []
    for i in raw if isinstance(raw, list) else []:
        if not isinstance(i, dict):
            continue
        try:
            items.append(PredictionItem(
                ticker_or_entity=_clip(str(i.get("ticker_or_entity") or ""), 100), direction=i.get("direction"), horizon=i.get("horizon"),
                rationale=_clip(str(i.get("rationale") or "")), evidence_refs=list(i.get("evidence_refs") or []),
                strongest_counter=_clip(str(i.get("strongest_counter") or ""), 300)))
        except (TypeError, ValidationError):
            continue
    return Prediction(items=items)


def parse_content(text: str) -> AnalysisContent:
    """Model metnini katı biçimde AnalysisContent'e çevirir; şemaya uymayan HER çıktı InvalidProviderOutput ile reddedilir."""
    if not text or not text.strip():
        raise InvalidProviderOutput("Model boş çıktı döndürdü.")
    t = THINK_RE.sub("", text).strip()
    m = FENCE_RE.match(t)
    if m:
        t = m.group(1)
    try:
        obj = json.loads(t)
    except ValueError:
        a, b = t.find("{"), t.rfind("}")  # tek seferlik, sınırlı kurtarma: metin etrafındaki gürültüyü at
        try:
            obj = json.loads(t[a:b + 1]) if 0 <= a < b else None
        except ValueError:
            obj = None
        if obj is None:
            raise InvalidProviderOutput("Model çıktısı geçerli JSON değil.") from None
    if not isinstance(obj, dict):
        raise InvalidProviderOutput("Model çıktısı bir JSON nesnesi değil.")
    missing = [k for k in REQUIRED_KEYS if k not in obj]
    if missing:  # şema zorunlu alanları içerir; eksik alan = şemaya uymayan çıktı (geçerli ama boş analiz sayılmaz)
        raise InvalidProviderOutput(f"Model çıktısında zorunlu alanlar eksik: {', '.join(missing)}.")
    try:
        watch = obj.get("watch_items", [])
        if not isinstance(watch, list) or any(not isinstance(w, str) for w in watch):
            raise InvalidProviderOutput("'watch_items' alanı metin listesi olmalı.")
        # Modelin döndürebileceği başka alanlar (facts, source_claims, counterarguments, unknowns…) YOK SAYILIR: o katmanlar kodla üretilir.
        return AnalysisContent(
            interpretations=[Interpretation(kind=i["kind"], text=_clip(i["text"]), basis_refs=list(i["refs"]), confidence="low",
                                            evidence=_clip(str(i.get("evidence") or ""), 200),
                                            effect_target=_clip(str(i.get("effect_target") or ""), 100),
                                            effect_direction=_direction(i.get("effect_direction")))
                             for i in _list(obj, "interpretations")]
                            # M10.55: işaretli çıkarım ayrı alanda gelir (zorunlu değil: eski çıktılar geçerli kalır)
                            + [Interpretation(kind="inference", text=_clip(i["text"]), basis_refs=list(i["refs"]), confidence="low",
                                              evidence=_clip(str(i.get("evidence") or ""), 200))
                               for i in _list(obj, "inferences")],
            watch_items=[_clip(w, 200) for w in watch],
            prediction=_prediction(obj.get("prediction")),
        )
    except InvalidProviderOutput:
        raise
    except (KeyError, TypeError, ValueError, ValidationError) as exc:
        raise InvalidProviderOutput(f"Model çıktısı şemaya uymuyor ({type(exc).__name__}).") from None


class OllamaProvider:
    name = "ollama"
    prompt_version = PROMPT_VERSION
    is_demo = False  # gerçek (yerel) model çıktısı; YORUMDUR, doğrulanmış gerçek değildir
    external = False  # veri bu bilgisayardan çıkmaz (base_url loopback'e kilitli)
    guards = True
    secrets: tuple[str, ...] = ()
    last_model_text: str = ""
    last_prediction_text: str = ""  # M10.2: tahmin çağrısının HAM metni (değerlendirme için)

    def __init__(self, base_url: str = "http://127.0.0.1:11434", model: str = "qwen3:8b", *, num_ctx: int = 4096,
                 num_predict: int = 1500, timeout: float = 180.0, transport: httpx.BaseTransport | None = None):
        self.base_url = validate_base_url(base_url)
        if not MODEL_RE.match(model or ""):
            raise ValueError("OLLAMA_MODEL geçersiz biçimde.")
        self.model = model
        self.num_ctx, self.num_predict = int(num_ctx), int(num_predict)
        self.prompt_version = f"{PROMPT_VERSION}/ctx{self.num_ctx}"  # bağlam değişirse önbellek anahtarı değişir
        self._client = httpx.Client(base_url=self.base_url, timeout=timeout, follow_redirects=False, trust_env=False, transport=transport)

    # ---- durum (analiz çağrısı değildir) ----
    def status(self) -> tuple[bool, str | None]:
        """(kullanılabilir, açıklama). Yalnızca model listesini sorar; model yüklemez."""
        try:
            r = self._client.get("/api/tags", timeout=2.0)
            r.raise_for_status()
            names = {m.get("name") for m in r.json().get("models", []) if isinstance(m, dict)}
        except (httpx.HTTPError, ValueError, AttributeError):
            return False, f"Ollama sunucusuna ulaşılamadı ({self.base_url}). Sunucu çalışıyor mu?"
        if self.model not in names:
            return False, f"Model '{self.model}' yerelde yok (ollama pull {self.model})."
        return True, None

    # ---- analiz ----
    def analyze(self, data: AnalysisInput) -> AnalysisContent:
        refs = [s.ref for s in data.sources]
        self.last_model_text = self._chat(SYSTEM, build_user_message(data), response_schema(refs))  # değerlendirme için HAM model metni
        content = parse_content(self.last_model_text)
        # OLGULAR, KAYNAK İDDİALARI, KARŞI ARGÜMANLAR ve BİLİNMEYENLER modelden alınmaz: kaynak üst verisinden KODLA üretilir.
        return content.model_copy(update={
            "facts": metadata_facts(data), "source_claims": claims_from_sources(data),
            "counterarguments": counterarguments_for(data), "unknowns": unknowns_for(data),
            "prediction": self._predict(data, refs)})

    def _predict(self, data: AnalysisInput, refs: list[str]) -> Prediction:
        """M10.2: tahmin AYRI çağrıda (kendi kısa, çekincesiz istemiyle). Bu adım başarısız olursa analizin geri kalanı korunur;
        tahmin bölümüne neden yazılır (yeniden deneme yok). Uydurma/atıf korumaları servis katmanında uygulanır."""
        self.last_prediction_text = ""
        try:
            self.last_prediction_text = self._chat(PREDICTION_SYSTEM, build_prediction_message(data), prediction_schema(refs))
            obj = json.loads(THINK_RE.sub("", self.last_prediction_text).strip())
        except (ProviderUnavailable, InvalidProviderOutput, ValueError) as exc:
            reason = exc.args[0] if isinstance(exc, (ProviderUnavailable, InvalidProviderOutput)) else "çıktı JSON değil"
            return Prediction(unknown=f"Tahmin adımı başarısız oldu ({_clip(str(reason), 160)}); bu analizde tahmin yok.")
        return _prediction(obj.get("prediction") if isinstance(obj, dict) else None)

    def _chat(self, system: str, user_msg: str, schema: dict) -> str:
        # Girdi + çıktı payı bağlama sığmazsa Ollama GİRDİYİ SESSİZCE KIRPAR (kaynaklar düşer, analiz yanıltıcı olur): kaba tahminle reddet.
        est_tokens = (len(system) + len(user_msg)) // 3
        if est_tokens + self.num_predict > self.num_ctx:
            raise InvalidProviderOutput(f"Girdi bağlama sığmıyor (~{est_tokens} token + {self.num_predict} çıktı payı > {self.num_ctx}); "
                                        "kaynak sayısını azaltın veya OLLAMA_NUM_CTX'i ölçerek artırın.")
        payload = {
            "model": self.model, "stream": False, "think": False,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user_msg}],
            "format": schema,
            "options": {"temperature": 0, "seed": 0, "num_ctx": self.num_ctx, "num_predict": self.num_predict},
            "keep_alive": "5m",
        }
        try:
            resp = self._client.post("/api/chat", json=payload)
        except httpx.ConnectError:
            raise ProviderUnavailable(f"Ollama sunucusuna bağlanılamadı ({self.base_url}). Sunucu çalışıyor mu?") from None
        except httpx.TimeoutException:
            raise ProviderUnavailable("Yerel model zaman aşımına uğradı; istek iptal edildi, yeniden denenmedi.") from None
        except httpx.HTTPError as exc:
            raise ProviderUnavailable(f"Ollama isteği başarısız ({type(exc).__name__}).") from None

        if 300 <= resp.status_code < 400:
            raise ProviderUnavailable("Ollama yönlendirme döndürdü; yönlendirmeler izlenmez.")
        if resp.status_code >= 400:
            try:
                err = str(resp.json().get("error", ""))[:200]
            except ValueError:
                err = ""
            if resp.status_code == 404 and "not found" in err.lower():
                raise ProviderModelNotFound(f"Model '{self.model}' yerelde bulunamadı. Kurmak için: ollama pull {self.model}")
            raise ProviderUnavailable(f"Ollama HTTP {resp.status_code}" + (f": {err}" if err else ""))
        try:
            body = resp.json()
        except ValueError:
            raise InvalidProviderOutput("Ollama yanıtı JSON değil.") from None
        if not isinstance(body, dict) or not isinstance(body.get("message"), dict):
            raise InvalidProviderOutput("Ollama yanıtında 'message' yok.")
        if body.get("done_reason") == "length":
            raise InvalidProviderOutput("Model çıktısı uzunluk sınırında kesildi (num_predict); JSON eksik olabilir.")
        return str(body["message"].get("content") or "")
