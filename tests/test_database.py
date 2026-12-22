import pytest
from gallery_agent.database import repository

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
    "categories",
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


def test_delete_image_cascades_related_records(db_connection, tmp_path):
    """Fotoğraf silindiğinde ilişkili kayıtların temizlendiğini,
    ortak kayıtların ve orijinal dosyanın korunduğunu kontrol eder."""

    image_path = tmp_path / "photo.jpg"
    image_path.write_bytes(b"test image")

    image_id = repository.add_image(
        db_connection,
        file_path=str(image_path),
        file_name="photo.jpg",
        file_size=image_path.stat().st_size
    )

    # Analiz kaydı oluştur.
    repository.save_image_analysis(
        db_connection,
        image_id,
        description="Test fotoğrafı",
        category_code="nature"
    )

    # OCR kaydı oluştur.
    repository.save_ocr_result(
        db_connection,
        image_id,
        extracted_text="Test metni",
        language="tr",
        engine_name="EasyOCR"
    )

    # Etiket oluştur ve fotoğrafa bağla.
    tag_id = repository.add_tag(
        db_connection,
        "test-etiketi",
        "general"
    )

    repository.add_tag_to_image(
        db_connection,
        image_id,
        tag_id
    )

    category_count_before = len(
        repository.get_all_categories(db_connection)
    )

    # Repository fonksiyonuyla fotoğrafı sil.
    result = repository.delete_image(
        db_connection,
        image_id
    )

    # Fotoğraf ve ilişkili kayıtlar silinmiş olmalı.
    assert result is True
    assert repository.get_image_by_id(db_connection, image_id) is None
    assert repository.get_image_analysis(db_connection, image_id) is None
    assert repository.get_ocr_result(db_connection, image_id) is None
    assert repository.get_image_tags(db_connection, image_id) == []

    # Ortak etiket ve kategoriler korunmalı.
    remaining_tag = db_connection.execute(
        "SELECT id FROM tags WHERE id = ?",
        (tag_id,)
    ).fetchone()

    assert remaining_tag is not None
    assert len(repository.get_all_categories(db_connection)) == category_count_before

    # Orijinal dosya korunmalı.
    assert image_path.exists()



def test_delete_image_returns_false_for_missing_id(db_connection):
    """Olmayan fotoğraf ID'sinde silme yapılmadığını kontrol eder."""

    result = repository.delete_image(
        db_connection,
        999999
    )

    assert result is False


def test_delete_images_validates_all_ids_before_deleting(db_connection):
    """Toplu silmede geçersiz ID varsa hiçbir kaydın silinmediğini kontrol eder."""

    first_id = repository.add_image(
        db_connection,
        file_path="C:/test/first.jpg",
        file_name="first.jpg",
        file_size=100000
    )

    second_id = repository.add_image(
        db_connection,
        file_path="C:/test/second.jpg",
        file_name="second.jpg",
        file_size=200000
    )

    # Geçersiz ID nedeniyle işlem tamamen iptal edilmeli.
    with pytest.raises(ValueError):
        repository.delete_images(
            db_connection,
            [first_id, second_id, 999999]
        )

    assert repository.get_image_by_id(db_connection, first_id) is not None
    assert repository.get_image_by_id(db_connection, second_id) is not None

    # Geçerli ID'lerle toplu silme yapılmalı.
    deleted_count = repository.delete_images(
        db_connection,
        [first_id, second_id, first_id]
    )

    assert deleted_count == 2
    assert repository.get_image_count(db_connection) == 0


def test_delete_all_images_preserves_shared_data_and_files(db_connection, tmp_path):
    """Tüm galeri silindiğinde ortak verilerin ve orijinal dosyaların
    korunduğunu kontrol eder."""

    first_path = tmp_path / "first.jpg"
    second_path = tmp_path / "second.jpg"

    first_path.write_bytes(b"first image")
    second_path.write_bytes(b"second image")

    first_id = repository.add_image(
        db_connection,
        file_path=str(first_path),
        file_name="first.jpg",
        file_size=first_path.stat().st_size
    )

    second_id = repository.add_image(
        db_connection,
        file_path=str(second_path),
        file_name="second.jpg",
        file_size=second_path.stat().st_size
    )

    # Analiz ve OCR kayıtları oluştur.
    repository.save_image_analysis(
        db_connection,
        first_id,
        description="Birinci fotoğraf",
        category_code="nature"
    )

    repository.save_ocr_result(
        db_connection,
        second_id,
        extracted_text="İkinci fotoğraf metni",
        language="tr",
        engine_name="EasyOCR"
    )

    # Ortak etiket oluştur.
    tag_id = repository.add_tag(
        db_connection,
        "ortak-etiket",
        "general"
    )

    category_count_before = len(
        repository.get_all_categories(db_connection)
    )

    # Tüm galeriyi temizle.
    deleted_count = repository.delete_all_images(db_connection)

    assert deleted_count == 2

    # Fotoğraf ve ilişkili kayıtlar temizlenmiş olmalı.
    assert repository.get_image_count(db_connection) == 0
    assert repository.get_analyzed_image_count(db_connection) == 0

    assert repository.get_image_analysis(db_connection, first_id) is None
    assert repository.get_ocr_result(db_connection, second_id) is None

    assert db_connection.execute(
        "SELECT COUNT(*) FROM image_tags"
    ).fetchone()[0] == 0

    assert db_connection.execute(
        "SELECT COUNT(*) FROM ocr_results"
    ).fetchone()[0] == 0

    # Ortak etiket ve kategoriler korunmalı.
    assert db_connection.execute(
        "SELECT id FROM tags WHERE id = ?",
        (tag_id,)
    ).fetchone() is not None

    assert len(repository.get_all_categories(db_connection)) == category_count_before

    # Orijinal dosyalar korunmalı.
    assert first_path.exists()
    assert second_path.exists()


