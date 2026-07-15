# 🚀 ICT Trading Bot — Hızlı Başlangıç

## ⚡ 3 Adımda Başlayın

### 1️⃣ ZIP'i Aç

```bash
unzip ict_trading_bot.zip
cd ict_trading_bot
```

### 2️⃣ Kurulum Scriptini Çalıştır

```bash
chmod +x install.sh
./install.sh
```

**Bu komut:**
- ✅ Python bağımlılıklarını yükler
- ✅ Konfigürasyon dosyasını hazırlar
- ✅ Veritabanını oluşturur
- ✅ Bot'u otomatik başlatır

### 3️⃣ Telegram'da Sinyalleri İzle

Bot başladıktan sonra, Telegram grubunuza sinyaller gelmeye başlayacak!

---

## 📊 Sinyal Örneği

```
🟢 BULLISH SIGNAL
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 Entry: $65,234 USDT
🛑 Stop-Loss: $64,800 USDT
🎯 TP1 (1R): $65,668 USDT
🎯 TP2 (2R): $66,102 USDT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚙️ Leverage: 5x
📊 Risk/Reward: 1:2
📏 Liquidity Distance: 25.2%
💪 Confidence: 70%
💰 Funding Rate: 0.01%
```

---

## 🛑 Bot'u Durdur

```bash
# Ctrl+C tuşlarına bas
Ctrl+C
```

---

## 🔧 Ayarları Değiştir

```bash
nano .env
```

**Değiştirebileceğiniz Ayarlar:**
- `BOT_LEVERAGE`: Kaldıraç (5, 10, 20)
- `BOT_RISK_PER_TRADE`: Risk yüzdesi (0.5, 1.0)
- `BOT_MAX_OPEN_SIGNALS`: Maksimum açık sinyal (1-5)
- `BOT_SESSION`: Seans (new_york, london, all)

---

## 📱 Telegram Komutları

Telegram grubunda bot'a yazın:

| Komut | Açıklama |
|-------|----------|
| `/start` | Bot tanıtımı |
| `/status` | Mevcut durum |
| `/report` | Günlük rapor |
| `/stats` | İstatistikler |
| `/help` | Yardım |

---

## 📝 Logları İzle

```bash
# Gerçek zamanda logları izle
tail -f ict_bot.log

# Son 50 satırı göster
tail -50 ict_bot.log

# Hataları filtrele
grep "ERROR" ict_bot.log
```

---

## ⚠️ Önemli

- **Demo Modunda:** Binance API olmadan çalışır (gerçek veri yerine demo veri)
- **Gerçek Ticaret İçin:** Binance API Key ve Secret'ı `.env` dosyasına ekleyin
- **Risk Yönetimi:** Kendi risk yönetiminizi yapın
- **Disclaimer:** Geçmiş performans, gelecekteki sonuçları garanti etmez

---

## 🆘 Sorun Giderme

### Bot Başlamıyor

```bash
# Python versiyonunu kontrol et
python3 --version

# Bağımlılıkları yeniden kur
pip install -r requirements.txt
```

### Telegram'a Sinyal Gelmiyor

1. `.env` dosyasında token ve chat_id doğru mu?
2. Bot'u gruba ekledin mi?
3. Logları kontrol et: `tail -f ict_bot.log`

### "ModuleNotFoundError" Hatası

```bash
# Bağımlılıkları yeniden kur
pip install -r requirements.txt --upgrade
```

---

## 📞 Daha Fazla Bilgi

- **Detaylı Rehber:** `README.md`
- **Bot Mimarisi:** `bot_architecture.md`
- **Backtest Raporu:** `../ict_backtest/comprehensive_report.md`

---

**Başarılı Ticaretler! 🚀**
