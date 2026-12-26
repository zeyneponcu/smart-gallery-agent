import sqlite3
from pathlib import Path

import streamlit as st

from gallery_agent.database.connection import get_connection
from gallery_agent.database import repository

from gallery_agent.ui.pages.gallery import (
    interpret_search_query,
    render_image_details
)

from gallery_agent.analysis.query_interpreter import QueryInterpreterError
from gallery_agent.analysis.query_parser import QueryParserError


PAGE_SIZE = 50

def get_albums():
    """Tüm albümleri fotoğraf sayılarıyla birlikte getirir."""
    connection = get_connection()

    try:
        return repository.get_all_albums(connection)
    finally:
        connection.close()


def create_new_album(name):
    """Yeni albüm oluşturur."""
    connection = get_connection()

    try:
        return repository.create_album(connection, name)
    finally:
        connection.close()


def update_album_name(album_id, new_name):
    """Albüm adını günceller."""
    connection = get_connection()

    try:
        return repository.rename_album(
            connection,
            album_id,
            new_name
        )
    finally:
        connection.close()


def remove_album(album_id):
    """Albümü siler, fotoğraflara dokunmaz."""
    connection = get_connection()

    try:
        return repository.delete_album(connection, album_id)
    finally:
        connection.close()

def paste_images_to_album(album_id, image_ids):
    """Panodaki fotoğrafları seçilen albüme ekler."""

    connection = get_connection()

    try:
        return repository.add_images_to_album(
            connection,
            album_id,
            image_ids
        )
    finally:
        connection.close()

def render_album_list():
    """Albüm kartlarını ve albüm oluşturma alanını gösterir."""

    st.title("📚 Albümler")
    st.caption("Fotoğraflarını albümler halinde düzenle.")

    # Yeni albüm oluşturma
    with st.expander("➕ Yeni albüm oluştur", expanded=False):

        with st.form("create_album_form"):
            album_name = st.text_input(
                "Albüm adı",
                placeholder="Örneğin: Tatil fotoğrafları"
            )

            submitted = st.form_submit_button(
                "Albüm oluştur",
                width="stretch"
            )

            if submitted:
                try:
                    if not album_name.strip():
                        st.warning("Lütfen bir albüm adı gir.")
                    else:
                        create_new_album(album_name)
                        st.success("Albüm oluşturuldu.")
                        st.rerun()

                except ValueError as error:
                    st.error(str(error))

                except sqlite3.Error as error:
                    st.error(f"Albüm oluşturulamadı: {error}")

    st.divider()

    # Albümleri getir
    try:
        albums = get_albums()

    except sqlite3.Error as error:
        st.error(f"Albümler yüklenemedi: {error}")
        return

    if not albums:
        st.info(
            "Henüz oluşturulmuş bir albüm bulunmuyor. "
            "Yeni bir albüm oluşturarak başlayabilirsin."
        )
        return

    st.subheader(f"Albümler ({len(albums)})")

    # Albüm kartları
    columns = st.columns(3)

    for index, album in enumerate(albums):

        album_id = album["id"]
        album_name = album["name"]
        image_count = album["image_count"]

        with columns[index % 3]:

            with st.container(border=True):

                st.markdown("### 📁")
                st.markdown(f"**{album_name}**")
                st.caption(f"{image_count} fotoğraf")

                if st.button(
                    "Albümü aç",
                    key=f"open_album_{album_id}",
                    width="stretch"
                ):
                    st.session_state.selected_album_id = album_id
                    st.rerun()

                if st.button(
                    "Adını değiştir",
                    key=f"edit_album_{album_id}",
                    width="stretch"
                ):
                    st.session_state.edit_album_id = album_id
                    st.rerun()

                if st.button(
                    "Albümü sil",
                    key=f"delete_album_{album_id}",
                    width="stretch",
                    type="secondary"
                ):
                    st.session_state.delete_album_id = album_id
                    st.rerun()

                # Albüm adı değiştirme alanı
                if st.session_state.get("edit_album_id") == album_id:

                    with st.form(f"rename_album_form_{album_id}"):

                        new_name = st.text_input(
                            "Yeni albüm adı",
                            value=album_name
                        )

                        save = st.form_submit_button("Kaydet")

                        if save:
                            try:
                                update_album_name(album_id, new_name)
                                st.session_state.edit_album_id = None
                                st.success("Albüm adı güncellendi.")
                                st.rerun()

                            except ValueError as error:
                                st.error(str(error))

                            except sqlite3.Error as error:
                                st.error(
                                    f"Albüm adı değiştirilemedi: {error}"
                                )

                # Albüm silme onayı
                if st.session_state.get("delete_album_id") == album_id:

                    st.warning(
                        "Bu albüm silinecek. "
                        "İçindeki fotoğraflar galeride kalacak."
                    )

                    confirm_col, cancel_col = st.columns(2)

                    with confirm_col:
                        if st.button(
                            "Evet, sil",
                            key=f"confirm_delete_{album_id}"
                        ):
                            try:
                                remove_album(album_id)
                                st.session_state.delete_album_id = None
                                st.success("Albüm silindi.")
                                st.rerun()

                            except sqlite3.Error as error:
                                st.error(
                                    f"Albüm silinemedi: {error}"
                                )

                    with cancel_col:
                        if st.button(
                            "Vazgeç",
                            key=f"cancel_delete_{album_id}"
                        ):
                            st.session_state.delete_album_id = None
                            st.rerun()



