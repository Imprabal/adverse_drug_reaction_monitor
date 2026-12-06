import sqlite3
import pandas as pd
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "adr.db"


def get_conn():
    DB_PATH.parent.mkdir(exist_ok=True)
    return sqlite3.connect(DB_PATH)


def init_db():
    with get_conn() as c:
        c.execute("""
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            brand_name TEXT,
            generic_name TEXT,
            dose TEXT,
            age INTEGER,
            gender TEXT,
            location TEXT,
            symptom TEXT,
            severity TEXT
        )""")


def add_report(brand, generic, dose, age, gender, location, symptoms, severity):
    """One row per symptom; this makes PRR calculation easier on Day 2."""
    with get_conn() as c:
        for s in symptoms:
            c.execute(
                """INSERT INTO reports
                (brand_name, generic_name, dose, age, gender, location, symptom, severity)
                VALUES (?,?,?,?,?,?,?,?)""",
                (brand, generic, dose, age, gender, location,
                 s.lower().strip(), severity),
            )


def load_reports() -> pd.DataFrame:
    with get_conn() as c:
        return pd.read_sql("SELECT * FROM reports", c)
