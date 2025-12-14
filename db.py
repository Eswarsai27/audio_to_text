import sqlite3

DB_FILE = "transcriptions.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()

    # USERS table (registration)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    )
    """)

    # TRANSCRIPTS (user-wise)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS transcripts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        text TEXT,
        language TEXT,
        timestamp TEXT
    )
    """)

    # UNKNOWN WORDS (user-wise learning)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS unknown_words (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        word TEXT,
        language TEXT,
        meaning TEXT,
        validated INTEGER DEFAULT 0
    )
    """)

    conn.commit()
    conn.close()
