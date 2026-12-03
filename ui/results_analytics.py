"""QuizForge M4 Results History and Analytics interface."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QDialog,
    QGroupBox, QGridLayout, QMessageBox
)

from services.results_service import ResultsService


class ResultsAnalyticsPage(QWidget):
    def __init__(self, service=None, parent=None):
        super().__init__(parent)
        self.service = service or ResultsService()
        self.setWindowTitle("QuizForge | Results & Analytics")
        self.setMinimumSize(1000, 680)
        self.setStyleSheet("""
            QWidget {
                background: #f3f8fa;
                color: #183746;
                font-family: Segoe UI;
                font-size: 13px;
            }
            QLabel#title { font-size: 26px; font-weight: 700; color: #123d50; }
            QLabel#metric {
                background: white; border: 1px solid #d8e8ed;
                border-radius: 10px; padding: 14px;
                font-size: 19px; font-weight: 700;
            }
            QGroupBox {
                background: white; border: 1px solid #d8e8ed;
                border-radius: 10px; margin-top: 12px;
                padding: 12px; font-weight: 600;
            }
            QPushButton {
                background: #167d91; color: white; border: none;
                border-radius: 7px; padding: 9px 16px; font-weight: 600;
            }
            QPushButton:hover { background: #116579; }
            QTableWidget {
                background: white; border: 1px solid #d8e8ed;
                border-radius: 8px; gridline-color: #e7eff2;
            }
            QHeaderView::section {
                background: #e5f1f4; padding: 9px;
                border: none; font-weight: 700;
            }
        """)
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 22, 24, 22)
        root.setSpacing(14)

        heading = QHBoxLayout()
        title = QLabel("Results & Analytics")
        title.setObjectName("title")
        heading.addWidget(title)
        heading.addStretch()
        refresh = QPushButton("Refresh")
        refresh.clicked.connect(self.refresh)
        heading.addWidget(refresh)
        root.addLayout(heading)

        subtitle = QLabel("Track quiz attempts and understand learning performance.")
        subtitle.setStyleSheet("color: #66808b;")
        root.addWidget(subtitle)

        metrics = QGridLayout()
        self.metric_labels = {}
        metric_names = [
            ("total_attempts", "Total Attempts"),
            ("completed_attempts", "Completed"),
            ("average_score", "Average Score"),
            ("best_score", "Best Score"),
        ]
        for index, (key, caption) in enumerate(metric_names):
            box = QGroupBox(caption)
            layout = QVBoxLayout(box)
            label = QLabel("?")
            label.setObjectName("metric")
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(label)
            self.metric_labels[key] = label
            metrics.addWidget(box, 0, index)
        root.addLayout(metrics)

        analytics = QHBoxLayout()
        topic_box = QGroupBox("Performance by Topic")
        topic_layout = QVBoxLayout(topic_box)
        self.topic_label = QLabel("No data yet.")
        self.topic_label.setWordWrap(True)
        topic_layout.addWidget(self.topic_label)
        difficulty_box = QGroupBox("Performance by Difficulty")
        difficulty_layout = QVBoxLayout(difficulty_box)
        self.difficulty_label = QLabel("No data yet.")
        self.difficulty_label.setWordWrap(True)
        difficulty_layout.addWidget(self.difficulty_label)
        analytics.addWidget(topic_box)
        analytics.addWidget(difficulty_box)
        root.addLayout(analytics)

        history_box = QGroupBox("Attempt History")
        history_layout = QVBoxLayout(history_box)
        self.history = QTableWidget(0, 7)
        self.history.setHorizontalHeaderLabels([
            "ID", "Learner", "Date", "Status",
            "Questions", "Points", "Score"
        ])
        self.history.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        self.history.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self.history.setAlternatingRowColors(True)
        self.history.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self.history.doubleClicked.connect(self.show_selected_details)
        history_layout.addWidget(self.history)

        actions = QHBoxLayout()
        actions.addStretch()
        details_button = QPushButton("View Attempt Details")
        details_button.clicked.connect(self.show_selected_details)
        actions.addWidget(details_button)
        history_layout.addLayout(actions)
        root.addWidget(history_box, 1)

    def refresh(self):
        try:
            data = self.service.get_analytics()
            for key, label in self.metric_labels.items():
                value = data[key]
                if key in ("average_score", "best_score"):
                    value = f"{value:.2f}%"
                label.setText(str(value))

            topics = data["topic_performance"]
            self.topic_label.setText(
                "\n".join(
                    f'{r["topic_name"]}: {r["accuracy"]}% '
                    f'({r["correct_answers"]}/{r["questions_answered"]})'
                    for r in topics
                ) if topics else "No topic performance data yet."
            )

            difficulty_names = {1: "Easy", 2: "Medium", 3: "Hard"}
            difficulties = data["difficulty_performance"]
            self.difficulty_label.setText(
                "\n".join(
                    f'{difficulty_names.get(r["difficulty"], r["difficulty"])}: '
                    f'{r["accuracy"]}% '
                    f'({r["correct_answers"]}/{r["questions_answered"]})'
                    for r in difficulties
                ) if difficulties else "No difficulty data yet."
            )

            self._load_history()
        except Exception as exc:
            QMessageBox.critical(self, "Results & Analytics", str(exc))

    def _load_history(self):
        attempts = self.service.get_history()
        self.history.setRowCount(len(attempts))
        for row_index, attempt in enumerate(attempts):
            values = [
                attempt["id"],
                attempt["learner_name"],
                attempt["finished_at"] or attempt["started_at"],
                attempt["status"],
                attempt["question_count"],
                f'{attempt["earned_points"]}/{attempt["max_points"]}',
                f'{attempt["score_percent"]}%'
            ]
            for column, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                item.setData(Qt.ItemDataRole.UserRole, attempt["id"])
                if column in (0, 4, 5, 6):
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.history.setItem(row_index, column, item)

    def show_selected_details(self):
        row = self.history.currentRow()
        if row < 0:
            QMessageBox.information(
                self, "Attempt Details", "Select an attempt first."
            )
            return

        attempt_id = int(self.history.item(row, 0).text())
        data = self.service.get_attempt_details(attempt_id)
        if data is None:
            QMessageBox.warning(self, "Attempt Details", "Attempt not found.")
            return

        attempt = data["attempt"]
        dialog = QDialog(self)
        dialog.setWindowTitle(f'Attempt #{attempt_id} Details')
        dialog.resize(900, 550)
        layout = QVBoxLayout(dialog)

        summary = QLabel(
            f'<b>{attempt["learner_name"]}</b> &nbsp; | &nbsp; '
            f'{attempt["status"]} &nbsp; | &nbsp; '
            f'Score: {attempt["earned_points"]}/{attempt["max_points"]} '
            f'({attempt["score_percent"]}%)'
        )
        summary.setWordWrap(True)
        layout.addWidget(summary)

        table = QTableWidget(len(data["answers"]), 6)
        table.setHorizontalHeaderLabels([
            "#", "Topic", "Question", "Chosen", "Correct", "Result"
        ])
        table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        table.setWordWrap(True)

        for i, answer in enumerate(data["answers"]):
            chosen = answer["chosen_option"] or "Not answered"
            values = [
                answer["order_no"],
                answer["topic_name"] or "Unknown",
                answer["question_text"] or
                    f'Question #{answer["question_id"]}',
                chosen,
                answer["correct_option"] or "?",
                "Correct" if answer["is_correct"] else "Incorrect"
            ]
            for j, value in enumerate(values):
                table.setItem(i, j, QTableWidgetItem(str(value)))

        layout.addWidget(table)
        close_button = QPushButton("Close")
        close_button.clicked.connect(dialog.accept)
        layout.addWidget(close_button, alignment=Qt.AlignmentFlag.AlignRight)
        dialog.exec()
