# Uygulamayı Devamlı Çalışır Hale Getirme Rehberi

## 1. Hızlı Yöntem (PC'niz açık kaldığı sürece)

1. Streamlit'i başlat:
   - `run.ps1` dosyasını çift tıklayın veya PowerShell'de:
     ```powershell
     cd C:\Users\ALI SERDAR SERTESER\serteser-branda-stok
     .\run.ps1
     ```

2. Tunnel'i başlat (ayrı pencerede):
   - `start_tunnel.bat` dosyasını çift tıklayın
   - Veya PowerShell:
     ```powershell
     cd "C:\Program Files (x86)\cloudflared"
     .\cloudflared.exe tunnel --url http://localhost:8501 --no-autoupdate
     ```

   Pencereleri **kapatmayın**. PC açık olduğu sürece link çalışır.

   Şu anki link (test için): https://welding-ids-pennsylvania-regulation.trycloudflare.com

## 2. Daha İyi Kalıcı Tünel (Cloudflare Hesabı ile - Önerilen)

1. Cloudflare Zero Trust dashboard'a git:
   https://dash.cloudflare.com/c505d864e19214db1aabc82183bb8060/zero-trust

2. Sol menüden **Tunnels**'a gir. Tünelini bul (veya oluşturduğun isimle).

3. Tünel satırında **Configure** → **Public Hostnames** sekmesine tıkla.

4. **Add a public hostname** butonuna bas (ekran görüntüsündeki "Add published application" formu bu).

   **Şu anda gördüğün formda tam olarak bunları gir:**

   - Subdomain: `serteser` (zaten yazmışsın, iyi)
   - Domain: Dropdown'dan **.cfargotunnel.com** ile biten olanı seç (bu en kritik kısım!)
   - Path: `/` (zaten öyle)
   - Service / Origin kısmı:
     - Type/Protocol: **HTTP** seç (HTTPS yapma!)
     - URL: `localhost:8501`   veya `http://localhost:8501`

   → **Add public hostname** / **Add route** butonuna bas.

5. Kaydettikten sonra tünelin Public Hostnames listesinde **kalıcı link** çıkacak.
   Örnek: https://serteser.uzun-rastgele.cfargotunnel.com

   Bu linki kopyala ve buraya yapıştır, hemen birlikte test edelim.

**Bu form için özel detaylı rehber:** `PUBLIC_HOSTNAME_FORM.md` dosyasını oku (ekran görüntüsüyle birebir anlatıyor).

## 3. Gerçek Cloud (PC Kapalıyken de Çalışsın - En İyisi)

Render.com'a deploy edin (dosyalar hazır).

Bakınız: `DEPLOY_RENDER.md`

Deploy bittikten sonra linkiniz şöyle olacak:
https://serteser-branda-stok.onrender.com   (veya seçtiğiniz isim)

Free planda uyuyabilir. Her zaman açık için Starter plan (~7$/ay) alın.

Giriş: ismail / ismail
