
import sqlite3
import tkinter as tk
from tkinter import filedialog

import streamlit as st

from pathlib import Path
from gallery_agent.database.connection import get_connection
from gallery_agent.database import repository
from gallery_agent.scanner.image_scanner import scan_directory
from gallery_agent.analysis.image_analyzer import analyze_image


def get_dashboard_stats():
    """Anasayfa için veritabanı istatistiklerini getirir."""

    connection = get_connection()

    try:
        total_images = repository.get_image_count(connection)
        analyzed_images = repository.get_analyzed_image_count(connection)

        # Veritabanındaki albümlerin toplam sayısı
        total_albums = len(repository.get_all_albums(connection))

        return {
            "total_images": total_images,
            "analyzed_images": analyzed_images,
            "total_albums": total_albums
        }

    finally:
        connection.close()


def select_gallery_folder():
    """Bilgisayardan fotoğraf klasörü seçilmesini sağlar."""

    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)

    try:
        folder_path = filedialog.askdirectory(
            title="Fotoğraf arşivini seç",
            mustexist=True
        )
    finally:
        root.destroy()

    return folder_path

def get_analysis_targets(only_unanalyzed=True):
    """Analiz edilecek fotoğrafları veritabanından getirir."""

    connection = get_connection()

    try:
        if only_unanalyzed:
            return connection.execute(
                """
                SELECT images.*
                FROM images
                LEFT JOIN image_analysis
                    ON images.id = image_analysis.image_id
                WHERE image_analysis.image_id IS NULL
                ORDER BY images.id
                """
            ).fetchall()

        return repository.get_all_images(connection)

    finally:
        connection.close()


def run_image_analysis(images):
    """Seçilen fotoğrafları sırayla analiz eder."""

    total = len(images)

    if total == 0:
        st.info("Analiz edilecek fotoğraf bulunamadı.")
        return

    progress_bar = st.progress(0)
    status_text = st.empty()

    success_count = 0
    error_count = 0
    errors = []

    connection = get_connection()

    try:
        for index, image in enumerate(images, start=1):
            image = dict(image)

            status_text.write(
                f"Analiz ediliyor ({index}/{total}): "
                f"{image['file_name']}"
            )

            try:
                analyze_image(
                    connection=connection,
                    image_id=image["id"],
                    image_path=image["file_path"]
                )

                connection.commit()
                success_count += 1

            except Exception as error:
                connection.rollback()
                error_count += 1

                errors.append({
                    "file_name": image["file_name"],
                    "error": str(error)
                })

            progress_bar.progress(index / total)

    finally:
        connection.close()

    status_text.empty()

    st.success(
        f"Analiz işlemi tamamlandı. "
        f"Başarılı: {success_count} | "
        f"Başarısız: {error_count}"
    )

    if errors:
        with st.expander("Analiz hatalarını görüntüle"):
            for item in errors:
                st.error(
                    f"{item['file_name']}: {item['error']}"
                )

    st.rerun()


