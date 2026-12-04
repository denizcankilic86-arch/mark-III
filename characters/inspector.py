# characters/inspector.py
import json
import os
from config.settings import DYNAMIC_SETTINGS, MUFETTIS_NOT_DOSYASI, MIN_BACKTEST_WIN_RATE


class InspectorAgent:
    """
    ajan b (müfettiş) - çoklu evren matris versiyonu:
    her coini ve her indikatörü bağımsız yargılar. hangi paritede hangi indikatörün
    daha iyi çalıştığını (tp/sl oranını) izler, başarısı düşen indikatörü eler,
    kazanan indikatörün parametrelerini canlı mutasyona uğratır.
    """

    def __init__(self):
        # yapı: {"BTCUSDT": {"RSI": {"tp": 0, "sl": 0}, "MACD": {"tp": 0, "sl": 0}, ...}}
        self.parite_karne_havuzu = {}

    def karneyi_guncelle(self, parite, kullanilan_indikator, sonuc):
        """bir pozisyon kapandığında telsizden gelen veriyle indikatörün puanını günceller."""
        if parite not in self.parite_karne_havuzu:
            self.parite_karne_havuzu[parite] = {
                "RSI": {"tp": 1, "sl": 1},  # sıfıra bölünme hatasını engellemek için 1 ile başlar
                "BOLLINGER": {"tp": 1, "sl": 1},
                "MACD": {"tp": 1, "sl": 1},
                "STOCH_RSI": {"tp": 1, "sl": 1}
            }

        if kullanilan_indikator in self.parite_karne_havuzu[parite]:
            if sonuc == "TP":
                self.parite_karne_havuzu[parite][kullanilan_indikator]["tp"] += 1
            elif sonuc == "SL":
                self.parite_karne_havuzu[parite][kullanilan_indikator]["sl"] += 1

    def pariteye_ozel_optimum_silahı_sec(self, parite):
        """yatırımcıya (ajan a) o coinde şu an en yüksek başarıya sahip indikatörü fırlatır."""
        if parite not in self.parite_karne_havuzu:
            return "RSI"  # veri henüz yoksa nötr olarak temel rsi ile başla

        en_iyi_silah = "RSI"
        en_yuksek_oran = 0.0

        for indikator, skor in self.parite_karne_havuzu[parite].items():
            # tp / (tp + sl) formulü ile başarı oranını buluyoruz
            basari_orani = skor["tp"] / (skor["tp"] + skor["sl"])
            if basari_orani > en_yuksek_oran:
                en_yuksek_oran = basari_orani
                en_iyi_silah = indikator

        return en_iyi_silah

    def performansi_yargila_ve_mutasyon_tetikle(self, parite, guncel_basari_orani, piyasa_tipi, adx_degeri):
        """
        [MATRİS MUTASYONU]
        coine ve o anki trend gücüne (adx) bakarak rsi ve stop çarpanlarını büker.
        """
        if guncel_basari_orani < MIN_BACKTEST_WIN_RATE:

            # coine özel başlangıç ayar hücrelerini güvenceye alıyoruz
            if parite not in DYNAMIC_SETTINGS:
                DYNAMIC_SETTINGS[parite] = {
                    "RSI_LONG_GIRIS": 30.0,
                    "RSI_SHORT_GIRIS": 70.0,
                    "ATR_STOP_CARPAN": 1.5,
                    "AKTIF_SILAH": "RSI"
                }

            DYNAMIC_SETTINGS[parite]["AKTIF_SILAH"] = self.parite_afet_optimum_silahı_sec(parite)

            if adx_degeri > 25.0:  # güçlü trend piyasası
                if DYNAMIC_SETTINGS[parite]["RSI_LONG_GIRIS"] > 20.0:
                    DYNAMIC_SETTINGS[parite]["RSI_LONG_GIRIS"] -= 0.5  # daha derinden dip bekler
                if DYNAMIC_SETTINGS[parite]["ATR_STOP_CARPAN"] < 3.0:
                    DYNAMIC_SETTINGS[parite]["ATR_STOP_CARPAN"] += 0.1  # stopu genişletir

            elif adx_degeri <= 20.0:  # yatay testere piyasası
                if DYNAMIC_SETTINGS[parite]["RSI_LONG_GIRIS"] < 35.0:
                    DYNAMIC_SETTINGS[parite]["RSI_LONG_GIRIS"] += 0.5  # yatayda agresifleşir
                if DYNAMIC_SETTINGS[parite]["ATR_STOP_CARPAN"] > 1.2:
                    DYNAMIC_SETTINGS[parite]["ATR_STOP_CARPAN"] -= 0.05  # stopu daraltır

            self.notlari_dosyaya_yaz()

    def notlari_dosyaya_yaz(self):
        try:
            os.makedirs(os.path.dirname(MUFETTIS_NOT_DOSYASI), exist_ok=True)
            with open(MUFETTIS_NOT_DOSYASI, "w", encoding="utf-8") as f:
                json.dump(self.parite_karne_havuzu, f, indent=4, ensure_ascii=False)
        except Exception:
            pass
