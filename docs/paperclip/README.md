# Paperclip kurulumu (Haber Takip Lab)

Bu klasör, projeyi yöneten Paperclip ajanlarının yapılandırmasının kopyasını tutar.

## Sunucu

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\docs\paperclip\start-server.ps1
```

Panel: http://127.0.0.1:3100. Instance verisi `.paperclip/` altında (Git'e girmez).

## Ajanlar

| Ajan | Rol | Talimat |
|---|---|---|
| CEO | Planlama, delegasyon, işe alım teklifi | `ceo/` (Paperclip içindeki canlı kopya esas) |
| Backend Engineer | Python/FastAPI geliştirme | CEO tarafından yazıldı, yalnızca Paperclip'te |
| Data Sources Researcher | Kaynak/şart doğrulama, yalnızca `docs/` | CEO tarafından yazıldı, yalnızca Paperclip'te |

Kimlik doğrulama: makinedeki `claude` CLI'ın Claude aboneliği girişi (`claude auth login`). API anahtarı yok.
Heartbeat zamanlayıcıları kapalı; ajanlar yalnızca görev atanınca çalışır.

## Verimlilik skill'leri (tüm ajanlar ve yeni işe alımlar)

- **graphify** (Apache-2.0): Yerel kod bilgi grafiği. CLI ayrı bir venv'de: `C:\Users\Alf\.paperclip\tools\graphify-venv` (Scripts klasörü kullanıcı PATH'inde).
  Grafik: `graphify-out/` (Git'e girmez). Yenilemek için: `graphify update .` (yalnızca AST, LLM yok, ücretsiz).
  `.graphifyignore` büyük `docs/eval/` çıktılarını dışarıda tutar. Graphify'ın kendi hook'ları ve CLAUDE.md eklemeleri bilerek kurulmadı.
- **ponytail**, **ponytail-review**, **ponytail-audit**, **ponytail-debt** (MIT): En küçük tam değişiklik ve inceleme kuralları.

Ajan talimatlarındaki "Token efficiency" bölümü bu araçların nasıl kullanılacağını belirler. CEO, yeni işe aldığı her ajana bu skill'leri ve bölümü ekler.

## Windows'ta bilinen tuzaklar

- Paperclip arayüzündeki "Claude Subscription" girişi Windows'ta çalışmaz (Python `pty` gerektirir). Ajan kurulumu `POST /api/companies/{id}/agent-hires` + `setupAgentId` ile tamamlandı.
- `paperclipai ... --payload-json` Windows'ta boşluklu/ters eğik çizgili yollarda JSON'u bozar; bu durumda doğrudan yerel API kullanılır.
- Yerel skill içe aktarma yalnızca `~/.paperclip/instances/default/skills/<companyId>/` veya proje çalışma alanından kabul edilir.
- Ajanlar ayrı bir ev/AppData ortamında çalışır; Python araçlarını `pip --user` yerine kendi venv'lerine kurun.
