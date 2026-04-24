import sqlite3
import json
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "database" / "analysis.db"

def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    
    # subjects テーブル
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS subjects (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE,
        birthday TEXT NOT NULL,
        birth_time TEXT,
        gender TEXT NOT NULL,
        category TEXT,
        tags TEXT,
        meishiki_json TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    
    # meishiki_summary テーブル
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS meishiki_summary (
        subject_id INTEGER PRIMARY KEY,
        day_pillar TEXT,
        month_pillar TEXT,
        year_pillar TEXT,
        star_center TEXT,
        star_north TEXT,
        star_south TEXT,
        star_east TEXT,
        star_west TEXT,
        seihou_tenchusatsu TEXT,
        shukumei_tenchusatsu TEXT,
        shukumei_isouhou TEXT,
        junisei_shonen TEXT,
        junisei_chunen TEXT,
        junisei_bannen TEXT,
        taiun TEXT,
        nenun TEXT,
        FOREIGN KEY(subject_id) REFERENCES subjects(id)
    )
    """)
    
    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    print("Database initialized.")
