"""Kaynak adaptörü sözleşmesi. Sağlayıcıya özgü kod yalnızca bu arayüzün arkasındadır.

Akış:  fetch() -> RawRecord (ham)  ->  normalize() -> ArticleCandidate (ortak iç şema)
        -> runner -> apply_grouping (gruplama + doğrulama). Adaptör olay OLUŞTURMAZ.
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime

from ..grouping import ArticleCandidate
from .schedule import DEFAULT_MIN_INTERVAL_MIN, SCHEDULE


@dataclass
class RawRecord:
    provider: str
    provider_id: str  # sağlayıcı içinde tekil (tekrar kontrolü buna göre)
    fetched_at: datetime
    payload: dict


@dataclass(frozen=True)
class Window:
    since: datetime
    until: datetime


class SourceAdapter(ABC):
    name: str
    display_name: str
    terms_url: str
    config_hint: str = ""

    @property
    def min_run_interval_minutes(self) -> int:
        """Kota/nezaket: bu süreden sık çalıştırılmaz (--force ile aşılır). Değer tek noktada: schedule.SCHEDULE."""
        s = SCHEDULE.get(self.name)
        return s.min_interval_min if s else DEFAULT_MIN_INTERVAL_MIN

    def __init__(self) -> None:
        self.warnings: list[str] = []  # kısmi hatalar (ör. tek şirket başarısız); anahtar içermez
        self.provider_notes: list[str] = []  # sağlayıcının bilgilendirme notları (hata değil); maskelenmiş
        # Başarı/kısmi başarı/başarısızlık ayrımı için: fetch() içinde birim (şirket, seri…) sayımı
        self.attempted: int = 0
        self.failed: int = 0
        # normalize()'ın None döndürme nedenleri: {provider_id: kısa açıklama} (ham kayıt notuna yazılır)
        self.skip_reasons: dict[str, str] = {}
        # M2.7: revizyon takibi yapan adaptörler (ör. EIA) çekilen TÜM geçerli seri/dönem satırlarını burada sunar
        # (olay penceresinden bağımsız); koşucu bunları indicators.record_observations ile işler.
        self.observations: list = []
        # M10.13: per-unit results for sources made of several feeds; stored on the run (ingestion_runs.units)
        self.unit_results: list[dict] = []

    def reset_run_state(self) -> None:
        self.warnings, self.attempted, self.failed, self.skip_reasons = [], 0, 0, {}
        self.provider_notes = []
        self.observations = []
        self.unit_results = []

    @abstractmethod
    def is_configured(self) -> bool: ...

    @abstractmethod
    def fetch(self, window: Window) -> list[RawRecord]: ...

    @abstractmethod
    def normalize(self, raw: RawRecord) -> ArticleCandidate | None:
        """None: kayıt kullanılamaz (eksik alan veya kapsam dışı); runner bunu "atlandı" olarak sayar."""
