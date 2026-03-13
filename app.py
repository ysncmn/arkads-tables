"""
Arkad's Tables - Ana Sayfa
Borsada şirketlerin finansal analizini yapar
"""
import streamlit as st
import warnings
warnings.filterwarnings('ignore')
from utils.borsa_api import BorsaAPI
import pandas as pd

# Sayfa ayarları
st.set_page_config(
    page_title="Ana Sayfa",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.8rem;
        color: #555;
        text-align: center;
        margin-bottom: 1.5rem;
        font-weight: 500;
    }
</style>
""", unsafe_allow_html=True)

# Başlık
st.markdown('<h1 class="main-header">Arkad\'s Tables</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Arkad\'s Suite Financial Tables Module</p>', unsafe_allow_html=True)

st.markdown("---")

# Session state başlatma
if 'api' not in st.session_state:
    st.session_state.api = BorsaAPI()
if 'selected_company' not in st.session_state:
    st.session_state.selected_company = None
if 'company_symbol' not in st.session_state:
    st.session_state.company_symbol = None
if 'search_results' not in st.session_state:
    st.session_state.search_results = []

# Sidebar
with st.sidebar:
    st.markdown("# Ana Sayfa")
    st.markdown("---")
    st.header("🔍 Şirket Ara")

    # Şirket arama inputu
    search_query = st.text_input(
        "Şirket adı veya sembol girin:",
        placeholder="Örn: THYAO, Turkcell, Garanti...",
        help="Şirket adını veya BIST kodunu girin"
    )

    # Ara butonu
    if st.button("🔎 Ara", width="stretch"):
        if search_query:
            with st.spinner("Aranıyor..."):
                results = st.session_state.api.search_company(search_query)
                st.session_state.search_results = results
                st.rerun()
        else:
            st.warning("Lütfen bir arama terimi girin.")

    # Arama sonuçlarını göster
    if st.session_state.search_results:
        results = st.session_state.search_results

        if results:
            st.success(f"{len(results)} şirket bulundu!")

            # Sonuçları göster
            for company in results[:5]:  # İlk 5 sonuç
                symbol = company.get('symbol', company.get('code', ''))
                name = company.get('name', company.get('title', ''))

                if symbol and name:
                    if st.button(f"📌 {symbol} - {name}", key=f"select_{symbol}", width="stretch"):
                        st.session_state.selected_company = name
                        st.session_state.company_symbol = symbol
                        st.session_state.search_results = []  # Sonuçları temizle
                        st.rerun()
        else:
            st.warning("Şirket bulunamadı. Lütfen farklı bir arama deneyin.")
            st.session_state.search_results = []

    st.markdown("---")

    # Seçili şirket bilgisi
    if st.session_state.selected_company:
        st.success(f"**Seçili Şirket:**\n\n{st.session_state.selected_company}\n({st.session_state.company_symbol})")

        if st.button("🗑️ Temizle", width="stretch"):
            st.session_state.selected_company = None
            st.session_state.company_symbol = None
            st.session_state.search_results = []
            st.rerun()

# Ana içerik
# Kullanıcı kılavuzu
st.header("📖 Nasıl Kullanılır?")

st.markdown("""
### 1️⃣ Şirket Seçin
- Sol menüden şirket adı veya BIST kodu girin (örn: THYAO, AKBNK, KCHOL)
- Arama sonuçlarından şirketi seçin

### 2️⃣ Finansal Tablolar
- **Gelir Tablosu**: Şirketin gelir ve gider kalemleri
- **Bilanço**: Varlık ve kaynak yapısı
- **Nakit Akışı**: Nakit giriş-çıkışları

### 3️⃣ Rasyo Analizi
- **PD/DD**: Fiyat/Defter Değeri oranı
- **FAVÖK**: Faaliyet Karı
- **ROE/ROA**: Karlılık oranları
- **Likitlik**: Cari oran

### 4️⃣ Özel Rasyo Oluştur
- Kendi finansal metriklerinizi oluşturun
- İstediğiniz kalemleri birbirlerine bölün
- Grafiklerle görselleştirin
""")

st.markdown("---")

# Örnek şirketler
st.header("🎯 Örnek Şirketler")

example_companies = [
    {"symbol": "THYAO", "name": "Türk Hava Yolları"},
    {"symbol": "AKBNK", "name": "Akbank"},
    {"symbol": "KCHOL", "name": "Koç Holding"},
    {"symbol": "SAHOL", "name": "Sabancı Holding"},
    {"symbol": "TUPRS", "name": "Tüpraş"},
]

cols = st.columns(5)
for idx, company in enumerate(example_companies):
    with cols[idx]:
        if st.button(company['symbol'], key=f"example_{company['symbol']}", width="stretch"):
            st.session_state.selected_company = company['name']
            st.session_state.company_symbol = company['symbol']
            st.session_state.search_results = []
            st.rerun()

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666;'>
    <p>Arkad's Suite Financial Tables Module © 2026</p>
    <p>Yatırım tavsiyesi değildir.</p>
</div>
""", unsafe_allow_html=True)
