"""
Telegram Bot Handler — Sinyal Gönderimi ve Yönetim Komutları
"""

import os
import json
from datetime import datetime
from typing import Optional, Dict, List
import logging

try:
    from telegram import Update, Bot, ChatAction
    from telegram.ext import Application, CommandHandler, ContextTypes
    from telegram.error import TelegramError
except ImportError:
    print("⚠️ python-telegram-bot kütüphanesi yüklü değil. Yüklemek için:")
    print("pip install python-telegram-bot")

# Logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


class TelegramSignalBot:
    """Telegram ICT Sinyal Botu"""
    
    def __init__(self, token: str, chat_id: int):
        """
        Args:
            token: Telegram Bot Token
            chat_id: Grup Chat ID
        """
        self.token = token
        self.chat_id = chat_id
        self.bot = Bot(token=token)
        self.app = None
        self.signal_count = 0
        self.win_count = 0
        self.loss_count = 0
    
    async def send_signal(self, signal_data: Dict) -> bool:
        """
        Sinyal Gönder
        
        Args:
            signal_data: {
                'direction': 'bullish'/'bearish',
                'entry_price': float,
                'stop_price': float,
                'tp1_price': float,
                'tp2_price': float,
                'leverage': int,
                'liquidity_distance': float,
                'confidence': float,
                'funding_rate': float,
                'timestamp': datetime,
            }
            
        Returns:
            Başarılı mı
        """
        try:
            direction = signal_data['direction'].upper()
            emoji = "🟢" if direction == "BULLISH" else "🔴"
            
            message = f"""
{emoji} {direction} SIGNAL
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 Entry: ${signal_data['entry_price']:.2f}
🛑 Stop-Loss: ${signal_data['stop_price']:.2f}
🎯 TP1 (1R): ${signal_data['tp1_price']:.2f}
🎯 TP2 (2R): ${signal_data['tp2_price']:.2f}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚙️ Leverage: {signal_data['leverage']}x (Recommended)
📊 Risk/Reward: 1:2
📏 Liquidity Distance: {signal_data['liquidity_distance']:.1f}%
💪 Confidence: {signal_data['confidence']*100:.0f}% (Historical WR)
💰 Funding Rate: {signal_data['funding_rate']*100:.3f}%
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⏰ Time: {signal_data['timestamp'].strftime('%Y-%m-%d %H:%M UTC')}
"""
            
            await self.bot.send_message(
                chat_id=self.chat_id,
                text=message,
                parse_mode='HTML'
            )
            
            self.signal_count += 1
            logger.info(f"✅ Sinyal gönderildi: {direction}")
            return True
        
        except TelegramError as e:
            logger.error(f"❌ Telegram Hatası: {e}")
            return False
        except Exception as e:
            logger.error(f"❌ Hata: {e}")
            return False
    
    async def send_trade_result(self, trade_data: Dict) -> bool:
        """
        İşlem Sonucu Gönder
        
        Args:
            trade_data: {
                'signal_id': str,
                'entry_price': float,
                'exit_price': float,
                'pnl_r': float,
                'pnl_pct': float,
                'result': 'win'/'loss',
                'timestamp': datetime,
            }
        """
        try:
            result = trade_data['result'].upper()
            emoji = "✅" if result == "WIN" else "❌"
            color = "green" if result == "WIN" else "red"
            
            if result == "WIN":
                self.win_count += 1
            else:
                self.loss_count += 1
            
            wr = self.win_count / (self.win_count + self.loss_count) * 100 if (self.win_count + self.loss_count) > 0 else 0
            
            message = f"""
{emoji} TRADE CLOSED - {result}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 Entry: ${trade_data['entry_price']:.2f}
🚪 Exit: ${trade_data['exit_price']:.2f}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
💰 P&L: {trade_data['pnl_r']:.2f}R ({trade_data['pnl_pct']:+.2f}%)
📊 Win Rate: {wr:.1f}% ({self.win_count}W/{self.loss_count}L)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⏰ Time: {trade_data['timestamp'].strftime('%Y-%m-%d %H:%M UTC')}
"""
            
            await self.bot.send_message(
                chat_id=self.chat_id,
                text=message,
                parse_mode='HTML'
            )
            
            logger.info(f"✅ İşlem sonucu gönderildi: {result}")
            return True
        
        except Exception as e:
            logger.error(f"❌ Hata: {e}")
            return False
    
    async def send_daily_report(self, stats: Dict) -> bool:
        """
        Günlük Rapor Gönder
        
        Args:
            stats: {
                'date': str,
                'signals': int,
                'wins': int,
                'losses': int,
                'win_rate': float,
                'profit_factor': float,
                'net_r': float,
                'max_dd': float,
            }
        """
        try:
            message = f"""
📊 DAILY REPORT - {stats['date']}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📈 Signals: {stats['signals']}
✅ Wins: {stats['wins']}
❌ Losses: {stats['losses']}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📊 Win Rate: {stats['win_rate']*100:.1f}%
💹 Profit Factor: {stats['profit_factor']:.2f}
💰 Net P&L: {stats['net_r']:.2f}R
📉 Max Drawdown: {stats['max_dd']:.3f}R
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
            
            await self.bot.send_message(
                chat_id=self.chat_id,
                text=message,
                parse_mode='HTML'
            )
            
            logger.info("✅ Günlük rapor gönderildi")
            return True
        
        except Exception as e:
            logger.error(f"❌ Hata: {e}")
            return False
    
    async def send_status(self) -> bool:
        """Bot Durumu Gönder"""
        try:
            message = f"""
