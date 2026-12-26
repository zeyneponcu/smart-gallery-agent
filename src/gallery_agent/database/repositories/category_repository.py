
import sqlite3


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
