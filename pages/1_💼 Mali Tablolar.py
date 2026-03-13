"""
Mali Tablolar Sayfası
Gelir Tablosu, Bilanço ve Nakit Akışı tablolarını gösterir
"""
import streamlit as st
from utils.borsa_api import BorsaAPI
import pandas as pd
import numpy as np
from utils.ui_components import check_company_selection, render_period_selector

# Sayfa ayarları
st.set_page_config(
    page_title="Mali Tablolar",
    page_icon="💼",
    layout="wide"
)

# API başlatma
if 'api' not in st.session_state:
    st.session_state.api = BorsaAPI()

# Session state - veri periyodu seçimi
if 'data_period' not in st.session_state:
    st.session_state.data_period = 'yearly'  # 'yearly' or 'quarterly'

st.title("💼 Mali Tablolar")
st.markdown("---")

# Şirket seçimi kontrolü (ui_components modülünden)
symbol, company_name = check_company_selection()

if symbol is not None:
    # Veri periyodu seçimi
    period_option, quarterly = render_period_selector([1, 4])
    
    # Session state update mantığı artık render_period_selector içinde yapılıyor
    # Refresh butonu için col2 yerine yeni bir layout kullanılıyor:
    cols = st.columns([1, 4])
    with cols[1]:
        if st.button("🔄 Verileri Yenile", width="content"):
            st.rerun()

    st.markdown("---")

    # Tablo seçimi
    tab1, tab2, tab3 = st.tabs(["📈 Gelir Tablosu", "⚖️ Bilanço", "💰 Nakit Akışı"])

    # Gelir Tablosu
    with tab1:
        st.subheader("Gelir Tablosu")
        with st.spinner("Veriler çekiliyor..."):
            df_gelir = st.session_state.api.get_income_statement(symbol, quarterly)

            if df_gelir is not None and not df_gelir.empty:
                # DataFrame'i kopyala ve index'i unique yap
                df_display = df_gelir.reset_index(drop=False)
                df_display.columns = [str(col) for col in df_display.columns]

                # Binlik ayracı ile formatla (sadece sayısal sütunlar)
                st.dataframe(
                    df_display.style.format(lambda x: '{:,.0f}'.format(x) if isinstance(x, (int, float)) else x),
                    width="stretch",
                    height=600
                )

                # CSV indirme (orijinal DataFrame ile)
                csv = df_gelir.to_csv(encoding='utf-8-sig')
                st.download_button(
                    label="📥 CSV İndir",
                    data=csv,
                    file_name=f"{symbol}_gelir_tablosu_{period_option.lower()}.csv",
                    mime="text/csv"
                )
            else:
                st.error("Gelir tablosu verisi bulunamadı.")

    # Bilanço
    with tab2:
        st.subheader("Bilanço")
        with st.spinner("Veriler çekiliyor..."):
            df_bilanco = st.session_state.api.get_balance_sheet(symbol, quarterly)

            if df_bilanco is not None and not df_bilanco.empty:
                # DataFrame'i kopyala ve index'i unique yap
                df_display = df_bilanco.reset_index(drop=False)
                df_display.columns = [str(col) for col in df_display.columns]

                st.dataframe(
                    df_display.style.format(lambda x: '{:,.0f}'.format(x) if isinstance(x, (int, float)) else x),
                    width="stretch",
                    height=600
                )

                # CSV indirme (orijinal DataFrame ile)
                csv = df_bilanco.to_csv(encoding='utf-8-sig')
                st.download_button(
                    label="📥 CSV İndir",
                    data=csv,
                    file_name=f"{symbol}_bilanco_{period_option.lower()}.csv",
                    mime="text/csv"
                )
            else:
                st.error("Bilanço verisi bulunamadı.")

    # Nakit Akışı
    with tab3:
        st.subheader("Nakit Akış Tablosu")
        with st.spinner("Veriler çekiliyor..."):
            df_nakit = st.session_state.api.get_cash_flow(symbol, quarterly)

            if df_nakit is not None and not df_nakit.empty:
                # DataFrame'i kopyala ve index'i unique yap
                df_display = df_nakit.reset_index(drop=False)
                df_display.columns = [str(col) for col in df_display.columns]

                st.dataframe(
                    df_display.style.format(lambda x: '{:,.0f}'.format(x) if isinstance(x, (int, float)) else x),
                    width="stretch",
                    height=600
                )

                # CSV indirme
                csv = df_nakit.to_csv(encoding='utf-8-sig')
                st.download_button(
                    label="📥 CSV İndir",
                    data=csv,
                    file_name=f"{symbol}_nakit_akisi_{period_option.lower()}.csv",
                    mime="text/csv"
                )
            else:
                st.error("Nakit akış verisi bulunamadı.")

    st.markdown("---")
    st.info(f"""
    💡 **İpucu:**
    - **Yıllık**: Yıllık finansal tabloları gösterir
    - **Çeyreklik**: 3 aylık dönemsel finansal tabloları gösterir
    - Veriler canlı olarak çekilmektedir
    """)