🤖 BOT STATUS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ Bot Aktif
📊 Toplam Sinyal: {self.signal_count}
✅ Kazanma: {self.win_count}
❌ Kaybetme: {self.loss_count}
📊 Win Rate: {self.win_count/(self.win_count+self.loss_count)*100 if (self.win_count+self.loss_count)>0 else 0:.1f}%
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⏰ Time: {datetime.now().strftime('%Y-%m-%d %H:%M UTC')}
"""
            
            await self.bot.send_message(
                chat_id=self.chat_id,
                text=message,
                parse_mode='HTML'
            )
            
            return True
        
        except Exception as e:
            logger.error(f"❌ Hata: {e}")
            return False
    
    async def send_alert(self, alert_type: str, message: str) -> bool:
        """
        Uyarı Gönder
        
        Args:
            alert_type: 'warning', 'error', 'info'
            message: Uyarı mesajı
        """
        try:
            emoji_map = {
                'warning': '⚠️',
                'error': '❌',
                'info': 'ℹ️',
            }
            
            emoji = emoji_map.get(alert_type, 'ℹ️')
            full_message = f"{emoji} {alert_type.upper()}\n{message}"
            
            await self.bot.send_message(
                chat_id=self.chat_id,
                text=full_message,
                parse_mode='HTML'
            )
            
            return True
        
        except Exception as e:
            logger.error(f"❌ Hata: {e}")
            return False


# Telegram Bot Komutları
class TelegramCommands:
    """Telegram Bot Komutları"""
    
    def __init__(self, bot_handler: TelegramSignalBot):
        self.bot_handler = bot_handler
    
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Start Komutu"""
        message = """
🤖 ICT Trading Signal Bot
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Merhaba! Ben ICT Trading Sinyal Botuyum.

📊 Özellikleri:
• 15m BTC-USDT Perpetual sinyalleri
• 70% kazanma oranı (backtest)
• Otomatik entry, stop, TP gönderimi
• Günlük/haftalık raporlar

📋 Komutlar:
/status - Bot durumu
/report - Günlük rapor
/settings - Ayarlar
/help - Yardım

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚠️ DİSKLEYMER:
Geçmiş performans, gelecekteki sonuçları garanti etmez.
Kendi risk yönetiminizi yapın.
"""
        await update.message.reply_text(message)
    
    async def status(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Status Komutu"""
        await self.bot_handler.send_status()
    
    async def help(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Help Komutu"""
        message = """
📖 YARDIM
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
/start - Bot tanıtımı
/status - Mevcut durum
/report - Günlük rapor
/settings - Ayarları değiştir
/history - Son sinyaller
/stats - İstatistikler
/pause - Bot'u duraklat
/resume - Bot'u devam ettir
/help - Bu yardım

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
        await update.message.reply_text(message)


# Test
if __name__ == '__main__':
    import asyncio
    
    token = os.getenv('TELEGRAM_TOKEN')
    chat_id = int(os.getenv('GROUP_CHAT_ID', '-1004321466501'))
    
    if token:
        bot = TelegramSignalBot(token, chat_id)
        
        # Test sinyal
        test_signal = {
            'direction': 'bullish',
            'entry_price': 65234.50,
            'stop_price': 64800.00,
            'tp1_price': 65668.50,
            'tp2_price': 66102.50,
            'leverage': 5,
            'liquidity_distance': 25.2,
            'confidence': 0.708,
            'funding_rate': 0.0001,
            'timestamp': datetime.now(tz=pd.Timestamp.now(tz='UTC').tz),
        }
        
        print("✅ Telegram Bot Hazır")
        print(f"Token: {token[:20]}...")
        print(f"Chat ID: {chat_id}")
    else:
        print("❌ TELEGRAM_TOKEN bulunamadı")
