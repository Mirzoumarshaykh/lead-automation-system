"""SQLite database helper for recording lead assignments."""
from __future__ import annotations
import sqlite3

DEFAULT_DB_PATH = ":memory:"


def create_connection(path: str = DEFAULT_DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS assignments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company_name TEXT,
            tax_id TEXT,
            contact_email TEXT,
            assigned_manager TEXT,
            billing_tier TEXT,
            crm_status TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    return conn


def fetch_assignments(conn: sqlite3.Connection) -> list[dict]:
    cur = conn.execute("SELECT * FROM assignments ORDER BY id")
    cols = [d[0] for d in cur.description]
    return [dict(zip(cols, row)) for row in cur.fetchall()]
