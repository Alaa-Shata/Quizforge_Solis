from PySide6.QtCore import Signal, Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QGridLayout, QProgressBar, QTableWidget,
    QTableWidgetItem, QHeaderView
)


class DashboardPage(QWidget):
    startQuizRequested = Signal()

    def __init__(self, question_service, results_service, parent=None):
        super().__init__(parent)
        self.question_service = question_service
        self.results_service = results_service
        self.metrics = {}
        self.topic_rows = QVBoxLayout()

        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(16)

        title = QLabel("Dashboard")
        title.setStyleSheet("font-size:28px;font-weight:800;color:#173b4b")
        root.addWidget(title)

        subtitle = QLabel("Your learning activity at a glance")
        subtitle.setStyleSheet("color:#718995;font-size:13px")
        root.addWidget(subtitle)

        cards = QGridLayout()
        cards.setSpacing(14)

        for index, (key, label) in enumerate([
            ("questions", "Active Questions"),
            ("attempts", "Total Attempts"),
            ("average", "Average Score"),
            ("completed", "Completed Quizzes"),
        ]):
            card = QFrame()
            card.setStyleSheet(
                "QFrame{background:white;border:1px solid #e1ebef;border-radius:12px}"
            )
            layout = QVBoxLayout(card)
            name = QLabel(label)
            name.setStyleSheet("color:#718995;font-size:12px")
            value = QLabel("â€”")
            value.setStyleSheet("color:#087f83;font-size:26px;font-weight:800")
            layout.addWidget(name)
            layout.addWidget(value)
            self.metrics[key] = value
            cards.addWidget(card, 0, index)

        root.addLayout(cards)

        middle = QHBoxLayout()
        topic_card = QFrame()
        topic_card.setStyleSheet(
            "QFrame{background:white;border:1px solid #e1ebef;border-radius:12px}"
        )
        topic_layout = QVBoxLayout(topic_card)
        topic_layout.setContentsMargins(18, 16, 18, 16)
        topic_layout.addWidget(QLabel("Topic Performance"))
        topic_layout.addLayout(self.topic_rows)
        topic_layout.addStretch()
        middle.addWidget(topic_card, 1)

        action = QFrame()
        action.setStyleSheet("QFrame{background:#123b4b;border-radius:12px}")
        action_layout = QVBoxLayout(action)
        action_layout.setContentsMargins(22, 20, 22, 20)

        action_title = QLabel("Ready to practice?")
        action_title.setStyleSheet("color:white;font-size:21px;font-weight:800")
        action_text = QLabel("Start a new quiz and test your knowledge.")
        action_text.setWordWrap(True)
        action_text.setStyleSheet("color:#c5dce2")
        start = QPushButton("Start Quiz")
        start.setCursor(Qt.CursorShape.PointingHandCursor)
        start.setStyleSheet(
            "QPushButton{background:#32c4b7;color:#103743;border:0;"
            "border-radius:8px;padding:12px;font-weight:800}"
            "QPushButton:hover{background:#63d8cd}"
        )
        start.clicked.connect(self.startQuizRequested.emit)
        action_layout.addWidget(action_title)
        action_layout.addWidget(action_text)
        action_layout.addStretch()
        action_layout.addWidget(start)
        middle.addWidget(action, 1)
        root.addLayout(middle)

        recent = QLabel("Recent Attempts")
        recent.setStyleSheet("font-size:18px;font-weight:800;color:#173b4b")
        root.addWidget(recent)

        self.history = QTableWidget(0, 5)
        self.history.setHorizontalHeaderLabels(
            ["Learner", "Date", "Status", "Score", "Result"]
        )
        self.history.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self.history.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.history.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.history.setStyleSheet(
            "QTableWidget{background:white;border:1px solid #e1ebef;"
            "border-radius:9px;gridline-color:#edf2f4}"
            "QHeaderView::section{background:#eaf3f5;color:#315565;"
            "padding:9px;border:0;font-weight:700}"
        )
        root.addWidget(self.history, 1)
        self.refresh()

    def refresh(self):
        try:
            questions = self.question_service.list_questions(active_only=True)
            analytics = self.results_service.get_analytics()
            attempts = self.results_service.get_history(limit=8)

            self.metrics["questions"].setText(str(len(questions)))
            self.metrics["attempts"].setText(str(analytics["total_attempts"]))
            self.metrics["average"].setText(f'{analytics["average_score"]:.1f}%')
            self.metrics["completed"].setText(str(analytics["completed_attempts"]))

            while self.topic_rows.count():
                item = self.topic_rows.takeAt(0)
                if item.widget():
                    item.widget().deleteLater()

            for row in analytics["topic_performance"]:
                label = QLabel(f'{row["topic_name"]} Â· {row["accuracy"]}%')
                label.setStyleSheet("color:#315565;font-size:12px;font-weight:600")
                bar = QProgressBar()
                bar.setRange(0, 100)
                bar.setValue(int(row["accuracy"] or 0))
                bar.setTextVisible(False)
                bar.setFixedHeight(9)
                bar.setStyleSheet(
                    "QProgressBar{background:#eaf1f3;border:0;border-radius:4px}"
                    "QProgressBar::chunk{background:#27aaa6;border-radius:4px}"
                )
                self.topic_rows.addWidget(label)
                self.topic_rows.addWidget(bar)

            self.history.setRowCount(len(attempts))
            for r, attempt in enumerate(attempts):
                values = [
                    attempt["learner_name"], attempt["started_at"],
                    attempt["status"],
                    f'{attempt["earned_points"]}/{attempt["max_points"]}',
                    f'{attempt["score_percent"]:.1f}%'
                ]
                for c, value in enumerate(values):
                    self.history.setItem(r, c, QTableWidgetItem(str(value)))
        except Exception as exc:
            print(f"Dashboard refresh failed: {exc}")