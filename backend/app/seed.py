"""DEMO verisi. Tüm şirketler, olaylar ve bağlantılar KURGUSALDIR.

URL'ler example.com altındadır ve gerçek bir habere işaret etmez. Bu veri
canlı haber gibi sunulmamalıdır; arayüz her yerde DEMO etiketi gösterir.
Seed idempotenttir: slug'a göre ekler/günceller, tekrar çalıştırmak çoğaltmaz.
"""
from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import Event, SourceArticle
from .scoring import score
from .verification import verify


def _demo_events(now: datetime) -> list[dict]:
    def d(days: float) -> datetime:
        return now - timedelta(days=days)

    def src(pub, days, stype, claim, wire=None, contradicts=False, slug="x"):
        return dict(
            url=f"https://example.com/demo/{slug}",
            publisher=pub,
            published_at=d(days),
            source_type=stype,
            wire_origin=wire,
            claim=claim,
            contradicts=contradicts,
        )

    return [
        dict(
            slug="demo-cip-dava",
            title="[DEMO] Demo Çip A.Ş.'ye rekabet davası açıldı",
            summary="Kurgusal senaryo: Demo Çip A.Ş. hakkında yarı iletken tedarik sözleşmelerinde rekabeti kısıtladığı iddiasıyla federal dava açıldı.",
            category="us_tech", event_type="lawsuit", event_date=d(2), published_at=d(2),
            companies=["Demo Çip A.Ş."], sectors=["Yarı iletken"], countries=["ABD"],
            why_it_matters="Dava, sektörün en büyük tedarikçilerinden birinin sözleşme modelini değiştirebilir.",
            market_impact="Olası etki belirsizdir: uzun süren dava riski primi artırabilir; ancak benzer davalar çoğu zaman yıllarca sürer ve sonuçları öngörülemezdir.",
            score_inputs=dict(financial_magnitude=0.8, entity_importance=0.9, regulatory_impact=0.8, market_spread=0.7, novelty=0.9),
            sources=[
                src("Demo Federal Mahkeme Kayıtları", 2, "regulator", "Şikayet dilekçesi dosyalandı.", slug="cip-dilekce"),
                src("Demo Finans Gazetesi", 1.8, "news", "Davanın tedarik sözleşmelerini hedeflediği bildirildi.", slug="cip-haber-1"),
                src("Demo Teknoloji Günlüğü", 1.5, "news", "Şirket iddiaları reddetti.", slug="cip-haber-2"),
            ],
        ),
        dict(
            slug="demo-bulut-isten-cikarma",
            title="[DEMO] Örnek Bulut Ltd. işten çıkarma planı bildirildi",
            summary="Kurgusal senaryo: Çinli Örnek Bulut Ltd.'nin çalışanların bir bölümünü işten çıkaracağı bildirildi. Haber tek bir ajans metnine dayanıyor.",
            category="china_tech", event_type="layoff", event_date=d(3), published_at=d(3),
            companies=["Örnek Bulut Ltd."], sectors=["Bulut bilişim"], countries=["Çin"],
            why_it_matters="İşten çıkarmalar talep zayıflığı veya maliyet baskısına işaret edebilir.",
            market_impact="Etki sınırlı olabilir; yatırımcılar rakamın şirketin toplam çalışan sayısına oranına ve gerekçesine bakacaktır.",
            score_inputs=dict(financial_magnitude=0.4, entity_importance=0.6, regulatory_impact=0.1, market_spread=0.3, novelty=0.7),
            sources=[
                src("Demo Ajans", 3, "wire", "Şirketin çalışanların bir kısmını işten çıkaracağı bildirildi.", wire="demo-ajans", slug="bulut-ajans"),
                src("Demo Haber Sitesi A", 2.9, "news", "Ajans haberi yeniden yayımlandı.", wire="demo-ajans", slug="bulut-kopya-a"),
                src("Demo Haber Sitesi B", 2.8, "news", "Ajans haberi yeniden yayımlandı.", wire="demo-ajans", slug="bulut-kopya-b"),
            ],
        ),
        dict(
            slug="demo-rafineri-ariza",
            title="[DEMO] Örnek Petrol rafinerisinde arıza nedeniyle üretim durdu",
            summary="Kurgusal senaryo: Teksas'taki kurgusal bir rafinerinin arıza sonrası kapasitesinin bir bölümünü geçici olarak kapattığı bildirildi.",
            category="us_energy", event_type="accident", event_date=d(4), published_at=d(4),
            companies=["Örnek Petrol Corp."], sectors=["Rafineri", "Enerji"], countries=["ABD"],
            why_it_matters="Bölgesel rafineri kapasitesi, benzin ve dizel fiyatlarını kısa vadede etkileyebilir.",
            market_impact="Süre kısa kalırsa etki sınırlı olabilir; uzarsa bölgesel ürün fiyatlarında baskı oluşabilir. Her iki senaryo da olasıdır.",
            score_inputs=dict(financial_magnitude=0.6, entity_importance=0.6, regulatory_impact=0.3, market_spread=0.5, novelty=0.8),
            sources=[
                src("Demo Enerji Haber", 4, "news", "Arıza sonrası üretimin durduğu bildirildi.", slug="rafineri-1"),
                src("Demo Bölge Gazetesi", 3.8, "news", "Yerel yetkililer duman gözlemlendiğini söyledi.", slug="rafineri-2"),
            ],
        ),
        dict(
            slug="demo-enflasyon-verisi",
            title="[DEMO] Örnek enflasyon verisi beklentilerin üzerinde açıklandı",
            summary="Kurgusal senaryo: Resmî istatistik kurumunun aylık tüketici fiyat verisi analist beklentisinin üzerinde geldi.",
            category="macro", event_type="economic_data", event_date=d(5), published_at=d(5),
            companies=[], sectors=["Genel piyasa"], countries=["ABD"],
            why_it_matters="Faiz beklentilerini etkileyebilecek makro veridir.",
            market_impact="Veri, faiz indirimi beklentilerini ertelese de tek aylık veri trendi kanıtlamaz; piyasa tepkisi pozisyonlamaya göre değişir.",
            score_inputs=dict(financial_magnitude=0.7, entity_importance=0.8, regulatory_impact=0.4, market_spread=0.9, novelty=0.6),
            sources=[src("Demo İstatistik Kurumu", 5, "regulator", "Aylık tüketici fiyat verisi yayımlandı.", slug="enflasyon-resmi")],
        ),
        dict(
            slug="demo-ihracat-kontrolu",
            title="[DEMO] Yeni yarı iletken ihracat kısıtı iddiası tartışmalı",
            summary="Kurgusal senaryo: Bir yayın yeni ihracat kısıtı hazırlandığını öne sürdü; başka bir kaynak bunun doğru olmadığını bildirdi.",
            category="geopolitics", event_type="trade_tension", event_date=d(1), published_at=d(1),
            companies=["Demo Çip A.Ş.", "Örnek Bulut Ltd."], sectors=["Yarı iletken"], countries=["ABD", "Çin"],
            why_it_matters="ABD-Çin teknoloji gerilimi tedarik zincirlerini etkileyebilir.",
            market_impact="Doğrulanmamış iddia olduğundan etki değerlendirmesi spekülatiftir; kısıt gerçekleşirse ve gerçekleşmezse senaryoları farklıdır.",
            score_inputs=dict(financial_magnitude=0.7, entity_importance=0.8, regulatory_impact=0.9, market_spread=0.8, novelty=1.0),
            sources=[
                src("Demo Kaynaklı Haber", 1, "news", "Yeni kısıtın hazırlandığı öne sürüldü.", slug="ihracat-iddia"),
                src("Demo Bakanlık Sözcüsü", 0.5, "regulator", "Böyle bir kısıt planlanmadığı belirtildi.", contradicts=True, slug="ihracat-yalanlama"),
            ],
        ),
    ]


def seed_demo(db: Session, now: datetime | None = None) -> int:
    now = now or datetime.now(UTC).replace(tzinfo=None)
    count = 0
    for spec in _demo_events(now):
        sources = spec.pop("sources")
        event = db.scalar(select(Event).where(Event.slug == spec["slug"]))
        if event is None:
            event = Event(slug=spec["slug"], is_demo=True)
            db.add(event)
        for key, value in spec.items():
            setattr(event, key, value)
        event.is_demo = True
        # Yalnızca demo kaynaklar yenilenir; gruplamayla eklenmiş başka makaleler korunur.
        for old in [s for s in event.sources if s.is_demo]:
            event.sources.remove(old)
        db.flush()
        for s in sources:
            event.sources.append(SourceArticle(ingested_at=now, is_demo=True, **s))
        v = verify(event.sources)
        event.verification_status, event.verification_reason = v.status, v.reason
        event.importance_score, event.score_factors = score(event.score_inputs)
        count += 1
    db.commit()
    return count
