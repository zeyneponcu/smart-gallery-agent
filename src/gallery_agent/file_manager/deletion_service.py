
"""
Galerideki fotoğraf kayıtlarının silinmesini yönetir.

Bu modül yalnızca veritabanındaki kayıtları siler.
Bilgisayardaki orijinal fotoğraf dosyalarına dokunmaz.
"""

from gallery_agent.database import repository


def delete_single_image(connection, image_id: int) -> bool:
    """Tek bir fotoğrafı galeriden kaldırır."""

    return repository.delete_image(connection, image_id)


def delete_selected_images(connection, image_ids: list[int]) -> int:
    """Seçilen fotoğrafları galeriden topluca kaldırır."""

    return repository.delete_images(connection, image_ids)


def clear_gallery(connection) -> int:
    """Galerideki bütün fotoğraf kayıtlarını temizler."""

    return repository.delete_all_images(connection)
