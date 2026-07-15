#!/usr/bin/env python3
"""
ICT Trading Bot — Otomatik Başlatıcı
Bunu çalıştır: python3 run_bot.py
"""

import os
import sys
import subprocess
import logging
from pathlib import Path

# Logging konfigürasyonu
logging.basicConfig(
    format='%(asctime)s - %(levelname)s - %(message)s',
    level=logging.INFO,
    handlers=[
        logging.FileHandler('ict_bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Bot klasörü
BOT_DIR = Path(__file__).parent
BOT_SCRIPT = BOT_DIR / 'ict_trading_bot.py'
ENV_FILE = BOT_DIR / '.env'
REQUIREMENTS_FILE = BOT_DIR / 'requirements.txt'

def check_requirements():
    """Gerekli kütüphaneleri kontrol et ve yükle"""
    logger.info("📦 Gerekli kütüphaneler kontrol ediliyor...")
    
    required_packages = [
        'python-binance',
        'python-telegram-bot',
        'pandas',
        'numpy'
    ]
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            logger.info(f"✅ {package} yüklü")
        except ImportError:
            logger.warning(f"⚠️  {package} yüklenmemiş. Yükleniyor...")
            subprocess.run([sys.executable, '-m', 'pip', 'install', package, '-q'], check=True)
            logger.info(f"✅ {package} yüklendi")

def check_env():
    """Konfigürasyon dosyasını kontrol et"""
    logger.info("🔍 Konfigürasyon dosyası kontrol ediliyor...")
    
    if not ENV_FILE.exists():
        logger.error("❌ .env dosyası bulunamadı!")
        sys.exit(1)
    
    # .env dosyasını oku
    with open(ENV_FILE, 'r') as f:
        env_content = f.read()
    
    # Gerekli değişkenleri kontrol et
    required_vars = [
        'TELEGRAM_TOKEN',
        'GROUP_CHAT_ID',
        'BINANCE_API_KEY',
        'BINANCE_API_SECRET'
    ]
    
    missing_vars = []
    for var in required_vars:
        if f'{var}=' not in env_content or env_content.split(f'{var}=')[1].split('\n')[0].strip() == '':
            missing_vars.append(var)
    
    if missing_vars:
        logger.error(f"❌ Eksik konfigürasyon: {', '.join(missing_vars)}")
        logger.error("📝 .env dosyasını düzenle ve tekrar dene")
        sys.exit(1)
    
    logger.info("✅ Konfigürasyon tamam")

def test_binance_connection():
    """Binance API bağlantısını test et"""
    logger.info("🔗 Binance API bağlantısı test ediliyor...")
    
    try:
        from binance_client import BinanceClient
        import os
        
        # .env yükle
        with open(ENV_FILE, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    key, value = line.split('=', 1)
                    os.environ[key.strip()] = value.strip()
        
        api_key = os.getenv('BINANCE_API_KEY')
        api_secret = os.getenv('BINANCE_API_SECRET')
        
        client = BinanceClient(api_key, api_secret)
        
        if client.test_connection():
            logger.info("✅ Binance API bağlantısı başarılı")
            return True
        else:
            logger.error("❌ Binance API bağlantı hatası")
            logger.error("⚠️  Binance'de Futures izni açtığını kontrol et")
            return False
    except Exception as e:
        logger.error(f"❌ Hata: {e}")
        return False

def start_bot():
    """Bot'u başlat"""
    logger.info("=" * 60)
    logger.info("🤖 ICT TRADING BOT BAŞLATILIYOR")
    logger.info("=" * 60)
    
    try:
        # Bot scriptini çalıştır
        logger.info(f"📍 Bot script: {BOT_SCRIPT}")
        logger.info("⏳ Bot başlıyor...")
        
        subprocess.run([sys.executable, str(BOT_SCRIPT)], check=False)
    
    except KeyboardInterrupt:
        logger.info("\n⚡ Bot durduruldu (Ctrl+C)")
    except Exception as e:
        logger.error(f"❌ Hata: {e}")
        sys.exit(1)

def main():
    """Ana fonksiyon"""
    logger.info("=" * 60)
    logger.info("🚀 ICT TRADING BOT — OTOMATIK BAŞLATICI")
    logger.info("=" * 60)
    
    # 1. Kütüphaneleri kontrol et
    check_requirements()
    
    # 2. Konfigürasyonu kontrol et
    check_env()
    
    # 3. Binance bağlantısını test et
    if not test_binance_connection():
        logger.error("❌ Binance API bağlantısı başarısız")
        logger.error("⚠️  API Key/Secret ve Futures izni kontrol et")
        sys.exit(1)
    
    # 4. Bot'u başlat
    logger.info("\n" + "=" * 60)
    logger.info("✅ TÜM KONTROLLER BAŞARILI")
    logger.info("=" * 60)
    logger.info("\n💡 Bot Komutları:")
    logger.info("   /start   → Bot tanıtımı")
    logger.info("   /status  → Mevcut durum")
    logger.info("   /report  → Günlük rapor")
    logger.info("   /stats   → İstatistikler")
    logger.info("\n🛑 Bot'u durdurmak için: Ctrl+C\n")
    
    start_bot()

if __name__ == '__main__':
    main()
