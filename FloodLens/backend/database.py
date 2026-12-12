import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "floodlens.db"

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_connection() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                latitude REAL NOT NULL,
                longitude REAL NOT NULL,
                severity TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                image_filename TEXT,
                status TEXT NOT NULL DEFAULT 'unverified',
                created_at TEXT NOT NULL
            )
        ''')
        conn.commit()
