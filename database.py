import sqlite3
from pathlib import Path
from datetime import datetime


DB_PATH = Path(__file__).parent / "history.db"


def get_connection():

    conn = sqlite3.connect(DB_PATH)

    conn.row_factory = sqlite3.Row

    return conn


def init_db():

    with get_connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS history (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                document_name TEXT NOT NULL,

                analysis_type TEXT NOT NULL,

                content TEXT NOT NULL,

                created_at TEXT NOT NULL

            )
        """)

        conn.commit()


def save_analysis(document_name, analysis_type, content):

    with get_connection() as conn:

        conn.execute("""
            INSERT INTO history
            (
                document_name,
                analysis_type,
                content,
                created_at
            )

            VALUES (?, ?, ?, ?)
        """, (
            document_name,
            analysis_type,
            content,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))

        conn.commit()


def get_history():

    with get_connection() as conn:

        rows = conn.execute("""
            SELECT * FROM history
            ORDER BY id DESC
        """).fetchall()

        return [dict(row) for row in rows]


def delete_history(record_id):

    with get_connection() as conn:

        conn.execute(
            "DELETE FROM history WHERE id = ?",
            (record_id,)
        )

        conn.commit()