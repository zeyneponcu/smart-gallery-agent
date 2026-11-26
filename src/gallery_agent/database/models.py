import sqlite3


def create_tables(connection: sqlite3.Connection):
    """
    Galeri veritabanının tablolarını oluşturur.
    """

    connection.executescript("""

        -- 1. Fotoğrafların temel metadata bilgileri
        CREATE TABLE IF NOT EXISTS images (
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
        );


        -- 2. Yapay zeka görsel analiz sonuçları
        CREATE TABLE IF NOT EXISTS image_analysis (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            image_id INTEGER NOT NULL UNIQUE,
            description TEXT,
            scene TEXT,
            objects_json TEXT,
            model_name TEXT,
            analyzed_at TEXT DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (image_id)
                REFERENCES images(id)
                ON DELETE CASCADE
        );


        -- 3. OCR ile çıkarılan metinler
        CREATE TABLE IF NOT EXISTS ocr_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            image_id INTEGER NOT NULL UNIQUE,
            extracted_text TEXT,
            language TEXT,
            engine_name TEXT,
            processed_at TEXT DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (image_id)
                REFERENCES images(id)
                ON DELETE CASCADE
        );


        -- 4. Etiketler
        CREATE TABLE IF NOT EXISTS tags (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT,

            UNIQUE(name, category)
        );


        -- 5. Fotoğraf ve etiket arasındaki çoktan çoğa ilişki
        CREATE TABLE IF NOT EXISTS image_tags (
            image_id INTEGER NOT NULL,
            tag_id INTEGER NOT NULL,

            PRIMARY KEY (image_id, tag_id),

            FOREIGN KEY (image_id)
                REFERENCES images(id)
                ON DELETE CASCADE,

            FOREIGN KEY (tag_id)
                REFERENCES tags(id)
                ON DELETE CASCADE
        );


        -- Sık kullanılabilecek alanlar için indeksler
        CREATE INDEX IF NOT EXISTS idx_images_captured_at
            ON images(captured_at);

        CREATE INDEX IF NOT EXISTS idx_images_extension
            ON images(extension);

        CREATE INDEX IF NOT EXISTS idx_tags_name
            ON tags(name);

        CREATE INDEX IF NOT EXISTS idx_image_tags_tag_id
            ON image_tags(tag_id);

    """)

    connection.execute("PRAGMA user_version = 1")
    connection.commit()