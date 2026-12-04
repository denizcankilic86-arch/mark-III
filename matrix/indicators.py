# matrix/indicators.py
import pandas as pd
import numpy as np
from config.settings import DYNAMIC_SETTINGS


class TechnicalIndicators:
    """
    gelişmiş analiz motoru v3+:
    rsi, atr ve adx indikatörlerine ek olarak; çoklu parite matrisinde
    ajan b'nin seçici mutasyon yapabilmesi için bollinger bantları,
    macd ve stochastic rsi silahlarını içerir.
    """

    def __init__(self):
        pass

    def rsi_hesapla(self, mum_verileri, period=14):
        """Milisaniyeler içinde saf rsi değerini hesaplar."""
        kapanislar = pd.Series([float(m[4]) for m in mum_verileri])  # v3 mum formatından kapanışı çekiyoruz
        fark = kapanislar.diff()
        kazanc = fark.clip(lower=0)
        kayip = -fark.clip(upper=0)
        ortalama_kazanc = kazanc.ewm(com=period - 1, adjust=False).mean()
        ortalama_kayip = kayip.ewm(com=period - 1, adjust=False).mean()
        rs = ortalama_kazanc / (ortalama_kayip + 1e-10)
        rsi = 100 - (100 / (1 + rs))
        return rsi.iloc[-1] if not rsi.empty else 50.0

    def atr_hesapla(self, mum_verileri, period=14):
        """Piyasa oynaklığını (volatilitesini) ölçerek dinamik stop mesafesi üretir."""
        df = pd.DataFrame(mum_verileri, columns=['zaman', 'acilis', 'yuksek', 'dusuk', 'kapanis', 'hacim']).astype(
            float)
        df['h-l'] = df['yuksek'] - df['dusuk']
        df['h-pc'] = (df['yuksek'] - df['kapanis'].shift(1)).abs()
        df['l-pc'] = (df['dusuk'] - df['kapanis'].shift(1)).abs()
        df['tr'] = df[['h-l', 'h-pc', 'l-pc']].max(axis=1)
        df['atr'] = df['tr'].rolling(window=period).mean()
        return df['atr'].iloc[-1] if not pd.isna(df['atr'].iloc[-1]) else 5.0

    def adx_hesapla(self, mum_verileri, period=14):
        """Trendin gücünü ölçer. adx > 25 ise güçlü trend, adx < 20 ise yatay testere."""
        df = pd.DataFrame(mum_verileri, columns=['zaman', 'acilis', 'yuksek', 'dusuk', 'kapanis', 'hacim']).astype(
            float)
        df['h-l'] = df['yuksek'] - df['dusuk']
        df['h-pc'] = (df['yuksek'] - df['kapanis'].shift(1)).abs()
        df['l-pc'] = (df['dusuk'] - df['kapanis'].shift(1)).abs()
        df['tr'] = df[['h-l', 'h-pc', 'l-pc']].max(axis=1)
        df['up_move'] = df['yuksek'] - df['yuksek'].shift(1)
        df['dn_move'] = df['dusuk'].shift(1) - df['dusuk']
        df['+dm'] = np.where((df['up_move'] > df['dn_move']) & (df['up_move'] > 0), df['up_move'], 0)
        df['-dm'] = np.where((df['dn_move'] > df['up_move']) & (df['dn_move'] > 0), df['dn_move'], 0)
        tr_smooth = df['tr'].ewm(alpha=1 / period, adjust=False).mean()
        dm_pos_smooth = df['+dm'].ewm(alpha=1 / period, adjust=False).mean()
        dm_neg_smooth = df['-dm'].ewm(alpha=1 / period, adjust=False).mean()
        df['+di'] = 100 * (dm_pos_smooth / tr_smooth)
        df['-di'] = 100 * (dm_neg_smooth / tr_smooth)
        df['dx'] = 100 * (df['+di'] - df['-di']).abs() / (df['+di'] + df['-di'] + 1e-10)
        df['adx'] = df['dx'].ewm(alpha=1 / period, adjust=False).mean()
        return df['adx'].iloc[-1] if not pd.isna(df['adx'].iloc[-1]) else 20.0

    def bollinger_bantlari_hesapla(self, mum_verileri, period=20, standart_sapma=2):
        """[YENİ] Bollinger bantları. Fiyatın aşırı sıkıştığı patlama noktalarını yakalar."""
        kapanislar = pd.Series([float(m[4]) for m in mum_verileri])
        orta_bant = kapanislar.rolling(window=period).mean()
        sapma = kapanislar.rolling(window=period).std()
        ust_bant = orta_bant + (sapma * standart_sapma)
        alt_bant = orta_bant - (sapma * standart_sapma)
        return ust_bant.iloc[-1], orta_bant.iloc[-1], alt_bant.iloc[-1]

    def macd_hesapla(self, mum_verileri, fast=12, slow=26, signal=9):
        """[YENİ] Macd ve sinyal çizgisi. Trend yönünü ve momentumunu erken yakalar."""
        kapanislar = pd.Series([float(m[4]) for m in mum_verileri])
        ema_fast = kapanislar.ewm(span=fast, adjust=False).mean()
        ema_slow = kapanislar.ewm(span=slow, adjust=False).mean()
        macd_line = ema_fast - ema_slow
        signal_line = macd_line.ewm(span=signal, adjust=False).mean()
        histogram = macd_line - signal_line
        return macd_line.iloc[-1], signal_line.iloc[-1], histogram.iloc[-1]

    def stoch_rsi_hesapla(self, mum_verileri, rsi_period=14, stoch_period=14, k_period=3, d_period=3):
        """[YENİ] Hızlı coinde dipten ve tepeden dönüşleri keskin yakalar."""
        kapanislar = pd.Series([float(m[4]) for m in mum_verileri])
        # Önce rsi serisini tamamen çıkarıyoruz
        fark = kapanislar.diff()
        kazanc = fark.clip(lower=0)
        kayip = -fark.clip(upper=0)
        ortalama_kazanc = kazanc.ewm(com=rsi_period - 1, adjust=False).mean()
        ortalama_kayip = kayip.ewm(com=rsi_period - 1, adjust=False).mean()
        rs = ortalama_kazanc / (ortalama_kayip + 1e-10)
        rsi = 100 - (100 / (1 + rs))

        # Rsi üzerinden stochastic hesaplama
        rsi_min = rsi.rolling(window=stoch_period).min()
        rsi_max = rsi.rolling(window=stoch_period).max()
        stoch_rsi = 100 * (rsi - rsi_min) / (rsi_max - rsi_min + 1e-10)

        fast_k = stoch_rsi.rolling(window=k_period).mean()
        fast_d = fast_k.rolling(window=d_period).mean()
        return fast_k.iloc[-1], fast_d.iloc[-1]
