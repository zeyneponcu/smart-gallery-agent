
import sqlite3

import pytest
from PIL import Image, TiffImagePlugin

from gallery_agent.database.models import create_tables
from gallery_agent.scanner.image_scanner import scan_directory
from gallery_agent.database import repository

@pytest.fixture
def db_connection():
    """Her test için bağımsız ve geçici veritabanı oluşturur."""

    connection = sqlite3.connect(":memory:")
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    create_tables(connection)

    yield connection

    connection.close()


@pytest.fixture
def photo_folder(tmp_path):
    """Testler için geçici bir fotoğraf klasörü oluşturur."""

    folder = tmp_path / "photos"
    folder.mkdir()

    return folder


def create_test_image(path, size=(100, 80), color="blue"):
    """Belirtilen konumda örnek JPEG görsel oluşturur."""

    image = Image.new("RGB", size, color=color)
    image.save(path, format="JPEG")


def test_scan_adds_new_image(db_connection, photo_folder):
    """Yeni fotoğrafın veritabanına eklendiğini kontrol eder."""

    photo_path = photo_folder / "photo.jpg"
    create_test_image(photo_path)

    results = scan_directory(
        db_connection,
        str(photo_folder)
    )

    image = db_connection.execute(
        "SELECT * FROM images"
    ).fetchone()

    assert results["added"] == 1
    assert results["updated"] == 0
    assert results["unchanged"] == 0

    assert image is not None
    assert image["file_name"] == "photo.jpg"
    assert image["width"] == 100
    assert image["height"] == 80


def test_scan_skips_unchanged_image(db_connection, photo_folder):
    """Aynı fotoğrafın tekrar tarandığında yeniden eklenmediğini kontrol eder."""

    photo_path = photo_folder / "photo.jpg"
    create_test_image(photo_path)

    first_results = scan_directory(
        db_connection,
        str(photo_folder)
    )

    second_results = scan_directory(
        db_connection,
        str(photo_folder)
    )

    count = db_connection.execute(
        "SELECT COUNT(*) FROM images"
    ).fetchone()[0]

    assert first_results["added"] == 1
    assert second_results["added"] == 0
    assert second_results["unchanged"] == 1
    assert count == 1



def test_scan_updates_changed_image(db_connection, photo_folder):
    """Değiştirilen fotoğrafın metadata ve analiz kayıtlarını kontrol eder."""

    photo_path = photo_folder / "photo.jpg"

    create_test_image(
        photo_path,
        size=(100, 80),
        color="blue"
    )

    scan_directory(
        db_connection,
        str(photo_folder)
    )

    image = db_connection.execute(
        "SELECT id FROM images"
    ).fetchone()

    image_id = image["id"]

    # Fotoğraf için eski analiz ve OCR kayıtları oluştur
    repository.save_image_analysis(
        db_connection,
        image_id,
        description="Eski fotoğraf açıklaması",
        scene="Sahil",
        model_name="Gemma 3 4B"
    )

    repository.save_ocr_result(
        db_connection,
        image_id,
        extracted_text="Eski OCR metni",
        language="tr",
        engine_name="EasyOCR"
    )

    # Aynı dosyayı farklı boyut ve içerikle yeniden oluştur
    create_test_image(
        photo_path,
        size=(200, 150),
        color="red"
    )

    results = scan_directory(
        db_connection,
        str(photo_folder)
    )

    updated_image = db_connection.execute(
        "SELECT * FROM images WHERE id = ?",
        (image_id,)
    ).fetchone()

    analysis = repository.get_image_analysis(
        db_connection,
        image_id
    )

    ocr_result = repository.get_ocr_result(
        db_connection,
        image_id
    )

    assert results["updated"] == 1
    assert updated_image["width"] == 200
    assert updated_image["height"] == 150

    assert analysis is None
    assert ocr_result is None


def test_scan_finds_nested_images(db_connection, photo_folder):
    """Alt klasörlerdeki fotoğrafların da bulunduğunu kontrol eder."""

    nested_folder = photo_folder / "tatil" / "antalya"
    nested_folder.mkdir(parents=True)

    create_test_image(photo_folder / "photo1.jpg")
    create_test_image(nested_folder / "photo2.jpg")

    results = scan_directory(
        db_connection,
        str(photo_folder)
    )

    count = db_connection.execute(
        "SELECT COUNT(*) FROM images"
    ).fetchone()[0]

    assert results["added"] == 2
    assert count == 2


