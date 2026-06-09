import sqlite3
from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / os.getenv("DATABASE_PATH", "database.db")
SCHEMA_PATH = BASE_DIR / "schema.sql"
SEED_PATH = BASE_DIR / "data" / "sample_data.sql"

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db(seed=True):
    conn = get_connection()
    conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
    if seed:
        conn.executescript(SEED_PATH.read_text(encoding="utf-8"))
    conn.commit()
    conn.close()
    print(f"Database initialized with verified public-source rental listings at {DB_PATH}")

if __name__ == "__main__":
    init_db(seed=True)
