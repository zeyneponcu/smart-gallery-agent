
import sqlite3
from pathlib import Path

import streamlit as st

from gallery_agent.database.connection import get_connection
from gallery_agent.database import repository
from gallery_agent.analysis.query_prompt import build_query_prompt
from gallery_agent.analysis.query_interpreter import (
    QueryInterpreter,
    QueryInterpreterError
)
from gallery_agent.analysis.query_parser import (
    parse_query_response,
    QueryParserError
)
from gallery_agent.file_manager import deletion_service

PAGE_SIZE = 50


def get_gallery_page(offset=0):
    """Galeriden belirtilen konumdaki fotoğrafları getirir."""

    connection = get_connection()

    try:
        rows = repository.get_images_page(
            connection,
            limit=PAGE_SIZE + 1,
            offset=offset
        )

        has_more = len(rows) > PAGE_SIZE
        images = [dict(row) for row in rows[:PAGE_SIZE]]

        return images, has_more

    finally:
        connection.close()


def get_search_page(filters, offset=0):
    """Doğal dil aramasına göre fotoğrafları getirir."""

    connection = get_connection()

    try:
        rows = repository.search_images(
            connection,
            filters=filters,
            limit=PAGE_SIZE + 1,
            offset=offset
        )

        has_more = len(rows) > PAGE_SIZE
        images = [dict(row) for row in rows[:PAGE_SIZE]]

        return images, has_more

    finally:
        connection.close()


def interpret_search_query(user_query):
    """Doğal dil arama isteğini doğrulanmış filtrelere dönüştürür."""

    prompt = build_query_prompt(user_query)
    interpreter = QueryInterpreter()

    response = interpreter.generate(prompt)

    print("QWEN HAM YANIT:", response)

    return parse_query_response(response)


def get_image_details(image_id):
    """Seçilen fotoğrafın analiz ve etiket bilgilerini getirir."""

    connection = get_connection()

    try:
        image = repository.get_image_by_id(connection, image_id)

        if image is None:
            return None

        analysis = repository.get_image_analysis(
            connection,
            image_id
        )

        tags = repository.get_image_tags(
            connection,
            image_id
        )

        return {
            "image": dict(image),
            "analysis": dict(analysis) if analysis else None,
            "tags": [dict(tag) for tag in tags]
        }

    finally:
        connection.close()

def copy_images_to_clipboard(image_ids):
    """Fotoğraf ID'lerini uygulamanın oturum içi panosuna kopyalar."""

    st.session_state.gallery_clipboard = {
        "image_ids": list(dict.fromkeys(image_ids)),
        "operation": "copy"
    }


def delete_single_image_from_database(image_id):
    """Tek fotoğrafın yalnızca veritabanı kaydını siler."""

    connection = get_connection()

    try:
        return deletion_service.delete_single_image(
            connection,
            image_id
        )
    finally:
        connection.close()


def delete_multiple_images_from_database(image_ids):
    """Birden fazla fotoğrafın yalnızca veritabanı kayıtlarını siler."""

    connection = get_connection()

    try:
        return deletion_service.delete_selected_images(
            connection,
            image_ids
        )
    finally:
        connection.close()


def refresh_gallery_after_delete():
    """Silme işleminden sonra mevcut galeri veya arama sonuçlarını yeniler."""

    if st.session_state.get("search_active", False):
        images, has_more = get_search_page(
            st.session_state.get("search_filters"),
            offset=0
        )
    else:
        images, has_more = get_gallery_page(offset=0)

    st.session_state.gallery_images = images
    st.session_state.gallery_has_more = has_more
    st.session_state.selected_image_ids = []
    st.session_state.selected_image_id = None

def format_file_size(size):
    """Dosya boyutunu okunabilir biçime dönüştürür."""

    if size is None:
        return "Bilinmiyor"

    size = float(size)

    if size < 1024:
        return f"{size:.0f} B"

    if size < 1024 ** 2:
        return f"{size / 1024:.1f} KB"

    if size < 1024 ** 3:
        return f"{size / (1024 ** 2):.2f} MB"

    return f"{size / (1024 ** 3):.2f} GB"


