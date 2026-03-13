"""
Özel Rasyolar Sayfası
Kullanıcının kendi rasyolarını oluşturmasına izin verir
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
    page_title="Özel Rasyolar",
    page_icon="🎯",
    layout="wide"
)

# API ve hesaplayıcı başlatma
if 'api' not in st.session_state:
    st.session_state.api = BorsaAPI()

calculator = RatioCalculator()

# Custom ratio için session state
if 'custom_ratios' not in st.session_state:
    st.session_state.custom_ratios = []

# Session state - veri periyodu
if 'data_period' not in st.session_state:
    st.session_state.data_period = 'yearly'

st.title("🎯 Özel Rasyo Oluşturucu")
st.markdown("---")

st.markdown("""
Burada kendi finansal metriklerinizi oluşturabilirsiniz. İstediğiniz iki kalemi seçerek
birbirlerine bölüp özel rasyolar hesaplayabilirsiniz.

**Örnekler:**
- Dönemlik Satışlar / Dönemlik Yatırım Harcamaları
- FAVÖK / Toplam Varlıklar
- Nakit ve Nakit Benzerleri / Kısa Vadeli Yükümlülükler
""")

st.markdown("---")

# Şirket seçimi kontrolü (ui_components modülünden)
symbol, company_name = check_company_selection()

if symbol is not None:
    # Veri periyodu seçimi
    period_option, quarterly = render_period_selector()

    st.markdown("---")

    # Verileri çek
    with st.spinner("Finansal veriler çekiliyor..."):
        # TÜM finansal kalemleri çek (filtreleme yok)
        raw_data = st.session_state.api.get_raw_financial_data(symbol, quarterly)
        df_all = raw_data.get('all', pd.DataFrame())

    if df_all is None or df_all.empty:
        st.error("Finansal veriler çekilemedi.")
    else:
        # Dönem listesi
        periods = df_all.columns.tolist()
        periods = sorted(periods, reverse=True)

        # Tüm kalemleri birleştir (filtrelenmemiş ham veri)
        all_items = {}

        # Tüm kalemleri listele
        for item in df_all.index.tolist():
            all_items[item] = ('all', df_all, item)

        # Yeni rasyo oluşturma formu
        st.subheader("➕ Yeni Özel Rasyo Oluştur")

        col1, col2, col3 = st.columns([3, 3, 1])

        with col1:
            # Pay (Bölünen)
            numerator = st.selectbox(
                "Pay (Bölünen) - Üstteki değer:",
                options=list(all_items.keys()),
                key="numerator_select"
            )

        with col2:
            # Payda (Bölen)
            denominator = st.selectbox(
                "Payda (Bölen) - Altaki değer:",
                options=list(all_items.keys()),
                key="denominator_select"
            )

        with col3:
            # Rasyo adı
            ratio_name = st.text_input(
                "Rasyo Adı:",
                value="Özel Rasyo",
                key="ratio_name_input"
            )

        col1, col2, col3 = st.columns(3)

        with col1:
            create_btn = st.button("🔨 Rasyo Oluştur", width="stretch", type="primary")

        with col2:
            if st.session_state.custom_ratios:
                clear_btn = st.button("🗑️ Tümünü Temizle", width="stretch")
                if clear_btn:
                    st.session_state.custom_ratios = []
                    st.rerun()

        # Rasyo oluştur
        if create_btn:
            if numerator == denominator:
                st.error("⚠️ Pay ve Payda aynı kalem olamaz!")
            else:
                # Rasyoyu kaydet
                st.session_state.custom_ratios.append({
                    'name': ratio_name,
                    'numerator': numerator,
                    'denominator': denominator,
                    'numerator_item': numerator,
                    'denominator_item': denominator
                })
                st.success(f"✅ '{ratio_name}' rasyosu oluşturuldu!")
                st.rerun()

        st.markdown("---")

        # Oluşturulan rasyoları göster
        if st.session_state.custom_ratios:
            st.subheader("📋 Oluşturduğunuz Rasyolar")

            # Rasyo listesi
            for idx, ratio in enumerate(st.session_state.custom_ratios):
                with st.expander(f"📊 {ratio['name']}"):
                    col1, col2, col3 = st.columns([3, 3, 1])

                    with col1:
                        st.write(f"**Pay (Bölünen):** {ratio['numerator']}")

                    with col2:
                        st.write(f"**Payda (Bölen):** {ratio['denominator']}")

                    with col3:
                        if st.button("🗑️", key=f"delete_{idx}"):
                            st.session_state.custom_ratios.pop(idx)
                            st.rerun()

            st.markdown("---")

            # Hesapla ve göster
            st.subheader("📈 Rasyo Değerleri ve Grafikler")

            # Dönem seçimi
            selected_periods = st.multiselect(
                "Dönem Seçin:",
                periods,
                default=periods[:5]
            )

            if selected_periods:
                # Rasyo değerlerini hesapla
                ratio_results = []

                for period in selected_periods:
                    result = {'Dönem': period}

                    for ratio in st.session_state.custom_ratios:
                        # Pay değerini al
                        num_item = ratio['numerator_item']
                        num_value = calculator.get_value_from_dataframe(df_all, period, num_item)

                        # Payda değerini al
                        den_item = ratio['denominator_item']
                        den_value = calculator.get_value_from_dataframe(df_all, period, den_item)

                        # Rasyoyu hesapla
                        if den_value != 0:
                            ratio_value = num_value / den_value
                        else:
                            ratio_value = 0

                        result[ratio['name']] = ratio_value

                    ratio_results.append(result)

                df_results = pd.DataFrame(ratio_results)

                # Tabloyu göster (binlik ayracı ile)
                st.dataframe(
                    df_results.style.format(lambda x: '{:,.2f}'.format(x) if isinstance(x, (int, float)) else x),
                    width="stretch",
                    hide_index=True
                )

                # Grafik tipi seçimi
                st.markdown("---")
                st.subheader("📊 Grafik Gösterimi")

                chart_type = st.selectbox(
                    "Grafik Tipi:",
                    ["Çizgi Grafik", "Bar Grafik", "Isı Haritası"]
                )

                # Çizgi Grafik
                if chart_type == "Çizgi Grafik":
                    fig = go.Figure()

                    for ratio in st.session_state.custom_ratios:
                        fig.add_trace(go.Scatter(
                            x=df_results['Dönem'],
                            y=df_results[ratio['name']],
                            mode='lines+markers',
                            name=ratio['name'],
                            line=dict(width=2)
                        ))

                    fig.update_layout(
                        title="Özel Rasyo Değişimi",
                        xaxis_title="Dönem",
                        yaxis_title="Değer",
                        hovermode='x unified',
                        height=500
                    )

                # Bar Grafik
                elif chart_type == "Bar Grafik":
                    fig = go.Figure()

                    for ratio in st.session_state.custom_ratios:
                        fig.add_trace(go.Bar(
                            x=df_results['Dönem'],
                            y=df_results[ratio['name']],
                            name=ratio['name']
                        ))

                    fig.update_layout(
                        title="Özel Rasyo Karşılaştırması",
                        xaxis_title="Dönem",
                        yaxis_title="Değer",
                        barmode='group',
                        height=500
                    )

                # Isı Haritası
                else:
                    # Isı haritası için veriyi hazırla
                    df_heatmap = df_results.set_index('Dönem').T

                    fig = go.Figure(data=go.Heatmap(
                        z=df_heatmap.values,
                        x=df_heatmap.columns,
                        y=df_heatmap.index,
                        colorscale='RdYlGn',
                        hoverongaps=False
                    ))

                    fig.update_layout(
                        title="Özel Rasyo Isı Haritası",
                        xaxis_title="Dönem",
                        yaxis_title="Rasyo",
                        height=500
                    )

                st.plotly_chart(fig, width="stretch")

                # CSV indirme
                csv = df_results.to_csv(encoding='utf-8-sig')
                st.download_button(
                    label="📥 Verileri İndir (CSV)",
                    data=csv,
                    file_name=f"{symbol}_ozel_rasyolar_{period_option.lower()}.csv",
                    mime="text/csv"
                )

        else:
            st.info("👆 Henüz özel rasyo oluşturmadınız. Yukarıdan formu doldurarak ilk rasyonuzu oluşturun!")

        st.markdown("---")
        st.info(f"""
        💡 **İpucu:**
        - **Yıllık**: Yıllık finansal veriler kullanılır
        - **Çeyreklik**: 3 aylık dönemsel finansal veriler kullanılır
        - Oluşturduğunuz rasyoları grafiklerle görselleştirebilirsiniz
        """)
