# Serteser Branda Stok v2026 - Kolay baslatma scripti (PowerShell)
Set-Location $PSScriptRoot
Write-Host "Serteser Branda Stok v2026 baslatiliyor..." -ForegroundColor Cyan
python -m streamlit run app.py --server.headless true
pause