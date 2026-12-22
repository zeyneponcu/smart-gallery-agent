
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


def get_images_page(
    connection: sqlite3.Connection,
    limit: int = 50,
    offset: int = 0
):
    """Fotoğrafları sayfalı olarak, en yeni kayıt önce gelecek şekilde getirir."""

    return connection.execute(
        """
        SELECT *
        FROM images
        ORDER BY id DESC
        LIMIT ? OFFSET ?
        """,
        (limit, offset)
    ).fetchall()


def search_images(
    connection: sqlite3.Connection,
    filters: dict,
    limit: int = 50,
    offset: int = 0
):
    """
    Doğrulanmış filtrelere göre fotoğrafları arar.

    - Kategori: Belirtilmişse tam eşleşme.
    - Etiketler: En az birinin eşleşmesi yeterlidir (OR).
    - Tarihler: captured_at alanına uygulanır.
    - AI ve kullanıcı etiketleri birlikte aranır.
    """

    conditions = []
    parameters = []

    category = filters.get("category")
    tags = filters.get("tags", [])
    date_from = filters.get("date_from")
    date_to = filters.get("date_to")

    # Kategori filtresi
    if category:
        conditions.append("categories.code = ?")
        parameters.append(category)

    # Etiket filtresi: Etiketlerden herhangi biri eşleşebilir.
    if tags:
        placeholders = ", ".join("?" for _ in tags)

        conditions.append(
            f"""
            EXISTS (
                SELECT 1
                FROM image_tags
                INNER JOIN tags
                    ON image_tags.tag_id = tags.id
                WHERE image_tags.image_id = images.id
                AND LOWER(TRIM(tags.name)) IN ({placeholders})
            )
            """
        )

        parameters.extend(tags)

    # Başlangıç tarihi
    if date_from:
        conditions.append(
            "date(images.captured_at) >= date(?)"
        )
        parameters.append(date_from)

    # Bitiş tarihi
    if date_to:
        conditions.append(
            "date(images.captured_at) <= date(?)"
        )
        parameters.append(date_to)

    # Temel sorgu
    query = """
        SELECT images.*
        FROM images
        LEFT JOIN image_analysis
            ON images.id = image_analysis.image_id
        LEFT JOIN categories
            ON image_analysis.category_id = categories.id
    """

    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    query += """
        ORDER BY images.id DESC
        LIMIT ? OFFSET ?
    """

    parameters.extend([limit, offset])

    return connection.execute(
        query,
        parameters
    ).fetchall()


def get_recent_images(connection: sqlite3.Connection, limit: int = 6):
    """Veritabanına en son eklenen fotoğrafları getirir."""

    return connection.execute(
        """
        SELECT *
        FROM images
        ORDER BY id DESC
        LIMIT ?
        """,
        (limit,)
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


def get_image_count(connection: sqlite3.Connection) -> int:
    """Veritabanındaki toplam fotoğraf sayısını getirir."""

    row = connection.execute(
        "SELECT COUNT(*) AS total FROM images"
    ).fetchone()

    return row["total"]


def get_analyzed_image_count(connection: sqlite3.Connection) -> int:
    """Yapay zekâ analizi tamamlanmış fotoğraf sayısını getirir."""

    row = connection.execute(
        "SELECT COUNT(*) AS total FROM image_analysis"
    ).fetchone()

    return row["total"]


# --------------------------------------------------
# IMAGE DELETION OPERATIONS
# --------------------------------------------------

def delete_image(
    connection: sqlite3.Connection,
    image_id: int
) -> bool:
    """
    Tek bir fotoğrafın veritabanı kaydını siler.

    İlişkili analiz, OCR ve etiket bağlantıları
    foreign key CASCADE sayesinde otomatik silinir.

    Orijinal fotoğraf dosyasına dokunulmaz.

    Fotoğraf bulunamazsa False döndürür.
    """

    if isinstance(image_id, bool) or not isinstance(image_id, int) or image_id <= 0:
        raise ValueError("Geçerli bir fotoğraf ID'si verilmelidir.")

    with connection:
        cursor = connection.execute(
            "DELETE FROM images WHERE id = ?",
            (image_id,)
        )

    return cursor.rowcount > 0


def delete_images(
    connection: sqlite3.Connection,
    image_ids: list[int]
) -> int:
    """
    Birden fazla fotoğrafın veritabanı kayıtlarını siler.

    ID listesindeki tekrarlar ayıklanır.
    Listede bulunmayan bir fotoğraf ID'si varsa
    hiçbir kayıt silinmeden ValueError oluşturulur.

    Orijinal fotoğraf dosyalarına dokunulmaz.

    Silinen fotoğraf sayısını döndürür.
    """

    if not isinstance(image_ids, list):
        raise ValueError("Fotoğraf ID'leri liste olarak verilmelidir.")

    if not image_ids:
        return 0

    for image_id in image_ids:
        if (
            isinstance(image_id, bool)
            or not isinstance(image_id, int)
            or image_id <= 0
        ):
            raise ValueError("Listedeki tüm fotoğraf ID'leri pozitif tam sayı olmalıdır.")

    # Tekrarlanan ID'leri kaldır.
    unique_ids = list(dict.fromkeys(image_ids))

    placeholders = ", ".join("?" for _ in unique_ids)

    with connection:
        rows = connection.execute(
            f"""
            SELECT id
            FROM images
            WHERE id IN ({placeholders})
            """,
            unique_ids
        ).fetchall()

        existing_ids = {row["id"] for row in rows}

        missing_ids = set(unique_ids) - existing_ids

        if missing_ids:
            raise ValueError(
                f"Veritabanında bulunamayan fotoğraf ID'leri: {sorted(missing_ids)}"
            )

        connection.execute(
            f"""
            DELETE FROM images
            WHERE id IN ({placeholders})
            """,
            unique_ids
        )

    return len(unique_ids)


def delete_all_images(
    connection: sqlite3.Connection
) -> int:
    """
    Galerideki bütün fotoğraf kayıtlarını siler.

    İlişkili analiz, OCR ve etiket bağlantıları
    otomatik temizlenir.

    Tags ve categories tabloları korunur.
    Orijinal fotoğraf dosyalarına dokunulmaz.

    Silinen fotoğraf sayısını döndürür.
    """

    with connection:
        cursor = connection.execute(
            "DELETE FROM images"
        )

    return cursor.rowcount