def test_categories_are_created(db_connection):
    """10 ana kategorinin oluşturulduğunu kontrol eder."""

    categories = repository.get_all_categories(db_connection)

    assert len(categories) == 10

    category_codes = {row["code"] for row in categories}

    assert "people" in category_codes
    assert "nature" in category_codes
    assert "food" in category_codes
    assert "documents" in category_codes
    assert "other" in category_codes


def test_save_analysis_with_category(db_connection):
    """Analizle birlikte ana kategorinin kaydedilmesini kontrol eder."""

    image_id = repository.add_image(
        db_connection,
        file_path="C:/test/nature.jpg",
        file_name="nature.jpg",
        file_size=500000
    )

    repository.save_image_analysis(
        db_connection,
        image_id,
        description="Dağ ve göl manzarası.",
        scene="Dağ gölü",
        category_code="nature",
        activities_json='["yürüyüş"]',
        colors_json='["yeşil", "mavi"]',
        model_name="Gemma 3 4B"
    )

    analysis = repository.get_image_analysis(
        db_connection,
        image_id
    )

    assert analysis["category_code"] == "nature"
    assert analysis["category_name"] == "Doğa"
    assert analysis["activities_json"] == '["yürüyüş"]'
    assert analysis["colors_json"] == '["yeşil", "mavi"]'


def test_invalid_category_defaults_to_other(db_connection):
    """Geçersiz kategori geldiğinde other kullanılmasını kontrol eder."""

    image_id = repository.add_image(
        db_connection,
        file_path="C:/test/unknown.jpg",
        file_name="unknown.jpg",
        file_size=100000
    )

    repository.save_image_analysis(
        db_connection,
        image_id,
        category_code="invalid_category"
    )

    analysis = repository.get_image_analysis(
        db_connection,
        image_id
    )

    assert analysis["category_code"] == "other"


def test_user_and_ai_tags_can_coexist(db_connection):
    """Aynı etiketin hem AI hem kullanıcı kaynağıyla bağlanabilmesini kontrol eder."""

    image_id = repository.add_image(
        db_connection,
        file_path="C:/test/friends.jpg",
        file_name="friends.jpg",
        file_size=200000
    )

    tag_id = repository.add_tag(
        db_connection,
        "arkadaşlar",
        "people"
    )

    repository.add_tag_to_image(
        db_connection,
        image_id,
        tag_id,
        source="ai"
    )

    repository.add_tag_to_image(
        db_connection,
        image_id,
        tag_id,
        source="user"
    )

    tags = repository.get_image_tags(
        db_connection,
        image_id
    )

    assert len(tags) == 2
    assert {row["source"] for row in tags} == {"ai", "user"}


def test_replace_ai_tags_preserves_user_tags(db_connection):
    """AI etiketleri yenilenirken kullanıcı etiketlerinin korunmasını kontrol eder."""

    image_id = repository.add_image(
        db_connection,
        file_path="C:/test/trip.jpg",
        file_name="trip.jpg",
        file_size=300000
    )

    old_ai_tag = repository.add_tag(
        db_connection,
        "eski-ai-etiketi",
        "object"
    )

    new_ai_tag = repository.add_tag(
        db_connection,
        "yeni-ai-etiketi",
        "object"
    )

    user_tag = repository.add_tag(
        db_connection,
        "favorilerim",
        "general"
    )

    repository.add_tag_to_image(
        db_connection,
        image_id,
        old_ai_tag,
        source="ai"
    )

    repository.add_tag_to_image(
        db_connection,
        image_id,
        user_tag,
        source="user"
    )

    repository.replace_ai_tags_for_image(
        db_connection,
        image_id,
        [new_ai_tag]
    )

    tags = repository.get_image_tags(
        db_connection,
        image_id
    )

    tag_sources = {
        (row["name"], row["source"])
        for row in tags
    }

    assert ("eski-ai-etiketi", "ai") not in tag_sources
    assert ("yeni-ai-etiketi", "ai") in tag_sources
    assert ("favorilerim", "user") in tag_sources


def test_save_new_analysis_clears_only_ai_tags(db_connection):
    """Yeni analiz kaydedildiğinde yalnızca eski AI etiketlerinin silinmesini kontrol eder."""

    image_id = repository.add_image(
        db_connection,
        file_path="C:/test/analysis.jpg",
        file_name="analysis.jpg",
        file_size=250000
    )

    ai_tag = repository.add_tag(
        db_connection,
        "eski-analiz-etiketi",
        "object"
    )

    user_tag = repository.add_tag(
        db_connection,
        "kullanici-notu",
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

    repository.save_image_analysis(
        db_connection,
        image_id,
        description="Yeni analiz",
        category_code="people"
    )

    tags = repository.get_image_tags(
        db_connection,
        image_id
    )

    tag_sources = {
        (row["name"], row["source"])
        for row in tags
    }

    assert ("eski-analiz-etiketi", "ai") not in tag_sources
    assert ("kullanici-notu", "user") in tag_sources


def test_invalid_tag_source_raises_error(db_connection):
    """Geçersiz etiket kaynağının reddedilmesini kontrol eder."""

    image_id = repository.add_image(
        db_connection,
        file_path="C:/test/source.jpg",
        file_name="source.jpg",
        file_size=100000
    )

    tag_id = repository.add_tag(
        db_connection,
        "test-etiketi"
    )

    with pytest.raises(ValueError):
        repository.add_tag_to_image(
            db_connection,
            image_id,
            tag_id,
            source="unknown"
        )

