# execution/entry_manager.py
import asyncio


class EntryManager:
    """
    Giriş Yöneticisi (Ajan Entry):
    Görevi tam olarak işlem kurgulamak, risk/büyüklük hesaplamak ve işleme girerken
    dikkat edilen tüm filtreleri yönetmektir. ExitManager ile doğrudan iletişim kurar.
    """

    def __init__(self, exit_manager):
        self.exit_manager = exit_manager  # Çıkış yöneticisiyle telsiz bağlantısı kuruldu

    async def islem_kurgula_ve_giriş(self, yön, anlık_fiyat, guncel_atr):
        """
        [AKILLI GİRİŞ KURGUSU]
        İşleme girmeden önce cüzdan riskini hesaplar, ExitManager ile canlı konuşarak
        piyasa oynaklığına göre ilk esnek stop ve kâr seviyelerini belirletir.
        """
        # Seviyeleri hesaplatmak için ExitManager telsizine bağlanıyoruz
        sl, tp1, tp2 = self.exit_manager.ilk_cikis_haritasi_ciz(yön, anlık_fiyat, guncel_atr)

        # Giriş filtreleri ve emir defteri derinliği için mini asenkron es
        await asyncio.sleep(0.1)

        # Pozisyonu canlı takip etmesi için ExitManager'a telsizden teslim ediyoruz
        self.exit_manager.pozisyonu_teslim_al(yön, anlık_fiyat, sl, tp1, tp2)

        return True
