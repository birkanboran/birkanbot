@echo off
REM ICT Trading Bot - Windows Başlatıcısı
REM Bunu çalıştır: run_bot.bat

setlocal enabledelayedexpansion

echo ============================================================
echo.
echo   🤖 ICT TRADING BOT - WINDOWS BAŞLATICI
echo.
echo ============================================================
echo.

REM Python'un yüklü olduğunu kontrol et
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python yüklü değil!
    echo 📥 Python'u indir: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo ✅ Python bulundu

REM Gerekli kütüphaneleri yükle
echo.
echo 📦 Gerekli kütüphaneler yükleniyor...
pip install python-binance python-telegram-bot pandas numpy -q

echo.
echo 🔍 Konfigürasyon kontrol ediliyor...

REM .env dosyasını kontrol et
if not exist ".env" (
    echo ❌ .env dosyası bulunamadı!
    pause
    exit /b 1
)

echo ✅ Konfigürasyon tamam

REM Bot'u başlat
echo.
echo 🚀 Bot başlatılıyor...
echo.

python run_bot.py

pause