def render_home():

    # Oturum değişkenlerini başlat
    if "gallery_folder" not in st.session_state:
        st.session_state.gallery_folder = ""

    if "last_scan_result" not in st.session_state:
        st.session_state.last_scan_result = None

    # Veritabanı istatistikleri
    try:
        stats = get_dashboard_stats()
        database_error = None

    except sqlite3.Error as error:
        stats = None
        database_error = str(error)

   
    st.title("Hoş geldin!")

    st.markdown(
        """
        <p style="
            color:var(--text-color);
            opacity:0.7;
            font-size:15px;
        ">
            Fotoğraf arşivini keşfet, düzenle ve yönet.
        </p>
        """,
        unsafe_allow_html=True
    )

    if database_error:
        st.error(
            f"Veritabanı istatistikleri alınamadı: {database_error}"
        )

    st.write("")

    # İstatistik kartları
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Toplam fotoğraf",
            stats["total_images"] if stats else "—"
        )

    with col2:
        st.metric(
            "Analiz edilen",
            stats["analyzed_images"] if stats else "—"
        )

    with col3:
        st.metric(
            "Albümler",
            stats["total_albums"] if stats else "—"
        )
        st.write("")
        st.write("")

    # Galeri klasörü
    st.subheader("Galeri klasörün")

    st.html("""
        <p style="
            color:var(--text-color);
            opacity:0.7;
            font-size:14px;
            margin-top:-8px;
            margin-bottom:18px;
        ">
            Fotoğraflarının bulunduğu ana klasörü seçerek
            kişisel galerini oluşturmaya başlayabilirsin.
        </p>
    """)

    with st.container(border=True):

        col1, col2 = st.columns([1, 5])

        with col1:
            st.html("""
                <div style="
                    height:125px;
                    display:flex;
                    align-items:center;
                    justify-content:center;
                    font-size:60px;
                ">
                    📁
                </div>
            """)

        with col2:

            st.html("""
                <div style="padding-top:10px;">

                    <div style="
                        font-size:17px;
                        font-weight:700;
                        margin-bottom:8px;
                        color:var(--text-color);
                    ">
                        Fotoğraf arşivini bağla
                    </div>

                    <div style="
                        color:var(--text-color);
                        opacity:0.7;
                        font-size:13px;
                        line-height:1.7;
                    ">
                        Bilgisayarındaki mevcut fotoğraf klasörünü seç.
                        Fotoğrafların orijinal konumlarında kalır;
                        uygulama ek kopya oluşturmaz.
                    </div>

                </div>
            """)

            if st.button(
                "Klasör seç",
                type="primary",
                key="select_gallery_folder"
            ):
                try:
                    selected_folder = select_gallery_folder()

                    if selected_folder:
                        st.session_state.gallery_folder = selected_folder
                        st.session_state.last_scan_result = None
                        st.success("Klasör başarıyla seçildi.")

                except Exception as error:
                    st.error(
                        f"Klasör seçme penceresi açılamadı: {error}"
                    )

    # Seçilen klasör bilgisi ve tarama işlemi
    if st.session_state.gallery_folder:

        st.write("")

        st.info(
            f"Seçilen klasör: {st.session_state.gallery_folder}"
        )

        if st.button(
            "Taramayı başlat",
            type="primary",
            key="start_gallery_scan"
        ):

            connection = None

            try:
                with st.spinner(
                    "Fotoğraf klasörün taranıyor. "
                    "Bu işlem fotoğraf sayısına göre zaman alabilir..."
                ):

                    connection = get_connection()

                    scan_result = scan_directory(
                        connection,
                        st.session_state.gallery_folder
                    )

                    connection.commit()

                    st.session_state.last_scan_result = scan_result

                st.success("Fotoğraf taraması tamamlandı.")

                # Sayaçların güncellenmesi için sayfayı yenile
                st.rerun()

            except (OSError, ValueError, sqlite3.Error) as error:
                st.error(f"Tarama sırasında hata oluştu: {error}")

            except Exception as error:
                st.error(f"Beklenmeyen bir hata oluştu: {error}")

            finally:
                if connection is not None:
                    connection.close()

    # Son tarama sonuçları
    scan_result = st.session_state.last_scan_result

    if scan_result:

        st.write("")
        st.subheader("Son tarama sonuçları")

        result_col1, result_col2, result_col3 = st.columns(3)

        with result_col1:
            st.metric("Yeni eklenen", scan_result["added"])

        with result_col2:
            st.metric("Güncellenen", scan_result["updated"])

        with result_col3:
            st.metric("Değişmeyen", scan_result["unchanged"])

        errors = scan_result["errors"]

        if errors:
            with st.expander(
                f"Tarama sırasında oluşan hatalar ({len(errors)})"
            ):
                for error in errors[:20]:
                    st.warning(
                        f"{error['file']}\n\n{error['error']}"
                    )

                if len(errors) > 20:
                    st.caption(
                        f"İlk 20 hata gösteriliyor. "
                        f"Toplam hata: {len(errors)}"
                    )

        else:
            st.success("Tarama sırasında herhangi bir dosya hatası oluşmadı.")

    st.write("")

    st.divider()
    connection = get_connection()

    try:
        total_images = repository.get_image_count(connection)
        analyzed_images = repository.get_analyzed_image_count(connection)
    
    finally:
        connection.close()

    unanalyzed_images = total_images - analyzed_images
    
    analysis_scope = st.radio(
        "Analiz kapsamı",
        options=[
            "Yalnızca analiz edilmemiş fotoğraflar",
            "Tüm galeriyi yeniden analiz et"
        ],
        index=0
    )

    only_unanalyzed = (
        analysis_scope == "Yalnızca analiz edilmemiş fotoğraflar"
    )

    target_count = (
        unanalyzed_images if only_unanalyzed else total_images
    )

    st.info(
        f"Bu işlemde {target_count} fotoğraf analiz edilecek."
    )

    if not only_unanalyzed:
        st.warning(
            "Mevcut yapay zekâ analizleri yenilenecek. "
            "Kullanıcı tarafından eklenen etiketler korunacaktır."
        )

    if st.button(
        "Analizi başlat",
        type="primary",
        width="stretch",
        disabled=target_count == 0
    ):
        images = get_analysis_targets(
            only_unanalyzed=only_unanalyzed
        )

        run_image_analysis(images)


