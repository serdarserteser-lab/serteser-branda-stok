@echo off
echo ================================================
echo   SERTESER BRANDA STOK - Kalici Tunnel
echo ================================================
echo.
echo ONCE Streamlit'i calistir (run.ps1 veya run.bat).
echo.
echo Bu pencereyi KAPATMA! 
echo PC'ni acik birakirsan link calisir.
echo.
cd /d "C:\Program Files (x86)\cloudflared"
cloudflared.exe tunnel --url http://localhost:8501 --no-autoupdate
pause