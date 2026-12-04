# config/settings.py
import os

# --- ÇALIŞMA MODLARI ---
# TRUE: Simüle işlemler, sanal bakiye. FALSE: Gerçek para (PRO Mod)
TEST_MODE = True

# --- ÇOKLU EVREN PARİTE LİSTESİ (10 BÜYÜK KALE) ---
# Bot artık bu 10 paritede aynı anda, asenkron ve sıfır borsa radarıyla avlanacak.
POPULER_PARITELER = [
    "btcusdt", "ethusdt", "solusdt", "bnbusdt", "adausdt",
    "xrpusdt", "dotusdt", "avaxusdt", "linkusdt", "dogeusdt"
]

# TARGET_SYMBOL eski sürümler için nötr yedek olarak kalabilir, ana hat yukarısıdır
TARGET_SYMBOL = "BTCUSDT"

# --- TARGETS (KUTSAL HEDEFİMİZ) ---
MIN_BACKTEST_WIN_RATE = 90.0  # MüfettişinLaboratuvardan çıkış veya stabilite izni vermesi için gereken başarı oranı (%90)

# --- MATRİS MUTASYON HAVUZU (MÜFETTİŞİN DEĞİŞTİREBİLECEĞİ BAŞLANGIÇ AYARLARI) ---
# Bot bu sayılara mahkum değil. Müfettiş (Ajan B) her coinin karnesini bağımsız tutacak,
# performansa göre o coindeki aktif silahı (indikatörü) değiştirecek ve bu limitleri hackleyecek.
DYNAMIC_SETTINGS = {
    "PİYASA_TİPİ": "BİLİNMİYOR",  # Genel makro durum (Ayı, Boğa, Yatay, Volatil)
    "RSI_PERIOD": 14,
    "ATR_PERIOD": 14,
    "ATR_STOP_CARPAN": 1.5,
    "RSI_LONG_GIRIS": 30.0,       # Temel başlangıç sınırları
    "RSI_SHORT_GIRIS": 70.0,
}

# --- DOSYA YOLLARI ---
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HAFIZA_LOG_DOSYASI = os.path.join(BASE_DIR, "logs", "transaction_history.csv")
MUFETTIS_NOT_DOSYASI = os.path.join(BASE_DIR, "logs", "inspector_notes.json")
