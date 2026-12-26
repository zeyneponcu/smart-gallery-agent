
import sqlite3


# --------------------------------------------------
# ALBUM OPERATIONS
# --------------------------------------------------

def create_album(
    connection: sqlite3.Connection,
    name: str
) -> int:
    """Yeni albüm oluşturur ve albüm ID'sini döndürür."""

    if not isinstance(name, str):
        raise ValueError("Albüm adı metin olmalıdır.")

    name = " ".join(name.strip().split())

    if not name:
        raise ValueError("Albüm adı boş olamaz.")

    try:
        with connection:
            cursor = connection.execute(
                "INSERT INTO albums (name) VALUES (?)",
                (name,)
            )
        return cursor.lastrowid

    except sqlite3.IntegrityError as error:
        raise ValueError(
            "Bu isimde bir albüm zaten mevcut."
        ) from error


def get_all_albums(connection: sqlite3.Connection):
    """Albüm listesini fotoğraf sayılarıyla birlikte getirir."""

    return connection.execute("""
        SELECT
            albums.id,
            albums.name,
            albums.created_at,
            COUNT(album_images.image_id) AS image_count
        FROM albums
        LEFT JOIN album_images
            ON albums.id = album_images.album_id
        GROUP BY albums.id
        ORDER BY albums.created_at DESC, albums.id DESC
    """).fetchall()


def get_album_by_id(
    connection: sqlite3.Connection,
    album_id: int
):
    """ID üzerinden albüm bilgilerini getirir."""

    return connection.execute(
        "SELECT * FROM albums WHERE id = ?",
        (album_id,)
    ).fetchone()


def rename_album(
    connection: sqlite3.Connection,
    album_id: int,
    new_name: str
) -> bool:
    """Albümün adını değiştirir."""

    if not isinstance(new_name, str):
        raise ValueError("Albüm adı metin olmalıdır.")

    new_name = " ".join(new_name.strip().split())

    if not new_name:
        raise ValueError("Albüm adı boş olamaz.")

    try:
        with connection:
            cursor = connection.execute(
                "UPDATE albums SET name = ? WHERE id = ?",
                (new_name, album_id)
            )

        return cursor.rowcount > 0

    except sqlite3.IntegrityError as error:
        raise ValueError(
            "Bu isimde başka bir albüm zaten mevcut."
        ) from error


def delete_album(
    connection: sqlite3.Connection,
    album_id: int
) -> bool:
    """Albümü ve fotoğraf ilişkilerini siler; fotoğraflara dokunmaz."""

    with connection:
        cursor = connection.execute(
            "DELETE FROM albums WHERE id = ?",
            (album_id,)
        )

    return cursor.rowcount > 0


def add_images_to_album(
    connection: sqlite3.Connection,
    album_id: int,
    image_ids: list[int]
) -> int:
    """Fotoğrafları albüme ekler ve yeni ilişki sayısını döndürür."""

    if not isinstance(image_ids, list):
        raise ValueError("Fotoğraf ID'leri liste olmalıdır.")

    if not image_ids:
        return 0

    if (
        isinstance(album_id, bool)
        or not isinstance(album_id, int)
        or album_id <= 0
    ):
        raise ValueError("Geçerli bir albüm ID'si verilmelidir.")

    for image_id in image_ids:
        if (
            isinstance(image_id, bool)
            or not isinstance(image_id, int)
            or image_id <= 0
        ):
            raise ValueError(
                "Fotoğraf ID'leri pozitif tam sayı olmalıdır."
            )

    unique_ids = list(dict.fromkeys(image_ids))

    with connection:
        album = connection.execute(
            "SELECT id FROM albums WHERE id = ?",
            (album_id,)
        ).fetchone()

        if album is None:
            raise ValueError("Albüm bulunamadı.")

        placeholders = ", ".join("?" for _ in unique_ids)

        rows = connection.execute(
            f"""
            SELECT id FROM images
            WHERE id IN ({placeholders})
            """,
            unique_ids
        ).fetchall()

        existing_ids = {row["id"] for row in rows}
        missing_ids = set(unique_ids) - existing_ids

        if missing_ids:
            raise ValueError(
                f"Bulunamayan fotoğraf ID'leri: {sorted(missing_ids)}"
            )

        cursor = connection.executemany(
            """
            INSERT INTO album_images (album_id, image_id)
            VALUES (?, ?)
            ON CONFLICT(album_id, image_id) DO NOTHING
            """,
            [(album_id, image_id) for image_id in unique_ids]
        )

    return cursor.rowcount


