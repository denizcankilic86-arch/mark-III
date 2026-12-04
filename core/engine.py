# core/engine.py
import asyncio
import time
from datetime import datetime
from network.socket_client import BinanceWebSocketClient
from matrix.dominans_matrix import MarketDominanceMatrix
from characters.investor import InvestorAgent
from characters.inspector import InspectorAgent
from memory.short_term import ShortTermMemory
from memory.long_term import LongTermMemory
from execution.entry_manager import EntryManager
from execution.exit_manager import ExitManager
from execution.order_manager import OrderManager
from network.efficiency_center import EfficiencyAndPerformanceCenter
from core.interface_manager import InterfaceManager
from config.settings import POPULER_PARITELER


class V3CoreEngine:
    def __init__(self):
        self.ws_client = BinanceWebSocketClient()
        self.dominance_matrix = MarketDominanceMatrix()
        self.investor = InvestorAgent()
        self.inspector = InspectorAgent()
        self.short_memory = ShortTermMemory()
        self.long_memory = LongTermMemory()
        self.efficiency_center = EfficiencyAndPerformanceCenter()

        self.interface = InterfaceManager()
        self.exit_manager = ExitManager()
        self.entry_manager = EntryManager(self.exit_manager)

        self.orders = OrderManager(self.exit_manager, self.entry_manager, self.short_memory, self.long_memory,
                                   self.interface)

        self.loop_interval = 1
        self.rapor_periyodu = 600
        self.son_rapor_zamani = 0

    async def ana_akisi_baslat(self):
        print("sistem: aktif. raporlar 10 dakikada bir gelecek.")
        print("sistem: canli websocket hatti aciliyor...")

        asyncio.create_task(self.ws_client.baglan_ve_dinle())
        await asyncio.sleep(5)

        print("sistem: geçmiş veriler indirildi.")
        self.orders.guncel_skor_yukle()
        durum, cpu, ram, ping = await self.efficiency_center.sistem_sagligini_raporla()

        acik_pariteler = [p for p in POPULER_PARITELER if self.orders.aktif_pozisyonlar[p]]
        self.interface.dashboard_ciz(self.ws_client.latest_prices.get("btcusdt", 2595.0), self.orders.topham_tp_sayisi,
                                     self.orders.toplam_sl_sayisi, acik_pariteler, cpu, ram, ping, durum)
        self.son_rapor_zamani = time.time()
        print("sistem: canli simulasyon testi aktif.\n")

        while True:
            try:
                piyasa_tipi = await self.dominance_matrix.piyasa_röntgenini_cek()
                guncel_basari = self.long_memory.dinamik_basari_orani_hesapla()

                for parite in POPULER_PARITELER:
                    fiyat = self.ws_client.latest_prices.get(parite, 0.0)
                    if fiyat == 0.0:
                        continue

                    mumlar = self.ws_client.canli_mumlar.get(parite, [])
                    adx_val = self.investor.indicators.adx_hesapla(mumlar) if len(mumlar) >= 30 else 20.0
                    self.inspector.performansi_yargila_ve_mutasyon_tetikle(parite, guncel_basari, piyasa_tipi, adx_val)

                    import config.settings as cs
                    aktif_silah = cs.DYNAMIC_SETTINGS[parite].get("AKTIF_SILAH",
                                                                  "RSI") if parite in cs.DYNAMIC_SETTINGS else "RSI"

                    self.orders.pozisyonlari_canli_takip_et(parite, fiyat, piyasa_tipi, mumlar, self.investor)
                    await self.orders.yeni_sinyal_ara_ve_gir(parite, fiyat, mumlar, self.dominance_matrix, aktif_silah,
                                                             self.investor)

                simdiki_zaman = time.time()
                if simdiki_zaman - self.son_rapor_zamani >= self.rapor_periyodu:
                    durum, cpu, ram, ping = await self.efficiency_center.sistem_sagligini_raporla()
                    self.orders.guncel_skor_yukle()
                    acik_pariteler = [p for p in POPULER_PARITELER if self.orders.aktif_pozisyonlar[p]]
                    self.interface.dashboard_ciz(self.ws_client.latest_prices.get("btcusdt", 2595.0),
                                                 self.orders.topham_tp_sayisi, self.orders.toplam_sl_sayisi,
                                                 acik_pariteler, cpu, ram, ping, durum)
                    self.son_rapor_zamani = time.time()

                # [TEXT 6] Olağanüstü durum fren kontrolü
                if self.short_memory.bot_fren_yapmali_mi():
                    self.interface.olağanüstü_durum_ikazi()
                    await asyncio.sleep(10)
                    continue
            except Exception as e:
                # [TEXT 7] Kritik hata mesajı
                self.interface.kritik_hata_mesaji(str(e))
            await asyncio.sleep(self.loop_interval)


if __name__ == "__main__":
    asyncio.run(V3CoreEngine().ana_akisi_baslat())
