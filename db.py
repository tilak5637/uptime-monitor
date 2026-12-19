import sqlite3

DB_PATH = "uptime.db"

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_conn() as conn:
        conn.executescript("CREATE TABLE IF NOT EXISTS targets (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, url TEXT NOT NULL UNIQUE, consecutive_failures INTEGER NOT NULL DEFAULT 0, status TEXT NOT NULL DEFAULT 'UNKNOWN'); CREATE TABLE IF NOT EXISTS checks (id INTEGER PRIMARY KEY AUTOINCREMENT, target_id INTEGER NOT NULL, status_code INTEGER, latency_ms REAL NOT NULL, ok INTEGER NOT NULL, error TEXT, checked_at TEXT NOT NULL DEFAULT (datetime('now')), FOREIGN KEY (target_id) REFERENCES targets(id));")
