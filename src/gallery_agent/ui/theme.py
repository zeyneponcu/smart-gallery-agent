
import streamlit as st


def initialize_theme():
    """Tema durumunu başlatır."""
    if "dark_mode" not in st.session_state:
        st.session_state.dark_mode = False


def apply_theme():
    """Uygulamanın genel görsel tasarımını uygular."""

    dark = st.session_state.dark_mode

    # Sağ içerik alanının renkleri
    if dark:
        colors = {
            "background": "#111C2E",
            "surface": "#1B2A40",
            "surface_alt": "#22334B",
            "text": "#F1F5F9",
            "secondary": "#A7B6C9",
            "border": "#30425A",
            "input": "#1B2A40",
            "shadow": "0 4px 18px rgba(0,0,0,0.15)",
        }
    else:
        colors = {
            "background": "#F1F3F7",
            "surface": "#FFFFFF",
            "surface_alt": "#F8FAFC",
            "text": "#17243B",
            "secondary": "#718096",
            "border": "#E5EAF1",
            "input": "#FFFFFF",
            "shadow": "0 4px 18px rgba(23,36,59,0.04)",
        }

    # Sidebar her zaman sabit lacivert
    sidebar = "#17243B"
    sidebar_text = "#F1F5F9"
    sidebar_muted = "#AAB9CC"

    # Menü renkleri
    sidebar_hover = "#293B55"
    sidebar_active = "#344966"

    # Ana içerik vurgu rengi
    accent = "#5579AA"

    st.markdown(
        f"""
        <style>

        /* --------------------------------
           GENEL UYGULAMA
        -------------------------------- */

        html, body, [class*="css"] {{
            font-family: 'Inter', -apple-system, BlinkMacSystemFont,
                         'Segoe UI', sans-serif;
        }}

        .stApp {{
            background: {colors["background"]};
            color: {colors["text"]};
        }}

        [data-testid="stHeader"] {{
            background: transparent;
        }}

        [data-testid="stToolbar"] {{
            right: 1rem;
        }}

        .block-container {{
            max-width: 1500px;
            padding: 2.4rem 3rem 3rem 3rem;
        }}

        /* --------------------------------
           SOL SIDEBAR
           Her zaman lacivert
        -------------------------------- */

        [data-testid="stSidebar"] {{
            background: {sidebar} !important;
            border-right: 1px solid #293B55;
        }}

        [data-testid="stSidebar"] > div:first-child {{
            background: {sidebar} !important;
        }}

        [data-testid="stSidebar"] [data-testid="stVerticalBlock"] {{
            gap: 0.65rem;
        }}

        /* Sidebar metinleri */

        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] span {{
            color: {sidebar_text};
        }}

        [data-testid="stSidebar"] hr {{
            border-color: #34445C;
        }}

        /* Sidebar arama alanı */

        [data-testid="stSidebar"] .stTextInput input {{
            background: #263851 !important;
            color: #FFFFFF !important;
            border: 1px solid #3A4D68 !important;
            border-radius: 10px !important;
            min-height: 42px;
        }}

        [data-testid="stSidebar"] .stTextInput input::placeholder {{
            color: {sidebar_muted} !important;
            opacity: 1;
        }}

        [data-testid="stSidebar"] .stTextInput input:focus {{
            border-color: #7189A8 !important;
            box-shadow: 0 0 0 1px #7189A8 !important;
        }}

        /* --------------------------------
           SIDEBAR MENÜ BUTONLARI
        -------------------------------- */

        /* Normal durum: arka plan ve çerçeve yok */

        [data-testid="stSidebar"] .stButton button {{
            background: transparent !important;
            border: none !important;
            box-shadow: none !important;
            color: #FFFFFF !important;
            border-radius: 9px !important;
            text-align: left !important;
            min-height: 45px;
            padding: 10px 13px !important;
            font-size: 14px;
            font-weight: 500;
            transition: background-color 0.2s ease;
        }}

        /* İkon ve yazı rengi */

        [data-testid="stSidebar"] .stButton button span,
        [data-testid="stSidebar"] .stButton button svg {{
            color: #FFFFFF !important;
            fill: #FFFFFF !important;
        }}

        /* Fare üzerine geldiğinde */

        [data-testid="stSidebar"] .stButton button:hover {{
            background: {sidebar_hover} !important;
            border: none !important;
            color: #FFFFFF !important;
        }}

        /* Aktif sayfa */

        [data-testid="stSidebar"] .stButton button[kind="primary"] {{
            background: {sidebar_active} !important;
            border: none !important;
            color: #FFFFFF !important;
            font-weight: 650;
        }}

        [data-testid="stSidebar"] .stButton button[kind="primary"]:hover {{
            background: #405675 !important;
        }}

        /* Sidebar gece modu anahtarı */

        [data-testid="stSidebar"] [data-testid="stToggle"] {{
            color: #FFFFFF;
        }}

        /* --------------------------------
           ANA İÇERİK BAŞLIKLARI
        -------------------------------- */

        h1 {{
            color: {colors["text"]} !important;
            font-size: 30px !important;
            font-weight: 750 !important;
            letter-spacing: -0.8px;
        }}

        h2 {{
            color: {colors["text"]} !important;
            font-size: 22px !important;
            font-weight: 700 !important;
        }}

        h3, h4 {{
            color: {colors["text"]} !important;
            font-weight: 650 !important;
        }}

        
        /* Ana içerik metinleri */
        .main p,
        .main label,
        .main [data-testid="stMarkdownContainer"] p,
        .main [data-testid="stCaptionContainer"],
        .main [data-testid="stCaptionContainer"] p {{
            color: {colors["text"]} !important;
        }}

        /* İkincil açıklama metinleri */
        .main [data-testid="stCaptionContainer"] {{
            color: {colors["secondary"]} !important;
        }}


        /* --------------------------------
        FORM VE GİRİŞ ALANI ETİKETLERİ
        -------------------------------- */

        .main [data-testid="stWidgetLabel"],
        .main [data-testid="stWidgetLabel"] *,
        .main .stTextInput label,
        .main .stTextInput label p {{
            color: {colors["text"]} !important;
            -webkit-text-fill-color: {colors["text"]} !important;
            opacity: 1 !important;
        }}

        
        /* --------------------------------
           METRİK KARTLARI
        -------------------------------- */

        [data-testid="stMetric"] {{
            background: {colors["surface"]};
            border: 1px solid {colors["border"]};
            border-radius: 14px;
            padding: 22px 24px;
            box-shadow: {colors["shadow"]};
        }}

        [data-testid="stMetricLabel"] {{
            color: {colors["secondary"]} !important;
            font-size: 13px;
            font-weight: 550;
        }}

        [data-testid="stMetricValue"] {{
            color: {colors["text"]} !important;
            font-size: 29px;
            font-weight: 750;
        }}

        /* --------------------------------
           KUTULAR VE KARTLAR
        -------------------------------- */

        [data-testid="stVerticalBlockBorderWrapper"] {{
            background: {colors["surface"]};
            border-color: {colors["border"]} !important;
            border-radius: 15px;
            box-shadow: {colors["shadow"]};
        }}

        /* --------------------------------
           GİRİŞ ALANLARI
        -------------------------------- */

        .main .stTextInput input,
        .main .stTextArea textarea,
        .main .stNumberInput input {{
            background: {colors["input"]} !important;
            color: {colors["text"]} !important;
            border: 1px solid {colors["border"]} !important;
            border-radius: 10px !important;
            min-height: 42px;
        }}

        .main .stTextInput input:focus,
        .main .stTextArea textarea:focus,
        .main .stNumberInput input:focus {{
            border-color: {accent} !important;
            box-shadow: 0 0 0 1px {accent} !important;
        }}

        
        /* --------------------------------
        ANA İÇERİK BUTONLARI
        -------------------------------- */

        /* Birincil butonlar */
        .main button[data-testid="stBaseButton-primary"] {{
            background-color: #344F73 !important;
            border: 1px solid #344F73 !important;
            color: #FFFFFF !important;
            -webkit-text-fill-color: #FFFFFF !important;
            opacity: 1 !important;
        }}

        /* Birincil butonların içindeki tüm metinler */
        .main button[data-testid="stBaseButton-primary"] *,
        .main button[data-testid="stBaseButton-primary"] p,
        .main button[data-testid="stBaseButton-primary"] span {{
            color: #FFFFFF !important;
            -webkit-text-fill-color: #FFFFFF !important;
            opacity: 1 !important;
        }}

        /* İkincil butonlar */
        .main button[data-testid="stBaseButton-secondary"] {{
            background-color: {colors["surface"]} !important;
            border: 1px solid {colors["border"]} !important;
            color: {colors["text"]} !important;
            -webkit-text-fill-color: {colors["text"]} !important;
        }}

        /* İkincil butonların içindeki metinler */
        .main button[data-testid="stBaseButton-secondary"] *,
        .main button[data-testid="stBaseButton-secondary"] p,
        .main button[data-testid="stBaseButton-secondary"] span {{
            color: {colors["text"]} !important;
            -webkit-text-fill-color: {colors["text"]} !important;
        }}

        /* Hover */
        .main button[data-testid="stBaseButton-primary"]:hover {{
            background-color: #42648F !important;
            border-color: #42648F !important;
        }}

        .main button[data-testid="stBaseButton-secondary"]:hover {{
            background-color: {colors["surface_alt"]} !important;
        }}

        /* --------------------------------
           SEÇİM ALANLARI
        -------------------------------- */

        .main [data-testid="stSelectbox"] div[data-baseweb="select"] > div,
        .main [data-testid="stMultiSelect"] div[data-baseweb="select"] > div {{
            background: {colors["surface"]};
            border-color: {colors["border"]};
            color: {colors["text"]};
        }}

        /* --------------------------------
           BİLGİ KUTULARI
        -------------------------------- */

        [data-testid="stAlert"] {{
            border-radius: 11px;
        }}

        /* --------------------------------
           AYIRICILAR
        -------------------------------- */

        .main hr {{
            border-color: {colors["border"]};
        }}

        /* --------------------------------
           SCROLLBAR
        -------------------------------- */

        ::-webkit-scrollbar {{
            width: 7px;
            height: 7px;
        }}

        ::-webkit-scrollbar-thumb {{
            background: #7C8CA1;
            border-radius: 10px;
        }}

        ::-webkit-scrollbar-track {{
            background: transparent;
        }}


        /* Form gönderme butonları */
        .main [data-testid="stFormSubmitButton"] button {{
            color: #FFFFFF !important;
            -webkit-text-fill-color: #FFFFFF !important;
        }}

        .main [data-testid="stFormSubmitButton"] button * {{
            color: #FFFFFF !important;
            -webkit-text-fill-color: #FFFFFF !important;
        }}


        </style>
        """,
        unsafe_allow_html=True
    )