def render_album_detail(album_id):
    """Seçilen albümün fotoğraflarını ve arama alanını gösterir."""

    connection = get_connection()

    try:
        album = repository.get_album_by_id(
            connection,
            album_id
        )
    finally:
        connection.close()

    if album is None:
        st.warning("Bu albüm artık mevcut değil.")
        st.session_state.selected_album_id = None
        st.rerun()
        return

    # Albüm değiştiğinde önceki albümün arama durumunu temizle
    if st.session_state.get("album_loaded_id") != album_id:

        st.session_state.album_loaded_id = album_id
        st.session_state.album_images = []
        st.session_state.album_has_more = True
        st.session_state.album_search_active = False
        st.session_state.album_search_filters = None
        st.session_state.album_search_query = ""
        st.session_state.album_selected_image_id = None

    # Geri dönme butonu
    if st.button("← Albümlere dön"):
        st.session_state.selected_album_id = None
        st.rerun()

    st.title(f"📁 {album['name']}")
    st.caption("Bu albümdeki fotoğrafları görüntüle ve ara.")

    # Panodaki fotoğrafları albüme yapıştır
    clipboard = st.session_state.get(
        "gallery_clipboard",
        {}
    )

    clipboard_image_ids = clipboard.get("image_ids", [])

    if clipboard_image_ids:

        st.info(
            f"Panoda {len(clipboard_image_ids)} fotoğraf bulunuyor."
        )

        if st.button(
            "📋 Panodaki fotoğrafları yapıştır",
            key=f"paste_images_to_album_{album_id}"
        ):
            try:
                with st.spinner("Fotoğraflar albüme ekleniyor..."):

                    added_count = paste_images_to_album(
                        album_id,
                        clipboard_image_ids
                    )

                    # Albüm fotoğraflarını yenile
                    if st.session_state.album_search_active:
                        images, has_more = get_album_search_page(
                            album_id,
                            st.session_state.album_search_filters
                        )
                    else:
                        images, has_more = get_album_page(album_id)

                    st.session_state.album_images = images
                    st.session_state.album_has_more = has_more

                if added_count > 0:
                    st.success(
                        f"{added_count} fotoğraf albüme eklendi."
                    )
                else:
                    st.info(
                        "Panodaki fotoğraflar zaten bu albümde bulunuyor."
                    )

                st.rerun()

            except (ValueError, sqlite3.Error) as error:
                st.error(f"Fotoğraflar albüme eklenemedi: {error}")

    # Albüm içi doğal dil arama
    with st.form(f"album_search_form_{album_id}"):

        search_col, button_col = st.columns([5, 1])

        with search_col:
            user_query = st.text_input(
                "Albümde akıllı arama",
                placeholder="Örneğin: 2019 yılında çektiğim deniz fotoğrafları",
                key=f"album_search_input_{album_id}"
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
                            "Arama isteğinden herhangi bir filtre "
                            "çıkarılamadı. Daha açıklayıcı bir istek yaz."
                        )

                    else:
                        images, has_more = get_album_search_page(
                            album_id,
                            filters
                        )

                        st.session_state.album_images = images
                        st.session_state.album_has_more = has_more
                        st.session_state.album_search_active = True
                        st.session_state.album_search_filters = filters
                        st.session_state.album_search_query = user_query
                        st.session_state.album_selected_image_id = None

                        st.rerun()

            except (
                QueryInterpreterError,
                QueryParserError,
                ValueError,
                sqlite3.Error
            ) as error:
                st.error(f"Arama gerçekleştirilemedi: {error}")

    # Aramayı temizle
    if st.session_state.album_search_active:

        if st.button("✕ Aramayı temizle"):

            st.session_state.album_search_active = False
            st.session_state.album_search_filters = None
            st.session_state.album_search_query = ""
            st.session_state.album_images = []
            st.session_state.album_has_more = True
            st.session_state.album_selected_image_id = None

            st.rerun()

    # İlk fotoğraf sayfasını yükle
    if (
        not st.session_state.album_images
        and not st.session_state.album_search_active
    ):
        try:
            images, has_more = get_album_page(album_id)

            st.session_state.album_images = images
            st.session_state.album_has_more = has_more

        except sqlite3.Error as error:
            st.error(f"Albüm fotoğrafları yüklenemedi: {error}")
            return

    st.divider()

    selected_image_id = st.session_state.album_selected_image_id

    # Fotoğraf alanı ve detay paneli
    if selected_image_id is not None:

        gallery_column, details_column = st.columns([3, 1])

    else:
        gallery_column = st.container()
        details_column = None

    with gallery_column:

        images = st.session_state.album_images

        if st.session_state.album_search_active:
            st.caption(
                f"Arama sonuçları: {len(images)} fotoğraf gösteriliyor."
            )
        else:
            st.caption(
                f"Albümde gösterilen fotoğraf: {len(images)}"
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
                            key=f"album_select_image_{album_id}_{image['id']}",
                            width="stretch"
                        ):
                            st.session_state.album_selected_image_id = image["id"]
                            st.rerun()

            # Daha fazla fotoğraf yükleme
            if st.session_state.album_has_more:

                st.write("")

                if st.button(
                    "Daha fazla yükle",
                    width="stretch",
                    key=f"load_more_album_{album_id}"
                ):

                    try:
                        current_count = len(
                            st.session_state.album_images
                        )

                        with st.spinner("Fotoğraflar yükleniyor..."):

                            if st.session_state.album_search_active:

                                new_images, has_more = get_album_search_page(
                                    album_id,
                                    st.session_state.album_search_filters,
                                    offset=current_count
                                )

                            else:

                                new_images, has_more = get_album_page(
                                    album_id,
                                    offset=current_count
                                )

                        st.session_state.album_images.extend(new_images)
                        st.session_state.album_has_more = has_more

                        st.rerun()

                    except sqlite3.Error as error:
                        st.error(
                            f"Yeni fotoğraflar yüklenemedi: {error}"
                        )

        else:
            if st.session_state.album_search_active:
                st.info("Arama kriterlerine uygun fotoğraf bulunamadı.")
            else:
                st.info(
                    "Bu albümde henüz fotoğraf bulunmuyor."
                )

    # Fotoğraf detay paneli
    if selected_image_id is not None and details_column is not None:

        with details_column:
            with st.container(border=True):
                render_image_details(selected_image_id)


