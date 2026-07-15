# ICT Trading Signal Bot — Mimari Tasarım

## 1. Sistem Mimarisi

```
┌─────────────────────────────────────────────────────────────┐
│                    BINANCE PERPETUAL API                     │
│              (Canlı 15m BTCUSDT Kline Verileri)             │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│              ICT SIGNAL ENGINE (15m Analyzer)               │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ • Likidite Sweep Tespit                             │   │
│  │ • Displacement Ölçüm (0.8 × ATR)                   │   │
│  │ • Market Structure Shift (MSS)                      │   │
│  │ • Fair Value Gap (FVG) Tespit                       │   │
│  │ • Order Block Tanıma                               │   │
│  │ • Maliyet/R Filtresi (≤ 0.25)                      │   │
│  │ • New York Seans Filtresi (13:00–21:00 UTC)        │   │
│  └─────────────────────────────────────────────────────┘   │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│           SIGNAL VALIDATOR & POSITION MANAGER               │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ • Likidite Mesafesi Kontrolü (≥ 2 × Stop)          │   │
│  │ • Maksimum Açık Pozisyon Sınırı                    │   │
│  │ • Funding Rate Kontrolü                             │   │
│  │ • Ardışık Kayıp Filtresi (2 kayıp sonrası duruş)  │   │
│  │ • Kaldıraç Seçimi (5x önerilir)                    │   │
│  └─────────────────────────────────────────────────────┘   │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│            TELEGRAM SIGNAL BROADCASTER                      │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ • Sinyal Mesajı (Entry, SL, TP, Kaldıraç)         │   │
│  │ • Sinyal İptal Bildirimi                           │   │
│  │ • İşlem Sonuç Raporu                               │   │
│  │ • Günlük/Haftalık Özet                             │   │
│  └─────────────────────────────────────────────────────┘   │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│              TELEGRAM GROUP (Kullanıcı)                     │
│              /start, /status, /report komutları             │
└─────────────────────────────────────────────────────────────┘
```

---

## 2. Veri Akışı

### 2.1 Binance API → Signal Engine

```
Interval: Her 15 dakika (15:00, 15:15, 15:30, ...)
Endpoint: GET /fapi/v1/klines
Parametreler:
  - symbol: BTCUSDT
  - interval: 15m
  - limit: 100 (son 100 bar)
  
Veri Alanları:
  - open, high, low, close (OHLC)
  - volume
  - quote_asset_volume
```

### 2.2 Signal Engine → Sinyal Üretimi

```
Her 15m barın kapanışında:
1. Son 30 bar içinde likidite sweep tespit et
2. Displacement ölçüm yap (0.8 × ATR(14))
3. Market structure shift kontrol et
4. Fair value gap ara
5. Order block tanı
6. Maliyet/R filtresi uygula
7. Seans filtresi kontrol et (13:00–21:00 UTC)

Çıktı: Bullish/Bearish sinyal + parametreler
```

### 2.3 Telegram Gönderimi

```
Sinyal Tespit Edildi → Validator → Telegram Mesajı

Mesaj Format:
┌─────────────────────────────────┐
│ 🟢 BULLISH SIGNAL               │
│ ─────────────────────────────── │
│ Entry: 65,234 USDT              │
│ Stop-Loss: 64,800 USDT          │
│ Take-Profit 1R: 65,668 USDT     │
│ Take-Profit 2R: 66,102 USDT     │
│ ─────────────────────────────── │
│ Leverage: 5x (Recommended)      │
│ Risk/Reward: 1:2                │
│ Liquidity Distance: 25.2%       │
│ Confidence: 70% (Historical WR) │
│ ─────────────────────────────── │
│ Time: 2026-07-15 15:30 UTC      │
└─────────────────────────────────┘
```

---

## 3. Bot Bileşenleri

### 3.1 Binance API Client
- Canlı 15m kline verileri çek
- Funding rate kontrol et
- Likidite bilgisi al

### 3.2 ICT Signal Engine
- Likidite sweep, displacement, MSS, FVG, order block tespit
- Parametreler: 30 bar lookback, 0.8 ATR, 2R hedef
- Maliyet/R filtresi: ≤ 0.25

### 3.3 Position Manager
- Açık pozisyon sayısı takip (max 3)
- Ardışık kayıp sayacı (max 2)
- Funding rate ve likidite mesafesi kontrolü

### 3.4 Telegram Bot Handler
- /start: Bot tanıtımı
- /status: Mevcut açık sinyaller
- /report: Günlük/haftalık özet
- /settings: Kaldıraç, risk ayarları
- /manual_signal: Manuel sinyal gönderme

### 3.5 Database (SQLite)
- Sinyal geçmişi
- İşlem sonuçları
- Performans metrikleri
- Kullanıcı ayarları

---

## 4. Teknik Detaylar

### 4.1 Teknoloji Stack
- **Dil:** Python 3.11
- **Telegram:** python-telegram-bot (v20+)
- **Veri:** python-binance, pandas, numpy
- **Database:** SQLite3
- **Scheduling:** APScheduler
- **Hosting:** Manus Persistent Computing (24/7)

### 4.2 Konfigürasyon
```
TELEGRAM_TOKEN = "8993995766:AAGxfrHRnL-9VxBUjOJXA__9BaAVMgD4ndU"
GROUP_CHAT_ID = -1004321466501
BINANCE_API_KEY = "YOUR_KEY"
BINANCE_API_SECRET = "YOUR_SECRET"

BOT_CONFIG:
  - leverage: 5
  - max_open_signals: 3
  - max_consecutive_losses: 2
  - risk_per_trade: 0.5%
  - session: "new_york"  # 13:00-21:00 UTC
```

