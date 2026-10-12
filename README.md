# Piyasa İstihbarat Uygulaması

Kişisel kullanım için yerel çalışan piyasa istihbarat uygulaması. **Şu an yalnızca DEMO (kurgusal) verisiyle çalışır.** Bu uygulama yatırım tavsiyesi vermez.

## Yerelde çalıştırma (Windows / PowerShell)

Backend (http://127.0.0.1:8000, API dokümanı: /docs):

```powershell
cd backend
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m uvicorn app.main:app --reload --port 8000
```

Frontend (http://localhost:5173):

```powershell
cd frontend
npm install
npm run dev
```

Opsiyonel: `.env.example` dosyasını `backend/.env` olarak kopyalayıp düzenleyin.

## Testler

```powershell
cd backend; .venv\Scripts\python -m pytest -q
cd frontend; npm test; npm run build
```

## API örnekleri

```
GET /api/report/weekly?level=high&company=demo çip&date_from=2026-10-01&date_to=2026-10-12
GET /api/events?category=macro&min_score=50
GET /api/grouping/suggestions     # otomatik birleştirilmeyen belirsiz eşleşmeler
```

Filtreler birlikte uygulanır. Ters tarih aralığı 422 döner; sonuç yoksa boş liste döner. Ayrıntı: `docs/PROJECT_STATUS.md`.

## Yapı

- `backend/app/models.py` — `Event` ve `SourceArticle` (ayrı tablolar)
- `backend/app/verification.py` — kaynaklardan doğrulama durumu + gerekçe (ajans kopyaları tek sayılır)
- `backend/app/scoring.py` — açıklanabilir ağırlıklı önem puanı
- `backend/app/grouping.py` / `grouping_service.py` — olay gruplama kuralları (açıklanabilir) ve idempotent uygulama
- `backend/app/seed.py` — idempotent DEMO verisi (tamamı kurgusal)
- `backend/app/routers/events.py` — `/api/events`, `/api/events/{id}`, `/api/report/weekly`
- `frontend/src` — React olay listesi ve detay ekranı
