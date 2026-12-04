import sqlite3
from app import config

def connect(path: str | None = None) -> sqlite3.Connection:
    conn = sqlite3.connect(path or config.DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS documents(
      id INTEGER PRIMARY KEY, name TEXT NOT NULL, jurisdiction TEXT NOT NULL,
      version INTEGER NOT NULL, synthetic INTEGER NOT NULL DEFAULT 0,
      UNIQUE(name, jurisdiction, version));
    CREATE TABLE IF NOT EXISTS sections(
      id INTEGER PRIMARY KEY, doc_id INTEGER NOT NULL REFERENCES documents(id),
      label TEXT NOT NULL, text TEXT NOT NULL);
    CREATE INDEX IF NOT EXISTS ix_sections_doc ON sections(doc_id);""")
    return conn
