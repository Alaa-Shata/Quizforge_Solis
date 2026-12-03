"""Business logic for Results History and Analytics."""

from database.repositories.results_repository import ResultsRepository


class ResultsService:
    def __init__(self, repository=None):
        self.repository = repository or ResultsRepository()

    def get_history(self, limit=200):
        return self.repository.list_attempts(limit)

    def get_attempt_details(self, attempt_id):
        if not isinstance(attempt_id, int) or attempt_id < 1:
            raise ValueError("Invalid attempt ID.")
        return self.repository.get_attempt_details(attempt_id)

    def get_analytics(self):
        attempts = self.repository.list_attempts(limit=100000)

        total = len(attempts)
        completed = sum(a["status"] == "COMPLETED" for a in attempts)
        timed_out = sum(a["status"] == "TIMED_OUT" for a in attempts)
        abandoned = sum(a["status"] == "ABANDONED" for a in attempts)

        scored = [a for a in attempts if a["max_points"] > 0]
        percentages = [a["score_percent"] for a in scored]

        return {
            "total_attempts": total,
            "completed_attempts": completed,
            "timed_out_attempts": timed_out,
            "abandoned_attempts": abandoned,
            "average_score": round(sum(percentages) / len(percentages), 2)
                if percentages else 0,
            "best_score": max(percentages) if percentages else 0,
            "topic_performance": self.repository.get_topic_performance(),
            "difficulty_performance":
                self.repository.get_difficulty_performance(),
        }
