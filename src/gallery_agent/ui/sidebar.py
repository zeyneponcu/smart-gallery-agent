
import streamlit as st


PAGES = {
    "Anasayfa": ":material/home:",
    "Galeri": ":material/photo_library:",
    "Albümler": ":material/collections_bookmark:",
}


def render_sidebar():

    if "current_page" not in st.session_state:
        st.session_state.current_page = "Anasayfa"

    # Önceki oturumdan kalan geçersiz sayfa seçimini düzelt.
    if st.session_state.current_page not in PAGES:
        st.session_state.current_page = "Anasayfa"

    with st.sidebar:

        # Logo ve uygulama adı
        st.html("""
            <div style="padding: 14px 4px 26px 4px;">
                <div style="
                    font-size:23px;
                    font-weight:750;
                    color:#FFFFFF;
                    letter-spacing:-0.5px;
                ">
                    Akıllı Galeri
                </div>

                <div style="
                    font-size:13px;
                    color:#AAB9CC;
                    margin-top:5px;
                ">
                    Yönetim Ajanı
                </div>
            </div>
        """)

        # Menü başlığı
        st.html("""
            <div style="
                color:#AAB9CC;
                font-size:11px;
                font-weight:700;
                letter-spacing:1.2px;
                margin:18px 0 12px 8px;
            ">
                MENÜ
            </div>
        """)

        # Menü butonlarının görünümü
        st.html("""
            <style>
                section[data-testid="stSidebar"] button {
                    font-size: 16px;
                    min-height: 46px;
                }
            </style>
        """)

        # Sayfa menüsü
        for page_name, page_icon in PAGES.items():

            is_active = (
                st.session_state.current_page == page_name
            )

            if st.button(
                page_name,
                key=f"nav_{page_name}",
                icon=page_icon,
                width="stretch",
                type="primary" if is_active else "secondary"
            ):
                st.session_state.current_page = page_name
                st.rerun()

        # Alt bölüm ayırıcısı
        st.html("""
            <div style="
                margin-top:35px;
                border-top:1px solid #34445C;
                padding-top:18px;
            "></div>
        """)

        # Tema seçimi
        st.toggle(
            "Gece modu",
            key="dark_mode"
        )

    return st.session_state.current_page
