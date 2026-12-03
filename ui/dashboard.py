from PySide6.QtCore import Qt, Signal, QPropertyAnimation, QEasingCurve
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QGridLayout, QProgressBar, QTableWidget,
    QTableWidgetItem, QHeaderView, QSizePolicy
)


class DashboardPage(QWidget):
    startQuizRequested = Signal()

    def __init__(self, question_service, results_service, parent=None):
        super().__init__(parent)
        self.question_service = question_service
        self.results_service = results_service
        self.metric_values = {}
        self.progress_animations = []

        self.setObjectName("DashboardPage")

        root = QVBoxLayout(self)
        root.setContentsMargins(32, 26, 32, 28)
        root.setSpacing(20)

        # HEADER
        header = QHBoxLayout()
        header.setSpacing(15)

        heading = QVBoxLayout()
        heading.setSpacing(5)

        eyebrow = QLabel("YOUR LEARNING SPACE")
        eyebrow.setObjectName("eyebrow")

        title = QLabel("Welcome to QuizForge")
        title.setObjectName("pageTitle")

        subtitle = QLabel(
            "Track your progress, explore your performance and keep improving."
        )
        subtitle.setObjectName("pageSubtitle")

        heading.addWidget(eyebrow)
        heading.addWidget(title)
        heading.addWidget(subtitle)

        header.addLayout(heading)
        header.addStretch()

        self.start_button = QPushButton("＋  Start New Quiz")
        self.start_button.setObjectName("startButton")
        self.start_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.start_button.setMinimumHeight(48)
        self.start_button.clicked.connect(self.startQuizRequested.emit)

        header.addWidget(self.start_button)
        root.addLayout(header)

        # HERO
        hero = QFrame()
        hero.setObjectName("hero")
        hero.setMinimumHeight(145)

        hero_layout = QHBoxLayout(hero)
        hero_layout.setContentsMargins(30, 24, 30, 24)
        hero_layout.setSpacing(20)

        hero_text = QVBoxLayout()
        hero_text.setSpacing(9)

        hero_tag = QLabel("YOUR NEXT STEP STARTS HERE")
        hero_tag.setObjectName("heroTag")

        hero_title = QLabel("Learn. Practice. Improve.")
        hero_title.setObjectName("heroTitle")
        hero_title.setWordWrap(True)

        hero_subtitle = QLabel(
            "Build confidence through consistent practice."
        )
        hero_subtitle.setObjectName("heroSubtitle")

        hero_text.addWidget(hero_tag)
        hero_text.addWidget(hero_title)
        hero_text.addWidget(hero_subtitle)
        hero_text.addStretch()

        hero_layout.addLayout(hero_text, 1)

        hero_badge = QFrame()
        hero_badge.setObjectName("heroBadge")
        hero_badge.setMinimumWidth(175)

        badge_layout = QVBoxLayout(hero_badge)
        badge_layout.setContentsMargins(18, 15, 18, 15)
        badge_layout.setSpacing(7)

        badge_number = QLabel("01")
        badge_number.setObjectName("badgeNumber")

        badge_text = QLabel("ONE QUIZ AT A TIME")
        badge_text.setObjectName("badgeText")
        badge_text.setWordWrap(True)

        badge_layout.addWidget(badge_number)
        badge_layout.addWidget(badge_text)
        badge_layout.addStretch()

        hero_layout.addWidget(hero_badge)
        root.addWidget(hero)

        # STATISTICS
        stats_heading = QHBoxLayout()

        stats_title = QLabel("Your Overview")
        stats_title.setObjectName("sectionTitle")

        stats_caption = QLabel("A snapshot of your learning activity")
        stats_caption.setObjectName("sectionCaption")

        stats_heading.addWidget(stats_title)
        stats_heading.addStretch()
        stats_heading.addWidget(stats_caption)

        root.addLayout(stats_heading)

        cards = QGridLayout()
        cards.setSpacing(15)

        definitions = [
            ("questions", "ACTIVE QUESTIONS", "0", "#078F81", "Available for practice"),
            ("attempts", "TOTAL ATTEMPTS", "0", "#397FC4", "All quiz attempts"),
            ("average", "AVERAGE SCORE", "0%", "#239D79", "Your overall performance"),
            ("completed", "COMPLETED QUIZZES", "0", "#806BC2", "Successfully completed"),
        ]

        for index, (key, label, initial, accent, description) in enumerate(definitions):
            card = QFrame()
            card.setObjectName("metricCard")
            card.setMinimumHeight(137)
            card.setSizePolicy(
                QSizePolicy.Policy.Expanding,
                QSizePolicy.Policy.Preferred
            )

            layout = QVBoxLayout(card)
            layout.setContentsMargins(19, 17, 19, 17)
            layout.setSpacing(8)

            top = QHBoxLayout()

            name = QLabel(label)
            name.setObjectName("metricLabel")

            dot = QLabel("●")
            dot.setStyleSheet(f"color:{accent};font-size:13px;")

            top.addWidget(name)
            top.addStretch()
            top.addWidget(dot)

            value = QLabel(initial)
            value.setObjectName("metricValue")
            value.setStyleSheet(f"color:{accent};")

            detail = QLabel(description)
            detail.setObjectName("metricDescription")

            layout.addLayout(top)
            layout.addWidget(value)
            layout.addWidget(detail)
            layout.addStretch()

            self.metric_values[key] = value
            cards.addWidget(card, 0, index)

        root.addLayout(cards)

        # LOWER CONTENT
        lower = QHBoxLayout()
        lower.setSpacing(17)

        # TOPIC PERFORMANCE
        topic_card = QFrame()
        topic_card.setObjectName("contentCard")
        topic_card.setMinimumWidth(220)

        topic_layout = QVBoxLayout(topic_card)
        topic_layout.setContentsMargins(21, 20, 21, 20)
        topic_layout.setSpacing(12)

        topic_title = QLabel("Topic Performance")
        topic_title.setObjectName("sectionTitle")

        topic_description = QLabel(
            "See how you're performing across topics."
        )
        topic_description.setObjectName("sectionCaption")
        topic_description.setWordWrap(True)

        topic_layout.addWidget(topic_title)
        topic_layout.addWidget(topic_description)

        self.topic_rows = QVBoxLayout()
        self.topic_rows.setSpacing(17)
        topic_layout.addLayout(self.topic_rows)
        topic_layout.addStretch()

        # RECENT ATTEMPTS
        recent_card = QFrame()
        recent_card.setObjectName("contentCard")
        recent_card.setMinimumWidth(300)

        recent_layout = QVBoxLayout(recent_card)
        recent_layout.setContentsMargins(21, 20, 21, 20)
        recent_layout.setSpacing(12)

        recent_header = QHBoxLayout()

        recent_title = QLabel("Recent Attempts")
        recent_title.setObjectName("sectionTitle")

        recent_label = QLabel("LATEST ACTIVITY")
        recent_label.setObjectName("tableTag")

        recent_header.addWidget(recent_title)
        recent_header.addStretch()
        recent_header.addWidget(recent_label)

        recent_layout.addLayout(recent_header)

        self.history_table = QTableWidget(0, 4)
        self.history_table.setObjectName("historyTable")
        self.history_table.setHorizontalHeaderLabels(
            ["Learner", "Status", "Points", "Score"]
        )

        self.history_table.verticalHeader().setVisible(False)
        self.history_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self.history_table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        self.history_table.setSelectionMode(
            QTableWidget.SelectionMode.SingleSelection
        )
        self.history_table.setAlternatingRowColors(True)
        self.history_table.setShowGrid(False)
        self.history_table.setMinimumHeight(220)
        self.history_table.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        header_view = self.history_table.horizontalHeader()
        header_view.setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        header_view.setMinimumHeight(38)

        recent_layout.addWidget(self.history_table)

        lower.addWidget(topic_card, 4)
        lower.addWidget(recent_card, 6)

        root.addLayout(lower, 1)

        self.setStyleSheet("""
            QWidget#DashboardPage {
                background: #F1F6F8;
                color: #173B4B;
                font-family: "Segoe UI";
            }

            QLabel#eyebrow {
                color: #078F81;
                font-size: 10px;
                font-weight: 900;
                letter-spacing: 2px;
            }

            QLabel#pageTitle {
                color: #153B4A;
                font-size: 28px;
                font-weight: 900;
            }

            QLabel#pageSubtitle {
                color: #718994;
                font-size: 12px;
            }

            QPushButton#startButton {
                background: #078F81;
                color: white;
                border: none;
                border-radius: 11px;
                padding: 0 22px;
                font-size: 13px;
                font-weight: 800;
            }

            QPushButton#startButton:hover {
                background: #06786E;
            }

            QPushButton#startButton:pressed {
                background: #055F58;
            }

            QFrame#hero {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:1,
                    stop:0 #125B70,
                    stop:0.52 #078F81,
                    stop:1 #42B8A7
                );
                border: none;
                border-radius: 19px;
            }

            QLabel#heroTag {
                color: #C8F5EC;
                font-size: 10px;
                font-weight: 900;
                letter-spacing: 2px;
            }

            QLabel#heroTitle {
                color: white;
                font-size: 25px;
                font-weight: 900;
            }

            QLabel#heroSubtitle {
                color: #E0F6F3;
                font-size: 13px;
            }

            QFrame#heroBadge {
                background: rgba(255,255,255,0.12);
                border: 1px solid rgba(255,255,255,0.35);
                border-radius: 14px;
            }

            QLabel#badgeNumber {
                color: white;
                font-size: 30px;
                font-weight: 900;
            }

            QLabel#badgeText {
                color: #E0F6F3;
                font-size: 10px;
                font-weight: 800;
                letter-spacing: 1px;
            }

            QLabel#sectionTitle {
                color: #173B4B;
                font-size: 17px;
                font-weight: 900;
            }

            QLabel#sectionCaption {
                color: #82969F;
                font-size: 11px;
            }

            QFrame#metricCard, QFrame#contentCard {
                background: #FFFFFF;
                border: 1px solid #E1EBEF;
                border-radius: 15px;
            }

            QFrame#metricCard:hover, QFrame#contentCard:hover {
                border: 1px solid #B9DCD8;
            }

            QLabel#metricLabel {
                color: #78909A;
                font-size: 10px;
                font-weight: 900;
                letter-spacing: 1px;
            }

            QLabel#metricValue {
                font-size: 30px;
                font-weight: 900;
            }

            QLabel#metricDescription {
                color: #91A2AA;
                font-size: 10px;
            }

            QLabel#tableTag {
                color: #078F81;
                background: #E7F6F2;
                border-radius: 7px;
                padding: 6px 9px;
                font-size: 9px;
                font-weight: 900;
                letter-spacing: 1px;
            }

            QTableWidget#historyTable {
                background: white;
                alternate-background-color: #F6FAFB;
                border: none;
                color: #355565;
                font-size: 11px;
                selection-background-color: #DDF2ED;
                selection-color: #174D48;
            }

            QTableWidget#historyTable::item {
                padding: 8px 5px;
                border-bottom: 1px solid #EDF2F4;
            }

            QHeaderView::section {
                background: #EDF5F6;
                color: #52717E;
                border: none;
                padding: 10px 5px;
                font-size: 10px;
                font-weight: 900;
            }

            QProgressBar {
                background: #EAF1F3;
                border: none;
                border-radius: 5px;
            }

            QProgressBar::chunk {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 #078F81,
                    stop:1 #51C4B0
                );
                border-radius: 5px;
            }
        """)

        self.refresh()

    def _clear_topics(self):
        while self.topic_rows.count():
            item = self.topic_rows.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

    def _add_topic(self, name, score):
        try:
            numeric_score = float(score)
        except (TypeError, ValueError):
            numeric_score = 0

        numeric_score = max(0, min(100, numeric_score))

        row_widget = QWidget()
        row = QVBoxLayout(row_widget)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(8)

        labels = QHBoxLayout()

        name_label = QLabel(str(name))
        name_label.setStyleSheet(
            "font-size:12px;font-weight:800;color:#355565;"
        )

        score_label = QLabel(f"{numeric_score:.1f}%")
        score_label.setStyleSheet(
            "font-size:12px;font-weight:900;color:#078F81;"
        )

        labels.addWidget(name_label)
        labels.addStretch()
        labels.addWidget(score_label)

        bar = QProgressBar()
        bar.setRange(0, 100)
        bar.setValue(0)
        bar.setTextVisible(False)
        bar.setFixedHeight(9)

        row.addLayout(labels)
        row.addWidget(bar)

        self.topic_rows.addWidget(row_widget)

        animation = QPropertyAnimation(bar, b"value", self)
        animation.setDuration(700)
        animation.setStartValue(0)
        animation.setEndValue(int(numeric_score))
        animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        animation.start()

        self.progress_animations.append(animation)

    def refresh(self):
        try:
            analytics = self.results_service.get_analytics() or {}

            questions = self.question_service.list_questions(
                active_only=True
            ) or []

            total_questions = len(questions)
            attempts = int(analytics.get("total_attempts", 0) or 0)
            completed = int(analytics.get("completed_attempts", 0) or 0)
            average = analytics.get("average_score", 0) or 0

            self.metric_values["questions"].setText(str(total_questions))
            self.metric_values["attempts"].setText(str(attempts))
            self.metric_values["average"].setText(
                f"{float(average):.1f}%"
            )
            self.metric_values["completed"].setText(str(completed))

            self._clear_topics()
            self.progress_animations.clear()

            topics = analytics.get("topic_performance", []) or []

            if isinstance(topics, dict):
                topics = [
                    {"topic": key, "average_score": value}
                    for key, value in topics.items()
                ]

            valid_topics = []

            for topic in topics:
                if not isinstance(topic, dict):
                    continue

                name = topic.get(
                    "topic",
                    topic.get("topic_name", topic.get("name", "Topic"))
                )

                score = topic.get(
                    "average_score",
                    topic.get("score", topic.get("score_percent", 0))
                )

                valid_topics.append((name, score))

            for name, score in valid_topics[:7]:
                self._add_topic(name, score)

            if not valid_topics:
                empty = QLabel(
                    "Complete your first quiz to see your topic performance."
                )
                empty.setWordWrap(True)
                empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
                empty.setStyleSheet(
                    "color:#8A9DA6;font-size:12px;padding:25px;"
                )
                self.topic_rows.addWidget(empty)

            history = self.results_service.get_history(limit=6) or []
            self.history_table.setRowCount(0)

            for attempt in history[:6]:
                row = self.history_table.rowCount()
                self.history_table.insertRow(row)

                learner = str(attempt.get("learner_name", "Learner"))
                status = str(attempt.get("status", "—"))
                earned = attempt.get("earned_points", 0) or 0
                maximum = attempt.get("max_points", 0) or 0
                score = attempt.get("score_percent", 0) or 0

                values = [
                    learner,
                    status.replace("_", " ").title(),
                    f"{earned}/{maximum}",
                    f"{float(score):.1f}%",
                ]

                for column, value in enumerate(values):
                    item = QTableWidgetItem(value)
                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignVCenter
                        | Qt.AlignmentFlag.AlignHCenter
                    )
                    self.history_table.setItem(row, column, item)

        except Exception as error:
            print(f"Dashboard refresh failed: {error}")
