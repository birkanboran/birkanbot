"""
ICT Trading Signal Bot — Ana Uygulama
24/7 BTC-USDT Perpetual Sinyal Gönderimi
"""

import os
import sys
import asyncio
import sqlite3
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, Dict, List
import logging

# Bağımlılıklar
import pandas as pd
import numpy as np

# Kendi modülleri
from ict_signal_engine import ICTSignalEngine, ICTSignal
from binance_client import BinanceClient, BinanceSignalMonitor
from telegram_handler import TelegramSignalBot

# Logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO,
    handlers=[
        logging.FileHandler('ict_bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class ICTTradingBot:
    """ICT Trading Signal Bot — Ana Sınıf"""
    
    def __init__(self, telegram_token: str, chat_id: int, 
                 binance_api_key: str = None, binance_api_secret: str = None):
        """
        Args:
            telegram_token: Telegram Bot Token
            chat_id: Telegram Grup Chat ID
            binance_api_key: Binance API Key (opsiyonel)
            binance_api_secret: Binance API Secret (opsiyonel)
        """
        self.telegram_token = telegram_token
        self.chat_id = chat_id
        
        # Bileşenleri başlat
        self.telegram_bot = TelegramSignalBot(telegram_token, chat_id)
        self.binance_monitor = BinanceSignalMonitor(binance_api_key, binance_api_secret)
        self.ict_engine = ICTSignalEngine(
            lookback_liquidity=30,
            displacement_atr_mult=0.8,
            target_r=2.0,
            cost_r_threshold=0.25
        )
        
        # Veritabanı
        self.db_path = Path(__file__).parent / 'ict_bot.db'
        self._init_database()
        
        # Durum
        self.is_running = False
        self.consecutive_losses = 0
        self.open_signals = []
        self.last_signal_time = None
    
    def _init_database(self):
        """Veritabanını Başlat"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Sinyaller Tablosu
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS signals (
                id TEXT PRIMARY KEY,
                timestamp DATETIME,
                direction TEXT,
                entry_price REAL,
                stop_price REAL,
                tp1_price REAL,
                tp2_price REAL,
                leverage INTEGER,
                liquidity_distance REAL,
                confidence REAL,
                funding_rate REAL,
                status TEXT,
                created_at DATETIME
            )
        ''')
        
        # İşlemler Tablosu
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS trades (
                id TEXT PRIMARY KEY,
                signal_id TEXT,
                entry_time DATETIME,
                exit_time DATETIME,
                entry_price REAL,
                exit_price REAL,
                pnl_r REAL,
                pnl_pct REAL,
                result TEXT,
                FOREIGN KEY (signal_id) REFERENCES signals(id)
            )
        ''')
        
        # Günlük İstatistikler Tablosu
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS daily_stats (
                date DATE PRIMARY KEY,
                signals_count INTEGER,
                wins INTEGER,
                losses INTEGER,
                win_rate REAL,
                profit_factor REAL,
                net_r REAL,
                max_dd REAL
            )
        ''')
        
        conn.commit()
        conn.close()
        logger.info("✅ Veritabanı başlatıldı")
    
    async def start(self):
        """Bot'u Başlat"""
        self.is_running = True
        logger.info("🤖 ICT Trading Bot başlatıldı")
        
        # Binance bağlantısını test et
        logger.info("🔍 Binance API bağlantısı test ediliyor...")
        if self.binance_monitor.client.client:
            if self.binance_monitor.client.test_connection():
                await self.telegram_bot.send_alert('info', '🔍 Binance API bağlantısı başarılı. Bot başlatıldı.')
            else:
                await self.telegram_bot.send_alert('error', '🔍 Binance API bağlantı hatası. Demo modunda çalışılıyor.')
        else:
            await self.telegram_bot.send_alert('warning', '🔍 Binance API Key/Secret bulunamadı. Demo modunda çalışılıyor.')
        
        # Ana loop
        logger.info("✅ Bot sinyal kontrolüne başlıyor. Her 1 dakika kontrol edilecek.")
        while self.is_running:
            try:
                await self._check_signals()
                await asyncio.sleep(60)  # Her 1 dakika kontrol et
            except KeyboardInterrupt:
                logger.info("⚡ Bot durduruldu (Ctrl+C)")
                break
            except Exception as e:
                logger.error(f"❌ Hata: {e}")
                await self.telegram_bot.send_alert('error', f'Bot Hatası: {str(e)}')
                await asyncio.sleep(60)
    
    async def _check_signals(self):
        """Sinyalleri Kontrol Et"""
        try:
            # Binance'den veri al
            monitor_data = self.binance_monitor.check_new_signal(
                symbol='BTCUSDT',
                interval='15m'
            )
            
            if monitor_data is None:
                return
            
            df = monitor_data['df']
            funding_rate = monitor_data['funding_rate'] or 0.0001
            mark_price = monitor_data['mark_price']
            
            # ICT Sinyal Motoru
            signal = self.ict_engine.analyze(df, session_filter='new_york')
            
            if signal is None:
                return
            
            # Ardışık Kayıp Kontrolü
            if self.consecutive_losses >= 2:
                logger.warning("⚠️ 2 ardışık kayıp. Sinyal gönderilmiyor.")
                return
            
            # Açık Sinyal Sayısı Kontrolü
            if len(self.open_signals) >= 3:
                logger.warning("⚠️ Maksimum 3 açık sinyal. Yeni sinyal gönderilmiyor.")
                return
            
            # Likidite Mesafesi Kontrolü
            if signal.liquidity_distance_pct < 15:
                logger.warning(f"⚠️ Likidite mesafesi çok dar ({signal.liquidity_distance_pct:.1f}%). Sinyal reddedildi.")
                return
            
            # Sinyal Verisini Hazırla
            signal_data = {
                'direction': signal.direction,
                'entry_price': signal.entry_price,
                'stop_price': signal.stop_price,
                'tp1_price': signal.tp1_price,
                'tp2_price': signal.tp2_price,
                'leverage': 5,
                'liquidity_distance': signal.liquidity_distance_pct,
                'confidence': signal.confidence,
                'funding_rate': funding_rate,
                'timestamp': signal.timestamp,
            }
            
            # Telegram'a Gönder
            sent = await self.telegram_bot.send_signal(signal_data)
            
            if sent:
                # Veritabanına Kaydet
                self._save_signal(signal, signal_data)
                self.open_signals.append(signal.timestamp)
                self.last_signal_time = datetime.now()
                logger.info(f"✅ Sinyal gönderildi: {signal.direction.upper()}")
            
        except Exception as e:
            logger.error(f"❌ Sinyal Kontrol Hatası: {e}")
    
    def _save_signal(self, signal: ICTSignal, signal_data: Dict):
        """Sinyali Veritabanına Kaydet"""
        try:
            signal_id = f"{signal.timestamp.strftime('%Y%m%d%H%M')}"
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO signals 
                (id, timestamp, direction, entry_price, stop_price, tp1_price, tp2_price,
                 leverage, liquidity_distance, confidence, funding_rate, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                signal_id,
                signal.timestamp,
                signal.direction,
                signal.entry_price,
                signal.stop_price,
                signal.tp1_price,
                signal.tp2_price,
                5,
                signal.liquidity_distance_pct,
                signal.confidence,
                signal_data['funding_rate'],
                'active',
                datetime.now()
            ))
            
            conn.commit()
            conn.close()
        except Exception as e:
            logger.error(f"❌ Veritabanı Kayıt Hatası: {e}")
    
    async def record_trade_result(self, signal_id: str, exit_price: float, 
                                  entry_price: float, result: str):
        """İşlem Sonucunu Kaydet"""
        try:
            pnl_r = (exit_price - entry_price) / (entry_price * 0.02)  # Stop = 2% olarak varsay
            pnl_pct = (exit_price - entry_price) / entry_price * 100
            
            trade_data = {
                'signal_id': signal_id,
                'entry_price': entry_price,
                'exit_price': exit_price,
                'pnl_r': pnl_r,
                'pnl_pct': pnl_pct,
                'result': result,
                'timestamp': datetime.now(),
            }
            
            # Telegram'a Gönder
            await self.telegram_bot.send_trade_result(trade_data)
            
            # Veritabanına Kaydet
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            trade_id = f"{signal_id}_trade"
            cursor.execute('''
                INSERT INTO trades 
                (id, signal_id, entry_time, exit_time, entry_price, exit_price, pnl_r, pnl_pct, result)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                trade_id,
                signal_id,
                datetime.now(),
                datetime.now(),
                entry_price,
                exit_price,
                pnl_r,
                pnl_pct,
                result
            ))
            
            conn.commit()
            conn.close()
            
            # Ardışık Kayıp Sayacı
            if result == 'loss':
                self.consecutive_losses += 1
            else:
                self.consecutive_losses = 0
            
            logger.info(f"✅ İşlem Sonucu Kaydedildi: {result.upper()}")
        
        except Exception as e:
            logger.error(f"❌ İşlem Kayıt Hatası: {e}")
    
    async def send_daily_report(self):
        """Günlük Rapor Gönder"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            today = datetime.now().date()
            
            # Bugünün sinyalleri
            cursor.execute('''
                SELECT COUNT(*), 
                       SUM(CASE WHEN result='win' THEN 1 ELSE 0 END),
                       SUM(CASE WHEN result='loss' THEN 1 ELSE 0 END)
                FROM trades
                WHERE DATE(exit_time) = ?
            ''', (today,))
            
            result = cursor.fetchone()
            total, wins, losses = result if result[0] else (0, 0, 0)
            
            conn.close()
            
            if total == 0:
                return
            
            win_rate = wins / total if total > 0 else 0
            profit_factor = 1.5  # Örnek
            net_r = wins - losses
            max_dd = -0.05
            
            stats = {
                'date': today.strftime('%Y-%m-%d'),
                'signals': total,
                'wins': wins,
                'losses': losses,
                'win_rate': win_rate,
                'profit_factor': profit_factor,
                'net_r': net_r,
                'max_dd': max_dd,
            }
            
            await self.telegram_bot.send_daily_report(stats)
            logger.info("✅ Günlük Rapor Gönderildi")
        
        except Exception as e:
            logger.error(f"❌ Rapor Hatası: {e}")
    
    async def stop(self):
        """Bot'u Durdur"""
        self.is_running = False
        logger.info("🛑 Bot durduruldu")
        await self.telegram_bot.send_alert('info', 'Bot durduruldu.')


async def main():
    """Ana Fonksiyon"""
    
    # Konfigürasyon
    telegram_token = os.getenv('TELEGRAM_TOKEN')
    chat_id = int(os.getenv('GROUP_CHAT_ID', '-1004321466501'))
    binance_api_key = os.getenv('BINANCE_API_KEY')
    binance_api_secret = os.getenv('BINANCE_API_SECRET')
    
    if not telegram_token:
        print("❌ TELEGRAM_TOKEN bulunamadı. .env dosyasını kontrol et.")
        sys.exit(1)
    
    # Bot'u Başlat
    bot = ICTTradingBot(
        telegram_token=telegram_token,
        chat_id=chat_id,
        binance_api_key=binance_api_key,
        binance_api_secret=binance_api_secret
    )
    
    try:
        await bot.start()
    except KeyboardInterrupt:
        logger.info("⏸️ Bot durduruldu (Ctrl+C)")
        await bot.stop()


if __name__ == '__main__':
    print("""
    ╔════════════════════════════════════════════════════════╗
    ║     ICT TRADING SIGNAL BOT — 24/7 PERPETUAL SIGNALS    ║
    ║                                                        ║
    ║  🤖 Bot başlatılıyor...                               ║
    ║  📊 15m BTC-USDT Perpetual                            ║
    ║  🟢 Bullish/Bearish Sinyalleri                        ║
    ║  💬 Telegram Grup: {chat_id}                         ║
    ╚════════════════════════════════════════════════════════╝
    """)
    
    # Async loop başlat
    asyncio.run(main())
