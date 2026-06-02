# Render.com'a Deploy Rehberi (Serteser Branda Stok)

Bu proje **tamamen Render için hazır**. Dockerfile + render.yaml + persistent disk + SQLite.

## Hızlı Deploy Adımları

1. **GitHub'a Push Et**
   ```powershell
   cd C:\Users\ALI SERDAR SERTESER\serteser-branda-stok
   git init
   git add .
   git commit -m "Initial deploy - Render ready"
   git branch -M main
   git remote add origin https://github.com/KULLANICI_ADIN/serteser-branda-stok.git
   git push -u origin main
   ```
   (Repo'yu GitHub'da önceden oluştur.)

2. **Render Dashboard**
   - https://dashboard.render.com adresine git.
   - **New +** → **Web Service**.
   - "Connect a repository" ile GitHub repo'nu seç.

3. **Disk Ekle (En Önemli Adım)**
   Deploy sırasında veya Settings → Disks:
   - Name: `stok-data`
   - Mount Path: `/app/data`
   - Size GB: 1 (veya daha fazla)
   Bu sayede `stok_hareketleri.db` kalıcı olur.

4. **Deploy**
   - "Create Web Service" de.
   - Render Dockerfile'ı kullanacak, pip install yapacak, uygulamayı başlatacak.

5. **İlk Erişim**
   Link: `https://serteser-branda-stok.onrender.com` (veya senin seçtiğin servis adı)
   Kullanıcı: `ismail`
   Şifre: `ismail`

## Önemli Notlar

- **Free Plan**: 15 dakika inaktivite sonrası uyur. İlk istekte uyanır (bazen 30 saniye sürer). Gerçek zamanlı stok için Starter plan önerilir.
- **Veri**: Disk sayesinde SQLite verisi deploy'lar ve uyandırmalar arasında korunur.
- **Auth**: Basit hardcoded (ismail/ismail). İstersen sonra geliştirebiliriz.
- **Güncelleme**: GitHub'a push yapınca Render otomatik redeploy eder.

## Sorun Giderme

- Uygulama açılmıyor → Render Logs'a bak (hata mesajı genellikle açık).
- Veri sıfırlanmış gibi → Disk'in doğru mount edildiğinden emin ol.
- Port hatası → Gerekli değil, render.yaml ve Dockerfile PORT'u otomatik kullanır.

Her şey hazır. Deploy bittikten sonra linkini buraya yaz, birlikte test edelim!
