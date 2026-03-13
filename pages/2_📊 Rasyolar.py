"""
Rasyolar Sayfası
Finansal rasyoları hesaplar ve gösterir
"""
import streamlit as st
from utils.borsa_api import BorsaAPI
from utils.calculators import RatioCalculator
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from utils.ui_components import check_company_selection, render_period_selector

# Sayfa ayarları
st.set_page_config(
    page_title="Rasyolar",
    page_icon="📊",
    layout="wide"
)

# API ve hesaplayıcı başlatma
if 'api' not in st.session_state:
    st.session_state.api = BorsaAPI()

calculator = RatioCalculator()

# Session state - veri periyodu
if 'data_period' not in st.session_state:
    st.session_state.data_period = 'yearly'

st.title("📊 Finansal Rasyolar")
st.markdown("---")

# Şirket seçimi kontrolü (ui_components modülünden)
symbol, company_name = check_company_selection()

if symbol is not None:
    # Veri periyodu seçimi
    period_option, quarterly = render_period_selector()

    st.markdown("---")

    # Verileri çek
    with st.spinner("Finansal veriler çekiliyor..."):
        df_gelir = st.session_state.api.get_income_statement(symbol, quarterly)
        df_bilanco = st.session_state.api.get_balance_sheet(symbol, quarterly)

    if df_gelir is None or df_gelir.empty or df_bilanco is None or df_bilanco.empty:
        st.error("Finansal veriler çekilemedi. Lütfen başka bir şirket deneyin.")
    else:
        # Dönem listesi (sütun isimleri)
        periods = df_gelir.columns.tolist()

        if not periods:
            st.error("Dönem bilgisi bulunamadı.")
        else:
            # Dönem seçimi
            col1, col2 = st.columns([1, 3])
            with col1:
                selected_period = st.selectbox("Dönem Seçin:", periods)

            st.markdown("---")

            # Seçili dönem için rasyoları hesapla
            ratios = calculator.calculate_all_ratios(
                df_gelir, df_bilanco, selected_period
            )

            # Rasyoları göster
            st.subheader(f"📈 {selected_period} Dönemi Finansal Rasyolar")

            # Metrik kartları
            col1, col2, col3, col4, col5 = st.columns(5)

            metric_names = {
                'Net Kar Marjı': '%',
                'ROE': '%',
                'ROA': '%',
                'Cari Oran': 'x',
                'Borç/Özsermaye': 'x'
            }

            for idx, (key, unit) in enumerate(metric_names.items()):
                col = [col1, col2, col3, col4, col5][idx % 5]
                value = ratios.get(key, 0)
                col.metric(
                    key,
                    f"{value}{unit}",
                    help="Finansal rasyo"
                )

            st.markdown("---")

            # Detaylı tablo
            st.subheader("📋 Rasyo Detayları")

            ratio_details = {
                'Rasyo': [],
                'Değer': [],
                'Açıklama': []
            }

            descriptions = {
                'Net Kar Marjı': 'Şirketin her bir TL satışından ne kadar kar ettiğini gösterir',
                'ROE': 'Özsermayenin ne kadar kar ettiğini gösterir (Yüksek = İyi)',
                'ROA': 'Toplam varlıkların ne kadar kar ettiğini gösterir',
                'Cari Oran': 'Kısa vadeli borçların ödenme yeteneğini gösterir (İdeal: >1.5)',
                'Borç/Özsermaye': 'Borçların özsermayeye oranını gösterir (Düşük = Daha güvenli)'
            }

            for key, value in ratios.items():
                ratio_details['Rasyo'].append(key)
                ratio_details['Değer'].append(f"{value}")
                ratio_details['Açıklama'].append(descriptions.get(key, '-'))

            df_ratios = pd.DataFrame(ratio_details)
            st.dataframe(df_ratios, width="stretch", hide_index=True)

            st.markdown("---")

            # Grafikler
            st.subheader("📊 Grafiksel Gösterim")

            # Tüm dönemler için rasyoları hesapla
            all_ratios = []
            for period in periods[:6]:  # Son 6 dönem
                period_ratios = calculator.calculate_all_ratios(
                    df_gelir, df_bilanco, period
                )
                period_ratios['Dönem'] = period
                all_ratios.append(period_ratios)

            df_all_ratios = pd.DataFrame(all_ratios)

            # Grafik tipi seçimi
            chart_type = st.selectbox(
                "Grafik Tipi:",
                ["Çizgi Grafik", "Bar Grafik", "Radar"]
            )

            # Rasyo seçimi
            numeric_ratios = [col for col in df_all_ratios.columns if col != 'Dönem']
            selected_ratios = st.multiselect(
                "Gösterilecek Rasyolar:",
                numeric_ratios,
                default=['Net Kar Marjı', 'ROE', 'Cari Oran']
            )

            if selected_ratios:
                # Grafik oluştur
                if chart_type == "Çizgi Grafik":
                    fig = go.Figure()

                    for ratio in selected_ratios:
                        fig.add_trace(go.Scatter(
                            x=df_all_ratios['Dönem'],
                            y=df_all_ratios[ratio],
                            mode='lines+markers',
                            name=ratio,
                            line=dict(width=2)
                        ))

                    fig.update_layout(
                        title="Rasyo Değişimi (Zaman Serisi)",
                        xaxis_title="Dönem",
                        yaxis_title="Değer",
                        hovermode='x unified',
                        height=500
                    )

                elif chart_type == "Bar Grafik":
                    fig = go.Figure()

                    for ratio in selected_ratios:
                        fig.add_trace(go.Bar(
                            x=df_all_ratios['Dönem'],
                            y=df_all_ratios[ratio],
                            name=ratio
                        ))

                    fig.update_layout(
                        title="Rasyo Karşılaştırması",
                        xaxis_title="Dönem",
                        yaxis_title="Değer",
                        barmode='group',
                        height=500
                    )

                else:  # Radar
                    fig = go.Figure()

                    for idx, period in enumerate(df_all_ratios['Dönem'][:3]):  # Son 3 dönem
                        values = [df_all_ratios.loc[idx, r] if pd.notna(df_all_ratios.loc[idx, r]) else 0 for r in selected_ratios]
                        fig.add_trace(go.Scatterpolar(
                            r=values,
                            theta=selected_ratios,
                            fill='toself',
                            name=period
                        ))

                    fig.update_layout(
                        polar=dict(
                            radialaxis=dict(
                                visible=True,
                                range=[0, max([df_all_ratios[r].max() for r in selected_ratios]) * 1.2]
                            )
                        ),
                        title="Radyo Grafik (Son 3 Dönem)",
                        height=500
                    )

                st.plotly_chart(fig, width="stretch")

            st.markdown("---")
            st.info(f"""
            💡 **İpucu:**
            - **Yıllık**: Yıllık rasyolar gösterir
            - **Çeyreklik**: 3 aylık dönemsel rasyolar gösterir
            - Rasyolar finansal tablolardan otomatik hesaplanır
            """)
