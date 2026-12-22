import streamlit as st

from gallery_agent.ui.theme import (
    initialize_theme,
    apply_theme
)

from gallery_agent.ui.sidebar import render_sidebar

from gallery_agent.ui.pages.home import render_home
from gallery_agent.ui.pages.gallery import render_gallery
from gallery_agent.ui.pages.albums import render_albums
from gallery_agent.ui.pages.operations import render_operations
from gallery_agent.ui.pages.settings import render_settings


def run_app():
    """Streamlit uygulamasını çalıştırır."""

    st.set_page_config(
        page_title="Akıllı Galeri Yönetim Ajanı",
        page_icon="🖼️",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    initialize_theme()
    apply_theme()

    selected_page, search_query = render_sidebar()

    # Sayfaya göre içerik göster
    page_functions = {
        "Anasayfa": render_home,
        "Galeri": render_gallery,
        "Albümler": render_albums,
        "İşlemler": render_operations,
        "Ayarlar": render_settings
    }

    page_functions[selected_page]()

    # Arama henüz veritabanına bağlanmadı.
    # Bağlandığında bütün sayfalardan kullanılabilecek.