def render_albums():

    # Oturum değişkenlerini başlat
    if "selected_album_id" not in st.session_state:
        st.session_state.selected_album_id = None

    if "edit_album_id" not in st.session_state:
        st.session_state.edit_album_id = None

    if "delete_album_id" not in st.session_state:
        st.session_state.delete_album_id = None

    selected_album_id = st.session_state.selected_album_id

    if selected_album_id is not None:
        render_album_detail(selected_album_id)
    else:
        render_album_list()


def get_album_page(album_id, offset=0):
    """Seçilen albümün fotoğraflarını getirir."""

    connection = get_connection()

    try:
        rows = repository.get_album_images(
            connection,
            album_id,
            limit=PAGE_SIZE + 1,
            offset=offset
        )

        has_more = len(rows) > PAGE_SIZE
        images = [dict(row) for row in rows[:PAGE_SIZE]]

        return images, has_more

    finally:
        connection.close()


def get_album_search_page(album_id, filters, offset=0):
    """Seçilen albümde filtrelere göre fotoğraf arar."""

    connection = get_connection()

    try:
        rows = repository.search_album_images(
            connection,
            album_id,
            filters=filters,
            limit=PAGE_SIZE + 1,
            offset=offset
        )

        has_more = len(rows) > PAGE_SIZE
        images = [dict(row) for row in rows[:PAGE_SIZE]]

        return images, has_more

    finally:
        connection.close()
