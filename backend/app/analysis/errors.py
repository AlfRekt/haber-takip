"""AI sağlayıcı hataları ve sır maskeleme (M3.4). Başarısız çağrılar önbelleğe ALINMAZ."""


class ProviderError(Exception):
    """Sağlayıcı kaynaklı hata tabanı. Mesaj, atılmadan önce sağlayıcının gizli değerlerinden arındırılmalıdır."""


class ProviderQuotaExceeded(ProviderError):
    """Kota/oran sınırı (HTTP 429 benzeri). Otomatik yeniden deneme YOKTUR."""


class ProviderAuthFailed(ProviderError):
    """Anahtar geçersiz/yetkisiz. Yapılandırma sorunudur."""


class ProviderUnavailable(ProviderError):
    """Zaman aşımı, 5xx, ağ hatası."""


class ProviderModelNotFound(ProviderError):
    """İstenen model sağlayıcıda yok (yerel modelde: henüz indirilmemiş)."""


class InvalidProviderOutput(ProviderError):
    """Sağlayıcı şemaya uymayan çıktı döndürdü."""


def redact(text: str, secrets: tuple[str, ...] = ()) -> str:
    """Bilinen gizli değerleri maskeler (kısa/boş değerler yok sayılır)."""
    for s in secrets:
        if s and len(s) >= 6:
            text = text.replace(s, "***")
    return text
