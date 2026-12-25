import sqlite3

DB_NAME = "tasks.db"


def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS Users (
                ID INTEGER PRIMARY KEY,
                Email TEXT NOT NULL UNIQUE,
                PwHash BLOB NOT NULL,
                Salt BLOB NOT NULL,
                CreatedAt TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS Tasks (
                ID INTEGER PRIMARY KEY,
                Title TEXT NOT NULL,
                Done INTEGER DEFAULT 0,
                CreatedAt TEXT DEFAULT CURRENT_TIMESTAMP,
                UserID INTEGER REFERENCES Users(ID)
            )
        """)