# network/socket_client.py
import asyncio
import json
import aiohttp


class BinanceWebSocketClient:
    """
    gelişmiş çoklu evren veri istasyonu v3+:
    [OPTİMUM ENERJİ - MAKSİMUM VERİM] 10 ayrı parite için ayrı bağlantı açmaz.
    binance combined stream kullanarak tek bir asenkron hat üzerinden 10 coini
    birden sıfır borsa taciziyle dinler ve mum havuzlarını şişirmeden besler.
    """

    def __init__(self):
        # en popüler 10 coin kalesi (askeri nizamda küçük harf kurgusu için hazır)
        self.pariteler = ["btcusdt", "ethusdt", "solusdt", "bnbusdt", "adausdt", "xrpusdt", "dotusdt", "avaxusdt",
                          "linkusdt", "dogeusdt"]

        # çoklu kanal kombine akış adresi oluşturuluyor
        stream_adresleri = "/".join([f"{p}@kline_1m" for p in self.pariteler])
        self.socket_url = f"wss://://binance.com{stream_adresleri}"
        self.rest_url = "https://binance.com"

        self.is_running = False

        # 10 coinin anlık fiyatlarını ve mum geçmişlerini tutan izole hafıza matrisi
        self.latest_prices = {p: 0.0 for p in self.pariteler}
        self.canli_mumlar = {p: [] for p in self.pariteler}

    async def gecmis_mumları_doldur(self):
        """bot açıldığı an 10 coinin birden geçmiş 100'er adet mumunu asenkron ve paralel indirir."""
        print("sistem: 10 popüler paritenin borsa geçmişi paralel indiriliyor...")

        async def tek_parite_indir(session, parite):
            params = {"symbol": parite.upper(), "interval": "1m", "limit": 100}
            try:
                async with session.get(self.rest_url, params=params) as resp:
                    if resp.status == 200:
                        raw_data = await resp.json()
                        self.canli_mumlar[parite] = [
                            [int(m), float(m), float(m), float(m), float(m), float(m)]
                            for m in raw_data
                        ]
            except Exception:
                pass

        try:
            async with aiohttp.ClientSession() as session:
                # 10 coinin verisini tek tek beklemek yerine tek saniyede paralel (asyncio.gather) indiriyoruz!
                gorevler = [tek_parite_indir(session, p) for p in self.pariteler]
                await asyncio.gather(*gorevler)
            print("sistem: çoklu evren geçmiş veri havuzları başarıyla dolduruldu.")
            return True
        except Exception as e:
            print(f"KRİTİK UYARI: GEÇMİŞ VERİ MATRİSİ DOLDURULAMADI! HATA: {str(e).upper()}")
        return False

    async def baglan_ve_dinle(self):
        import websockets

        # önce 10 coinin geçmişini paralel indirip beyni ısıtıyoruz kral
        await self.gecmis_mumları_doldur()

        self.is_running = True
        while self.is_running:
            try:
                # tek bir boru hattından 10 coini birden dinleme mucizesi başlıyor
                async with websockets.connect(self.socket_url) as ws:
                    while self.is_running:
                        msg = await ws.recv()
                        combined_data = json.loads(msg)

                        # kombine akışta veri 'data' anahtarının altında gelir
                        data = combined_data.get("data", {})
                        stream_name = combined_data.get("stream", "")
                        parite = stream_name.split("@")[0]  # hangi coinden veri geldiğini ayıklıyoruz

                        kline = data.get("k", {})
                        if kline and parite in self.pariteler:
                            # anlık fiyatı o coinin hücresine kilitliyoruz
                            self.latest_prices[parite] = float(kline.get("c", 0.0))

                            # eğer 1 dakikalık mum canlı borsa sunucusunda kapandıysa
                            if kline.get("x", False):
                                t_time = int(kline.get("t"))
                                open_p = float(kline.get("o"))
                                high_p = float(kline.get("h"))
                                low_p = float(kline.get("l"))
                                close_p = float(kline.get("c"))
                                vol = float(kline.get("v"))

                                # ilgili coinin havuzunun sonuna ekleme yapıyoruz
                                self.canli_mumlar[parite].append([t_time, open_p, high_p, low_p, close_p, vol])

                                # bellek şişmesini ve pc çökmelerini önleyen tavizsiz filtre: son 100 mum sabit!
                                if len(self.canli_mumlar[parite]) > 100:
                                    self.canli_mumlar[parite].pop(0)
            except Exception:
                # kopma anlarında ekrana hata kusup darlamaz, sessizce asenkron nefes alır
                await asyncio.sleep(5)

    def durdur(self):
        self.is_running = False
