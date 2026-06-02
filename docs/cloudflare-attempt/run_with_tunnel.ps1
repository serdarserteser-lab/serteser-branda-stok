# Serteser Branda Stok - Hem uygulamayı hem tüneli başlatır
# Bu scripti çalıştır, iki pencere açılacak. Pencereleri KAPATMA!

Write-Host "Serteser Branda Stok başlatılıyor..." -ForegroundColor Cyan

# 1. Streamlit'i arka planda başlat (yeni pencere)
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot'; python -m streamlit run app.py --server.port 8501 --server.headless true"

Start-Sleep -Seconds 8

# 2. Cloudflare Tunnel'i yeni pencerede başlat (kalıcı tünel için)
Write-Host "Tunnel başlatılıyor (bu pencereyi açık bırak)..." -ForegroundColor Yellow
cd "C:\Program Files (x86)\cloudflared"
.\cloudflared.exe tunnel --url http://localhost:8501 --no-autoupdate

# Not: Daha kalıcı (named) tünel için önce cloudflared tunnel login yap ve dashboard'dan tunnel oluştur.