"""
Binance API Client — Canlı 15m BTCUSDT Verileri
"""

import os
import json
import logging
from datetime import datetime, timedelta
from typing import Optional, List, Dict
import pandas as pd
import numpy as np

logger = logging.getLogger(__name__)

try:
    from binance.client import Client
    from binance.exceptions import BinanceAPIException
except ImportError:
    logger.warning("⚠️ python-binance kütüphanesi yüklü değil.")
    logger.warning("Yüklemek için: pip install python-binance")


class BinanceClient:
    """Binance Perpetual API Client"""
    
    def __init__(self, api_key: str = None, api_secret: str = None):
        """
        Args:
            api_key: Binance API Key
            api_secret: Binance API Secret
        """
        self.api_key = api_key or os.getenv('BINANCE_API_KEY')
        self.api_secret = api_secret or os.getenv('BINANCE_API_SECRET')
        
        if self.api_key and self.api_secret:
            self.client = Client(self.api_key, self.api_secret)
        else:
            self.client = None
            logger.warning("⚠️ Binance API Key ve Secret bulunamadı. Demo modunda çalışıyor.")
    
    def get_klines(self, symbol: str = 'BTCUSDT', interval: str = '15m', 
                   limit: int = 100) -> Optional[pd.DataFrame]:
        """
        Kline (OHLCV) Verileri Al
        
        Args:
            symbol: Sembol (BTCUSDT, ETHUSDT, vb.)
            interval: Zaman dilimi (1m, 5m, 15m, 1h, 4h, 1d)
            limit: Kaç bar (max 1500)
            
        Returns:
            DataFrame (index=timestamp, columns=[open, high, low, close, volume])
        """
        if not self.client:
            logger.warning("❌ Binance API bağlantısı yok. Demo veri kullanılıyor.")
            return self._get_demo_klines(limit)
        
        # Futures API'den gerçek veri al
        return self._get_futures_klines(symbol, interval, limit)
    
    def _get_futures_klines(self, symbol: str, interval: str, limit: int) -> Optional[pd.DataFrame]:
        """Futures API'den Kline Verileri Al (Gerçek Veri)"""
        try:
            klines = self.client.futures_klines(
                symbol=symbol,
                interval=interval,
                limit=limit,
            )
            
            df = pd.DataFrame(klines, columns=[
                'timestamp', 'open', 'high', 'low', 'close', 'volume',
                'close_time', 'quote_asset_volume', 'number_of_trades',
                'taker_buy_base_asset_volume', 'taker_buy_quote_asset_volume', 'ignore'
            ])
            
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms', utc=True)
            df['open'] = df['open'].astype(float)
            df['high'] = df['high'].astype(float)
            df['low'] = df['low'].astype(float)
            df['close'] = df['close'].astype(float)
            df['volume'] = df['volume'].astype(float)
            
            df.set_index('timestamp', inplace=True)
            
            logger.info(f"✅ Gerçek veri alındı: {symbol} {interval} ({len(df)} bar)")
            return df[['open', 'high', 'low', 'close', 'volume']]
        
        except BinanceAPIException as e:
            logger.error(f"❌ Binance API Hatası: {e}")
            return self._get_demo_klines(limit)  # Fallback
        except Exception as e:
            logger.error(f"❌ Futures Kline Hatası: {e}")
            return self._get_demo_klines(limit)  # Fallback
    
    def get_funding_rate(self, symbol: str = 'BTCUSDT') -> Optional[float]:
        """
        Mevcut Funding Rate Al
        
        Args:
            symbol: Sembol
            
        Returns:
            Funding rate (örn. 0.0001 = 0.01%)
        """
        if not self.client:
            return 0.0001  # Demo
        
        try:
            funding = self.client.futures_funding_rate(symbol=symbol, limit=1)
            if funding:
                return float(funding[0]['fundingRate'])
        except Exception as e:
            logger.error(f"❌ Funding Rate Hatası: {e}")
        
        return None
    
    def get_mark_price(self, symbol: str = 'BTCUSDT') -> Optional[float]:
        """
        Mark Fiyatı Al
        
        Args:
            symbol: Sembol
            
        Returns:
            Mark fiyatı
        """
        if not self.client:
            return None
        
        try:
            mark = self.client.futures_mark_price(symbol=symbol)
            return float(mark['markPrice'])
        except Exception as e:
            logger.error(f"❌ Mark Price Hatası: {e}")
        
        return None
    
    def test_connection(self) -> bool:
        """Binance API Bağlantısını Test Et"""
        if not self.client:
            logger.error("❌ Binance API bağlantısı yok")
            return False
        
        try:
            # Basit bir istek yap
            status = self.client.futures_ping()
            logger.info("✅ Binance API bağlantısı başarılı")
            return True
        except Exception as e:
            logger.error(f"❌ Binance API bağlantı hatası: {e}")
            return False
    
    def get_liquidation_price(self, entry_price: float, symbol: str = 'BTCUSDT', 
                             leverage: int = 5, direction: str = 'long') -> float:
        """
        Likidite Fiyatı Hesapla
        
        Args:
            symbol: Sembol
            entry_price: Giriş fiyatı
            leverage: Kaldıraç
            direction: 'long' veya 'short'
            
        Returns:
            Likidite fiyatı
        """
        maintenance_margin = 0.05  # Binance standart
        
        if direction == 'long':
            liq_price = entry_price * (1 - 1/leverage) * (1 - maintenance_margin)
        else:  # short
            liq_price = entry_price * (1 + 1/leverage) * (1 + maintenance_margin)
        
        return liq_price
    
    def _get_demo_klines(self, limit: int = 100) -> pd.DataFrame:
        """Demo Kline Verileri (Fallback için)"""
        dates = pd.date_range(
            end=datetime.now(tz=pd.Timestamp.now(tz='UTC').tz),
            periods=limit,
            freq='15min'
        )
        
        np.random.seed(42)
        close = 65000 + np.cumsum(np.random.randn(limit) * 50)
        high = close + np.abs(np.random.randn(limit) * 30)
        low = close - np.abs(np.random.randn(limit) * 30)
        open_ = close + np.random.randn(limit) * 20
        volume = np.random.randint(1000, 5000, limit)
        
        df = pd.DataFrame({
            'open': open_,
            'high': high,
            'low': low,
            'close': close,
            'volume': volume,
        }, index=dates)
        
        logger.info(f"⚠️  Demo veri kullanılıyor ({limit} bar)")
        return df


