import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "leads.db"

def _connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with _connect() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL, website TEXT, email TEXT, source TEXT,
            notes TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP)""")
        conn.execute("""CREATE TABLE IF NOT EXISTS campaigns (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL, description TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP)""")

def add_lead(name, website="", email="", source="", notes=""):
    with _connect() as conn:
        conn.execute("INSERT INTO leads(name,website,email,source,notes) VALUES(?,?,?,?,?)",
                     (name.strip(), website.strip(), email.strip(), source.strip(), notes.strip()))

def list_leads():
    with _connect() as conn:
        return [dict(r) for r in conn.execute("SELECT * FROM leads ORDER BY id DESC")]

def create_campaign(title, description=""):
    with _connect() as conn:
        conn.execute("INSERT INTO campaigns(title,description) VALUES(?,?)",
                     (title.strip(), description.strip()))

def list_campaigns():
    with _connect() as conn:
        return [dict(r) for r in conn.execute("SELECT * FROM campaigns ORDER BY id DESC")]
