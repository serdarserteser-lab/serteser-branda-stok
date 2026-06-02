# Cloudflare Named Tunnel ile kalıcı çalıştırma
# Önce dashboard'dan tünel oluştur, token'ı kopyala ve buraya yapıştır.

$token = "BURAYA_TOKEN_YAPIŞTIR"

if ($token -eq "BURAYA_TOKEN_YAPIŞTIR") {
    Write-Host "Lütfen token'ı bu dosyaya yapıştır!" -ForegroundColor Red
    exit
}

Write-Host "Cloudflare Tünel başlatılıyor (token ile)..." -ForegroundColor Cyan
cd "C:\Program Files (x86)\cloudflared"

# Tüneli token ile çalıştır
.\cloudflared.exe tunnel run --token $token

# Not: Bu pencereyi açık bırak. Servis olarak kurmak için dashboard'daki komutu kullan.