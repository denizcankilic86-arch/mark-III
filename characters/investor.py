# characters/investor.py
import asyncio
from config.settings import DYNAMIC_SETTINGS
from matrix.indicators import TechnicalIndicators

class InvestorAgent:
    """
    ajan a (yatırımcı) - çoklu indikatör ve çoklu evren sürümü:
    sabit kurallara asla inanmaz. müfettişin (ajan b) her parite için
    belirlediği en verimli indikatörü (aktif silahı) kuşanır ve o coine özel
    kırılım parametrelerine göre asenkron sinyal avlar.
    """
    def __init__(self):
        self.indicators = TechnicalIndicators()
        self.current_position = None

    async def strateji_kontrol_et(self, parite, mum_verileri, dominans_matrix, aktif_silah):
        """
        [SEÇİCİ AVLANMA MOTORU]
        müfettişten gelen aktif_silah emrine göre ilgili indikatörün
        kırılım haritasına kilitlenir.
        """
        if not mum_verileri or len(mum_verileri) < 30:
            return "BEKLE"

        # pariteye özel dinamik mutasyon ayarlarını güvenli havuzdan okuyoruz
        if parite not in DYNAMIC_SETTINGS:
            # eğer ayar yoksa varsayılan baz hücreyi baz al
            rsi_long_esigi = 30.0
            rsi_short_esigi = 70.0
        else:
            rsi_long_esigi = DYNAMIC_SETTINGS[parite].get("RSI_LONG_GIRIS", 30.0)
            rsi_short_esigi = DYNAMIC_SETTINGS[parite].get("RSI_SHORT_GIRIS", 70.0)

        # anlık kapanış fiyatı (mum serisindeki son elemanın kapanış fiyatı)
        anlik_fiyat = float(mum_verileri[-1][4])

        # RSI
        if aktif_silah == "RSI":
            guncel_rsi = self.indicators.rsi_hesapla(mum_verileri)
            if guncel_rsi <= rsi_long_esigi and dominans_matrix.isleme_izin_var_mi("LONG"):
                return "LONG", "RSI"
            elif guncel_rsi >= rsi_short_esigi and dominans_matrix.isleme_izin_var_mi("SHORT"):
                return "SHORT", "RSI"

        # BOLLİNGER BANTLARI
        elif aktif_silah == "BOLLINGER":
            ust_b, orta_b, alt_b = self.indicators.bollinger_bantlari_hesapla(mum_verileri)
            # fiyat alt bandın dışına taştıysa (aşırı ucuz) ve dominans onaylıysa long
            if anlik_fiyat <= alt_b and dominans_matrix.isleme_izin_var_mi("LONG"):
                return "LONG", "BOLLINGER"
            # fiyat üst bandın dışına taştıysa (aşırı pahalı) short
            elif anlik_fiyat >= ust_b and dominans_matrix.isleme_izin_var_mi("SHORT"):
                return "SHORT", "BOLLINGER"

        # MACD MOMENTUM KESİŞMESİ
        elif aktif_silah == "MACD":
            macd_l, signal_l, hist = self.indicators.macd_hesapla(mum_verileri)
            # macd çizgisi sinyal çizgisini yukarı yönlü kestiğinde (histogram pozitif ve sıfıra yakınsa)
            if hist > 0 and (macd_l > signal_l) and dominans_matrix.isleme_izin_var_mi("LONG"):
                return "LONG", "MACD"
            # macd çizgisi sinyal çizgisini aşağı yönlü kestiğinde short
            elif hist < 0 and (macd_l < signal_l) and dominans_matrix.isleme_izin_var_mi("SHORT"):
                return "SHORT", "MACD"

        #  STOCHASTIC RSI
        elif aktif_silah == "STOCH_RSI":
            k, d = self.indicators.stoch_rsi_hesapla(mum_verileri)
            # k çizgisi d'yi 20'nin altında yukarı kestiğinde aşırı satımdan dönüş (long)
            if k < 20.0 and k > d and dominans_matrix.isleme_izin_var_mi("LONG"):
                return "LONG", "STOCH_RSI"
            # k çizgisi d'yi 80'nin üstünde aşağı kestiğinde aşırı alımdan dönüş (short)
            elif k > 80.0 and k < d and dominans_matrix.isleme_izin_var_mi("SHORT"):
                return "SHORT", "STOCH_RSI"

        return "BEKLE", "YOK"
