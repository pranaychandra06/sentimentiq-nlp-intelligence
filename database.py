
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

DB_PATH = DATA_DIR / "sentiment.db"


def get_connection():

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    return connection


def init_db():

    with get_connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                text TEXT NOT NULL,
                sentiment TEXT NOT NULL,
                polarity REAL NOT NULL,
                subjectivity REAL NOT NULL,
                intensity TEXT NOT NULL,
                word_count INTEGER NOT NULL,
                character_count INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


def save_analysis(result):

    with get_connection() as conn:

        cursor = conn.execute("""
            INSERT INTO analyses (
                text,
                sentiment,
                polarity,
                subjectivity,
                intensity,
                word_count,
                character_count
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            result["text"],
            result["sentiment"],
            result["polarity"],
            result["subjectivity"],
            result["intensity"],
            result["word_count"],
            result["character_count"]
        ))

        return cursor.lastrowid


def get_history():

    with get_connection() as conn:

        rows = conn.execute("""
            SELECT * FROM analyses
            ORDER BY id DESC
        """).fetchall()

        return [dict(row) for row in rows]


def get_statistics():

    with get_connection() as conn:

        row = conn.execute("""
            SELECT
                COUNT(*) AS total,
                COALESCE(SUM(
                    CASE WHEN sentiment = 'Positive'
                    THEN 1 ELSE 0 END
                ), 0) AS positive,

                COALESCE(SUM(
                    CASE WHEN sentiment = 'Negative'
                    THEN 1 ELSE 0 END
                ), 0) AS negative,

                COALESCE(SUM(
                    CASE WHEN sentiment = 'Neutral'
                    THEN 1 ELSE 0 END
                ), 0) AS neutral,

                COALESCE(AVG(polarity), 0)
                    AS average_polarity,

                COALESCE(AVG(subjectivity), 0)
                    AS average_subjectivity

            FROM analyses
        """).fetchone()

        return dict(row)


def clear_history():

    with get_connection() as conn:

        conn.execute("DELETE FROM analyses")
