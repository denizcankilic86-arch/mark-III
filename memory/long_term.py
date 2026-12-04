# memory/long_term.py
import pandas as pd
import os
from config.settings import HAFIZA_LOG_DOSYASI


class LongTermMemory:
    """
    Uzun Vadeli Hafıza & Seçici Unutma:
    Geçmiş tüm işlemleri transaction_history.csv dosyasına kaydeder.
    Başarı oranını hesaplarken eski verileri yavaşça UNUTUR, son verilere ağırlık verir.
    """

    def __init__(self):
        pass

    def kalici_islem_yaz(self, islem_detaylari):
        """İşlemi bir veri analisti gibi CSV dosyasına kalıcı olarak işler."""
        try:
            os.makedirs(os.path.dirname(HAFIZA_LOG_DOSYASI), exist_ok=True)
            df = pd.DataFrame([islem_detaylari])

            # Dosya varsa üstüne ekle, yoksa yeni oluştur
            header_gerekli = not os.path.exists(HAFIZA_LOG_DOSYASI)
            df.to_csv(HAFIZA_LOG_DOSYASI, mode='a', index=False, header=header_gerekli, encoding='utf-8')
            print("💾 [UZUN VADELİ HAFIZA] İşlem detayları kalıcı veri tabanına yazıldı.")
        except Exception as hata:
            print(f"⚠️ [HAFIZA HATASI] CSV dosyasına yazılamadı: {hata}")

    def dinamik_basari_orani_hesapla(self):
        """
        [SEÇİCİ UNUTMA AKTİF]
        Botun 6 ay önceki piyasa alışkanlıklarını unutmasını sağlar.
        Son 10 işlemin başarısına %70, daha eski işlemlerin başarısına %30 ağırlık verir.
        """
        if not os.path.exists(HAFIZA_LOG_DOSYASI):
            return 100.0  # Eğer henüz hiç işlem yoksa temiz sicille %100 başla

        try:
            df = pd.read_csv(HAFIZA_LOG_DOSYASI)
            if df.empty or len(df) < 5:
                return 50.0  # Yeterli veri yoksa nötr başla

            # Sonuçları 1 (TP) ve 0 (SL) olarak sayıya döküyoruz
            df['skor'] = df['sonuc'].apply(lambda x: 1.0 if x == "TP" else 0.0)

            # Veriyi ikiye bölüyoruz: Son işlemler ve Eski işlemler (Unutma aşaması)
            son_islemler = df.tail(10)
            eski_islemler = df.iloc[:-10]

            son_basari = son_islemler['skor'].mean() * 100

            if not eski_islemler.empty:
                eski_basari = eski_islemler['skor'].mean() * 100
                # Akıllı ağırlıklandırma: Yeni işlemler baskın, eskiler yavaşça etkisini kaybediyor (unutuluyor)
                agirlikli_oran = (son_basari * 0.70) + (eski_basari * 0.30)
            else:
                agirlikli_oran = son_basari

            return round(agirlikli_oran, 2)

        except Exception as hata:
            print(f"⚠️ [HAFIZA HESAPLAMA HATASI] Başarı oranı hesaplanamadı: {hata}")
            return 50.0
