
import sqlite3
import pytest

from gallery_agent.database.models import create_tables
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


def test_tables_are_created(db_connection):
    """Beş temel tablonun oluşturulduğunu kontrol eder."""

    tables = db_connection.execute(
        """
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        """
    ).fetchall()

    table_names = {row["name"] for row in tables}

    expected_tables = {
        "images",
        "image_analysis",
        "ocr_results",
        "tags",
        "image_tags"
    }

    assert expected_tables.issubset(table_names)


def test_add_image(db_connection):
    """Fotoğraf kaydının başarıyla eklenmesini kontrol eder."""

    image_id = repository.add_image(
        db_connection,
        file_path="C:/test/photo.jpg",
        file_name="photo.jpg",
        extension=".jpg",
        file_size=500000,
        width=1920,
        height=1080
    )

    image = repository.get_image_by_id(
        db_connection,
        image_id
    )

    assert image is not None
    assert image["file_name"] == "photo.jpg"
    assert image["file_size"] == 500000


def test_duplicate_image(db_connection):
    """Aynı dosya yolunun ikinci kez kaydedilmesini engeller."""

    first_id = repository.add_image(
        db_connection,
        file_path="C:/test/photo.jpg",
        file_name="photo.jpg",
        file_size=500000
    )

    second_id = repository.add_image(
        db_connection,
        file_path="C:/test/photo.jpg",
        file_name="photo.jpg",
        file_size=500000
    )

    count = db_connection.execute(
        "SELECT COUNT(*) FROM images"
    ).fetchone()[0]

    assert first_id == second_id
    assert count == 1


def test_save_image_analysis(db_connection):
    """Yapay zeka analizinin kaydedilmesini kontrol eder."""

    image_id = repository.add_image(
        db_connection,
        file_path="C:/test/photo.jpg",
        file_name="photo.jpg",
        file_size=500000
    )

    repository.save_image_analysis(
        db_connection,
        image_id,
        description="Bir sahil fotoğrafı.",
        scene="Sahil",
        objects_json='["deniz", "kum"]',
        model_name="Gemma 3 4B"
    )

    analysis = repository.get_image_analysis(
        db_connection,
        image_id
    )

    assert analysis is not None
    assert analysis["scene"] == "Sahil"
    assert analysis["model_name"] == "Gemma 3 4B"


def test_add_tag_to_image(db_connection):
    """Etiket oluşturma ve fotoğrafa bağlama işlemini kontrol eder."""

    image_id = repository.add_image(
        db_connection,
        file_path="C:/test/photo.jpg",
        file_name="photo.jpg",
        file_size=500000
    )

    tag_id = repository.add_tag(
        db_connection,
        "sahil",
        "scene"
    )

    repository.add_tag_to_image(
        db_connection,
        image_id,
        tag_id
    )

    tags = repository.get_image_tags(
        db_connection,
        image_id
    )

    assert len(tags) == 1
    assert tags[0]["name"] == "sahil"


def test_delete_image_cascades_related_records(db_connection):
    """Fotoğraf silindiğinde ilişkili kayıtların da silindiğini kontrol eder."""

    image_id = repository.add_image(
        db_connection,
        file_path="C:/test/photo.jpg",
        file_name="photo.jpg",
        file_size=500000
    )

    tag_id = repository.add_tag(
        db_connection,
        "tatil",
        "activity"
    )

    repository.add_tag_to_image(
        db_connection,
        image_id,
        tag_id
    )

    db_connection.execute(
        "DELETE FROM images WHERE id = ?",
        (image_id,)
    )

    db_connection.commit()

    remaining_tags = repository.get_image_tags(
        db_connection,
        image_id
    )

    remaining_image = repository.get_image_by_id(
        db_connection,
        image_id
    )

    assert remaining_image is None
    assert len(remaining_tags) == 0