def test_scan_ignores_unsupported_extensions(db_connection, photo_folder):
    """Desteklenmeyen dosya uzantılarının taranmadığını kontrol eder."""

    create_test_image(photo_folder / "photo.jpg")

    text_file = photo_folder / "document.txt"
    text_file.write_text("Bu bir test dosyasıdır.")

    results = scan_directory(
        db_connection,
        str(photo_folder)
    )

    count = db_connection.execute(
        "SELECT COUNT(*) FROM images"
    ).fetchone()[0]

    assert results["added"] == 1
    assert count == 1


def test_scan_reads_exif_capture_date(db_connection, photo_folder):
    """EXIF çekim tarihinin doğru okunduğunu kontrol eder."""

    photo_path = photo_folder / "exif_photo.jpg"

    exif = Image.Exif()
    exif[36867] = "2025:08:15 14:30:00"

    image = Image.new("RGB", (100, 80), color="green")
    image.save(photo_path, format="JPEG", exif=exif)

    results = scan_directory(
        db_connection,
        str(photo_folder)
    )

    record = db_connection.execute(
        "SELECT captured_at FROM images"
    ).fetchone()

    assert results["added"] == 1
    assert record["captured_at"] == "2025-08-15T14:30:00"


def test_scan_continues_after_corrupt_image(db_connection, photo_folder):
    """Bozuk görselin diğer fotoğrafların taranmasını engellemediğini kontrol eder."""

    corrupt_photo = photo_folder / "corrupt.jpg"
    corrupt_photo.write_bytes(b"Bu bozuk bir fotograf dosyasidir.")

    valid_photo = photo_folder / "valid.jpg"
    create_test_image(valid_photo)

    results = scan_directory(
        db_connection,
        str(photo_folder)
    )

    count = db_connection.execute(
        "SELECT COUNT(*) FROM images"
    ).fetchone()[0]

    assert results["added"] == 1
    assert len(results["errors"]) == 1
    assert "corrupt.jpg" in results["errors"][0]["file"]
    assert count == 1


def test_scan_updates_changed_image_preserves_user_tags(
    db_connection,
    photo_folder
):
    """Fotoğraf değiştiğinde AI etiketleri silinir, kullanıcı etiketleri korunur."""

    from PIL import Image

    image_path = photo_folder / "changed_photo.jpg"

    # İlk fotoğrafı oluştur ve galeriye kaydet
    Image.new("RGB", (200, 100), color="red").save(image_path)

    scan_directory(db_connection, photo_folder)

    image = repository.get_image_by_path(
        db_connection,
        str(image_path.resolve())
    )

    image_id = image["id"]

    # Analiz ve OCR kayıtları oluştur
    repository.save_image_analysis(
        db_connection,
        image_id,
        description="İlk analiz",
        category_code="nature"
    )

    repository.save_ocr_result(
        db_connection,
        image_id,
        extracted_text="Örnek metin"
    )

    # AI ve kullanıcı etiketleri oluştur
    ai_tag = repository.add_tag(
        db_connection,
        "ai-etiketi",
        "object"
    )

    user_tag = repository.add_tag(
        db_connection,
        "benim-etiketim",
        "general"
    )

    repository.add_tag_to_image(
        db_connection,
        image_id,
        ai_tag,
        source="ai"
    )

    repository.add_tag_to_image(
        db_connection,
        image_id,
        user_tag,
        source="user"
    )

    # Fotoğrafı değiştir
    Image.new("RGB", (400, 300), color="blue").save(image_path)

    # Yeniden tara
    result = scan_directory(db_connection, photo_folder)

    assert result["updated"] == 1

    # Eski analiz ve OCR silinmiş olmalı
    assert repository.get_image_analysis(db_connection, image_id) is None
    assert repository.get_ocr_result(db_connection, image_id) is None

    # Kullanıcı etiketi korunmalı, AI etiketi silinmeli
    tags = repository.get_image_tags(
        db_connection,
        image_id
    )

    tag_sources = {
        (row["name"], row["source"])
        for row in tags
    }

    assert ("ai-etiketi", "ai") not in tag_sources
    assert ("benim-etiketim", "user") in tag_sources

