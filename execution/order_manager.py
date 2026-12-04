# execution/order_manager.py
import time
from datetime import datetime
from config.settings import POPULER_PARITELER


class OrderManager:
    """
    Emir ve Takip Motoru (Ajan Order):
    [HAFİFLETME KATMANI] 10 coinin birden aktif pozisyon durumunu, kâr/zarar
    kapatma kontrollerini ve bakiye güncellemelerini ana motorun sırtından alır.
    """

    def __init__(self, exit_manager, entry_manager, short_memory, long_memory, interface):
        self.exit_manager = exit_manager
        self.entry_manager = entry_manager
        self.short_memory = short_memory
        self.long_memory = long_memory
        self.interface = interface

        # 10 coinin izole canlı takip hücreleri
        self.sanal_bakiye = 1000.0
        self.islem_butcesi = 50.0
        self.kaldirac = 5
        self.aktif_pozisyonlar = {p: None for p in POPULER_PARITELER}
        self.poz_sl_seviyeleri = {p: 0.0 for p in POPULER_PARITELER}
        self.poz_tp2_seviyeleri = {p: 0.0 for p in POPULER_PARITELER}
        self.kullanilan_silahlar = {p: "RSI" for p in POPULER_PARITELER}
        self.son_tp_durumlari = {p: 0 for p in POPULER_PARITELER}

    def pozisyonlari_canli_takip_et(self, parite, fiyat, piyasa_tipi, mumlar, investor):
        """Açık pozisyonların kâr/zarar ve esnek seviye durumlarını anlık yönetir."""
        if not self.aktif_pozisyonlar[parite]:
            return

        # Telsizden esnek seviye güncellemelerini yapıyoruz
        guncel_atr = investor.indicators.atr_hesapla(mumlar) if len(mumlar) >= 14 else 15.0
        self.exit_manager.piyasaya_göre_seviyeleri_esnet(fiyat, guncel_atr, piyasa_tipi)
        self.poz_sl_seviyeleri[parite] = self.exit_manager.sl
        self.poz_tp2_seviyeleri[parite] = self.exit_manager.tp2

        # [TEXT 4] Kademeli kâr telsiz kontrolü
        if self.exit_manager.kademeli_tp_durumu == 1 and self.son_tp_durumlari[parite] == 0:
            self.son_tp_durumlari[parite] = 1
            anlik_pnl = self.islem_butcesi * 0.1
            self.sanal_bakiye += anlik_pnl
            self.interface.anlik_islem_bildirimi("KADEMELI_TP", {
                "parite": parite, "bakiye": self.sanal_bakiye,
                "sl": self.poz_sl_seviyeleri[parite], "pnl": anlik_pnl
            })

        # --- KAPATMA KONTROLLERİ ---
        yon = self.aktif_pozisyonlar[parite]
        if yon == "LONG":
            if fiyat <= self.poz_sl_seviyeleri[parite]:
                self.pozisyonu_kapat(parite, "SL", 0.0 if self.exit_manager.kademeli_tp_durumu == 1 else -5.0, fiyat)
            elif fiyat >= self.poz_tp2_seviyeleri[parite]:
                self.pozisyonu_kapat(parite, "TP", 10.0, fiyat)
        elif yon == "SHORT":
            if fiyat >= self.poz_sl_seviyeleri[parite]:
                self.pozisyonu_kapat(parite, "SL", 0.0 if self.exit_manager.kademeli_tp_durumu == 1 else -5.0, fiyat)
            elif fiyat <= self.poz_tp2_seviyeleri[parite]:
                self.pozisyonu_kapat(parite, "TP", 10.0, fiyat)

    def pozisyonu_kapat(self, parite, sonuc, pnl, fiyat):
        """İşlemi bitirir, bakiyeyi günceller ve [TEXT 5] nizamında kapatma basar."""
        self.sanal_bakiye += pnl
        self.short_memory.islem_kaydet(sonuc, pnl)
        self.long_memory.kalici_islem_yaz({
            "parite": parite, "sonuc": sonuc, "pnl": pnl,
            "yon": self.aktif_pozisyonlar[parite], "fiyat": fiyat, "silah": self.kullanilan_silahlar[parite]
        })
        self.interface.anlik_islem_bildirimi("POZ_KAPANDI",
                                             {"sonuc": sonuc, "pnl": pnl, "fiyat": fiyat, "bakiye": self.sanal_bakiye})
        self.aktif_pozisyonlar[parite] = None

    async def yeni_sinyal_ara_ve_gir(self, parite, fiyat, canli_mum_verisi, dominans_matrix, aktif_silah, investor):
        """Pozisyon yoksa [TEXT 3] kurallarına göre yeni bir işleme kurgu yapar."""
        if self.aktif_pozisyonlar[parite] or self.short_memory.bot_fren_yapmali_mi():
            return

        sinyal, silah_adi = await investor.strateji_kontrol_et(parite, canli_mum_verisi, dominans_matrix, aktif_silah)
        if sinyal in ["LONG", "SHORT"]:
            guncel_atr = investor.indicators.atr_hesapla(canli_mum_verisi) if len(canli_mum_verisi) >= 14 else 15.0
            onay = await self.entry_manager.islem_kurgula_ve_giriş(sinyal, fiyat, guncel_atr)
            if onay:
                self.aktif_pozisyonlar[parite] = self.exit_manager.aktif_pozisyon
                self.poz_sl_seviyeleri[parite] = self.exit_manager.sl
                self.poz_tp2_seviyeleri[parite] = self.exit_manager.tp2
                self.kullanilan_silahlar[parite] = aktif_silah
                self.son_tp_durumlari[parite] = 0

                self.interface.anlik_islem_bildirimi("POZ_ACILDI", {
                    "yon": sinyal, "kalidirac": self.kaldirac, "fiyat": fiyat,
                    "miktar": self.islem_butcesi, "bakiye": self.sanal_bakiye,
                    "sl": self.poz_sl_seviyeleri[parite], "tp1": self.exit_manager.tp1,
                    "tp2": self.poz_tp2_seviyeleri[parite]
                })
