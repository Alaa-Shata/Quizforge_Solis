"""QuizForge M4 Results History and Analytics interface."""

from html import escape

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QDialog,
    QGroupBox, QGridLayout, QMessageBox, QScrollArea, QFrame
)

from services.results_service import ResultsService


class ResultsAnalyticsPage(QWidget):
    def __init__(self, service=None, parent=None):
        super().__init__(parent)
        self.service = service or ResultsService()
        self.setWindowTitle("QuizForge | Results & Analytics")
        self.setObjectName("ResultsPage")
        self.setStyleSheet("""
            QWidget#ResultsPage, QWidget#resultsContent {
                background: #f4f8fb; color: #183746;
                font-family: 'Segoe UI'; font-size: 13px;
            }
            QLabel#title { font-size: 27px; font-weight: 800; color: #123d50; }
            QLabel#metric {
                background: white; border: 1px solid #dce9ef;
                border-radius: 14px; padding: 17px;
                font-size: 23px; font-weight: 800; color: #147f91;
            }
            QLabel#subtitle { color: #718894; font-size: 13px; padding-bottom: 4px; }
            QLabel#chartEmpty { color: #8498a1; padding: 18px; }
            QGroupBox {
                background: white; border: 1px solid #dce9ef;
                border-radius: 15px; margin-top: 13px;
                padding: 15px; font-weight: 700; color: #244a5a;
            }
            QPushButton {
                background: #147f91; color: white; border: none;
                border-radius: 9px; padding: 10px 17px; font-weight: 700;
            }
            QPushButton:hover { background: #106b7b; }
            QTableWidget {
                background: white; alternate-background-color: #f7fafc;
                border: 1px solid #e2edf1; border-radius: 10px;
                gridline-color: transparent; selection-background-color: #dff2f1;
                selection-color: #164b5b;
            }
            QHeaderView::section {
                background: #edf5f7; color: #547382; padding: 11px 8px;
                border: none; font-weight: 800;
            }
            QScrollBar:vertical { background: transparent; width: 9px; margin: 3px; }
            QScrollBar::handle:vertical { background: #bfd6df; border-radius: 4px; min-height: 28px; }
            QScrollBar::handle:vertical:hover { background: #7caeb9; }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
        """)
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        content = QWidget()
        content.setObjectName("resultsContent")
        root = QVBoxLayout(content)
        root.setContentsMargins(30, 26, 30, 30)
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
        subtitle.setObjectName("subtitle")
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
        self.topic_label.setTextFormat(Qt.TextFormat.RichText)
        topic_layout.addWidget(self.topic_label)
        difficulty_box = QGroupBox("Performance by Difficulty")
        difficulty_layout = QVBoxLayout(difficulty_box)
        self.difficulty_label = QLabel("No data yet.")
        self.difficulty_label.setWordWrap(True)
        self.difficulty_label.setTextFormat(Qt.TextFormat.RichText)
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
        self.history.setWordWrap(True)
        self.history.verticalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents
        )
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
        root.addStretch(1)
        scroll.setWidget(content)
        outer.addWidget(scroll)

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
                self._performance_chart(
                    topics, lambda r: r["topic_name"], lambda r: r["accuracy"],
                    lambda r: (r["correct_answers"], r["questions_answered"]),
                )
            )

            difficulty_names = {1: "Easy", 2: "Medium", 3: "Hard"}
            difficulties = data["difficulty_performance"]
            self.difficulty_label.setText(
                self._performance_chart(
                    difficulties,
                    lambda r: difficulty_names.get(r["difficulty"], r["difficulty"]),
                    lambda r: r["accuracy"],
                    lambda r: (r["correct_answers"], r["questions_answered"]),
                )
            )

            self._load_history()
        except Exception as exc:
            QMessageBox.critical(self, "Results & Analytics", str(exc))

    @staticmethod
    def _performance_chart(rows, get_name, get_score, get_counts):
        if not rows:
            return '<div style="color:#8498a1;padding:16px">No performance data yet. Complete a quiz to see your progress.</div>'
        parts = []
        for row in rows:
            try:
                score = max(0, min(100, float(get_score(row))))
            except (TypeError, ValueError):
                score = 0
            correct, total = get_counts(row)
            parts.append(
                '<div style="margin:7px 0 13px">'
                '<table width="100%" cellspacing="0" cellpadding="0"><tr>'
                f'<td style="font-size:12px;font-weight:700;color:#294c5b">{escape(str(get_name(row)))}</td>'
                f'<td align="right" style="font-size:12px;font-weight:800;color:#138b91">{score:.0f}%</td>'
                '</tr></table>'
                '<div style="height:8px;background:#eaf1f4;border-radius:5px;margin-top:6px">'
                f'<div style="height:8px;width:{score:.1f}%;background:#20a99e;border-radius:5px"></div>'
                '</div>'
                f'<div style="font-size:10px;color:#82949d;margin-top:3px">{correct} correct of {total}</div>'
                '</div>'
            )
        return ''.join(parts)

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
        table.verticalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents
        )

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
