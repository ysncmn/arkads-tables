"""
Ortak UI Bileşenleri Modülü
Sayfalarda tekrar eden arayüz kodlarını merkezileştirir.
"""
import streamlit as st
from typing import Tuple, Optional


def check_company_selection() -> Tuple[Optional[str], Optional[str]]:
    """
    Kullanıcının ana sayfadan bir şirket seçip seçmediğini kontrol eder
    ve seçiliyse UI'da şirket başlığını gösterir.

    Returns:
        (symbol, company_name) tuple, eğer seçilmemişse (None, None) döner.
    """
    if st.session_state.get('company_symbol') is None:
        st.warning("⚠️ Lütfen ana sayfadan bir şirket seçin.")
        st.info("👆 Sol menüden şirket arayabilir veya örnek şirketleri seçebilirsiniz.")
        return None, None
    
    symbol = st.session_state.company_symbol
    company_name = st.session_state.selected_company

    st.header(f"📊 {company_name} ({symbol})")
    st.markdown("---")
    
    return symbol, company_name


def render_period_selector(col_ratio: list = [1, 3]) -> Tuple[str, bool]:
    """
    Yıllık / Çeyreklik veri periyodu seçim radyosunu çizer.
    
    Args:
        col_ratio: Sütun genişlik oranları (örn: [1, 3])
        
    Returns:
        (period_option, is_quarterly) tuple döner. 
        örn: ("Yıllık", False) veya ("Çeyreklik", True)
    """
    # Session state kontrolü (eğer ilk defa geliniyorsa)
    if 'data_period' not in st.session_state:
        st.session_state.data_period = 'yearly'
        
    cols = st.columns(col_ratio)
    
    with cols[0]:
        period_option = st.radio(
            "Veri Periyodu:",
            options=["Yıllık", "Çeyreklik"],
            horizontal=True,
            index=0 if st.session_state.data_period == 'yearly' else 1
        )

        # Durumu session state'e kaydet
        if period_option == "Yıllık":
            st.session_state.data_period = 'yearly'
            is_quarterly = False
        else:
            st.session_state.data_period = 'quarterly'
            is_quarterly = True
            
    return period_option, is_quarterly
