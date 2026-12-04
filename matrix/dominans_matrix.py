# matrix/dominans_matrix.py
import asyncio
from config.settings import DYNAMIC_SETTINGS


class MarketDominanceMatrix:
    """
    Korelasyon ve Dominans Matrisi:
    İşleme girmeden önce Bitcoin Dominansı, Ethereum/Bitcoin dengesi ve
    piyasa tipini analiz ederek botun fırtınalı havalarda işlem açmasını engeller.
    """

    def __init__(self):
        self.btc_dominance = 55.0  # Başlangıç hayali değeri (Canlıda güncellenecek)
        self.eth_btc_ratio = 0.04  # Ethereum'un BTC karşısındaki gücü
        self.market_regime = "YATAY"  # AYI, BOĞA, YATAY, VOLATİL

    async def piyasa_röntgenini_cek(self):
        """
        Asenkron olarak piyasa dinamiklerini tarar ve piyasa tipini belirler.
        Müfettiş (Ajan B) buradaki piyasa tipine bakarak ayarları günceller.
        """

        await asyncio.sleep(1)

        # Örnek Akıllı Mantık Kurgusu:
        if self.btc_dominance > 58.0:
            self.market_regime = "AYI_ALTLAR_EZİLİYOR"
        elif self.btc_dominance < 50.0:
            self.market_regime = "ALCOIN_BOĞASI"
        else:
            self.market_regime = "DENGELİ_TREND"

        # Dinamik ayarlara mevcut piyasa tipini fırlatıyoruz ki tüm organlar bilsin
        DYNAMIC_SETTINGS["PİYASA_TİPİ"] = self.market_regime
        #print(f"📊 [PİYASA DURUMU] Güncel Makro Durum: {self.market_regime}")#
        return self.market_regime

    def isleme_izin_var_mi(self, yon):
        """Bireysel grafikte sinyal olsa bile makro piyasaya bakıp onay verir."""
        if self.market_regime == "AYI_ALTLAR_EZİLİYOR" and yon == "LONG":
           # print(" [MAKRO ENGEL] BTC Dominansı çok yüksek, altcoin LONG işlemi riskli! İptal edildi.")
            return False
        return True
