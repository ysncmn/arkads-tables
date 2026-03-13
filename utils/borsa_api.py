"""
Finansal Veri API Wrapper
Şirket verilerini çekmek için kullanılır
"""
import borsapy
import pandas as pd
from datetime import datetime
import streamlit as st


class BorsaAPI:
    """Finansal Veri API wrapper sınıfı"""

    def __init__(self):
        """API başlatma"""
        pass

    @st.cache_data(ttl=3600)  # 1 saat cache
    def search_company(_self, keyword: str) -> list:
        """
        Şirket arama

        Args:
            keyword: Aranacak şirket adı veya sembolü

        Returns:
            Bulunan şirketlerin listesi
        """
        try:
            results = borsapy.search_companies(keyword)

            if results is not None and len(results) > 0:
                # Sonuçları uygun formata çevir
                companies = []
                for _, row in results.iterrows():
                    companies.append({
                        'symbol': row.get('ticker', row.get('symbol', '')),
                        'name': row.get('name', ''),
                        'sector': row.get('sector', row.get('city', ''))
                    })
                return companies
            return []
        except Exception as e:
            print(f"Arama hatası: {e}")
            return []

    def get_ticker(self, symbol: str):
        """
        Ticker nesnesi oluştur

        Args:
            symbol: Şirket sembolü

        Returns:
            Ticker nesnesi
        """
        try:
            return borsapy.Ticker(symbol)
        except Exception as e:
            print(f"Ticker oluşturma hatası: {e}")
            return None

    def get_company_info(self, symbol: str) -> dict:
        """
        Şirket genel bilgilerini getir

        Args:
            symbol: Şirket sembolü (örn: 'THYAO')

        Returns:
            Şirket bilgileri
        """
        try:
            ticker = self.get_ticker(symbol)
            if ticker and hasattr(ticker, 'info'):
                return ticker.info
            return {}
        except Exception as e:
            print(f"Şirket bilgisi hatası: {e}")
            return {}

    def _filter_income_stmt(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        DataFrame'den sadece gelir tablosu kalemlerini filtrele

        Args:
            df: Tam finansal veri DataFrame'i

        Returns:
            Sadece gelir tablosu kalemleri
        """
        if df is None or df.empty:
            return pd.DataFrame()

        # Gelir tablosu kalemleri - anahtar kelimeler
        income_keywords = [
            'Satış Gelirleri',
            'Satışların Maliyeti',
            'Brüt Kar',
            'Faaliyet Karı',
            'Pazarlama',
            'Genel Yönetim',
            'Faaliyet Gelirleri',
            'Faaliyet Giderleri',
            'Net Faaliyet Kar',
            'Yatırım Faaliyetleri',
            'Finansman Gelirleri',
            'Finansman Giderleri',
            'Vergi Öncesi',
            'SÜRDÜRÜLEN FAALİYETLER',
            'Dönem Net Kar',
            'Amortisman',
            'Yurtiçi Satışlar',
            'Yurtdışı Satışlar',
            'Dönem Karı Vergi',
            'Kardan Ayrılan',
            'Geçmiş Yıllar Kar',
            'Faaliyet Kârı'
        ]

        # Kalemleri filtrele
        mask = df.index.to_series().str.contains('|'.join(income_keywords), case=False, na=False)
        return df[mask]

    def _filter_balance_sheet(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        DataFrame'den sadece bilanço kalemlerini filtrele

        Args:
            df: Tam finansal veri DataFrame'i

        Returns:
            Sadece bilanço kalemleri
        """
        if df is None or df.empty:
            return pd.DataFrame()

        # Bilanço kalemleri - anahtar kelimeler
        balance_keywords = [
            'Dönen Varlıklar',
            'Duran Varlıklar',
            'TOPLAM VARLIKLAR',
            'Kısa Vadeli Yükümlülükler',
            'Uzun Vadeli Yükümlülükler',
            'Özkaynaklar',
            'Ana Ortaklığa Ait',
            'Sermaye',
            'Hisse Senedi',
            'Yabancı Para',
            'Kardan Ayrılan',
            'Geçmiş Yıllar',
            'Azınlık Payları'
        ]

        # Kalemleri filtrele
        mask = df.index.to_series().str.contains('|'.join(balance_keywords), case=False, na=False)
        return df[mask]

    def _filter_cashflow(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        DataFrame'den sadece nakit akışı kalemlerini filtrele

        Args:
            df: Tam finansal veri DataFrame'i

        Returns:
            Sadece nakit akışı kalemleri
        """
        if df is None or df.empty:
            return pd.DataFrame()

        # Nakit akışı kalemleri - anahtar kelimeler
        cashflow_keywords = [
            'İşletme Faaliyetlerinden',
            'Yatırım Faaliyetlerinden',
            'Finansman Faaliyetlerden',
            'Serbest Nakit Akış',
            'Nakit',
            'Kasa',
            'Dönem Başı Nakit',
            'Dönem Sonu Nakit',
            'Nakit ve Benzerlerindeki',
            'Yab. Para',
            'Finansal Borçlardaki',
            'Temettü',
            'Sabit Sermaye'
        ]

        # Kalemleri filtrele
        mask = df.index.to_series().str.contains('|'.join(cashflow_keywords), case=False, na=False)
        return df[mask]

    @st.cache_data(ttl=1800)  # 30 dakika cache (finansal veriler)
    def get_income_statement(_self, symbol: str, quarterly: bool = False) -> pd.DataFrame:
        """
        Gelir tablosunu getir

        Args:
            symbol: Şirket sembolü
            quarterly: Çeyreklik veri mi? (False = yıllık)

        Returns:
            DataFrame (yıllar sütun, kalemler satır)
        """
        try:
            ticker = _self.get_ticker(symbol)
            if ticker:
                # Veriyi al (tüm finansal veriler)
                if quarterly:
                    df = ticker.quarterly_income_stmt
                else:
                    df = ticker.income_stmt

                if df is not None and not df.empty:
                    # Gelir tablosu kalemlerini filtrele
                    return _self._filter_income_stmt(df)
            return pd.DataFrame()
        except Exception as e:
            print(f"Gelir tablosu hatası: {e}")
            return pd.DataFrame()

    @st.cache_data(ttl=1800)  # 30 dakika cache
    def get_balance_sheet(_self, symbol: str, quarterly: bool = False) -> pd.DataFrame:
        """
        Bilanço tablosunu getir

        Args:
            symbol: Şirket sembolü
            quarterly: Çeyreklik veri mi? (False = yıllık)

        Returns:
            DataFrame (yıllar sütun, kalemler satır)
        """
        try:
            ticker = _self.get_ticker(symbol)
            if ticker:
                # Veriyi al (tüm finansal veriler)
                if quarterly:
                    df = ticker.quarterly_balance_sheet
                else:
                    df = ticker.balance_sheet

                if df is not None and not df.empty:
                    # Bilanço kalemlerini filtrele
                    return _self._filter_balance_sheet(df)
            return pd.DataFrame()
        except Exception as e:
            print(f"Bilanço hatası: {e}")
            return pd.DataFrame()

    @st.cache_data(ttl=1800)  # 30 dakika cache
    def get_cash_flow(_self, symbol: str, quarterly: bool = False) -> pd.DataFrame:
        """
        Nakit akış tablosunu getir

        Args:
            symbol: Şirket sembolü
            quarterly: Çeyreklik veri mi? (False = yıllık)

        Returns:
            DataFrame (yıllar sütun, kalemler satır)
        """
        try:
            ticker = _self.get_ticker(symbol)
            if ticker:
                # Veriyi al (tüm finansal veriler)
                if quarterly:
                    df = ticker.quarterly_cashflow
                else:
                    df = ticker.cashflow

                if df is not None and not df.empty:
                    # Nakit akışı kalemlerini filtrele
                    return _self._filter_cashflow(df)
            return pd.DataFrame()
        except Exception as e:
            print(f"Nakit akışı hatası: {e}")
            return pd.DataFrame()

    def get_financial_statements(self, symbol: str, quarterly: bool = False) -> dict:
        """
        Tüm finansal tabloları getir

        Args:
            symbol: Şirket sembolü
            quarterly: Çeyreklik veri mi? (False = yıllık)

        Returns:
            Finansal tablolar (Bilanço, Gelir Tablosu, Nakit Akışı)
        """
        statements = {}

        try:
            # Gelir Tablosu
            gelir_df = self.get_income_statement(symbol, quarterly)
            if gelir_df is not None and not gelir_df.empty:
                statements['gelir'] = gelir_df

            # Bilanço
            bilanco_df = self.get_balance_sheet(symbol, quarterly)
            if bilanco_df is not None and not bilanco_df.empty:
                statements['bilanco'] = bilanco_df

            # Nakit Akışı
            nakit_df = self.get_cash_flow(symbol, quarterly)
            if nakit_df is not None and not nakit_df.empty:
                statements['nakit'] = nakit_df

        except Exception as e:
            print(f"Finansal tablo hatası: {e}")

        return statements

    @st.cache_data(ttl=600)  # 10 dakika cache (ham veri)
    def get_raw_financial_data(_self, symbol: str, quarterly: bool = False) -> dict:
        """
        FİLTRELENMİŞ tüm finansal verileri getir (Özel rasyolar için)

        Args:
            symbol: Şirket sembolü
            quarterly: Çeyreklik veri mi? (False = yıllık)

        Returns:
            Tüm finansal veriler (filtreleme yok)
        """
        raw_data = {}

        try:
            ticker = _self.get_ticker(symbol)
            if ticker:
                # Veriyi al (filtreleme YOK)
                if quarterly:
                    df = ticker.quarterly_income_stmt
                else:
                    df = ticker.income_stmt

                if df is not None and not df.empty:
                    raw_data['all'] = df

        except Exception as e:
            print(f"Ham veri hatası: {e}")

        return raw_data
