# memory/short_term.py
from config.settings import DYNAMIC_SETTINGS


class ShortTermMemory:
    """
    Kısa Vadeli Hafıza:
    Botun son açtığı işlemleri anlık olarak RAM üzerinde takip eder.
    Üst üste gelen zararları koklayarak botu durdurma kararı alabilir.
    """

    def __init__(self):
        self.recent_trades = []  # Son işlemlerin listesi: [{"sonuc": "SL", "pnl": -0.78}, ...]
        self.max_memory_size = 20

    def islem_kaydet(self, sonuc, pnl):
        """Yeni biten bir işlemi sıcak hafızaya ekler."""
        trade_data = {"sonuc": sonuc, "pnl": pnl}
        self.recent_trades.append(trade_data)

        # Hafıza sınırını aşarsa en eskiyi sil (Kayıt kaydırma)
        if len(self.recent_trades) > self.max_memory_size:
            self.recent_trades.pop(0)

    def bot_fren_yapmali_mi(self):
        """Üst üste 3 kez SL (Zarar) alındıysa botu korumak için True döner."""
        if len(self.recent_trades) < 3:
            return False

        # Son 3 işlemi kontrol et
        son_uc_islem = self.recent_trades[-3:]
        tum_zarar_mi = all(t["sonuc"] == "SL" for t in son_uc_islem)

        if tum_zarar_mi:
            print("🚨 [KISA VADELİ HAFIZA] Üst üste 3 işlem ZARAR (SL) oldu! Bot geçici olarak frene basıyor.")
            return True
        return False
