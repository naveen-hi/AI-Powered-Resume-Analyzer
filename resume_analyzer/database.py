import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "resume_analysis.db"

def connection():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def initialize_database():
    conn = connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS analyses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            resume_name TEXT NOT NULL,
            ats_score REAL NOT NULL,
            job_match_score REAL,
            skills_found TEXT NOT NULL,
            suggestions TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def save_analysis(resume_name, ats_score, job_match_score, skills, suggestions):
    conn = connection()
    conn.execute(
        """
        INSERT INTO analyses
        (resume_name, ats_score, job_match_score, skills_found, suggestions)
        VALUES (?, ?, ?, ?, ?)
        """,
        (resume_name, ats_score, job_match_score,
         ", ".join(skills), " | ".join(suggestions)),
    )
    conn.commit()
    conn.close()
