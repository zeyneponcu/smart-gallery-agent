
import sqlite3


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
    """Bir etiketi fotoğrafa bağlar."""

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
    """Fotoğrafın AI etiketlerini topluca yeniler."""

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

def remove_user_tag_from_image(
    connection: sqlite3.Connection,
    image_id: int,
    tag_id: int
) -> bool:
    """Kullanıcı tarafından eklenen etiketi yalnızca ilgili fotoğraftan kaldırır."""

    with connection:
        cursor = connection.execute(
            """
            DELETE FROM image_tags
            WHERE image_id = ?
              AND tag_id = ?
              AND source = 'user'
            """,
            (image_id, tag_id)
        )

    return cursor.rowcount > 0
