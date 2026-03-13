"""
Finansal rasyo hesaplama modülü
"""
import pandas as pd
from typing import Dict, List, Union


class RatioCalculator:
    """Finansal rasyo hesaplama sınıfı"""

    @staticmethod
    def get_value_from_dataframe(df: pd.DataFrame, period: str, item: str) -> float:
        """
        DataFrame'den verilen dönem ve kalemden değeri al

        Args:
            df: Finansal veri DataFrame'i (satır = kalemler, sütun = yıllar)
            period: Dönem (örn: '2024', '2023', '2024Q1')
            item: Kalemi adı

        Returns:
            Değer (float), bulunamazsa 0
        """
        try:
            if df is None or df.empty:
                return 0

            # Hem index hem sütunlarda ara
            if item in df.index and period in df.columns:
                value = df.loc[item, period]
                if pd.notna(value):
                    return float(value)

            return 0
        except:
            return 0

    @staticmethod
    def pd_dd_ratio(hisse_fiyati: float, pd_dd: float) -> Dict[str, float]:
        """
        PD/DD Oranı

        Args:
            hisse_fiyati: Hisse başı fiyat
            pd_dd: Hisse başı defter değeri

        Returns:
            PD/DD oranı
        """
        if pd_dd == 0:
            return {'PD/DD': 0}
        return {'PD/DD': round(hisse_fiyati / pd_dd, 2)}

    @staticmethod
    def favok(favok: float, pd_dd: float) -> Dict[str, float]:
        """
        FAVÖK/DD Oranı

        Args:
            favok: Hisse başı FAVÖK
            pd_dd: Hisse başı defter değeri

        Returns:
            FAVÖK/DD oranı
        """
        if pd_dd == 0:
            return {'FAVÖK/DD': 0}
        return {'FAVÖK/DD': round(favok / pd_dd, 2)}

    @staticmethod
    def net_profit_margin(net_kar: float, satis: float) -> Dict[str, float]:
        """
        Net Kar Marjı

        Args:
            net_kar: Net kar
            satis: Net satış

        Returns:
            Net kar marjı (%)
        """
        if satis == 0:
            return {'Net Kar Marjı': 0}
        return {'Net Kar Marjı': round((net_kar / satis) * 100, 2)}

    @staticmethod
    def roe(ozkaynak: float, net_kar: float) -> Dict[str, float]:
        """
        Özsermaye Karlılığı (ROE)

        Args:
            ozkaynak: Özsermaye toplamı
            net_kar: Net kar

        Returns:
            ROE (%)
        """
        if ozkaynak == 0:
            return {'ROE': 0}
        return {'ROE': round((net_kar / ozkaynak) * 100, 2)}

    @staticmethod
    def roa(toplam_varlik: float, net_kar: float) -> Dict[str, float]:
        """
        Aktif Karlılığı (ROA)

        Args:
            toplam_varlik: Toplam varlıklar
            net_kar: Net kar

        Returns:
            ROA (%)
        """
        if toplam_varlik == 0:
            return {'ROA': 0}
        return {'ROA': round((net_kar / toplam_varlik) * 100, 2)}

    @staticmethod
    def current_ratio(donen_varliklar: float, kisa_vadeli_yukumlulukler: float) -> Dict[str, float]:
        """
        Cari Oran (Likitlik)

        Args:
            donen_varliklar: Dönen varlıklar
            kisa_vadeli_yukumlulukler: Kısa vadeli yükümlülükler

        Returns:
            Cari oran
        """
        if kisa_vadeli_yukumlulukler == 0:
            return {'Cari Oran': 0}
        return {'Cari Oran': round(donen_varliklar / kisa_vadeli_yukumlulukler, 2)}

    @staticmethod
    def debt_to_equity(toplam_yukumluluk: float, ozkaynak: float) -> Dict[str, float]:
        """
        Borç/Eşsermaye Oranı

        Args:
            toplam_yukumluluk: Toplam yükümlülükler
            ozkaynak: Özsermaye

        Returns:
            Borç/Özsermaye oranı
        """
        if ozkaynak == 0:
            return {'Borç/Özsermaye': 0}
        return {'Borç/Özsermaye': round(toplam_yukumluluk / ozkaynak, 2)}

    @staticmethod
    def custom_ratio(numarator: float, pay: float, ratio_name: str = "Özel Rasyo") -> Dict[str, float]:
        """
        Kullanıcı tanımlı rasyo

        Args:
            numarator: Pay (bölünen)
            pay: Payda (bölen)
            ratio_name: Rasyo adı

        Returns:
            Özel rasyo değeri
        """
        if pay == 0:
            return {ratio_name: 0}
        return {ratio_name: round(numarator / pay, 2)}

    def calculate_all_ratios(self, df_gelir: pd.DataFrame, df_bilanco: pd.DataFrame,
                            period: str, hisse_fiyati: float = 0, pd_dd_value: float = 0) -> Dict[str, float]:
        """
        Belirli bir dönem için tüm temel rasyoları hesapla

        Args:
            df_gelir: Gelir tablosu DataFrame'i
            df_bilanco: Bilanço DataFrame'i
            period: Dönem
            hisse_fiyati: Hisse fiyatı (opsiyonel)
            pd_dd_value: Hisse başı defter değeri (opsiyonel)

        Returns:
            Tüm hesaplanan rasyolar
        """
        ratios = {}

        # Gelir tablosundan değerler - çeşitli olabilecek isimleri dene
        net_kar = self.get_value_from_dataframe(df_gelir, period, 'Dönem Net Kar/Zararı')
        if net_kar == 0:
            net_kar = self.get_value_from_dataframe(df_gelir, period, 'SÜRDÜRÜLEN FAALİYETLER DÖNEM KARI/ZARARI')

        satis = self.get_value_from_dataframe(df_gelir, period, 'Satış Gelirleri')
        if satis == 0:
            satis = self.get_value_from_dataframe(df_gelir, period, 'Yurtiçi Satışlar')
            satis += self.get_value_from_dataframe(df_gelir, period, 'Yurtdışı Satışlar')

        # Bilançodan değerler
        ozkaynak = self.get_value_from_dataframe(df_bilanco, period, 'Özkaynaklar')
        toplam_varlik = self.get_value_from_dataframe(df_bilanco, period, 'TOPLAM VARLIKLAR')
        donen_varliklar = self.get_value_from_dataframe(df_bilanco, period, 'Dönen Varlıklar')
        kisa_vadeli_yukumlulukler = self.get_value_from_dataframe(df_bilanco, period, 'Kısa Vadeli Yükümlülükler')
        toplam_yukumluluk = (
            self.get_value_from_dataframe(df_bilanco, period, 'Kısa Vadeli Yükümlülükler') +
            self.get_value_from_dataframe(df_bilanco, period, 'Uzun Vadeli Yükümlülükler')
        )

        # Rasyoları hesapla
        ratios.update(self.net_profit_margin(net_kar, satis))
        ratios.update(self.roe(ozkaynak, net_kar))
        ratios.update(self.roa(toplam_varlik, net_kar))
        ratios.update(self.current_ratio(donen_varliklar, kisa_vadeli_yukumlulukler))
        ratios.update(self.debt_to_equity(toplam_yukumluluk, ozkaynak))

        if hisse_fiyati > 0 and pd_dd_value > 0:
            ratios.update(self.pd_dd_ratio(hisse_fiyati, pd_dd_value))

        return ratios
