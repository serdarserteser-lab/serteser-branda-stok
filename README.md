# Serteser Branda Stok Yönetim Portalı v2026

İsmail'in 01.06.2026 fiziksel sayımına dayalı dinamik ve kalıcı stok takip uygulaması.

## Özellikler

- **Kalıcı Veri (Render + SQLite)**: Veriler persistent disk'te `data/stok_hareketleri.db` (SQLite) ile saklanır. Deploy'lar arasında veri kaybolmaz.
- **İki Tür İşlem**:
  - Depodan Çıkış (Satış/Üretim) → METRAJ_SABITLERI çarpanına göre otomatik metre düşüşü
  - Depoya Giriş (Yükleme) → Serbest metre girişi
- **Renk Bazlı Gerçek Zamanlı Stok**: GRİ, SİYAH, POMPIX
- **Aylık Tüketim Grafiği + Özet Tablosu**: Bu ay / tüm zaman tüketim, kalan stok, üretim adetleri.
- **PDF Rapor**: Tüm hareketler + özet içeren tek tıkla PDF indirme.
- **Filtreli Log + CSV & Excel (.xlsx) İndirme** (openpyxl ile güzel formatlı)
- **Güvenli Erişim**: Basit kullanıcı adı/şifre (ismail / ismail) — dışarıdan erişim için hazır.
- **Geri Al Desteği**: Yanlış girilen son kaydı tek tuşla geri alabilirsiniz.

## Kurulum

```powershell
cd serteser-branda-stok
pip install -r requirements.txt
```

## Çalıştırma

**En kolay yol (Windows):**

- Çift tıkla: `run.bat` veya `run.ps1`

**Manuel:**

```powershell
cd serteser-branda-stok
streamlit run app.py
```

Tarayıcıda otomatik açılır (genellikle http://localhost:8501).

## Kullanım Notları (Yerel)

- İlk çalıştırmada `data/stok_hareketleri.db` (SQLite) oluşturulur ve İsmail'in 01.06.2026 sayım değerleriyle doldurulur.
- "Son İşlemi Geri Al" butonu sadece milat sayımı kayıtlarını korumak için en fazla 3 kayda kadar silmeye izin vermez.
- "Tüm Veriyi Sıfırla" butonu veritabanını siler ve uygulamayı milat durumuna döndürür.
- Metraj çarpanları (MOTOR=6.5m vb.) `app.py` içindeki `METRAJ_SABITLERI` sözlüğünden değiştirilebilir.

## Dosya Yapısı

```
serteser-branda-stok/
├── app.py
├── requirements.txt
├── Dockerfile
├── render.yaml
├── README.md
├── .streamlit/
├── data/                  ← Yerel geliştirme verisi (Render'da disk kullanılır)
└── run.ps1 / run.bat      ← Yerel kolay başlatma
```

## Dışarıdan Erişim — Render.com (Önerilen: 7/24, PC'siz)

Bu uygulama **Render.com** için hazırlandı. PC'ni kapalı tutsan bile (Render uyandığında) çalışır.

**Deploy adımları (5-10 dk):**

1. Bu klasörü bir GitHub reposuna at (git init + push).
2. https://dashboard.render.com 'a gir → **New + Web Service**.
3. GitHub repo'nu seç. Render Dockerfile'ı otomatik algılar.
4. **Disk ekle (zorunlu)**:
   - Name: `stok-data`
   - Mount Path: `/app/data`
   - Size: 1 GB (veya daha fazla)
5. Deploy et.

**Linkin** şu şekilde olacak: `https://serteser-branda-stok.onrender.com` (veya seçtiğin isim).

**Giriş**: `ismail` / `ismail`

**Not**: Free planda 15 dk inaktivite sonrası uyur, ilk istekte uyanır (30 sn sürebilir). Gerçek 7/24 için Starter plana geç (ucuz).

Detaylı rehber: `DEPLOY_RENDER.md` dosyasını oku.

## Yerel Geliştirme / Test

```powershell
cd serteser-branda-stok
.\run.ps1          # veya run.bat
```

Tarayıcıda http://localhost:8501 açılır.

## Güvenlik
Uygulama basit şifre korumalı (ismail/ismail). Dışarıdan erişim için Render linkini paylaşırken şifreyi de ver.

## Kod İyileştirmeleri (Yapılanlar)
- Veritabanı CSV → **SQLite** (Render persistent disk ile tam uyumlu).
- Aylık tüketim grafiği + özet tablosu.
- Tek tık PDF rapor (tüm hareketler + özet).
- Basit auth.
- Eski CSV varsa otomatik migrate.

---
Serteser Branda • 2026 (Render-ready)

---

Serteser Branda • 2026
