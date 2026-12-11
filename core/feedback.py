import os
import sqlite3
from datetime import datetime

import config


def _run(query, params=(), fetch=False):
    os.makedirs(config.DATA_DIR, exist_ok=True)
    conn = sqlite3.connect(config.DB_PATH)
    try:
        cursor = conn.execute(query, params)
        rows = cursor.fetchall() if fetch else None
        conn.commit()
        return rows
    finally:
        conn.close()


def init_db():
    _run("""CREATE TABLE IF NOT EXISTS feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                time TEXT,
                question TEXT,
                answer TEXT,
                rating INTEGER,      -- 1 = thumbs up, -1 = thumbs down
                score REAL           -- best similarity score for that question
            )""")


def save_feedback(question, answer, rating, score):
    _run(
        "INSERT INTO feedback (time, question, answer, rating, score) VALUES (?, ?, ?, ?, ?)",
        (datetime.now().isoformat(timespec="seconds"), question, answer, rating, score),
    )


def get_stats():
    rows = _run("SELECT rating, COUNT(*) FROM feedback GROUP BY rating", fetch=True)
    counts = dict(rows)
    return {"up": counts.get(1, 0), "down": counts.get(-1, 0)}


def get_bad_questions(limit=5):
    rows = _run(
        "SELECT question FROM feedback WHERE rating = -1 ORDER BY id DESC LIMIT ?",
        (limit,),
        fetch=True,
    )
    return [r[0] for r in rows]
