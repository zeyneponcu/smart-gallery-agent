
import sqlite3

from gallery_agent.database.repositories import category_repository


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

    Geçersiz kategori kodu gelirse 'other' kullanılır.
    Yeni analiz kaydedildiğinde eski AI etiketleri temizlenir.
    Kullanıcı etiketleri korunur.
    """

    category = category_repository.get_category_by_code(
        connection,
        category_code
    )

    if category is None:
        category = category_repository.get_category_by_code(
            connection,
            "other"
        )

    if category is None:
        raise ValueError(
            "Veritabanında 'other' kategorisi bulunamadı."
        )

    category_id = category["id"]

    connection.execute(
        """
        DELETE FROM image_tags
        WHERE image_id = ? AND source = 'ai'
        """,
        (image_id,)
    )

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


def get_analyzed_image_count(
    connection: sqlite3.Connection
) -> int:
    """Yapay zekâ analizi tamamlanmış fotoğraf sayısını getirir."""

    row = connection.execute(
        "SELECT COUNT(*) AS total FROM image_analysis"
    ).fetchone()

    return row["total"]
