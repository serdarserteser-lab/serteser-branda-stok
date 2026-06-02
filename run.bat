@echo off
cd /d "%~dp0"
echo Serteser Branda Stok v2026 baslatiliyor...
python -m streamlit run app.py --server.headless true
pause