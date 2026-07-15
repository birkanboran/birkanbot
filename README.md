# ICT Trading Signal Bot — Kullanıcı Rehberi

## 📋 İçindekiler

1. [Kurulum](#kurulum)
2. [Konfigürasyon](#konfigürasyon)
3. [Çalıştırma](#çalıştırma)
4. [Telegram Komutları](#telegram-komutları)
5. [Performans Takibi](#performans-takibi)
6. [Sorun Giderme](#sorun-giderme)

---

## 🚀 Kurulum

### Gereksinimler
- Python 3.8+
- pip (Python paket yöneticisi)
- Telegram Bot Token
- Telegram Grup Chat ID

### Adım 1: Bağımlılıkları Kur

```bash
cd /home/ubuntu/ict_trading_bot
pip install -r requirements.txt
```

### Adım 2: .env Dosyasını Oluştur

```bash
cp .env.example .env
```

---

## ⚙️ Konfigürasyon

### .env Dosyasını Düzenle

```bash
nano .env
```

**Gerekli Alanlar:**

```
# Telegram
TELEGRAM_TOKEN=8993995766:AAGxfrHRnL-9VxBUjOJXA__9BaAVMgD4ndU
GROUP_CHAT_ID=-1004321466501

# Binance API (Opsiyonel)
BINANCE_API_KEY=your_key
BINANCE_API_SECRET=your_secret

# Bot Ayarları
BOT_LEVERAGE=5
BOT_RISK_PER_TRADE=0.5
BOT_MAX_OPEN_SIGNALS=3
BOT_MAX_CONSECUTIVE_LOSSES=2
BOT_SESSION=new_york
```

### Telegram Bot Token Nasıl Alınır?

1. Telegram'da **@BotFather** ile sohbet aç
2. `/newbot` komutu gönder
3. Bot adı ve kullanıcı adı belirle
4. Token'ı kopyala ve .env dosyasına yapıştır

### Telegram Grup Chat ID Nasıl Alınır?

1. Telegram'da bir grup oluştur
2. Bot'u gruba ekle
3. Grupta bir mesaj gönder
4. Aşağıdaki komutu çalıştır:

```bash
curl "https://api.telegram.org/bot<TOKEN>/getUpdates" | grep -o '"chat":{"id":-[0-9]*'
```

---

## ▶️ Çalıştırma

### Yerel Bilgisayarda (Test)

```bash
python ict_trading_bot.py
```

**Beklenen Çıktı:**

```
╔════════════════════════════════════════════════════════╗
║     ICT TRADING SIGNAL BOT — 24/7 PERPETUAL SIGNALS    ║
║                                                        ║
║  🤖 Bot başlatıldı...                                 ║
║  📊 15m BTC-USDT Perpetual                            ║
║  🟢 Bullish/Bearish Sinyalleri                        ║
║  💬 Telegram Grup: -1004321466501                     ║
╚════════════════════════════════════════════════════════╝
```

### Manus Persistent Computing'de (24/7)

Bot'u 24/7 çalıştırmak için Manus Persistent Computing kullanmanız önerilir.

---

## 💬 Telegram Komutları

### Temel Komutlar

| Komut | Açıklama |
|-------|----------|
| `/start` | Bot tanıtımı ve rehber |
| `/status` | Mevcut bot durumu |
| `/help` | Yardım menüsü |

### Raporlama Komutları

| Komut | Açıklama |
|-------|----------|
| `/report` | Günlük rapor |
| `/stats` | İstatistikler (WR, PF, Net R) |
| `/history` | Son 10 sinyal geçmişi |

### Yönetim Komutları

| Komut | Açıklama |
|-------|----------|
| `/settings` | Bot ayarlarını değiştir |
| `/pause` | Bot'u duraklat |
| `/resume` | Bot'u devam ettir |

---

## 📊 Performans Takibi

### Sinyal Mesajı Örneği

```
🟢 BULLISH SIGNAL
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 Entry: $65,234 USDT
🛑 Stop-Loss: $64,800 USDT
🎯 TP1 (1R): $65,668 USDT
🎯 TP2 (2R): $66,102 USDT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚙️ Leverage: 5x (Recommended)
📊 Risk/Reward: 1:2
📏 Liquidity Distance: 25.2%
💪 Confidence: 70% (Historical WR)
💰 Funding Rate: 0.01%
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⏰ Time: 2026-07-15 15:30 UTC
```

### İşlem Sonucu Mesajı Örneği

```
✅ TRADE CLOSED - WIN
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 Entry: $65,234 USDT
🚪 Exit: $65,668 USDT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
💰 P&L: +1.00R (+0.67%)
📊 Win Rate: 72.0% (18W/7L)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⏰ Time: 2026-07-15 16:45 UTC
```

### Günlük Rapor Örneği

```
📊 DAILY REPORT - 2026-07-15
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📈 Signals: 5
✅ Wins: 4
❌ Losses: 1
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📊 Win Rate: 80.0%
💹 Profit Factor: 2.50
💰 Net P&L: +3.50R
📉 Max Drawdown: -0.50R
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

## 🔍 Veritabanı

Bot, tüm sinyalleri ve işlem sonuçlarını SQLite veritabanında saklar.

### Veritabanı Dosyası

```
/home/ubuntu/ict_trading_bot/ict_bot.db
```

### Tablolar

#### signals
- Signal ID, timestamp, direction, entry/stop/TP fiyatları
- Likidite mesafesi, confidence, funding rate
- Status (active/closed/cancelled)

#### trades
- Trade ID, signal ID, entry/exit zamanları
- Entry/exit fiyatları, P&L (R ve %)
- Result (win/loss)

#### daily_stats
- Tarih, sinyal sayısı, kazanma/kaybetme
- Win rate, profit factor, net R, max DD

---

## 🛠️ Sorun Giderme

### Problem: "TELEGRAM_TOKEN bulunamadı"

**Çözüm:**
```bash
# .env dosyasını kontrol et
cat .env

# Token'ı doğru şekilde ayarla
export TELEGRAM_TOKEN="your_token_here"
```

### Problem: "Sinyal Telegram'a gönderilmiyor"

**Çözüm:**
1. Bot'u gruba ekle
2. Chat ID'yi doğru ayarla
3. Bot'un gruba mesaj gönderme izni var mı kontrol et

### Problem: "Binance API Hatası"

**Çözüm:**
1. API Key ve Secret'ı doğru ayarla
2. API Key'in Futures ticareti izni var mı kontrol et
3. IP whitelist'e sandbox IP'sini ekle

### Problem: "Bot sinyalleri tespit etmiyor"

**Çözüm:**
1. Bot loglarını kontrol et: `tail -f ict_bot.log`
2. Seans filtresi kontrol et (13:00–21:00 UTC)
3. Likidite mesafesi yeterli mi kontrol et (min 15%)

---

## 📝 Loglar

Bot, tüm aktiviteleri `ict_bot.log` dosyasına kaydeder.

```bash
# Logları gerçek zamanda izle
tail -f ict_bot.log

# Son 50 satırı göster
tail -50 ict_bot.log

# Hataları filtrele
grep "ERROR" ict_bot.log
```

---

## ⚠️ Uyarılar

### Disclaimer

- **Geçmiş performans, gelecekteki sonuçları garanti etmez.**
- **Backtest sonuçları idealize edilmiş koşullarda elde edilmiştir.**
- **Gerçek ticarette slippage, likidite ve volatilite farklı olabilir.**
- **Kendi risk yönetiminizi yapın. Yalnızca göze alabileceğiniz miktarı ticarete koyun.**

### Risk Yönetimi

1. **Kaldıraç:** 5x önerilir (10x+ riskli)
2. **Risk/İşlem:** %0.5 eşdeğer (hesap büyüklüğünün %0.5'i)
3. **Stop-Loss:** Kesinlikle uygulanmalı
4. **Maksimum Açık Sinyal:** 3 (risk dağıtımı)
5. **Ardışık Kayıp Sınırı:** 2 kayıptan sonra duruş

---

## 📞 Destek

Sorunlar veya öneriler için:
- Logları kontrol et
- Bot mimarisini oku: `bot_architecture.md`
- Backtest raporunu oku: `../ict_backtest/comprehensive_report.md`

---

## 📄 Lisans

Bu bot eğitim amaçlıdır. Ticari kullanımda kendi sorumluluğunuz altında.

---

**Son Güncelleme:** 15 Temmuz 2026  
**Durum:** ✅ Uygulamaya Hazır
