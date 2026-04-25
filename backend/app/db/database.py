import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "portfolio.db")


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS videos (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                title     TEXT    NOT NULL,
                tag       TEXT    NOT NULL,
                filename  TEXT    NOT NULL UNIQUE,
                created_at TEXT   NOT NULL DEFAULT (datetime('now'))
            )
        """)
        conn.commit()
