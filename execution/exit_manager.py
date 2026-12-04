# execution/exit_manager.py
from config.settings import DYNAMIC_SETTINGS


class ExitManager:
    """
    Cikis Yoneticisi (Ajan Exit):
    Pozisyona girildigi andan cikana kadar tum sureci asenkron yonetir.
    [TELSIZ BAGLANTILI ZIRH] Fiyat TP1'e ulastigi an pozisyonun yarisini karla kapatir
    ve kalan kismin stop seviyesini milisaniyeler icinde GIRIS FIYATINA (Breakeven) ceker.
    """

    def __init__(self):
        self.aktif_pozisyon = None
        self.giris_fiyati = 0.0
        self.sl = 0.0
        self.tp1 = 0.0
        self.tp2 = 0.0
        self.kademeli_tp_durumu = 0  # 0: Beklemede, 1: TP1 Alindi (Risk Sifir), 2: Tam Kapandi

    def ilk_cikis_haritasi_ciz(self, yon, giris_fiyati, guncel_atr):
        """Giris yapilmadan once EntryManager icin ilk esnek ATR haritasini uretir."""
        stop_carpani = DYNAMIC_SETTINGS["ATR_STOP_CARPAN"]
        atr_mesafesi = guncel_atr * stop_carpani

        if yon == "LONG":
            sl = giris_fiyati - atr_mesafesi
            tp1 = giris_fiyati + (atr_mesafesi * 1.2)  # Ilk kismi kar al bölgesi
            tp2 = giris_fiyati + (atr_mesafesi * 2.5)  # Ana hedef bölgesi
        else:  # SHORT
            sl = giris_fiyati + atr_mesafesi
            tp1 = giris_fiyati - (atr_mesafesi * 1.2)
            tp2 = giris_fiyati - (atr_mesafesi * 2.5)

        return sl, tp1, tp2

    def pozisyonu_teslim_al(self, yon, giris_fiyati, sl, tp1, tp2):
        """EntryManager emri borsaya ilettigi an pozisyonun kontrolunu devralir."""
        self.aktif_pozisyon = yon
        self.giris_fiyati = giris_fiyati
        self.sl = sl
        self.tp1 = tp1
        self.tp2 = tp2
        self.kademeli_tp_durumu = 0  # Sayac sifirlandi

    def piyasaya_göre_seviyeleri_esnet(self, anlik_fiyat, guncel_atr, piyasa_tipi):
        """
        [ESNEK DUZENLEME VE GERCEK IZ SURME MOTORU]
        Fiyat adim adim hedefe giderken telsiz emirlerini koordine eder.
        TP1 alindigi an stopu canli olarak girise kitler.
        """
        if not self.aktif_pozisyon:
            return

        # 1. Piyasa asiri volatil olduysa ilk asamada stop mesafesini korur
        if "VOLATİL" in piyasa_tipi and self.kademeli_tp_durumu == 0:
            genisleme_miktari = guncel_atr * 0.3
            if self.aktif_pozisyon == "LONG":
                self.sl -= genisleme_miktari
            else:
                self.sl += genisleme_miktari

        # 2. 🔥 [KADEMELİ KÂR ALMA VE RISK SIFIRLAMA TETIKLEYICISI]
        if self.aktif_pozisyon == "LONG":
            # Fiyat ilk kar alma hedefine (TP1) degdi mi ve henüz aksiyon alinmadi mı?
            if self.kademeli_tp_durumu == 0 and anlik_fiyat >= self.tp1:
                self.kademeli_tp_durumu = 1  # TP1 kilitlendi flag'i
                self.sl = self.giris_fiyati  # STOP SEVIYESI CANLI OLARAK GIRISE CEKILDI!

        elif self.aktif_pozisyon == "SHORT":
            if self.kademeli_tp_durumu == 0 and anlik_fiyat <= self.tp1:
                self.kademeli_tp_durumu = 1
                self.sl = self.giris_fiyati
