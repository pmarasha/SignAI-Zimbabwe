
import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
DATABASE_FILE = os.path.join(BASE_DIR, "database", "signai_progress.db")


def initialize_database():
    os.makedirs(os.path.dirname(DATABASE_FILE), exist_ok=True)

    connection = sqlite3.connect(DATABASE_FILE)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS learning_progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            learner_id TEXT NOT NULL,
            word TEXT NOT NULL,
            learned INTEGER DEFAULT 1,
            date_learned TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(learner_id, word)
        )
    """)

    connection.commit()
    connection.close()


def mark_as_learned(learner_id, word):
    connection = sqlite3.connect(DATABASE_FILE)

    connection.execute("""
        INSERT OR REPLACE INTO learning_progress
        (learner_id, word, learned)
        VALUES (?, ?, 1)
    """, (learner_id, word.upper()))

    connection.commit()
    connection.close()


def get_learned_words(learner_id):
    connection = sqlite3.connect(DATABASE_FILE)

    results = connection.execute("""
        SELECT word
        FROM learning_progress
        WHERE learner_id = ? AND learned = 1
    """, (learner_id,)).fetchall()

    connection.close()

    return [row[0] for row in results]
