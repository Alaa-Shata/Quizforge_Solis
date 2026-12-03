import sys
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QStackedWidget, QMessageBox, QFrame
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
        self.setMinimumSize(1100, 720)

        self.question_service = QuestionService()
        self.results_service = ResultsService()

        central = QWidget()
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(245)
        side = QVBoxLayout(sidebar)
        side.setContentsMargins(18, 28, 18, 22)
        side.setSpacing(10)

        brand = QLabel("QUIZFORGE")
        brand.setObjectName("brand")
        side.addWidget(brand)

        tagline = QLabel("LEARN  â€¢  PRACTICE  â€¢  IMPROVE")
        tagline.setObjectName("tagline")
        side.addWidget(tagline)
        side.addSpacing(35)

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

        self.nav_buttons = []
        navigation = [
            ("âŒ‚", "Dashboard"),
            ("â–¤", "Question Bank"),
            ("â–¶", "Quiz Session"),
            ("â–¥", "Results & Analytics"),
        ]

        for index, (icon, label) in enumerate(navigation):
            button = QPushButton(f"  {icon}     {label}")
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

        footer = QLabel("QUIZFORGE  â€¢  OFFLINE LEARNING")
        footer.setObjectName("footer")
        side.addWidget(footer)

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        header = QFrame()
        header.setObjectName("topHeader")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(28, 15, 28, 15)

        self.page_heading = QLabel("Dashboard")
        self.page_heading.setObjectName("pageHeading")
        header_layout.addWidget(self.page_heading)
        header_layout.addStretch()

        status = QLabel("â—  SYSTEM READY")
        status.setObjectName("status")
        header_layout.addWidget(status)

        content_layout.addWidget(header)
        content_layout.addWidget(self.stack, 1)

        root.addWidget(sidebar)
        root.addWidget(content, 1)
        self.setCentralWidget(central)

        self.quiz_btn = self.nav_buttons[2]
        self.analytics_btn = self.nav_buttons[3]

        self.dashboard_page.startQuizRequested.connect(lambda: self.navigate(2))
        controller = self.quiz_page.quiz_controller
        controller.sessionFinished.connect(self.refresh_after_quiz)
        controller.navigationLockChanged.connect(self.set_navigation_lock)

        self.setStyleSheet("""
            QMainWindow, QWidget {
                background: #f3f8fa;
                color: #183746;
                font-family: Segoe UI;
            }
            QFrame#sidebar {
                background: #102f40;
                border: none;
            }
            QLabel#brand {
                color: white;
                font-size: 23px;
                font-weight: 900;
                letter-spacing: 2px;
            }
            QLabel#tagline {
                color: #91b7c2;
                font-size: 9px;
                letter-spacing: 1px;
            }
            QLabel#sectionLabel {
                color: #7196a3;
                font-size: 10px;
                font-weight: 800;
                letter-spacing: 2px;
            }
            QPushButton#navButton {
                background: transparent;
                color: #c4dce3;
                border: none;
                border-radius: 9px;
                text-align: left;
                padding: 14px 12px;
                font-size: 13px;
                font-weight: 600;
            }
            QPushButton#navButton:hover {
                background: #1b4858;
                color: white;
            }
            QPushButton#navButton:checked {
                background: #1c5964;
                color: white;
                border-left: 4px solid #35c3b8;
                font-weight: 800;
            }
            QPushButton#navButton:disabled {
                color: #68818b;
            }
            QFrame#topHeader {
                background: white;
                border: none;
                border-bottom: 1px solid #e2ecef;
            }
            QLabel#pageHeading {
                color: #173b4b;
                font-size: 17px;
                font-weight: 800;
            }
            QLabel#status {
                color: #168b7e;
                font-size: 10px;
                font-weight: 800;
            }
            QLabel#footer {
                color: #7196a3;
                font-size: 9px;
            }
        """)

        self.navigate(0)

    def navigate(self, index):
        self.dashboard_page.startQuizRequested.connect(lambda: self.navigate(2))
        controller = self.quiz_page.quiz_controller
        if controller.service.is_active and index != 2:
            return

        self.stack.setCurrentIndex(index)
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
        self.dashboard_page.startQuizRequested.connect(lambda: self.navigate(2))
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