
import sqlite3


# --------------------------------------------------
# IMAGE CRUD OPERATIONS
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
    """Yeni fotoğraf kaydı oluşturur. Dosya yolu mevcutsa ID'sini döndürür."""

    connection.execute(
        """
        INSERT INTO images (
            file_path, file_name, extension, file_size,
            modified_at, width, height, captured_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(file_path) DO NOTHING
        """,
        (
            file_path, file_name, extension, file_size,
            modified_at, width, height, captured_at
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

    Fotoğraf değiştiğinde eski AI analizi, OCR sonucu ve
    AI etiketleri temizlenir. Kullanıcı etiketleri korunur.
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
    """Doğrulanmış kategori, etiket ve tarih filtrelerine göre fotoğrafları arar."""

    conditions = []
    parameters = []

    category = filters.get("category")
    tags = filters.get("tags", [])
    date_from = filters.get("date_from")
    date_to = filters.get("date_to")

    if category:
        conditions.append("categories.code = ?")
        parameters.append(category)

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

    if date_from:
        conditions.append("date(images.captured_at) >= date(?)")
        parameters.append(date_from)

    if date_to:
        conditions.append("date(images.captured_at) <= date(?)")
        parameters.append(date_to)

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

    return connection.execute(query, parameters).fetchall()


def get_recent_images(
    connection: sqlite3.Connection,
    limit: int = 6
):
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


def get_image_count(connection: sqlite3.Connection) -> int:
    """Veritabanındaki toplam fotoğraf sayısını getirir."""

    row = connection.execute(
        "SELECT COUNT(*) AS total FROM images"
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
    """Birden fazla fotoğrafın veritabanı kayıtlarını siler."""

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
            raise ValueError(
                "Listedeki tüm fotoğraf ID'leri pozitif tam sayı olmalıdır."
            )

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
    """Galerideki bütün fotoğraf kayıtlarını siler."""

    with connection:
        cursor = connection.execute(
            "DELETE FROM images"
        )

    return cursor.rowcount
