#!/bin/bash

# ICT Trading Bot - Linux/macOS Başlatıcısı
# Bunu çalıştır: chmod +x run_bot.sh && ./run_bot.sh

echo "============================================================"
echo ""
echo "  🤖 ICT TRADING BOT - LINUX/macOS BAŞLATICI"
echo ""
echo "============================================================"
echo ""

# Python'un yüklü olduğunu kontrol et
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 yüklü değil!"
    echo "📥 Yüklemek için:"
    echo "   Ubuntu/Debian: sudo apt-get install python3 python3-pip"
    echo "   macOS: brew install python3"
    exit 1
fi

echo "✅ Python3 bulundu"

# Gerekli kütüphaneleri yükle
echo ""
echo "📦 Gerekli kütüphaneler yükleniyor..."
pip3 install python-binance python-telegram-bot pandas numpy -q

echo ""
echo "🔍 Konfigürasyon kontrol ediliyor..."

# .env dosyasını kontrol et
if [ ! -f ".env" ]; then
    echo "❌ .env dosyası bulunamadı!"
    exit 1
fi

echo "✅ Konfigürasyon tamam"

# Bot'u başlat
echo ""
echo "🚀 Bot başlatılıyor..."
echo ""

python3 run_bot.py
