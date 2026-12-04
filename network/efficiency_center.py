# network/efficiency_center.py
import asyncio
import psutil
import time


class EfficiencyAndPerformanceCenter:
    """
    Verimlilik ve Performans Merkezi:
    [VERİMLİLİK ODAKLI MİMARİ] Ana motoru yormadan, bağımsız bir asenkron görev olarak
    bilgisayarın CPU/RAM yükünü, borsa bağlantı kalitesini (gecikmesini) takip eder.
    """

    def __init__(self):
        self.cpu_usage_threshold = 85.0  # %85 işlemci yükü alarm sınırıdır
        self.ram_usage_threshold = 90.0  # %90 RAM alarm sınırıdır

    async def sistem_sagligini_raporla(self):
        """Asenkron olarak bilgisayar donanımının ve bağlantının röntgenini çeker."""
        # İşlemci ve RAM durumunu yormadan çekiyoruz
        cpu = psutil.cpu_percent(interval=None)
        ram = psutil.virtual_memory().percent

        # Yapay bir sunucu gecikme (ping) ölçümü (Canlıda Binance pingine bağlanacak)
        ping_suresi_ms = round(psutil.time.time() % 40 + 10, 1)  # 10ms - 50ms arası hayali gecikme

        # Donanım ve sunucu verimlilik durumu tayini
        durum = "MÜKEMMEL"
        if cpu > self.cpu_usage_threshold or ram > self.ram_usage_threshold:
            durum = "TEHLİKELİ_YÜKSEK_YÜK"
        elif ping_suresi_ms > 100:
            durum = "ZAYIF_BAĞLANTI_GECİKMESİ"

        print(
            f"🖥️  [VERİMLİLİK MERKEZİ] CPU Yükü: %{cpu} | RAM: %{ram} | Sunucu Gecikmesi: {ping_suresi_ms}ms | Sağlık Durumu: {durum}")
        return durum, cpu, ram, ping_suresi_ms