def remove_images_from_album(
    connection: sqlite3.Connection,
    album_id: int,
    image_ids: list[int]
) -> int:
    """Fotoğrafları yalnızca belirtilen albümden çıkarır."""

    if not isinstance(image_ids, list):
        raise ValueError("Fotoğraf ID'leri liste olmalıdır.")

    if not image_ids:
        return 0

    unique_ids = list(dict.fromkeys(image_ids))

    for image_id in unique_ids:
        if (
            isinstance(image_id, bool)
            or not isinstance(image_id, int)
            or image_id <= 0
        ):
            raise ValueError(
                "Fotoğraf ID'leri pozitif tam sayı olmalıdır."
            )

    placeholders = ", ".join("?" for _ in unique_ids)

    with connection:
        cursor = connection.execute(
            f"""
            DELETE FROM album_images
            WHERE album_id = ?
            AND image_id IN ({placeholders})
            """,
            [album_id, *unique_ids]
        )

    return cursor.rowcount


def get_album_images(
    connection: sqlite3.Connection,
    album_id: int,
    limit: int = 50,
    offset: int = 0
):
    """Bir albümün fotoğraflarını sayfalı olarak getirir."""

    return connection.execute("""
        SELECT images.*
        FROM images
        INNER JOIN album_images
            ON images.id = album_images.image_id
        WHERE album_images.album_id = ?
        ORDER BY images.id DESC
        LIMIT ? OFFSET ?
    """, (album_id, limit, offset)).fetchall()


def get_album_image_count(
    connection: sqlite3.Connection,
    album_id: int
) -> int:
    """Albümdeki fotoğraf sayısını getirir."""

    row = connection.execute("""
        SELECT COUNT(*) AS total
        FROM album_images
        WHERE album_id = ?
    """, (album_id,)).fetchone()

    return row["total"]


def search_album_images(
    connection: sqlite3.Connection,
    album_id: int,
    filters: dict,
    limit: int = 50,
    offset: int = 0
):
    """Yalnızca belirtilen albümdeki fotoğrafları filtreler."""

    conditions = ["album_images.album_id = ?"]
    parameters = [album_id]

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
        INNER JOIN album_images
            ON images.id = album_images.image_id
        LEFT JOIN image_analysis
            ON images.id = image_analysis.image_id
        LEFT JOIN categories
            ON image_analysis.category_id = categories.id
        WHERE
    """

    query += " AND ".join(conditions)

    query += """
        ORDER BY images.id DESC
        LIMIT ? OFFSET ?
    """

    parameters.extend([limit, offset])

    return connection.execute(
        query,
        parameters
    ).fetchall()


def move_images_between_albums(
    connection: sqlite3.Connection,
    source_album_id: int,
    destination_album_id: int,
    image_ids: list
) -> int:
    """Fotoğrafları bir albümden diğerine transaction ile taşır."""

    if not isinstance(image_ids, list):
        raise ValueError("Fotoğraf ID'leri liste olmalıdır.")

    if not image_ids:
        return 0

    if (
        not isinstance(source_album_id, int)
        or isinstance(source_album_id, bool)
        or source_album_id <= 0
    ):
        raise ValueError("Kaynak albüm ID'si geçersiz.")

    if (
        not isinstance(destination_album_id, int)
        or isinstance(destination_album_id, bool)
        or destination_album_id <= 0
    ):
        raise ValueError("Hedef albüm ID'si geçersiz.")

    if any(
        not isinstance(image_id, int)
        or isinstance(image_id, bool)
        or image_id <= 0
        for image_id in image_ids
    ):
        raise ValueError("Fotoğraf ID'leri pozitif tam sayı olmalıdır.")

    image_ids = list(dict.fromkeys(image_ids))

    if source_album_id == destination_album_id:
        return 0

    placeholders = ", ".join("?" for _ in image_ids)

    with connection:
        albums = connection.execute(
            """
            SELECT id
            FROM albums
            WHERE id IN (?, ?)
            """,
            (source_album_id, destination_album_id)
        ).fetchall()

        if len(albums) != 2:
            raise ValueError("Kaynak veya hedef albüm bulunamadı.")

        source_count = connection.execute(
            f"""
            SELECT COUNT(*)
            FROM album_images
            WHERE album_id = ?
            AND image_id IN ({placeholders})
            """,
            [source_album_id, *image_ids]
        ).fetchone()[0]

        if source_count != len(image_ids):
            raise ValueError(
                "Seçilen fotoğrafların tamamı kaynak albümde bulunmuyor."
            )

        connection.execute(
            f"""
            INSERT INTO album_images (album_id, image_id)
            SELECT ?, image_id
            FROM album_images
            WHERE album_id = ?
            AND image_id IN ({placeholders})
            ON CONFLICT(album_id, image_id) DO NOTHING
            """,
            [destination_album_id, source_album_id, *image_ids]
        )

        cursor = connection.execute(
            f"""
            DELETE FROM album_images
            WHERE album_id = ?
            AND image_id IN ({placeholders})
            """,
            [source_album_id, *image_ids]
        )

        return cursor.rowcount
