import sys
from PySide6.QtCore import Qt, QPropertyAnimation, QEasingCurve
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QStackedWidget, QMessageBox, QFrame,
    QGraphicsOpacityEffect
)
from services.question_service import QuestionService
from services.results_service import ResultsService
from ui.dashboard import DashboardPage
from ui.question_bank import QuestionBankPage
from ui.quiz_session import QuizSessionPage
from ui.results_analytics import ResultsAnalyticsPage


class QuizForgeMainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("QuizForge | Learning & Assessment")
        self.resize(1440, 900)
        self.setMinimumSize(1020, 680)

        self.question_service = QuestionService()
        self.results_service = ResultsService()

        central = QWidget()
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(272)
        side = QVBoxLayout(sidebar)
        side.setContentsMargins(23, 32, 23, 26)
        side.setSpacing(11)

        brand = QLabel("QUIZFORGE")
        brand.setObjectName("brand")
        side.addWidget(brand)

        tagline = QLabel("LEARN  |  PRACTICE  |  IMPROVE")
        tagline.setObjectName("tagline")
        side.addWidget(tagline)
        side.addSpacing(42)

        nav_title = QLabel("WORKSPACE")
        nav_title.setObjectName("sectionLabel")
        side.addWidget(nav_title)
        side.addSpacing(8)

        self.stack = QStackedWidget()

        self.dashboard_page = DashboardPage(
            self.question_service, self.results_service
        )
        self.question_page = QuestionBankPage(self.question_service)
        self.quiz_page = QuizSessionPage()
        self.analytics_page = ResultsAnalyticsPage(self.results_service)

        self.pages = [
            self.dashboard_page,
            self.question_page,
            self.quiz_page,
            self.analytics_page,
        ]

        # ===== QUIZFORGE_UNIFIED_DESIGN =====
        unified_theme = """
            QWidget {
                color: #243B53;
                font-family: "Segoe UI";
                font-size: 12px;
            }

            QLabel {
                color: #243B53;
                background: transparent;
                font-size: 12px;
            }

            QFrame {
                border-radius: 12px;
            }

            QLineEdit, QTextEdit, QComboBox {
                background-color: #FFFFFF;
                color: #20394D;
                border: 1px solid #D5E2EC;
                border-radius: 9px;
                padding: 10px 12px;
                font-size: 12px;
                selection-background-color: #0D9488;
                selection-color: white;
            }

            QLineEdit:focus, QTextEdit:focus, QComboBox:focus {
                border: 2px solid #0D9488;
                background-color: #FFFFFF;
            }

            QPushButton {
                background-color: #0D8585;
                color: #FFFFFF;
                border: none;
                border-radius: 9px;
                padding: 10px 17px;
                font-size: 12px;
                font-weight: 600;
            }

            QPushButton:hover {
                background-color: #096C70;
                border: 1px solid #65D6C7;
            }

            QPushButton:pressed {
                background-color: #07565D;
                padding-top: 12px;
            }

            QPushButton:disabled {
                background-color: #C7D5DF;
                color: #718596;
            }

            QTableWidget {
                background-color: #FFFFFF;
                alternate-background-color: #F0F6F9;
                color: #243B53;
                border: 1px solid #DCE7EE;
                border-radius: 10px;
                gridline-color: #E8EFF4;
                font-size: 12px;
                selection-background-color: #D5F1EC;
                selection-color: #124E52;
            }

            QTableWidget::item {
                padding: 9px;
                border-bottom: 1px solid #EDF2F6;
            }

            QHeaderView::section {
                background-color: #E8F1F5;
                color: #24465A;
                padding: 11px 8px;
                border: none;
                border-bottom: 2px solid #0D9488;
                font-size: 12px;
                font-weight: 700;
            }

            QScrollArea {
                background: transparent;
                border: none;
            }

            QScrollBar:vertical {
                background: #EAF0F4;
                width: 10px;
                margin: 3px;
                border-radius: 5px;
            }

            QScrollBar::handle:vertical {
                background: #A5C7CB;
                min-height: 30px;
                border-radius: 5px;
            }

            QScrollBar::handle:vertical:hover {
                background: #0D9488;
            }

            QScrollBar:horizontal {
                background: #EAF0F4;
                height: 10px;
                margin: 3px;
                border-radius: 5px;
            }

            QScrollBar::handle:horizontal {
                background: #A5C7CB;
                min-width: 30px;
                border-radius: 5px;
            }

            QToolTip {
                background-color: #173B50;
                color: white;
                border: 1px solid #3A8290;
                padding: 7px;
                border-radius: 6px;
            }
        """

        for page in self.pages:
            page.setStyleSheet(page.styleSheet() + unified_theme)

        self.stack.setStyleSheet("""
            QStackedWidget {
                background-color: #EDF3F7;
                border: none;
            }
        """)

        self._page_opacity = QGraphicsOpacityEffect(self.stack)
        self.stack.setGraphicsEffect(self._page_opacity)
        self._page_animation = None

        self.nav_buttons = []
        navigation = [
            ("01", "Dashboard"),
            ("02", "Question Bank"),
            ("03", "Quiz Session"),
            ("04", "Results & Analytics"),
        ]

        for index, (icon, label) in enumerate(navigation):
            button = QPushButton(f"   {icon}       {label}")
            button.setObjectName("navButton")
            button.setCheckable(True)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.clicked.connect(
                lambda checked=False, i=index: self.navigate(i)
            )
            side.addWidget(button)
            self.nav_buttons.append(button)
            self.stack.addWidget(self.pages[index])

        side.addStretch()

        footer = QLabel("QUIZFORGE  |  OFFLINE LEARNING")
        footer.setObjectName("footer")
        side.addWidget(footer)

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        header = QFrame()
        header.setObjectName("topHeader")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(30, 17, 30, 17)

        self.page_heading = QLabel("Dashboard")
        self.page_heading.setObjectName("pageHeading")
        header_layout.addWidget(self.page_heading)
        header_layout.addStretch()

        status = QLabel("●  SYSTEM READY")
        status.setObjectName("status")
        header_layout.addWidget(status)

        content_layout.addWidget(header)
        content_layout.addWidget(self.stack, 1)

        root.addWidget(sidebar)
        root.addWidget(content, 1)
        self.setCentralWidget(central)

        self.dashboard_page.startQuizRequested.connect(
            lambda: self.navigate(2)
        )
        controller = self.quiz_page.quiz_controller
        controller.sessionFinished.connect(self.refresh_after_quiz)
        controller.navigationLockChanged.connect(self.set_navigation_lock)

        self.setStyleSheet("""
            QMainWindow, QWidget {
                background: #f4f7fb;
                color: #183746;
                font-family: "Segoe UI";
            }
            QFrame#sidebar {
                background: #102b3a;
                border: none;
                border-right: 1px solid #203d4b;
            }
            QLabel#brand {
                color: #f5fbfd;
                font-size: 24px;
                font-weight: 900;
                letter-spacing: 2px;
            }
            QLabel#tagline {
                color: #9ab4bf;
                font-size: 9px;
                font-weight: 700;
                letter-spacing: 1px;
            }
            QLabel#sectionLabel {
                color: #7898a5;
                font-size: 10px;
                font-weight: 800;
                letter-spacing: 2px;
            }
            QPushButton#navButton {
                background: transparent;
                color: #c0d1d8;
                border: none;
                border-radius: 11px;
                text-align: left;
                padding: 15px 12px;
                font-size: 13px;
                font-weight: 650;
            }
            QPushButton#navButton:hover {
                background: #1b3d4c;
                color: white;
            }
            QPushButton#navButton:checked {
                background: #1b5962;
                color: white;
                border-left: 4px solid #42d3c3;
                font-weight: 900;
            }
            QPushButton#navButton:disabled {
                color: #718792;
            }
            QFrame#topHeader {
                background: white;
                border: none;
                border-bottom: 1px solid #e1eaf0;
            }
            QLabel#pageHeading {
                color: #173b4b;
                font-size: 19px;
                font-weight: 850;
            }
            QLabel#status {
                background: #e5f6ef;
                color: #14856e;
                border-radius: 10px;
                padding: 8px 12px;
                font-size: 10px;
                font-weight: 800;
            }
            QLabel#footer {
                color: #7898a5;
                font-size: 9px;
                font-weight: 700;
                padding-top: 12px;
                border-top: 1px solid #294653;
            }
        """)

        self.navigate(0)

    def navigate(self, index):
        controller = self.quiz_page.quiz_controller
        if controller.service.is_active and index != 2:
            return

        self.stack.setCurrentIndex(index)
        if self._page_animation is not None:
            self._page_animation.stop()
        self._page_animation = QPropertyAnimation(
            self._page_opacity, b"opacity", self
        )
        self._page_animation.setDuration(220)
        self._page_animation.setStartValue(0.72)
        self._page_animation.setEndValue(1.0)
        self._page_animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._page_animation.start()
        self.nav_buttons[index].setChecked(True)

        headings = [
            "Dashboard",
            "Question Bank",
            "Quiz Session",
            "Results & Analytics",
        ]
        self.page_heading.setText(headings[index])

        if index == 0:
            self.dashboard_page.refresh()
        elif index == 1:
            if hasattr(self.question_page, "refresh_data"):
                self.question_page.refresh_data()
        elif index == 2:
            self.quiz_page.show_setup()
        elif index == 3:
            self.analytics_page.refresh()

    def refresh_after_quiz(self, _data):
        self.dashboard_page.refresh()
        self.analytics_page.refresh()

    def set_navigation_lock(self, locked):
        for index, button in enumerate(self.nav_buttons):
            button.setEnabled(not locked or index == 2)

    def closeEvent(self, event):
        controller = self.quiz_page.quiz_controller

        if controller.service.is_active or controller.pending_result is not None:
            answer = QMessageBox.question(
                self,
                "Exit QuizForge",
                "A quiz is active or awaiting save. Save the attempt before closing?",
                QMessageBox.StandardButton.Yes
                | QMessageBox.StandardButton.No
                | QMessageBox.StandardButton.Cancel,
                QMessageBox.StandardButton.Yes,
            )

            if answer == QMessageBox.StandardButton.Cancel:
                event.ignore()
                return

            if answer == QMessageBox.StandardButton.Yes:
                if not controller.abandon_and_save_for_close():
                    QMessageBox.warning(
                        self,
                        "Save failed",
                        "The attempt could not be saved. Please retry.",
                    )
                    event.ignore()
                    return

        event.accept()


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("QuizForge")
    window = QuizForgeMainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
