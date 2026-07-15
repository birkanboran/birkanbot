#!/bin/bash

# ICT Trading Signal Bot — Otomatik Kurulum Scripti

echo "╔════════════════════════════════════════════════════════╗"
echo "║   ICT TRADING SIGNAL BOT — KURULUM SCRIPTI             ║"
echo "║                                                        ║"
echo "║  🤖 Bot otomatik olarak kurulacak ve başlatılacak    ║"
echo "╚════════════════════════════════════════════════════════╝"
echo ""

# Python versiyonu kontrol et
echo "✓ Python versiyonu kontrol ediliyor..."
python3 --version

# Bağımlılıkları kur
echo ""
echo "✓ Bağımlılıklar yükleniyor..."
pip install -r requirements.txt -q

if [ $? -eq 0 ]; then
    echo "✅ Bağımlılıklar başarıyla yüklendi"
else
    echo "❌ Bağımlılık yüklemesi başarısız"
    exit 1
fi

# .env dosyasını kontrol et
echo ""
echo "✓ Konfigürasyon kontrol ediliyor..."
if [ -f ".env" ]; then
    echo "✅ .env dosyası bulundu"
    echo ""
    echo "📋 Konfigürasyon:"
    grep -v "^#" .env | grep -v "^$"
else
    echo "❌ .env dosyası bulunamadı"
    echo "   .env.example'dan kopyalanıyor..."
    cp .env.example .env
    echo "✅ .env dosyası oluşturuldu"
fi

# Veritabanını kontrol et
echo ""
echo "✓ Veritabanı kontrol ediliyor..."
if [ -f "ict_bot.db" ]; then
    echo "✅ Veritabanı bulundu"
else
    echo "ℹ️  Veritabanı ilk çalıştırmada oluşturulacak"
fi

# Bot'u başlat
echo ""
echo "╔════════════════════════════════════════════════════════╗"
echo "║  🚀 BOT BAŞLATILIYOR...                                ║"
echo "╚════════════════════════════════════════════════════════╝"
echo ""

python3 ict_trading_bot.py
