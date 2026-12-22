
import sqlite3

import pytest

from gallery_agent.database.models import create_tables


@pytest.fixture
def db_connection():
    """Her test için bağımsız ve geçici veritabanı oluşturur."""

    connection = sqlite3.connect(":memory:")
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    create_tables(connection)

    yield connection

    connection.close()
