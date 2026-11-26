import sqlite3
from pathlib import Path


# Projenin ana dizinini belirle
BASE_DIR = Path(__file__).resolve().parents[3]

# Veritabanı dosyasının konumu
DATABASE_DIR = BASE_DIR / "data"
DATABASE_PATH = DATABASE_DIR / "gallery.db"


def get_connection():
    
    # data klasörü yoksa oluştur
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    # Veritabanı bağlantısını aç
    connection = sqlite3.connect(
        DATABASE_PATH,
        timeout=10
    )

    # Sorgu sonuçlarına sütun isimleriyle erişebilmemizi sağlar
    connection.row_factory = sqlite3.Row

    # Foreign key kontrollerini etkinleştir
    connection.execute("PRAGMA foreign_keys = ON")

    return connection