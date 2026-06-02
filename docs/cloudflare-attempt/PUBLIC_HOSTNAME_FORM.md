# Cloudflare "Add public hostname" / "Add published application" Formu - Tam Doldurma Rehberi

Bu form tünelini internete açmak için en önemli yer.

## Ekran Görüntüsündeki Alanlar ve Ne Yazman Gerekiyor

1. **Subdomain (optional)**
   - Örnekte: `serteser`
   - İstediğin gibi yaz. Bu, linkinin başı olacak.
   - Örnek sonuç: `https://serteser.uzun-rastgele-karakterler.cfargotunnel.com`

2. **Domain**
   - **En önemli alan!**
   - Dropdown'dan **cfargotunnel.com** ile biten olanı seç.
   - Eğer listede hiçbir şey yoksa:
     - Önce tüneli dashboard'da "Create a tunnel" ile oluştur.
     - Tünel oluşturulduktan sonra bu forma tekrar gel.
   - Kendi domainin varsa onu da seçebilirsin (sonra DNS ayarı gerekir).

3. **Path (optional)**
   - `/` yaz (zaten öyle).
   - Değiştirme.

4. **Service / Origin / Service URL kısmı (altta)**
   - **Type / Protocol**: **HTTP** seç (HTTPS değil!)
   - **URL / Service URL**: 
     - `localhost:8501` yaz
     - Veya tam `http://localhost:8501`
   - **ÖNEMLİ**: Local Streamlit uygulaması HTTP ile çalışıyor. https:// yazarsan bağlantı çalışmaz!

5. **Add public hostname** veya **Add route** veya **Save** butonuna bas.

## Kaydettikten Sonra Ne Olacak?
- Tünelin "Public Hostnames" listesinde yeni satır görünecek.
- O satırda **tam link** yazacak (https://serteser....cfargotunnel.com)
- Bu linki kopyala ve buraya yaz, test edelim.

## Ek Kontroller (Şu anki ekran görüntüne göre)
- Tünel Healthy görünüyor ve 7 dakika uptime var → cloudflared servisi çalışıyor (güzel!).
- Routes = 0 ve "+ Add route" butonu var → Henüz public hostname eklenmemiş.
- Port 8501 dinleniyor (netstat'ten kontrol ettim) → Streamlit çalışıyor gibi.
- cloudflared servisi kurulmuş (sol PowerShell "Agent service installed successfully").

Şimdi yapman gereken: Dashboard'da tünel sayfasına gir, "+ Add route" veya "Public Hostnames" → "Add a public hostname" butonuna bas ve formu doldur.

## Sorun Olursa
- Domain dropdown boş geliyorsa → Tüneli önce oluştur.
- Bağlantı hatası alırsan → Service URL'yi `http://localhost:8501` yap (https kaldırılsın).
- Linke girdiğinde "This site can’t be reached" → Tünel servisi veya Streamlit kapalı demektir.

Bu formu doğru doldurursan kalıcı linkin hazır olur.
