
import streamlit as st

from gallery_agent.database.connection import get_connection
from gallery_agent.database import repository
from gallery_agent.file_manager import deletion_service



def get_gallery_images():
    """Galerideki fotoğrafları getirir."""

    connection = get_connection()

    try:
        images = repository.get_all_images(connection)
        return [dict(image) for image in images]

    finally:
        connection.close()


def delete_single_image(image_id):
    """Tek fotoğrafı siler."""

    connection = get_connection()

    try:
        return deletion_service.delete_single_image(
            connection,
            image_id
        )

    finally:
        connection.close()


def delete_selected_images(image_ids):
    """Seçilen fotoğrafları siler."""

    connection = get_connection()

    try:
        return deletion_service.delete_selected_images(
            connection,
            image_ids
        )

    finally:
        connection.close()


def clear_gallery():
    """Galerideki bütün fotoğraf kayıtlarını siler."""

    connection = get_connection()

    try:
        return deletion_service.clear_gallery(connection)

    finally:
        connection.close()


def render_deletion_section():
    """Galeriden fotoğraf silme arayüzünü oluşturur."""

    st.subheader("Galeriden fotoğraf silme")

    st.warning(
        "Bu işlemler fotoğrafları yalnızca uygulamanın "
        "veritabanından kaldırır. Bilgisayarındaki orijinal "
        "dosyalar silinmez."
    )

    images = get_gallery_images()

    if not images:
        st.info("Galeride silinebilecek fotoğraf bulunmuyor.")
        return

    image_map = {
        image["id"]: image
        for image in images
    }

    image_ids = list(image_map.keys())

    def format_image(image_id):
        image = image_map[image_id]
        return f"{image['file_name']} (ID: {image_id})"

    # Tek fotoğraf silme
    with st.expander("Tek fotoğraf sil", expanded=True):

        selected_image_id = st.selectbox(
            "Silinecek fotoğraf",
            options=image_ids,
            format_func=format_image,
            key="delete_single_image"
        )

        confirm_single = st.checkbox(
            "Bu fotoğrafı galeriden kaldırmak istediğimi onaylıyorum.",
            key="confirm_single_delete"
        )

        if st.button(
            "Fotoğrafı sil",
            disabled=not confirm_single,
            key="delete_single_button"
        ):
            try:
                deleted = delete_single_image(selected_image_id)

                if deleted:
                    st.success("Fotoğraf galeriden kaldırıldı.")
                else:
                    st.warning("Fotoğraf zaten galeride bulunmuyor.")

                st.rerun()

            except Exception as error:
                st.error(f"Silme işlemi başarısız: {error}")

    # Birden fazla fotoğraf silme
    with st.expander("Seçilen fotoğrafları sil"):

        selected_image_ids = st.multiselect(
            "Silinecek fotoğrafları seç",
            options=image_ids,
            format_func=format_image,
            key="delete_selected_images"
        )

        st.caption(
            f"Seçilen fotoğraf sayısı: {len(selected_image_ids)}"
        )

        confirm_selected = st.checkbox(
            "Seçtiğim fotoğrafları galeriden kaldırmak istiyorum.",
            key="confirm_selected_delete"
        )

        if st.button(
            "Seçilen fotoğrafları sil",
            disabled=(
                not selected_image_ids or not confirm_selected
            ),
            key="delete_selected_button"
        ):
            try:
                deleted_count = delete_selected_images(
                    selected_image_ids
                )

                st.success(
                    f"{deleted_count} fotoğraf galeriden kaldırıldı."
                )

                st.rerun()

            except Exception as error:
                st.error(f"Toplu silme başarısız: {error}")

    # Tüm galeriyi temizleme
    with st.expander("Tüm galeriyi temizle"):

        st.error(
            f"Bu işlem galerideki {len(images)} fotoğrafın "
            "veritabanı kayıtlarını kaldıracaktır."
        )

        confirm_all = st.checkbox(
            "Galerideki bütün fotoğrafları kaldırmak istediğimi onaylıyorum.",
            key="confirm_clear_gallery"
        )

        if st.button(
            "Tüm galeriyi temizle",
            disabled=not confirm_all,
            type="primary",
            key="clear_gallery_button"
        ):
            try:
                deleted_count = clear_gallery()

                st.success(
                    f"Galeri temizlendi. "
                    f"Kaldırılan fotoğraf sayısı: {deleted_count}"
                )

                st.rerun()

            except Exception as error:
                st.error(f"Galeri temizlenemedi: {error}")


def render_operations():
    st.title("📁 İşlemler")
    st.caption(
        "Fotoğrafların üzerinde toplu işlemler gerçekleştir."
    )

    st.subheader("Yapay zekâ ile fotoğraf analizi")

    st.write(
        "Fotoğraflarını Gemma 3 4B modeliyle analiz ederek "
        "açıklama, sahne, kategori ve etiket bilgileri oluştur."
    )

    connection = get_connection()

    try:
        total_images = repository.get_image_count(connection)
        analyzed_images = repository.get_analyzed_image_count(connection)

    finally:
        connection.close()

    unanalyzed_images = total_images - analyzed_images

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Toplam fotoğraf", total_images)

    with col2:
        st.metric("Analiz edilen", analyzed_images)

    with col3:
        st.metric("Analiz edilmeyen", unanalyzed_images)

    
    st.divider()

    render_deletion_section()

    st.divider()

    st.subheader("Diğer toplu işlemler")

    st.info(
        "Fotoğraf taşıma, kopyalama ve toplu düzenleme "
        "işlemlerini burada geliştireceğiz."
    )
