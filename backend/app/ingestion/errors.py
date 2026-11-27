"""Sağlayıcı hataları. Mesajlar kullanıcıya/loglara gidebilir; ANAHTAR veya sorgu dizesi içermemelidir."""


class ProviderError(Exception):
    status = "error"


class RateLimited(ProviderError):
    status = "rate_limited"


class QuotaExceeded(ProviderError):
    status = "quota_exceeded"


class ProviderAuthError(ProviderError):
    status = "auth_error"


class ProviderUnavailable(ProviderError):
    """Sağlayıcı bu istek için kullanılamıyor (ör. plan kapsamı dışında)."""

    status = "unavailable"