def render_image_details(image_id):
    """Sağ taraftaki fotoğraf detay panelini oluşturur."""

    try:
        details = get_image_details(image_id)

        if details is None:
            st.warning("Bu fotoğraf veritabanında bulunamadı.")
            return

        image = details["image"]
        analysis = details["analysis"]
        tags = details["tags"]

        header_col, close_col = st.columns([5, 1])

        with header_col:
            st.subheader("Fotoğraf detayları")

        with close_col:
            if st.button(
                "×",
                key="close_image_details",
                help="Detay panelini kapat"
            ):
                st.session_state.selected_image_id = None
                st.rerun()

        st.divider()

        image_path = Path(image["file_path"])

        if image_path.is_file():
            st.image(str(image_path), width="stretch")
        else:
            st.warning("Orijinal fotoğraf dosyası bulunamadı.")

        st.markdown(f"**{image['file_name']}**")

        st.divider()

        st.markdown("#### Dosya bilgileri")

        st.caption("Dosya boyutu")
        st.write(format_file_size(image["file_size"]))

        st.caption("Çözünürlük")

        if image["width"] and image["height"]:
            st.write(
                f"{image['width']} × {image['height']} px"
            )
        else:
            st.write("Bilinmiyor")

        st.caption("Yüklenme tarihi")
        st.write(image["indexed_at"] or "Bilinmiyor")

        st.caption("Çekim tarihi")
        st.write(image["captured_at"] or "Bilinmiyor")

        st.caption("Dosya türü")
        st.write(image["extension"] or "Bilinmiyor")

        st.divider()

        st.markdown("#### Açıklama")

        if analysis and analysis.get("description"):
            st.write(analysis["description"])
        else:
            st.caption("Bu fotoğraf henüz analiz edilmedi.")

        if analysis and analysis.get("scene"):
            st.caption(f"Sahne: {analysis['scene']}")

        if analysis and analysis.get("category_name"):
            st.caption(f"Kategori: {analysis['category_name']}")

        st.divider()

        st.markdown("#### Etiketler")

        if tags:
            for tag in tags:
                source_label = (
                    "Yapay zekâ"
                    if tag["source"] == "ai"
                    else "Kullanıcı"
                )

                st.markdown(
                    f"- **{tag['name']}** "
                    f"({tag['category'] or 'Genel'} · {source_label})"
                )
        else:
            st.caption("Bu fotoğraf için henüz etiket bulunmuyor.")

        st.divider()
        st.markdown("#### Fotoğraf işlemleri")

        copy_col, delete_col = st.columns(2)

        with copy_col:
            if st.button(
                "📋 Kopyala",
                key=f"copy_single_image_button_{image_id}",
                width="stretch"
            ):
                st.session_state.gallery_clipboard = {
                    "image_ids": [image_id],
                    "operation": "copy"
                }

                st.success("Fotoğraf panoya kopyalandı.")

        with delete_col:
            if st.button(
                "🗑️ Sil",
                key=f"delete_single_image_button_{image_id}",
                width="stretch"
            ):
                st.session_state.confirm_delete_image_id = image_id
                st.rerun()

        if st.session_state.get("confirm_delete_image_id") == image_id:

            st.warning(
                "Fotoğraf galeriden silinecek. "
                "Orijinal dosya bilgisayarında kalacak."
            )

            confirm_col, cancel_col = st.columns(2)

            with confirm_col:
                if st.button(
                    "Evet, sil",
                    key=f"confirm_single_delete_button_{image_id}",
                    type="primary",
                    width="stretch"
                ):
                    try:
                        deleted = delete_single_image_from_database(image_id)

                        if deleted:
                            st.session_state.confirm_delete_image_id = None
                            refresh_gallery_after_delete()

                            st.success("Fotoğraf galeriden silindi.")
                            st.rerun()
                        else:
                            st.warning("Fotoğraf kaydı bulunamadı.")

                    except sqlite3.Error as error:
                        st.error(f"Fotoğraf silinemedi: {error}")

            with cancel_col:
                if st.button(
                    "Vazgeç",
                    key=f"cancel_single_delete_button_{image_id}",
                    width="stretch"
                ):
                    st.session_state.confirm_delete_image_id = None
                    st.rerun()

    except sqlite3.Error as error:
        st.error(f"Fotoğraf bilgileri alınamadı: {error}")