class BinanceSignalMonitor:
    """Binance Perpetual Sinyal Monitörü"""
    
    def __init__(self, api_key: str = None, api_secret: str = None):
        self.client = BinanceClient(api_key, api_secret)
        self.last_signal_time = None
        self.signal_history = []
    
    def check_new_signal(self, symbol: str = 'BTCUSDT', 
                        interval: str = '15m') -> Optional[Dict]:
        """
        Yeni Sinyal Kontrol Et
        
        Returns:
            {
                'timestamp': datetime,
                'symbol': 'BTCUSDT',
                'signal': ICTSignal veya None,
                'funding_rate': float,
                'mark_price': float,
            }
        """
        # Kline verileri al
        df = self.client.get_klines(symbol, interval, limit=100)
        if df is None or len(df) < 50:
            return None
        
        # Funding rate ve mark price
        funding_rate = self.client.get_funding_rate(symbol)
        mark_price = self.client.get_mark_price(symbol)
        
        return {
            'timestamp': datetime.now(tz=pd.Timestamp.now(tz='UTC').tz),
            'symbol': symbol,
            'df': df,
            'funding_rate': funding_rate,
            'mark_price': mark_price,
        }


# Test
if __name__ == '__main__':
    client = BinanceClient()
    
    logger.info("✅ Binance Client Test Başlıyor...")
    
    # Demo kline verileri
    df = client.get_klines(limit=50)
    if df is not None:
        logger.info("✅ Kline Verileri Alındı")
        logger.info(df.tail())
    
    # Likidite fiyatı hesapla
    liq = client.get_liquidation_price(
        entry_price=65000,
        leverage=5,
        direction='long'
    )
    logger.info(f"✅ Likidite Fiyatı (5x Long): {liq:.2f}")