### 4.3 Veritabanı Şeması
```
signals:
  - id (PK)
  - timestamp
  - direction (bullish/bearish)
  - entry_price
  - stop_price
  - tp1_price (1R)
  - tp2_price (2R)
  - leverage
  - liquidity_distance
  - confidence
  - status (active/closed/cancelled)

trades:
  - id (PK)
  - signal_id (FK)
  - entry_time
  - exit_time
  - exit_price
  - pnl_r
  - pnl_pct

daily_stats:
  - date
  - signals_count
  - win_rate
  - profit_factor
  - net_r
```

---

## 5. Sinyal Üretim Süreci (Detaylı)

### 5.1 Her 15 Dakika (Barın Kapanışında)

```python
1. Son 100 bar verisini Binance'den çek
2. ATR(14) hesapla
3. Likidite sweep kontrol et:
   - Son 30 bar içinde swing low/high kırılması
4. Displacement ölçüm:
   - Kırılmadan sonra ≥ 0.8 × ATR hareket
5. Market Structure Shift:
   - Önceki trend tersine dönüş
6. Fair Value Gap:
   - Giriş bölgesinde boşluk
7. Order Block:
   - Önceki yapısal destek/direnç
8. Maliyet/R Filtresi:
   - Stop mesafesi ≥ 4 × komisyon
9. Seans Filtresi:
   - 13:00–21:00 UTC (New York)
10. Likidite Mesafesi (5x):
    - ≥ 2 × Stop Distance
11. Ardışık Kayıp Kontrolü:
    - Son 2 işlem kaybetmişse sinyal yok
12. Sinyal Üret ve Telegram'a Gönder
```

### 5.2 Sinyal Parametreleri

```
Bullish Sinyal:
  Entry = FVG Üst Sınırı
  Stop-Loss = Order Block Altı
  TP1 (1R) = Entry + (Entry - Stop) × 1
  TP2 (2R) = Entry + (Entry - Stop) × 2
  
Bearish Sinyal:
  Entry = FVG Alt Sınırı
  Stop-Loss = Order Block Üstü
  TP1 (1R) = Entry - (Stop - Entry) × 1
  TP2 (2R) = Entry - (Stop - Entry) × 2
```

---

## 6. Telegram Komutları

| Komut | Açıklama |
|-------|----------|
| `/start` | Bot tanıtımı ve kullanım rehberi |
| `/status` | Mevcut açık sinyaller ve pozisyonlar |
| `/report` | Günlük/haftalık/aylık özet rapor |
| `/settings` | Kaldıraç, risk, seans ayarları |
| `/history` | Son 10 sinyal geçmişi |
| `/stats` | Win rate, Profit Factor, Net R |
| `/manual_signal` | Manuel sinyal gönderme (admin) |
| `/pause` | Bot'u duraklat |
| `/resume` | Bot'u devam ettir |
| `/help` | Yardım menüsü |

---

## 7. Performans Metrikleri (Otomatik Takip)

```
Günlük:
  - Sinyal Sayısı
  - Kazanma Oranı (%)
  - Profit Factor
  - Net Getiri (R)
  - Maksimum Düşüş (R)

Haftalık:
  - Toplam Sinyal
  - Ortalama Kazanma Oranı
  - Ortalama Profit Factor
  - Toplam Net Getiri
  - En İyi Gün / En Kötü Gün

Aylık:
  - Toplam Sinyal
  - Aylık Kazanma Oranı
  - Aylık Profit Factor
  - Aylık Net Getiri (%)
  - Likidite Olayı Sayısı
```

---

## 8. Hata Yönetimi & Güvenlik

### 8.1 Hata Senaryoları
- Binance API bağlantı hatası → Yeniden dene (3 kez)
- Telegram mesaj gönderilemedi → Log ve uyar
- Veri boşluğu → Sinyal iptal et
- Likidite mesafesi < 2 × Stop → Sinyal reddedilir

### 8.2 Güvenlik
- API Key ve Secret şifreli sakla (.env dosyası)
- Telegram Token güvenli tut
- Rate limiting: Binance API (1200 req/min)
- Telegram: 30 msg/saniye

---

## 9. Dağıtım & Hosting

### 9.1 Seçenekler
1. **Manus Persistent Computing:** 24/7, otomatik yönetim
2. **Kendi Bilgisayarında:** Yerel çalıştırma (PC açık kalmalı)
3. **VPS/Cloud:** AWS, Google Cloud, Heroku

### 9.2 Başlangıç
```bash
# 1. Bağımlılıkları kur
pip install python-telegram-bot python-binance pandas numpy apscheduler

# 2. .env dosyasını oluştur
TELEGRAM_TOKEN=...
GROUP_CHAT_ID=...
BINANCE_API_KEY=...
BINANCE_API_SECRET=...

# 3. Bot'u çalıştır
python3 ict_trading_bot.py
```

---

## 10. Başarı Kriterleri

| Metrik | Hedef |
|--------|-------|
| Sinyal Doğruluğu | ≥ 70% WR |
| Profit Factor | ≥ 1.8 |
| Maksimum Düşüş | ≤ -5% |
| Likidite Olayı | 0 (per ay) |
| Bot Uptime | ≥ 99% |
| Telegram Güvenilirliği | 100% |

---

**Sonraki Adım:** Faz 2'ye geçip, ICT sinyal motorunu ve Binance API entegrasyonunu kodlayacağım.
