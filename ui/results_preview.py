"""Standalone preview launcher for M4 Results & Analytics."""

import sys
from PySide6.QtWidgets import QApplication, QMainWindow
from ui.results_analytics import ResultsAnalyticsPage


def main():
    app = QApplication(sys.argv)
    window = QMainWindow()
    window.setWindowTitle("QuizForge | Results & Analytics")
    window.setCentralWidget(ResultsAnalyticsPage())
    window.resize(1280, 850)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
