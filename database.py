import sqlite3
from datetime import datetime

DB_NAME = "tasks.db"

def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row  
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            title       TEXT NOT NULL,
            description TEXT,
            completed   BOOLEAN DEFAULT FALSE,
            created_at  DATETIME,
            updated_at  DATETIME
        )
    """)
    conn.commit()
    conn.close()