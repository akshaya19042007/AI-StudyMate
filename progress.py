import sqlite3


class ProgressTracker:

    def __init__(self, database="study_progress.db"):

        self.connection = sqlite3.connect(database)

        self.cursor = self.connection.cursor()

        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS quiz_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                topic TEXT,
                score INTEGER,
                total_questions INTEGER
            )
        """)

        self.connection.commit()

    def save_result(self, topic, score, total_questions):

        self.cursor.execute(
            """
            INSERT INTO quiz_results
            (topic, score, total_questions)
            VALUES (?, ?, ?)
            """,
            (topic, score, total_questions)
        )

        self.connection.commit()

    def get_results(self):

        self.cursor.execute(
            "SELECT topic, score, total_questions FROM quiz_results"
        )

        return self.cursor.fetchall()

    def close(self):

        self.connection.close()