def render_gallery():
    """Ana galeri sayfasını oluşturur."""

    # Oturum değişkenlerini başlat
    defaults = {
        "gallery_images": [],
        "gallery_has_more": True,
        "selected_image_id": None,
        "search_active": False,
        "search_filters": None,
        "search_query": "",
        "multi_select_mode": False,
        "selected_image_ids": [],
        "gallery_clipboard": {
            "image_ids": [],
            "operation": None
        },
        "show_confirm_bulk_delete": False,
        "confirm_delete_image_id": None,
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

    st.title("🖼️ Galeri")
    st.caption("Fotoğraf arşivini görüntüle ve düzenle.")

    if st.button(
        "Toplu işlem modunu kapat" if st.session_state.multi_select_mode
        else "Toplu işlem modu",
        key="toggle_gallery_multi_select"
    ):
        st.session_state.multi_select_mode = not st.session_state.multi_select_mode

        if not st.session_state.multi_select_mode:
            st.session_state.selected_image_ids = []

            # Önceki seçimlerin tekrar görünmesini engelle
            for key in list(st.session_state.keys()):
                if key.startswith("gallery_bulk_select_"):
                    del st.session_state[key]

        st.rerun()

    if st.session_state.multi_select_mode:

        st.session_state.selected_image_ids = [
            image["id"]
            for image in st.session_state.gallery_images
            if st.session_state.get(
                f"gallery_bulk_select_{image['id']}",
                False
            )
        ]

    selected_ids = st.session_state.selected_image_ids

    st.caption(f"Seçilen fotoğraf sayısı: {len(selected_ids)}")

    if selected_ids:

        copy_col, delete_col = st.columns(2)

        # Toplu kopyalama
        with copy_col:
            if st.button(
                "📋 Seçilenleri kopyala",
                key="bulk_copy_images_button",
                width="stretch"
            ):
                st.session_state.gallery_clipboard = {
                    "image_ids": list(selected_ids),
                    "operation": "copy"
                }

                st.success(
                    f"{len(selected_ids)} fotoğraf panoya kopyalandı."
                )

        # Toplu silme isteği
        with delete_col:
            if st.button(
                "🗑️ Seçilenleri sil",
                key="bulk_delete_images_button",
                width="stretch"
            ):
                st.session_state.show_confirm_bulk_delete = True
                st.rerun()

    # Silme onayı
    if st.session_state.show_confirm_bulk_delete:

        st.warning(
            f"{len(selected_ids)} fotoğraf galeriden silinecek. "
            "Orijinal dosyalar korunacak."
        )

        confirm_col, cancel_col = st.columns(2)

        with confirm_col:
            if st.button(
                "Evet, hepsini sil",
                key="confirm_bulk_delete_button",
                type="primary",
                width="stretch"
            ):
                try:
                    deleted_count = delete_multiple_images_from_database(
                        selected_ids
                    )

                    st.session_state.show_confirm_bulk_delete = False

                    refresh_gallery_after_delete()

                    st.success(
                        f"{deleted_count} fotoğraf galeriden silindi."
                    )

                    st.rerun()

                except sqlite3.Error as error:
                    st.error(f"Fotoğraflar silinemedi: {error}")

        with cancel_col:
            if st.button(
                "Vazgeç",
                key="cancel_bulk_delete_button",
                width="stretch"
            ):
                st.session_state.show_confirm_bulk_delete = False
                st.rerun()
    # Doğal dil arama alanı
    with st.form("gallery_search_form"):

        search_col, button_col = st.columns([5, 1])

        with search_col:
            user_query = st.text_input(
                "Akıllı arama",
                placeholder="Örneğin: Geçen yaz çektiğim deniz fotoğrafları",
                key="gallery_search_input"
            )

        with button_col:
            st.write("")
            search_submitted = st.form_submit_button(
                "Ara",
                width="stretch"
            )

    if search_submitted:

        if not user_query.strip():
            st.warning("Lütfen bir arama isteği yaz.")

        else:
            try:
                with st.spinner("Arama isteğin yorumlanıyor..."):

                    filters = interpret_search_query(user_query)

                    has_filters = (
                        filters["category"] is not None
                        or bool(filters["tags"])
                        or filters["date_from"] is not None
                        or filters["date_to"] is not None
                    )

                    if not has_filters:
                        st.warning(
                            "Arama isteğinden herhangi bir filtre çıkarılamadı. "
                            "Lütfen daha açıklayıcı bir istek yaz."
                        )

                    else:
                        images, has_more = get_search_page(filters)

                        st.session_state.gallery_images = images
                        st.session_state.gallery_has_more = has_more
                        st.session_state.search_active = True
                        st.session_state.search_filters = filters
                        st.session_state.search_query = user_query
                        st.session_state.selected_image_id = None
                        st.session_state.selected_image_ids = []

                        st.rerun()

            except (
                QueryInterpreterError,
                QueryParserError,
                ValueError,
                sqlite3.Error
            ) as error:
                st.error(f"Arama gerçekleştirilemedi: {error}")

    # Aramayı temizle
    if st.session_state.search_active:

        if st.button("✕ Aramayı temizle"):

            st.session_state.search_active = False
            st.session_state.search_filters = None
            st.session_state.search_query = ""
            st.session_state.gallery_images = []
            st.session_state.gallery_has_more = True
            st.session_state.selected_image_id = None
            st.session_state.selected_image_ids = []

            st.rerun()

    # İlk fotoğraf sayfasını yükle
    if (
        not st.session_state.gallery_images
        and not st.session_state.search_active
    ):
        try:
            images, has_more = get_gallery_page(offset=0)

            st.session_state.gallery_images = images
            st.session_state.gallery_has_more = has_more

        except sqlite3.Error as error:
            st.error(f"Fotoğraflar yüklenemedi: {error}")
            return

    selected_image_id = st.session_state.selected_image_id

    # Panel açıkken galeri ve detay alanlarını yan yana göster
    if selected_image_id is not None:
        gallery_column, details_column = st.columns(
            [3, 1],
            gap="medium"
        )
    else:
        gallery_column = st.container()
        details_column = None

    # Fotoğraf galerisi
    with gallery_column:

        images = st.session_state.gallery_images

        if st.session_state.search_active:
            st.caption(
                f"Arama sonuçları: {len(images)} fotoğraf gösteriliyor."
            )
        else:
            st.caption(
                f"Galeride gösterilen fotoğraf: {len(images)}"
            )

        if images:

            column_count = 3 if selected_image_id else 4
            columns = st.columns(column_count)

            for index, image in enumerate(images):

                with columns[index % column_count]:

                    with st.container(border=True):

                        image_path = Path(image["file_path"])

                        if image_path.is_file():
                            st.image(
                                str(image_path),
                                width="stretch"
                            )
                        else:
                            st.warning("Fotoğraf dosyası bulunamadı.")

                        st.caption(
                            image["file_name"],
                            help=image["file_path"]
                        )

                        if st.button(
                            "Detayları görüntüle",
                            key=f"select_image_{image['id']}",
                            width="stretch"
                        ):
                            st.session_state.selected_image_id = image["id"]
                            st.rerun()

                        if st.session_state.multi_select_mode:
                            st.checkbox(
                                "Bu fotoğrafı seç",
                                key=f"gallery_bulk_select_{image['id']}"
                            )


            # Daha fazla fotoğraf yükleme
            if st.session_state.gallery_has_more:

                st.write("")

                if st.button(
                    "Daha fazla yükle",
                    width="stretch",
                    key="load_more_gallery"
                ):

                    try:
                        current_count = len(
                            st.session_state.gallery_images
                        )

                        with st.spinner("Fotoğraflar yükleniyor..."):

                            if st.session_state.search_active:
                                new_images, has_more = get_search_page(
                                    st.session_state.search_filters,
                                    offset=current_count
                                )
                            else:
                                new_images, has_more = get_gallery_page(
                                    offset=current_count
                                )

                        st.session_state.gallery_images.extend(new_images)
                        st.session_state.gallery_has_more = has_more

                        st.rerun()

                    except sqlite3.Error as error:
                        st.error(
                            f"Yeni fotoğraflar yüklenemedi: {error}"
                        )

        else:
            if st.session_state.search_active:
                st.info("Arama kriterlerine uygun fotoğraf bulunamadı.")
            else:
                st.info(
                    "Henüz galeride fotoğraf bulunmuyor. "
                    "Önce anasayfadan bir fotoğraf klasörü bağlayabilirsin."
                )

    # Sağ fotoğraf detay paneli
    if selected_image_id is not None and details_column is not None:

        with details_column:
            with st.container(border=True):
                render_image_details(selected_image_id)
