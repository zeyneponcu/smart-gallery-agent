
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

    Fotoğraf değiştiğinde:
    - Eski AI analizi silinir.
    - Eski OCR sonucu silinir.
    - Yalnızca AI tarafından eklenen etiketler silinir.
    - Kullanıcının eklediği etiketler korunur.
    """

    connection.execute(
        "DELETE FROM image_analysis WHERE image_id = ?",
        (image_id,)
    )

    connection.execute(
        "DELETE FROM ocr_results WHERE image_id = ?",
        (image_id,)
    )

    connection.execute(
        """
        DELETE FROM image_tags
        WHERE image_id = ? AND source = 'ai'
        """,
        (image_id,)
    )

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
# CATEGORY OPERATIONS
# --------------------------------------------------

def get_category_by_code(
    connection: sqlite3.Connection,
    category_code: str
):
    """Kategori kodu üzerinden kategori kaydını getirir."""

    return connection.execute(
        "SELECT * FROM categories WHERE code = ?",
        (category_code,)
    ).fetchone()


def get_all_categories(connection: sqlite3.Connection):
    """Tanımlı bütün ana kategorileri getirir."""

    return connection.execute(
        "SELECT * FROM categories ORDER BY display_name"
    ).fetchall()


# --------------------------------------------------
# IMAGE ANALYSIS OPERATIONS
# --------------------------------------------------

def save_image_analysis(
    connection: sqlite3.Connection,
    image_id: int,
    description: str = None,
    scene: str = None,
    objects_json: str = None,
    model_name: str = None,
    category_code: str = "other",
    activities_json: str = None,
    colors_json: str = None
):
    """
    Fotoğrafın yapay zeka analizini kaydeder veya günceller.

    Ana kategori categories tablosundan bulunur.
    Geçersiz kategori kodu gelirse 'other' kullanılır.

    Yeni analiz kaydedildiğinde eski AI etiketleri temizlenir.
    Kullanıcı etiketleri korunur.
    """

    # Kategori kodunun geçerli olup olmadığını kontrol et
    category = get_category_by_code(connection, category_code)

    if category is None:
        category = get_category_by_code(connection, "other")

    if category is None:
        raise ValueError(
            "Veritabanında 'other' kategorisi bulunamadı."
        )

    category_id = category["id"]

    # Eski AI etiketlerini temizle
    connection.execute(
        """
        DELETE FROM image_tags
        WHERE image_id = ? AND source = 'ai'
        """,
        (image_id,)
    )

    # Analiz sonucunu kaydet veya güncelle
    connection.execute(
        """
        INSERT INTO image_analysis (
            image_id,
            category_id,
            description,
            scene,
            objects_json,
            activities_json,
            colors_json,
            model_name
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)

        ON CONFLICT(image_id) DO UPDATE SET
            category_id = excluded.category_id,
            description = excluded.description,
            scene = excluded.scene,
            objects_json = excluded.objects_json,
            activities_json = excluded.activities_json,
            colors_json = excluded.colors_json,
            model_name = excluded.model_name,
            analyzed_at = CURRENT_TIMESTAMP
        """,
        (
            image_id,
            category_id,
            description,
            scene,
            objects_json,
            activities_json,
            colors_json,
            model_name
        )
    )

    connection.commit()


def get_image_analysis(
    connection: sqlite3.Connection,
    image_id: int
):
    """Fotoğrafın yapay zeka analizini ve ana kategorisini getirir."""

    return connection.execute(
        """
        SELECT
            image_analysis.*,
            categories.code AS category_code,
            categories.display_name AS category_name
        FROM image_analysis
        INNER JOIN categories
            ON image_analysis.category_id = categories.id
        WHERE image_analysis.image_id = ?
        """,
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

    normalized_name = " ".join(name.strip().split())

    connection.execute(
        """
        INSERT INTO tags (name, category)
        VALUES (?, ?)
        ON CONFLICT(name, category) DO NOTHING
        """,
        (normalized_name, category)
    )

    row = connection.execute(
        """
        SELECT id FROM tags
        WHERE name = ? AND category = ?
        """,
        (normalized_name, category)
    ).fetchone()

    connection.commit()
    return row["id"]


def add_tag_to_image(
    connection: sqlite3.Connection,
    image_id: int,
    tag_id: int,
    source: str = "ai"
):
    """
    Bir etiketi fotoğrafa bağlar.

    source:
        ai   -> Yapay zeka tarafından eklenen etiket
        user -> Kullanıcı tarafından eklenen etiket
    """

    if source not in ("ai", "user"):
        raise ValueError("Etiket kaynağı 'ai' veya 'user' olmalıdır.")

    connection.execute(
        """
        INSERT INTO image_tags (image_id, tag_id, source)
        VALUES (?, ?, ?)
        ON CONFLICT(image_id, tag_id, source) DO NOTHING
        """,
        (image_id, tag_id, source)
    )

    connection.commit()


def replace_ai_tags_for_image(
    connection: sqlite3.Connection,
    image_id: int,
    tag_ids: list[int]
):
    """
    Fotoğrafın AI etiketlerini topluca yeniler.

    Eski AI etiketleri silinir ve yeni AI etiketleri eklenir.
    Kullanıcı etiketlerine dokunulmaz.
    """

    with connection:
        connection.execute(
            """
            DELETE FROM image_tags
            WHERE image_id = ? AND source = 'ai'
            """,
            (image_id,)
        )

        connection.executemany(
            """
            INSERT INTO image_tags (image_id, tag_id, source)
            VALUES (?, ?, 'ai')
            ON CONFLICT(image_id, tag_id, source) DO NOTHING
            """,
            [(image_id, tag_id) for tag_id in tag_ids]
        )


def get_image_tags(
    connection: sqlite3.Connection,
    image_id: int
):
    """Fotoğrafa bağlı etiketleri kaynak bilgisiyle birlikte getirir."""

    return connection.execute(
        """
        SELECT
            tags.id,
            tags.name,
            tags.category,
            image_tags.source
        FROM tags
        INNER JOIN image_tags
            ON tags.id = image_tags.tag_id
        WHERE image_tags.image_id = ?
        ORDER BY tags.name
        """,
        (image_id,)
    ).fetchall()
