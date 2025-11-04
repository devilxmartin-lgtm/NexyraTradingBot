import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).parent / "data" / "bot.db"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        telegram_id INTEGER UNIQUE,
        username TEXT,
        first_name TEXT,
        last_name TEXT,
        started_at TEXT
    )""")
    c.execute("""
    CREATE TABLE IF NOT EXISTS actions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        telegram_id INTEGER,
        action TEXT,
        details TEXT,
        ts TEXT
    )""")
    conn.commit()
    conn.close()

def add_or_update_user(user):
    conn = get_connection()
    c = conn.cursor()
    now = datetime.utcnow().isoformat()
    c.execute("""
    INSERT INTO users (telegram_id, username, first_name, last_name, started_at)
    VALUES (?, ?, ?, ?, ?)
    ON CONFLICT(telegram_id) DO UPDATE SET
        username=excluded.username,
        first_name=excluded.first_name,
        last_name=excluded.last_name
    """, (user.id, user.username, user.first_name, user.last_name, now))
    conn.commit()
    conn.close()

def log_action(telegram_id, action, details=""):
    conn = get_connection()
    c = conn.cursor()
    now = datetime.utcnow().isoformat()
    c.execute("""
    INSERT INTO actions (telegram_id, action, details, ts)
    VALUES (?, ?, ?, ?)
    """, (telegram_id, action, details, now))
    conn.commit()
    conn.close()

def get_users(limit=100):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM users ORDER BY started_at DESC LIMIT ?", (limit,))
    rows = c.fetchall()
    conn.close()
    return [dict(r) for r in rows]
