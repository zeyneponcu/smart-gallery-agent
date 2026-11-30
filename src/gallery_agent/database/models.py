
import sqlite3


SCHEMA_VERSION = 2

DEFAULT_CATEGORIES = [
    ("people", "İnsanlar"),
    ("nature", "Doğa"),
    ("architecture", "Mimari ve Mekânlar"),
    ("food", "Yiyecek ve İçecek"),
    ("documents", "Belgeler ve Ders Notları"),
    ("animals", "Hayvanlar"),
    ("objects", "Nesneler"),
    ("events", "Etkinlikler"),
    ("screenshots", "Ekran Görüntüleri"),
    ("other", "Diğer"),
]


def _create_categories(connection: sqlite3.Connection):
    """Sabit ana kategori tablosunu oluşturur ve başlangıç kayıtlarını ekler."""

    connection.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT NOT NULL UNIQUE,
            display_name TEXT NOT NULL
        )
    """)

    connection.executemany(
        """
        INSERT INTO categories (code, display_name)
        VALUES (?, ?)
        ON CONFLICT(code) DO NOTHING
        """,
        DEFAULT_CATEGORIES
    )


def _create_fresh_database(connection: sqlite3.Connection):
    """Yeni bir veritabanının tüm tablolarını oluşturur."""

    connection.execute("""
        CREATE TABLE images (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            file_path TEXT NOT NULL UNIQUE,
            file_name TEXT NOT NULL,
            extension TEXT,
            file_size INTEGER NOT NULL CHECK (file_size >= 0),
            modified_at TEXT,
            width INTEGER,
            height INTEGER,
            captured_at TEXT,
            indexed_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    _create_categories(connection)

    connection.execute("""
        CREATE TABLE image_analysis (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            image_id INTEGER NOT NULL UNIQUE,
            category_id INTEGER NOT NULL,
            description TEXT,
            scene TEXT,
            objects_json TEXT,
            activities_json TEXT,
            colors_json TEXT,
            model_name TEXT,
            analyzed_at TEXT DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (image_id)
                REFERENCES images(id)
                ON DELETE CASCADE,

            FOREIGN KEY (category_id)
                REFERENCES categories(id)
        )
    """)

    connection.execute("""
        CREATE TABLE ocr_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            image_id INTEGER NOT NULL UNIQUE,
            extracted_text TEXT,
            language TEXT,
            engine_name TEXT,
            processed_at TEXT DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (image_id)
                REFERENCES images(id)
                ON DELETE CASCADE
        )
    """)

    connection.execute("""
        CREATE TABLE tags (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT,
            UNIQUE(name, category)
        )
    """)

    connection.execute("""
        CREATE TABLE image_tags (
            image_id INTEGER NOT NULL,
            tag_id INTEGER NOT NULL,
            source TEXT NOT NULL DEFAULT 'ai'
                CHECK (source IN ('ai', 'user')),

            PRIMARY KEY (image_id, tag_id, source),

            FOREIGN KEY (image_id)
                REFERENCES images(id)
                ON DELETE CASCADE,

            FOREIGN KEY (tag_id)
                REFERENCES tags(id)
                ON DELETE CASCADE
        )
    """)

    _create_indexes(connection)


def _migrate_v1_to_v2(connection: sqlite3.Connection):
    """Mevcut v1 veritabanını v2 şemasına dönüştürür."""

    # Önce sabit kategori tablosunu oluştur.
    _create_categories(connection)

    # Eski analiz tablosunu yeni yapısıyla oluştur.
    connection.execute("""
        CREATE TABLE image_analysis_new (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            image_id INTEGER NOT NULL UNIQUE,
            category_id INTEGER NOT NULL,
            description TEXT,
            scene TEXT,
            objects_json TEXT,
            activities_json TEXT,
            colors_json TEXT,
            model_name TEXT,
            analyzed_at TEXT DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (image_id)
                REFERENCES images(id)
                ON DELETE CASCADE,

            FOREIGN KEY (category_id)
                REFERENCES categories(id)
        )
    """)

    other_category = connection.execute(
        "SELECT id FROM categories WHERE code = 'other'"
    ).fetchone()

    # Eski analizleri koru. Önceden kategori bilgisi bulunmadığından
    # başlangıçta 'other' kategorisine bağla.
    connection.execute("""
        INSERT INTO image_analysis_new (
            id,
            image_id,
            category_id,
            description,
            scene,
            objects_json,
            model_name,
            analyzed_at
        )
        SELECT
            id,
            image_id,
            ?,
            description,
            scene,
            objects_json,
            model_name,
            analyzed_at
        FROM image_analysis
    """, (other_category["id"],))

    connection.execute("DROP TABLE image_analysis")
    connection.execute(
        "ALTER TABLE image_analysis_new RENAME TO image_analysis"
    )

    # Etiket ilişki tablosunu kaynak bilgisiyle yeniden oluştur.
    connection.execute("""
        CREATE TABLE image_tags_new (
            image_id INTEGER NOT NULL,
            tag_id INTEGER NOT NULL,
            source TEXT NOT NULL DEFAULT 'ai'
                CHECK (source IN ('ai', 'user')),

            PRIMARY KEY (image_id, tag_id, source),

            FOREIGN KEY (image_id)
                REFERENCES images(id)
                ON DELETE CASCADE,

            FOREIGN KEY (tag_id)
                REFERENCES tags(id)
                ON DELETE CASCADE
        )
    """)

    # Eski etiket ilişkilerini koru.
    # Kaynak bilgisi bulunmadığı için 'ai' kabul et.
    connection.execute("""
        INSERT INTO image_tags_new (image_id, tag_id, source)
        SELECT image_id, tag_id, 'ai'
        FROM image_tags
    """)

    connection.execute("DROP TABLE image_tags")
    connection.execute(
        "ALTER TABLE image_tags_new RENAME TO image_tags"
    )

    _create_indexes(connection)


def _create_indexes(connection: sqlite3.Connection):
    """Sorgularda kullanılacak indeksleri oluşturur."""

    connection.execute("""
        CREATE INDEX IF NOT EXISTS idx_images_captured_at
        ON images(captured_at)
    """)

    connection.execute("""
        CREATE INDEX IF NOT EXISTS idx_images_extension
        ON images(extension)
    """)

    connection.execute("""
        CREATE INDEX IF NOT EXISTS idx_tags_name
        ON tags(name)
    """)

    connection.execute("""
        CREATE INDEX IF NOT EXISTS idx_image_tags_tag_id
        ON image_tags(tag_id)
    """)

    connection.execute("""
        CREATE INDEX IF NOT EXISTS idx_image_analysis_category_id
        ON image_analysis(category_id)
    """)


def create_tables(connection: sqlite3.Connection):
    """
    Veritabanını oluşturur veya mevcut veritabanını günceller.

    v0: Yeni veritabanı oluşturur.
    v1: Migration ile v2'ye yükseltir.
    v2: Mevcut şemayı kullanır.
    """

    current_version = connection.execute(
        "PRAGMA user_version"
    ).fetchone()[0]

    if current_version > SCHEMA_VERSION:
        raise RuntimeError(
            f"Veritabanı sürümü ({current_version}) "
            f"uygulamanın desteklediği sürümden ({SCHEMA_VERSION}) yeni."
        )

    if current_version == SCHEMA_VERSION:
        return

    try:
        connection.execute("BEGIN IMMEDIATE")

        if current_version == 0:
            _create_fresh_database(connection)

        elif current_version == 1:
            _migrate_v1_to_v2(connection)

        connection.execute(
            f"PRAGMA user_version = {SCHEMA_VERSION}"
        )

        connection.commit()

    except Exception:
        connection.rollback()
        raise
