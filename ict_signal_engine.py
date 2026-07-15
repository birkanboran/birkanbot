"""
ICT Signal Engine — Likidite Sweep, Displacement, MSS, FVG, Order Block Tespit
"""

import numpy as np
import pandas as pd
from dataclasses import dataclass
from typing import Optional, Tuple, List


@dataclass
class ICTSignal:
    """ICT Sinyal Veri Sınıfı"""
    timestamp: pd.Timestamp
    direction: str  # 'bullish' or 'bearish'
    entry_price: float
    stop_price: float
    tp1_price: float  # 1R
    tp2_price: float  # 2R
    liquidity_distance_pct: float
    confidence: float  # 0-1 (backtest WR)
    parameters: dict  # Sinyal parametreleri


class ICTSignalEngine:
    """ICT Trading Signal Engine"""
    
    def __init__(self, lookback_liquidity=30, displacement_atr_mult=0.8, 
                 target_r=2.0, cost_r_threshold=0.25):
        """
        Args:
            lookback_liquidity: Likidite sweep için bar sayısı
            displacement_atr_mult: Displacement için ATR çarpanı
            target_r: Hedef (2R)
            cost_r_threshold: Maliyet/R filtresi
        """
        self.lookback_liquidity = lookback_liquidity
        self.displacement_atr_mult = displacement_atr_mult
        self.target_r = target_r
        self.cost_r_threshold = cost_r_threshold
        
    def analyze(self, df: pd.DataFrame, session_filter: str = 'new_york') -> Optional[ICTSignal]:
        """
        Analiz et ve sinyal üret
        
        Args:
            df: OHLCV DataFrame (close, high, low, open, volume)
            session_filter: 'new_york' (13:00-21:00 UTC), 'london', 'all'
            
        Returns:
            ICTSignal veya None
        """
        if len(df) < self.lookback_liquidity + 10:
            return None
        
        # Seans filtresi
        if session_filter == 'new_york':
            current_hour = df.index[-1].hour
            if not (13 <= current_hour < 21):
                return None
        
        # 1. Likidite Sweep Tespit
        liquidity_bar = self._detect_liquidity_sweep(df)
        if liquidity_bar is None:
            return None
        
        direction = liquidity_bar['direction']  # 'bullish' or 'bearish'
        
        # 2. Displacement Ölçüm
        displacement_info = self._measure_displacement(df, liquidity_bar, direction)
        if displacement_info is None:
            return None
        
        # 3. Market Structure Shift Kontrol
        if not self._check_market_structure_shift(df, direction):
            return None
        
        # 4. Fair Value Gap Tespit
        fvg_info = self._detect_fvg(df, direction)
        if fvg_info is None:
            return None
        
        entry_price = fvg_info['entry_price']
        
        # 5. Order Block Tanıma
        order_block_info = self._identify_order_block(df, direction)
        if order_block_info is None:
            return None
        
        stop_price = order_block_info['stop_price']
        
        # 6. Maliyet/R Filtresi
        stop_distance = abs(entry_price - stop_price) / entry_price
        if stop_distance == 0:
            return None
        
        # Komisyon tahmini (Binance: 0.04% taker)
        commission = 0.0004 * 2  # Entry + Exit
        cost_r_ratio = commission / stop_distance
        
        if cost_r_ratio > self.cost_r_threshold:
            return None
        
        # 7. Likidite Mesafesi Hesapla (5x kaldıraç)
        liquidity_distance_pct = self._calculate_liquidity_distance(
            entry_price, stop_price, leverage=5
        )
        
        # 8. TP Fiyatları Hesapla
        tp1_price = entry_price + (entry_price - stop_price) * 1
        tp2_price = entry_price + (entry_price - stop_price) * self.target_r
        
        if direction == 'bearish':
            tp1_price = entry_price - (stop_price - entry_price) * 1
            tp2_price = entry_price - (stop_price - entry_price) * self.target_r
        
        # Sinyal oluştur
        signal = ICTSignal(
            timestamp=df.index[-1],
            direction=direction,
            entry_price=entry_price,
            stop_price=stop_price,
            tp1_price=tp1_price,
            tp2_price=tp2_price,
            liquidity_distance_pct=liquidity_distance_pct,
            confidence=0.708,  # Backtest WR
            parameters={
                'liquidity_bar': liquidity_bar['bar_index'],
                'displacement': displacement_info['displacement'],
                'fvg_size': fvg_info['fvg_size'],
                'order_block_strength': order_block_info['strength'],
                'cost_r_ratio': cost_r_ratio,
            }
        )
        
        return signal
    
    def _detect_liquidity_sweep(self, df: pd.DataFrame) -> Optional[dict]:
        """Likidite Sweep Tespit"""
        if len(df) < self.lookback_liquidity + 5:
            return None
        
        recent = df.iloc[-self.lookback_liquidity:]
        
        # Swing low/high tespit
        swing_low = recent['low'].min()
        swing_high = recent['high'].max()
        
        swing_low_idx = recent['low'].idxmin()
        swing_high_idx = recent['high'].idxmax()
        
        current_low = df.iloc[-1]['low']
        current_high = df.iloc[-1]['high']
        
        # Bullish: Swing low kırılması
        if current_low < swing_low and swing_low_idx != df.index[-1]:
            return {
                'direction': 'bullish',
                'bar_index': len(df) - 1,
                'liquidity_level': swing_low,
            }
        
        # Bearish: Swing high kırılması
        if current_high > swing_high and swing_high_idx != df.index[-1]:
            return {
                'direction': 'bearish',
                'bar_index': len(df) - 1,
                'liquidity_level': swing_high,
            }
        
        return None
    
    def _measure_displacement(self, df: pd.DataFrame, liquidity_bar: dict, 
                             direction: str) -> Optional[dict]:
        """Displacement Ölçüm (0.8 × ATR)"""
        atr = self._calculate_atr(df, period=14)
        threshold = atr * self.displacement_atr_mult
        
        liquidity_price = liquidity_bar['liquidity_level']
        current_price = df.iloc[-1]['close']
        
        if direction == 'bullish':
            displacement = current_price - liquidity_price
            if displacement >= threshold:
                return {'displacement': displacement, 'threshold': threshold}
        else:  # bearish
            displacement = liquidity_price - current_price
            if displacement >= threshold:
                return {'displacement': displacement, 'threshold': threshold}
        
        return None
    
    def _check_market_structure_shift(self, df: pd.DataFrame, direction: str) -> bool:
        """Market Structure Shift Kontrol"""
        if len(df) < 20:
            return False
        
        recent = df.iloc[-20:]
        
        if direction == 'bullish':
            # Bullish: Önceki trend bearish olmalı
            return recent.iloc[:-5]['low'].min() < recent.iloc[-5:]['low'].min()
        else:  # bearish
            # Bearish: Önceki trend bullish olmalı
            return recent.iloc[:-5]['high'].max() > recent.iloc[-5:]['high'].max()
    
    def _detect_fvg(self, df: pd.DataFrame, direction: str) -> Optional[dict]:
        """Fair Value Gap Tespit"""
        if len(df) < 3:
            return None
        
        # Son 3 bar
        bar1 = df.iloc[-3]
        bar2 = df.iloc[-2]
        bar3 = df.iloc[-1]
        
        if direction == 'bullish':
            # Bullish FVG: bar1.high < bar3.low
            if bar1['high'] < bar3['low']:
                fvg_size = bar3['low'] - bar1['high']
                entry_price = bar3['low'] + fvg_size * 0.5  # FVG ortası
                return {
                    'entry_price': entry_price,
                    'fvg_size': fvg_size,
                }
        else:  # bearish
            # Bearish FVG: bar1.low > bar3.high
            if bar1['low'] > bar3['high']:
                fvg_size = bar1['low'] - bar3['high']
                entry_price = bar3['high'] - fvg_size * 0.5  # FVG ortası
                return {
                    'entry_price': entry_price,
                    'fvg_size': fvg_size,
                }
        
        return None
    
    def _identify_order_block(self, df: pd.DataFrame, direction: str) -> Optional[dict]:
        """Order Block Tanıma"""
        if len(df) < 10:
            return None
        
        recent = df.iloc[-10:]
        
        if direction == 'bullish':
            # Order block: Bullish bar'dan önceki bearish bar
            bearish_bars = recent[recent['close'] < recent['open']]
            if len(bearish_bars) > 0:
                ob_low = bearish_bars.iloc[-1]['low']
                return {
                    'stop_price': ob_low,
                    'strength': len(bearish_bars),
                }
        else:  # bearish
            # Order block: Bearish bar'dan önceki bullish bar
            bullish_bars = recent[recent['close'] > recent['open']]
            if len(bullish_bars) > 0:
                ob_high = bullish_bars.iloc[-1]['high']
                return {
                    'stop_price': ob_high,
                    'strength': len(bullish_bars),
                }
        
        return None
    
    def _calculate_liquidity_distance(self, entry: float, stop: float, 
                                     leverage: int = 5) -> float:
        """Likidite Mesafesi Hesapla (5x kaldıraç)"""
        maintenance_margin = 0.05
        
        if entry > stop:  # Bullish
            liq_price = entry * (1 - 1/leverage) * (1 - maintenance_margin)
            distance = (entry - liq_price) / entry * 100
        else:  # Bearish
            liq_price = entry * (1 + 1/leverage) * (1 + maintenance_margin)
            distance = (liq_price - entry) / entry * 100
        
        return distance
    
    def _calculate_atr(self, df: pd.DataFrame, period: int = 14) -> float:
        """ATR Hesapla"""
        high_low = df['high'] - df['low']
        high_close = abs(df['high'] - df['close'].shift())
        low_close = abs(df['low'] - df['close'].shift())
        
        tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
        atr = tr.rolling(period).mean().iloc[-1]
        
        return atr if atr > 0 else 0.001


# Test
if __name__ == '__main__':
    # Dummy veri
    dates = pd.date_range('2026-07-01', periods=100, freq='15min')
    np.random.seed(42)
    
    close = 65000 + np.cumsum(np.random.randn(100) * 50)
    high = close + np.abs(np.random.randn(100) * 30)
    low = close - np.abs(np.random.randn(100) * 30)
    open_ = close + np.random.randn(100) * 20
    volume = np.random.randint(1000, 5000, 100)
    
    df = pd.DataFrame({
        'open': open_,
        'high': high,
        'low': low,
        'close': close,
        'volume': volume,
    }, index=dates)
    
    engine = ICTSignalEngine()
    signal = engine.analyze(df)
    
    if signal:
        print(f"✅ Sinyal: {signal.direction.upper()}")
        print(f"Entry: {signal.entry_price:.2f}")
        print(f"Stop: {signal.stop_price:.2f}")
        print(f"TP1: {signal.tp1_price:.2f}")
        print(f"TP2: {signal.tp2_price:.2f}")
        print(f"Likidite Mesafesi: {signal.liquidity_distance_pct:.2f}%")
    else:
        print("❌ Sinyal tespit edilemedi")
