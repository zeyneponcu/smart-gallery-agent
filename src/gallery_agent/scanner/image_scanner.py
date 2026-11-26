
from datetime import datetime
from pathlib import Path
import sqlite3

from PIL import Image, ExifTags

from gallery_agent.database import repository


# Taranacak fotoğraf formatları
SUPPORTED_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp"
}



def get_capture_date(image: Image.Image):
    """
    Fotoğrafın EXIF bilgilerinden çekim tarihini alır.
    Öncelik sırası: DateTimeOriginal, DateTimeDigitized, DateTime.
    EXIF alt dizininde veya ana dizinde arama yapar.
    Bilgi bulunamazsa None döndürür.
    """

    try:
        exif = image.getexif()
        exif_ifd = exif.get_ifd(ExifTags.IFD.Exif)

        date_value = (
            exif_ifd.get(36867)
            or exif.get(36867)
            or exif_ifd.get(36868)
            or exif.get(36868)
            or exif.get(306)
        )

        if not date_value:
            return None

        capture_date = datetime.strptime(
            str(date_value),
            "%Y:%m:%d %H:%M:%S"
        )

        return capture_date.isoformat(timespec="seconds")

    except (ValueError, TypeError, KeyError, AttributeError):
        return None


def get_image_metadata(file_path: Path):
    """
    Fotoğrafın temel metadata bilgilerini çıkarır.
    """

    file_stat = file_path.stat()

    modified_at = datetime.fromtimestamp(
        file_stat.st_mtime
    ).isoformat(timespec="microseconds")

    with Image.open(file_path) as image:
        width, height = image.size
        captured_at = get_capture_date(image)

        # Görselin gerçekten okunabilir olduğunu kontrol et
        image.load()

    return {
        "file_path": str(file_path.resolve()),
        "file_name": file_path.name,
        "extension": file_path.suffix.lower(),
        "file_size": file_stat.st_size,
        "modified_at": modified_at,
        "width": width,
        "height": height,
        "captured_at": captured_at
    }


def scan_directory(
    connection: sqlite3.Connection,
    folder_path: str
):
    """
    Belirtilen klasörü ve alt klasörlerini tarar.

    Yeni fotoğrafları veritabanına ekler.
    Değişen fotoğrafların metadata bilgilerini günceller.
    Değişmeyen fotoğrafları tekrar işlemez.
    """

    root = Path(folder_path).expanduser()

    if not root.exists():
        raise FileNotFoundError(
            f"Klasör bulunamadı: {root}"
        )

    if not root.is_dir():
        raise NotADirectoryError(
            f"Belirtilen yol bir klasör değil: {root}"
        )

    results = {
        "added": 0,
        "updated": 0,
        "unchanged": 0,
        "errors": []
    }

    for file_path in root.rglob("*"):

        if not file_path.is_file():
            continue

        if file_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue

        try:
            metadata = get_image_metadata(file_path)

            existing_image = repository.get_image_by_path(
                connection,
                metadata["file_path"]
            )

            if existing_image is None:

                repository.add_image(
                    connection,
                    **metadata
                )

                results["added"] += 1

            else:
                is_changed = (
                    existing_image["file_size"] != metadata["file_size"]
                    or existing_image["modified_at"] != metadata["modified_at"]
                )

                if is_changed:

                    repository.update_image_metadata(
                        connection,
                        image_id=existing_image["id"],
                        file_name=metadata["file_name"],
                        extension=metadata["extension"],
                        file_size=metadata["file_size"],
                        modified_at=metadata["modified_at"],
                        width=metadata["width"],
                        height=metadata["height"],
                        captured_at=metadata["captured_at"]
                    )

                    results["updated"] += 1

                else:
                    results["unchanged"] += 1

        except (OSError, ValueError, Image.DecompressionBombError) as error:
            results["errors"].append({
                "file": str(file_path),
                "error": str(error)
            })

    return results
