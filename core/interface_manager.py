# core/interface_manager.py
from datetime import datetime


class InterfaceManager:
    """
    Arayüz ve Bildirim Yöneticisi:
    Kralın belirlediği o net, sade, emojisiz ve tamamen bilgi odaklı
    askeri nizam terminal dilini tek elden yönetir.
    """

    def __init__(self):
        pass

    def dashboard_ciz(self, btc_fiyat, tp_sayisi, sl_sayisi, acik_olan_coinler, cpu, ram, ping, durum_saglik):
        """[TEXT 2] 10 dakikada bir gelen, hacimsiz, parite zekalı net rapor."""
        su_an = datetime.now().strftime("%H:%M:%S")

        # Eğer aktif pozisyon olan coinler varsa isimlerini basar, yoksa boş kalır kral
        if acik_olan_coinler:
            parite_satiri = f"parite: {', '.join(acik_olan_coinler).upper()}"
            poz_durumu = f"islemde ({len(acik_olan_coinler)} coinde)"
        else:
            parite_satiri = "parite: "
            poz_durumu = "islemde degil"

        print("\n" + "=" * 60)
        print("performans raporu")
        print(f"rapor saati: {su_an} | durum: {poz_durumu}")
        print(parite_satiri)  # İşlem yoksa karşısı tamamen boş kalır kral
        print(f"skor tablosu: {tp_sayisi} tp / {sl_sayisi} sl")
        print(f"borsa pingi: {ping}ms")
        print(f"cpu yuku: %{cpu} | ram kullanimi: %{ram} | donanim sagligi: {durum_saglik}")
        print("=" * 60 + "\n")

    def anlik_islem_bildirimi(self, mesaj_tipi, detaylar):
        """[TEXT 3, TEXT 4, TEXT 5] Anlık işlem bildirim periyodu."""
        su_an = datetime.now().strftime("%H:%M:%S")

        if mesaj_tipi == "POZ_ACILDI":
            # [TEXT 3] Kısa ve net pozisyon açılış haritası
            print("\n" + "-" * 60)
            print(f"pozisyon acildi | saat: {su_an}")
            print(
                f"yon: {detaylar['yon']} | kaldirac: {detaylar['kalidirac']}x | giris fiyati: {detaylar['fiyat']:.2f}$")
            print(f"miktar: {detaylar['miktar']}$ | bakiye: {detaylar['bakiye']:.2f}$")
            print(f"sl: {detaylar['sl']:.2f}$ | tp1: {detaylar['tp1']:.2f}$ | tp2: {detaylar['tp2']:.2f}$")
            print("-" * 60 + "\n")

        elif mesaj_tipi == "KADEMELI_TP":
            # [TEXT 4] Kademeli kâr al telsiz anlık bildirimi (pnl ve bakiye eklendi)
            print("\n" + "-" * 60)
            print(f"kademeli kar alindi (tp1) | saat: {su_an}")
            print(
                f"parite: {detaylar['parite'].upper()} | pozisyonun yarisi satildi | guncel bakiye: {detaylar['bakiye']:.2f}$")
            print(f"yeni sl: {detaylar['sl']:.2f}$  |  pnl: +{detaylar['pnl']:.2f}$")
            print("-" * 60 + "\n")

        elif mesaj_tipi == "POZ_KAPANDI":
            # [TEXT 5] Pozisyon tamamen kapandığında güncel bakiyeyi basan alan
            print("\n" + "===============" * 4)
            print(f"anlik islem bildirimi: pozisyon kapandi | saat: {su_an}")
            print(
                f"islem sonucu: {detaylar['sonuc']} | pnl: {detaylar['pnl']:.2f} | guncel bakiye: {detaylar['bakiye']:.2f}$")
            print("===============" * 4 + "\n")

    def olağanüstü_durum_ikazi(self):
        """[TEXT 6] Üst üste 3 zarar kriz kalkanı satırları."""
        print("\nUYARI: üst üste 3 işlem zarar oldu bot yeni işlem açmayacak.")
        print("SİSTEM: piyasa yapısı bozuldu bot yeni işlem açmayacak.\n")

    def kritik_hata_mesaji(self, hata_metni):
        """[TEXT 7] Beklenmedik büyük çökme ikaz satırı."""
        print(f"\nUYARI: '{str(hata_metni).upper()}'\n")
