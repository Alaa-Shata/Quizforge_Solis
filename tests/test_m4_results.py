import pytest

from database.connection import init_db, get_connection
from database.repositories.results_repository import ResultsRepository
from services.results_service import ResultsService


@pytest.fixture
def results_service(tmp_path):
    db_path = tmp_path / "m4_test.db"
    init_db(db_path)

    def factory():
        return get_connection(db_path)

    conn = factory()
    conn.execute("INSERT INTO topics(name) VALUES (?)", ("Python",))
    topic_id = conn.execute(
        "SELECT id FROM topics WHERE name = ?", ("Python",)
    ).fetchone()["id"]

    conn.execute("""
        INSERT INTO questions (
            topic_id, text, option_a, option_b, option_c, option_d,
            correct_option, difficulty, explanation
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (topic_id, "What is Python?", "A", "B", "C", "D",
          "A", 1, "A programming language."))

    question_id = conn.execute(
        "SELECT id FROM questions"
    ).fetchone()["id"]

    cursor = conn.execute("""
        INSERT INTO attempts (
            learner_name, started_at, finished_at, status,
            question_count, earned_points, max_points
        ) VALUES (?, ?, ?, ?, ?, ?, ?)
    """, ("Test User", "2026-01-01T10:00:00+00:00",
          "2026-01-01T10:05:00+00:00", "COMPLETED", 5, 1, 1))
    attempt_id = cursor.lastrowid

    conn.execute("""
        INSERT INTO attempt_answers (
            attempt_id, question_id, order_no, level_asked,
            chosen_option, is_correct
        ) VALUES (?, ?, ?, ?, ?, ?)
    """, (attempt_id, question_id, 1, 1, "A", 1))
    conn.commit()
    conn.close()

    return ResultsService(ResultsRepository(factory)), attempt_id


def test_history_returns_saved_attempt(results_service):
    service, attempt_id = results_service
    history = service.get_history()
    assert len(history) == 1
    assert history[0]["id"] == attempt_id
    assert history[0]["learner_name"] == "Test User"
    assert history[0]["score_percent"] == 100.0


def test_attempt_details_include_answers(results_service):
    service, attempt_id = results_service
    details = service.get_attempt_details(attempt_id)
    assert details["attempt"]["id"] == attempt_id
    assert len(details["answers"]) == 1
    assert details["answers"][0]["question_text"] == "What is Python?"
    assert details["answers"][0]["is_correct"] == 1


def test_analytics_calculates_scores(results_service):
    service, _ = results_service
    analytics = service.get_analytics()
    assert analytics["total_attempts"] == 1
    assert analytics["completed_attempts"] == 1
    assert analytics["average_score"] == 100.0
    assert analytics["best_score"] == 100.0
    assert analytics["topic_performance"][0]["topic_name"] == "Python"


def test_invalid_attempt_id_is_rejected(results_service):
    service, _ = results_service
    with pytest.raises(ValueError):
        service.get_attempt_details(0)


def test_missing_attempt_returns_none(results_service):
    service, _ = results_service
    assert service.get_attempt_details(99999) is None
