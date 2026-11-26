import sqlite3


# --------------------------------------------------
# IMAGE OPERATIONS
# --------------------------------------------------

def add_image(
    connection: sqlite3.Connection,
    file_path: str,
    file_name: str,
    file_size: int,
    extension: str = None,
    modified_at: str = None,
    width: int = None,
    height: int = None,
    captured_at: str = None
) -> int:
    """
    Yeni fotoğraf kaydı oluşturur.
    Aynı dosya yolu zaten kayıtlıysa mevcut ID'yi döndürür.
    """

    connection.execute(
        """
        INSERT INTO images (
            file_path,
            file_name,
            extension,
            file_size,
            modified_at,
            width,
            height,
            captured_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(file_path) DO NOTHING
        """,
        (
            file_path,
            file_name,
            extension,
            file_size,
            modified_at,
            width,
            height,
            captured_at
        )
    )

    row = connection.execute(
        "SELECT id FROM images WHERE file_path = ?",
        (file_path,)
    ).fetchone()

    connection.commit()
    return row["id"]


def get_image_by_id(
    connection: sqlite3.Connection,
    image_id: int
):
    """ID üzerinden fotoğraf kaydını getirir."""

    return connection.execute(
        "SELECT * FROM images WHERE id = ?",
        (image_id,)
    ).fetchone()


def get_image_by_path(
    connection: sqlite3.Connection,
    file_path: str
):
    """Dosya yolu üzerinden fotoğraf kaydını getirir."""

    return connection.execute(
        "SELECT * FROM images WHERE file_path = ?",
        (file_path,)
    ).fetchone()


def update_image_metadata(
    connection: sqlite3.Connection,
    image_id: int,
    file_name: str,
    extension: str,
    file_size: int,
    modified_at: str,
    width: int,
    height: int,
    captured_at: str = None
):
    """
    Fotoğrafın metadata bilgilerini günceller.
    Eski yapay zeka analizi ve OCR sonuçlarını geçersiz kılar.
    """

    # Fotoğraf değiştiği için eski analiz sonuçlarını temizle
    connection.execute(
        "DELETE FROM image_analysis WHERE image_id = ?",
        (image_id,)
    )

    connection.execute(
        "DELETE FROM ocr_results WHERE image_id = ?",
        (image_id,)
    )

    # Güncel metadata bilgilerini kaydet
    connection.execute(
        """
        UPDATE images
        SET
            file_name = ?,
            extension = ?,
            file_size = ?,
            modified_at = ?,
            width = ?,
            height = ?,
            captured_at = ?
        WHERE id = ?
        """,
        (
            file_name,
            extension,
            file_size,
            modified_at,
            width,
            height,
            captured_at,
            image_id
        )
    )

    connection.commit()


def get_all_images(connection: sqlite3.Connection):
    """Veritabanındaki bütün fotoğrafları getirir."""

    return connection.execute(
        "SELECT * FROM images ORDER BY id"
    ).fetchall()


def update_image_path(
    connection: sqlite3.Connection,
    image_id: int,
    new_path: str,
    new_name: str
):
    """Fotoğrafın dosya yolu ve adını günceller."""

    connection.execute(
        """
        UPDATE images
        SET file_path = ?, file_name = ?
        WHERE id = ?
        """,
        (new_path, new_name, image_id)
    )

    connection.commit()


# --------------------------------------------------
# IMAGE ANALYSIS OPERATIONS
# --------------------------------------------------

def save_image_analysis(
    connection: sqlite3.Connection,
    image_id: int,
    description: str = None,
    scene: str = None,
    objects_json: str = None,
    model_name: str = None
):
    """Fotoğrafın yapay zeka analizini kaydeder veya günceller."""

    connection.execute(
        """
        INSERT INTO image_analysis (
            image_id,
            description,
            scene,
            objects_json,
            model_name
        )
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(image_id) DO UPDATE SET
            description = excluded.description,
            scene = excluded.scene,
            objects_json = excluded.objects_json,
            model_name = excluded.model_name,
            analyzed_at = CURRENT_TIMESTAMP
        """,
        (
            image_id,
            description,
            scene,
            objects_json,
            model_name
        )
    )

    connection.commit()


def get_image_analysis(
    connection: sqlite3.Connection,
    image_id: int
):
    """Fotoğrafın yapay zeka analizini getirir."""

    return connection.execute(
        "SELECT * FROM image_analysis WHERE image_id = ?",
        (image_id,)
    ).fetchone()


# --------------------------------------------------
# OCR OPERATIONS
# --------------------------------------------------

def save_ocr_result(
    connection: sqlite3.Connection,
    image_id: int,
    extracted_text: str = None,
    language: str = None,
    engine_name: str = None
):
    """OCR sonucunu kaydeder veya günceller."""

    connection.execute(
        """
        INSERT INTO ocr_results (
            image_id,
            extracted_text,
            language,
            engine_name
        )
        VALUES (?, ?, ?, ?)
        ON CONFLICT(image_id) DO UPDATE SET
            extracted_text = excluded.extracted_text,
            language = excluded.language,
            engine_name = excluded.engine_name,
            processed_at = CURRENT_TIMESTAMP
        """,
        (
            image_id,
            extracted_text,
            language,
            engine_name
        )
    )

    connection.commit()


def get_ocr_result(
    connection: sqlite3.Connection,
    image_id: int
):
    """Fotoğrafın OCR sonucunu getirir."""

    return connection.execute(
        "SELECT * FROM ocr_results WHERE image_id = ?",
        (image_id,)
    ).fetchone()


# --------------------------------------------------
# TAG OPERATIONS
# --------------------------------------------------

def add_tag(
    connection: sqlite3.Connection,
    name: str,
    category: str = "general"
) -> int:
    """Etiket oluşturur veya mevcut etiketin ID'sini döndürür."""

    connection.execute(
        """
        INSERT INTO tags (name, category)
        VALUES (?, ?)
        ON CONFLICT(name, category) DO NOTHING
        """,
        (name.strip(), category)
    )

    row = connection.execute(
        """
        SELECT id FROM tags
        WHERE name = ? AND category = ?
        """,
        (name.strip(), category)
    ).fetchone()

    connection.commit()
    return row["id"]


def add_tag_to_image(
    connection: sqlite3.Connection,
    image_id: int,
    tag_id: int
):
    """Bir etiketi fotoğrafa bağlar."""

    connection.execute(
        """
        INSERT INTO image_tags (image_id, tag_id)
        VALUES (?, ?)
        ON CONFLICT(image_id, tag_id) DO NOTHING
        """,
        (image_id, tag_id)
    )

    connection.commit()


def get_image_tags(
    connection: sqlite3.Connection,
    image_id: int
):
    """Fotoğrafa bağlı etiketleri getirir."""

    return connection.execute(
        """
        SELECT tags.id, tags.name, tags.category
        FROM tags
        INNER JOIN image_tags
            ON tags.id = image_tags.tag_id
        WHERE image_tags.image_id = ?
        ORDER BY tags.name
        """,
        (image_id,)
    ).fetchall()
