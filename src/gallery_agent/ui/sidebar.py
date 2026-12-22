
import streamlit as st


PAGES = {
    "Anasayfa": ":material/home:",
    "Galeri": ":material/photo_library:",
    "Albümler": ":material/collections_bookmark:",
    "İşlemler": ":material/drive_file_move:",
    "Ayarlar": ":material/settings:",
}


def render_sidebar():

    if "current_page" not in st.session_state:
        st.session_state.current_page = "Anasayfa"

    if "global_search" not in st.session_state:
        st.session_state.global_search = ""

    with st.sidebar:

        # Logo ve uygulama adı
        st.html("""
            <div style="padding: 12px 4px 24px 4px;">
                <div style="
                    font-size:20px;
                    font-weight:750;
                    color:#FFFFFF;
                    letter-spacing:-0.5px;
                ">
                    Akıllı Galeri
                </div>

                <div style="
                    font-size:12px;
                    color:#AAB9CC;
                    margin-top:4px;
                ">
                    Yönetim Ajanı
                </div>
            </div>
        """)

        # Genel arama
        st.text_input(
            "Genel arama",
            placeholder="Fotoğraflarında ara...",
            key="global_search",
            label_visibility="collapsed"
        )

        # Menü başlığı
        st.html("""
            <div style="
                color:#AAB9CC;
                font-size:10px;
                font-weight:700;
                letter-spacing:1.2px;
                margin:26px 0 10px 8px;
            ">
                MENÜ
            </div>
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
                width='stretch',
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

    return (
        st.session_state.current_page,
        st.session_state.global_search
    )
