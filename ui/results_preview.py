"""Standalone preview launcher for the M4 Results & Analytics page."""

import sys
from PySide6.QtWidgets import QApplication, QMainWindow
from ui.results_analytics import ResultsAnalyticsPage


def main():
    app = QApplication(sys.argv)
    window = QMainWindow()
    window.setWindowTitle("QuizForge - M4 Results & Analytics")
    window.setCentralWidget(ResultsAnalyticsPage())
    window.resize(1200, 850)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
