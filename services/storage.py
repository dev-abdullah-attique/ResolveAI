import sqlite3, json
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path("resolveai.db")

def connect():
    return sqlite3.connect(DB_PATH)

def init_db():
    with connect() as con:
        con.execute("""
        CREATE TABLE IF NOT EXISTS analyses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            document_name TEXT NOT NULL,
            result_json TEXT NOT NULL,
            created_at TEXT NOT NULL
        )""")

def save_run(name, result):
    with connect() as con:
        con.execute(
            "INSERT INTO analyses(document_name,result_json,created_at) VALUES(?,?,?)",
            (name, json.dumps(result, ensure_ascii=False),
             datetime.now(timezone.utc).isoformat())
        )

def list_runs():
    with connect() as con:
        rows = con.execute(
            "SELECT document_name,created_at FROM analyses ORDER BY id DESC LIMIT 8"
        ).fetchall()
    return [{"document_name": r[0], "created_at": r[1][:19]} for r in rows]
