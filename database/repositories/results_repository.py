"""Read-only repository for quiz results and analytics."""

from database.connection import get_connection


class ResultsRepository:
    def __init__(self, connection_factory=get_connection):
        self.connection_factory = connection_factory

    def list_attempts(self, limit=200):
        conn = self.connection_factory()
        try:
            rows = conn.execute("""
                SELECT id, learner_name, started_at, finished_at,
                       status, question_count, earned_points, max_points,
                       CASE WHEN max_points > 0
                            THEN ROUND(100.0 * earned_points / max_points, 2)
                            ELSE 0 END AS score_percent
                FROM attempts
                ORDER BY id DESC
                LIMIT ?
            """, (limit,)).fetchall()
            return [dict(row) for row in rows]
        finally:
            conn.close()

    def get_attempt_details(self, attempt_id):
        conn = self.connection_factory()
        try:
            attempt = conn.execute("""
                SELECT id, learner_name, started_at, finished_at,
                       status, question_count, earned_points, max_points,
                       CASE WHEN max_points > 0
                            THEN ROUND(100.0 * earned_points / max_points, 2)
                            ELSE 0 END AS score_percent
                FROM attempts
                WHERE id = ?
            """, (attempt_id,)).fetchone()

            if attempt is None:
                return None

            answers = conn.execute("""
                SELECT aa.order_no, aa.question_id, aa.level_asked,
                       aa.chosen_option, aa.is_correct,
                       q.text AS question_text,
                       q.option_a, q.option_b, q.option_c, q.option_d,
                       q.correct_option, q.explanation,
                       t.name AS topic_name
                FROM attempt_answers aa
                LEFT JOIN questions q ON q.id = aa.question_id
                LEFT JOIN topics t ON t.id = q.topic_id
                WHERE aa.attempt_id = ?
                ORDER BY aa.order_no
            """, (attempt_id,)).fetchall()

            return {
                "attempt": dict(attempt),
                "answers": [dict(row) for row in answers],
            }
        finally:
            conn.close()

    def get_topic_performance(self):
        conn = self.connection_factory()
        try:
            rows = conn.execute("""
                SELECT t.name AS topic_name,
                       COUNT(*) AS questions_answered,
                       SUM(aa.is_correct) AS correct_answers,
                       ROUND(100.0 * SUM(aa.is_correct) / COUNT(*), 2)
                           AS accuracy
                FROM attempt_answers aa
                JOIN questions q ON q.id = aa.question_id
                JOIN topics t ON t.id = q.topic_id
                GROUP BY t.id, t.name
                ORDER BY accuracy DESC, t.name
            """).fetchall()
            return [dict(row) for row in rows]
        finally:
            conn.close()

    def get_difficulty_performance(self):
        conn = self.connection_factory()
        try:
            rows = conn.execute("""
                SELECT level_asked AS difficulty,
                       COUNT(*) AS questions_answered,
                       SUM(is_correct) AS correct_answers,
                       ROUND(100.0 * SUM(is_correct) / COUNT(*), 2)
                           AS accuracy
                FROM attempt_answers
                GROUP BY level_asked
                ORDER BY level_asked
            """).fetchall()
            return [dict(row) for row in rows]
        finally:
            conn.close()
