from typing import Optional
from html import escape

from PySide6.QtCore import Qt, QPropertyAnimation, QEasingCurve, QTimer
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QGridLayout, QComboBox, QFileDialog, QLineEdit,
    QMessageBox, QRadioButton, QButtonGroup, QTableWidget,
    QTableWidgetItem, QTextEdit, QSplitter, QScrollArea,
    QGraphicsOpacityEffect, QApplication, QHeaderView, QSizePolicy
)

from services.question_service import QuestionService


class QuestionBankPage(QWidget):

    def __init__(
        self,
        service: QuestionService,
        parent: Optional[QWidget] = None
    ):
        super().__init__(parent)

        self._service = service
        self._selected_question_id = None
        self._toast_timer = QTimer(self)
        self._toast_timer.setSingleShot(True)
        self._search_timer = QTimer(self)
        self._search_timer.setSingleShot(True)
        self._search_timer.setInterval(300)
        self._search_timer.timeout.connect(self._refresh_table)

        self._build_ui()
        self.refresh_data()

    def _build_ui(self):

        root = QVBoxLayout(self)
        root.setContentsMargins(30, 25, 30, 24)
        root.setSpacing(17)

        # Header
        header = QHBoxLayout()

        title_area = QVBoxLayout()

        title = QLabel("Question Bank")
        title.setObjectName("pageTitle")

        subtitle = QLabel(
            "Manage, organize and create your learning questions."
        )
        subtitle.setObjectName("pageSubtitle")

        title_area.addWidget(title)
        title_area.addWidget(subtitle)

        header.addLayout(title_area)
        header.addStretch()

        self._btn_new = QPushButton("+  Create Question")
        self._btn_import = QPushButton("Import")
        self._btn_export = QPushButton("Export")

        self._btn_new.setObjectName("primaryButton")
        self._btn_import.setObjectName("secondaryButton")
        self._btn_export.setObjectName("secondaryButton")

        header.addWidget(self._btn_new)
        header.addWidget(self._btn_import)
        header.addWidget(self._btn_export)

        root.addLayout(header)

        # Filter panel
        filter_card = QFrame()
        filter_card.setObjectName("filterCard")

        filters = QHBoxLayout(filter_card)
        filters.setContentsMargins(15, 12, 15, 12)
        filters.setSpacing(12)

        self._txt_search = QLineEdit()
        self._txt_search.setPlaceholderText(
            "Search questions by keywords..."
        )
        self._txt_search.setMinimumHeight(40)

        self._cmb_topic = QComboBox()
        self._cmb_topic.setMinimumHeight(40)
        self._cmb_topic.setMinimumWidth(145)

        self._cmb_difficulty = QComboBox()
        self._cmb_difficulty.addItem("All Levels", None)
        self._cmb_difficulty.addItem("Easy", 1)
        self._cmb_difficulty.addItem("Medium", 2)
        self._cmb_difficulty.addItem("Hard", 3)
        self._cmb_difficulty.setMinimumHeight(40)

        self._btn_clear = QPushButton("Reset Filters")
        self._btn_clear.setObjectName("textButton")

        filters.addWidget(self._txt_search, 3)
        filters.addWidget(QLabel("TOPIC"))
        filters.addWidget(self._cmb_topic, 1)
        filters.addWidget(QLabel("LEVEL"))
        filters.addWidget(self._cmb_difficulty, 1)
        filters.addWidget(self._btn_clear)

        root.addWidget(filter_card)

        # Workspace
        workspace = QSplitter(Qt.Orientation.Horizontal)
        workspace.setChildrenCollapsible(False)
        workspace.setHandleWidth(9)

        # Question table section
        table_panel = QFrame()
        table_panel.setObjectName("surfaceCard")

        table_layout = QVBoxLayout(table_panel)
        table_layout.setContentsMargins(18, 17, 18, 17)
        table_layout.setSpacing(12)

        table_header = QHBoxLayout()

        table_title = QLabel("Question Library")
        table_title.setObjectName("sectionTitle")

        self._lbl_count = QLabel("0 QUESTIONS")
        self._lbl_count.setObjectName("countBadge")

        table_header.addWidget(table_title)
        table_header.addStretch()
        table_header.addWidget(self._lbl_count)

        table_layout.addLayout(table_header)

        description = QLabel(
            "Select a question to view or edit its details."
        )
        description.setObjectName("mutedText")
        table_layout.addWidget(description)

        self._table = QTableWidget(0, 4)
        self._table.setHorizontalHeaderLabels(
            ["ID", "Topic", "Question", "Level"]
        )

        self._table.setAlternatingRowColors(True)
        self._table.setShowGrid(False)
        self._table.setWordWrap(True)
        self._table.setSortingEnabled(False)

        self._table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        self._table.setSelectionMode(
            QTableWidget.SelectionMode.SingleSelection
        )
        self._table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self._table.verticalHeader().setVisible(False)
        self._table.verticalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents
        )

        header_view = self._table.horizontalHeader()
        header_view.setSectionResizeMode(
            0, QHeaderView.ResizeMode.ResizeToContents
        )
        header_view.setSectionResizeMode(
            1, QHeaderView.ResizeMode.ResizeToContents
        )
        header_view.setSectionResizeMode(
            2, QHeaderView.ResizeMode.Stretch
        )
        header_view.setSectionResizeMode(
            3, QHeaderView.ResizeMode.ResizeToContents
        )

        table_layout.addWidget(self._table, 1)

        workspace.addWidget(table_panel)

        # Editor panel
        editor_scroll = QScrollArea()
        editor_scroll.setWidgetResizable(True)
        editor_scroll.setFrameShape(QFrame.Shape.NoFrame)
        editor_scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        editor_content = QWidget()
        editor_content.setObjectName("editorContent")

        editor_layout = QVBoxLayout(editor_content)
        editor_layout.setContentsMargins(8, 4, 8, 10)
        editor_layout.setSpacing(15)

        editor_heading = QVBoxLayout()

        editor_title = QLabel("Question Studio")
        editor_title.setObjectName("sectionTitle")

        editor_subtitle = QLabel(
            "Build a question and preview how learners will see it."
        )
        editor_subtitle.setObjectName("mutedText")

        editor_heading.addWidget(editor_title)
        editor_heading.addWidget(editor_subtitle)

        editor_layout.addLayout(editor_heading)

        # Basic information
        basic_card = QFrame()
        basic_card.setObjectName("surfaceCard")

        basic_layout = QVBoxLayout(basic_card)
        basic_layout.setContentsMargins(18, 17, 18, 17)
        basic_layout.setSpacing(12)

        basic_label = QLabel("QUESTION DETAILS")
        basic_label.setObjectName("fieldHeading")
        basic_layout.addWidget(basic_label)

        self._edit_topic = QComboBox()
        self._edit_topic.setMinimumHeight(39)

        self._edit_difficulty = QComboBox()
        self._edit_difficulty.addItem("Easy", 1)
        self._edit_difficulty.addItem("Medium", 2)
        self._edit_difficulty.addItem("Hard", 3)
        self._edit_difficulty.setMinimumHeight(39)

        self._txt_question = QTextEdit()
        self._txt_question.setPlaceholderText(
            "Write your question here..."
        )
        self._txt_question.setMinimumHeight(90)
        self._txt_question.setMaximumHeight(125)

        self._add_field(basic_layout, "Topic", self._edit_topic)
        self._add_field(basic_layout, "Difficulty", self._edit_difficulty)
        self._add_field(basic_layout, "Question", self._txt_question)

        editor_layout.addWidget(basic_card)

        # Options
        options_card = QFrame()
        options_card.setObjectName("surfaceCard")

        options_layout = QVBoxLayout(options_card)
        options_layout.setContentsMargins(18, 17, 18, 17)
        options_layout.setSpacing(11)

        options_title = QLabel("ANSWER OPTIONS")
        options_title.setObjectName("fieldHeading")
        options_layout.addWidget(options_title)

        self._opt_a = QLineEdit()
        self._opt_b = QLineEdit()
        self._opt_c = QLineEdit()
        self._opt_d = QLineEdit()

        option_widgets = [
            ("A", self._opt_a),
            ("B", self._opt_b),
            ("C", self._opt_c),
            ("D", self._opt_d),
        ]

        self._correct_group = QButtonGroup(self)
        self._correct_group.setExclusive(True)

        self._rb_a = QRadioButton("A")
        self._rb_b = QRadioButton("B")
        self._rb_c = QRadioButton("C")
        self._rb_d = QRadioButton("D")

        radios = [
            self._rb_a, self._rb_b,
            self._rb_c, self._rb_d
        ]

        for radio in radios:
            self._correct_group.addButton(radio)

        for letter, widget in option_widgets:
            row = QHBoxLayout()

            badge = QLabel(letter)
            badge.setObjectName("optionBadge")
            badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
            badge.setFixedSize(32, 32)

            widget.setPlaceholderText(
                f"Enter option {letter}..."
            )
            widget.setMinimumHeight(39)

            row.addWidget(badge)
            row.addWidget(widget, 1)
            row.addWidget(radios[ord(letter) - ord("A")])

            options_layout.addLayout(row)

        editor_layout.addWidget(options_card)

        # Explanation
        explanation_card = QFrame()
        explanation_card.setObjectName("surfaceCard")

        explanation_layout = QVBoxLayout(explanation_card)
        explanation_layout.setContentsMargins(18, 17, 18, 17)

        explanation_title = QLabel("EXPLANATION")
        explanation_title.setObjectName("fieldHeading")

        self._txt_explanation = QTextEdit()
        self._txt_explanation.setPlaceholderText(
            "Explain why the correct answer is right..."
        )
        self._txt_explanation.setMinimumHeight(65)
        self._txt_explanation.setMaximumHeight(95)

        explanation_layout.addWidget(explanation_title)
        explanation_layout.addWidget(self._txt_explanation)

        editor_layout.addWidget(explanation_card)

        # Live preview
        preview_card = QFrame()
        preview_card.setObjectName("previewCard")

        preview_layout = QVBoxLayout(preview_card)
        preview_layout.setContentsMargins(18, 17, 18, 17)
        preview_layout.setSpacing(10)

        preview_header = QHBoxLayout()

        preview_title = QLabel("LIVE PREVIEW")
        preview_title.setObjectName("fieldHeading")

        preview_status = QLabel("LIVE")
        preview_status.setObjectName("liveBadge")

        preview_header.addWidget(preview_title)
        preview_header.addStretch()
        preview_header.addWidget(preview_status)

        preview_layout.addLayout(preview_header)

        self._lbl_preview = QLabel()
        self._lbl_preview.setObjectName("questionPreview")
        self._lbl_preview.setWordWrap(True)
        self._lbl_preview.setTextFormat(Qt.TextFormat.RichText)
        self._lbl_preview.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )

        preview_layout.addWidget(self._lbl_preview)

        self._btn_copy = QPushButton("Copy Question")
        self._btn_copy.setObjectName("secondaryButton")
        self._btn_copy.clicked.connect(self._copy_question)

        preview_layout.addWidget(
            self._btn_copy,
            alignment=Qt.AlignmentFlag.AlignRight
        )

        editor_layout.addWidget(preview_card)

        # Actions
        actions_card = QFrame()
        actions_card.setObjectName("actionCard")

        actions = QHBoxLayout(actions_card)
        actions.setContentsMargins(0, 0, 0, 0)
        actions.setSpacing(8)

        self._btn_save = QPushButton("Save Question")
        self._btn_save.setObjectName("primaryButton")

        self._btn_cancel = QPushButton("Clear")
        self._btn_cancel.setObjectName("secondaryButton")

        self._btn_deactivate = QPushButton("Deactivate")
        self._btn_deactivate.setObjectName("dangerButton")

        actions.addWidget(self._btn_save, 2)
        actions.addWidget(self._btn_cancel, 1)
        actions.addWidget(self._btn_deactivate, 1)

        editor_layout.addWidget(actions_card)

        editor_layout.addStretch()

        editor_scroll.setWidget(editor_content)
        workspace.addWidget(editor_scroll)

        workspace.setStretchFactor(0, 5)
        workspace.setStretchFactor(1, 4)
        workspace.setSizes([650, 650])

        root.addWidget(workspace, 1)

        self._toast = QLabel("", self)
        self._toast.setObjectName("toast")
        self._toast.hide()

        self._install_style()

        # Signals
        self._btn_new.clicked.connect(self._clear_editor)
        self._btn_cancel.clicked.connect(self._clear_editor)
        self._btn_save.clicked.connect(self._on_save)
        self._btn_deactivate.clicked.connect(self._on_deactivate)
        self._btn_import.clicked.connect(self._on_import)
        self._btn_export.clicked.connect(self._on_export)
        self._btn_clear.clicked.connect(self._on_clear_filters)

        self._txt_search.textChanged.connect(self._schedule_search)
        self._cmb_topic.currentIndexChanged.connect(self._refresh_table)
        self._cmb_difficulty.currentIndexChanged.connect(
            self._refresh_table
        )
        self._table.itemSelectionChanged.connect(
            self._on_row_selected
        )

        for widget in (
            self._txt_question,
            self._opt_a,
            self._opt_b,
            self._opt_c,
            self._opt_d,
            self._txt_explanation,
        ):
            if isinstance(widget, QTextEdit):
                widget.textChanged.connect(self._update_preview)
            else:
                widget.textChanged.connect(self._update_preview)

        for radio in radios:
            radio.toggled.connect(self._update_preview)

        self._update_preview()

    def _add_field(self, layout, label, widget):
        caption = QLabel(label.upper())
        caption.setObjectName("fieldLabel")
        layout.addWidget(caption)
        layout.addWidget(widget)

    def _install_style(self):
        self.setStyleSheet("""
            QuestionBankPage {
                background: #f3f8fa;
                color: #173b4b;
                font-family: Segoe UI;
            }

            QLabel#pageTitle {
                color: #173b4b;
                font-size: 27px;
                font-weight: 900;
            }

            QLabel#pageSubtitle {
                color: #8197a1;
                font-size: 12px;
            }

            QLabel#sectionTitle {
                color: #173b4b;
                font-size: 17px;
                font-weight: 900;
            }

            QLabel#mutedText {
                color: #8299a3;
                font-size: 11px;
            }

            QLabel#fieldHeading {
                color: #168b91;
                font-size: 10px;
                font-weight: 900;
                letter-spacing: 1px;
            }

            QLabel#fieldLabel {
                color: #607d89;
                font-size: 10px;
                font-weight: 800;
            }

            QLabel#countBadge, QLabel#liveBadge {
                background: #e0f4f1;
                color: #138c85;
                border-radius: 8px;
                padding: 6px 10px;
                font-size: 9px;
                font-weight: 900;
            }

            QFrame#surfaceCard, QFrame#filterCard {
                background: white;
                border: 1px solid #e3edf0;
                border-radius: 14px;
            }

            QFrame#previewCard {
                background: #f0f9f9;
                border: 1px solid #d9eeee;
                border-radius: 14px;
            }

            QFrame#actionCard {
                background: transparent;
                border: none;
            }

            QLineEdit, QTextEdit, QComboBox {
                background: #f8fbfc;
                color: #294b59;
                border: 1px solid #dce8ec;
                border-radius: 8px;
                padding: 9px 11px;
                font-size: 11px;
                selection-background-color: #bce9e4;
            }

            QLineEdit:focus, QTextEdit:focus, QComboBox:focus {
                background: white;
                border: 1px solid #22aaa5;
            }

            QComboBox::drop-down {
                border: none;
                width: 25px;
            }

            QTableWidget {
                background: white;
                alternate-background-color: #f6fafb;
                color: #385966;
                border: none;
                font-size: 11px;
                outline: none;
                selection-background-color: #d9f1ee;
                selection-color: #087c80;
            }

            QTableWidget::item {
                padding: 7px;
                border-bottom: 1px solid #edf2f4;
            }

            QTableWidget::item:selected {
                background: #d9f1ee;
                color: #087c80;
                font-weight: 700;
            }

            QHeaderView::section {
                background: #edf5f6;
                color: #547582;
                border: none;
                padding: 12px 7px;
                font-size: 10px;
                font-weight: 900;
            }

            QPushButton {
                min-height: 36px;
                border-radius: 8px;
                padding: 0 13px;
                font-size: 11px;
                font-weight: 800;
            }

            QPushButton#primaryButton {
                background: #159eaa;
                color: white;
                border: none;
            }

            QPushButton#primaryButton:hover {
                background: #117f91;
            }

            QPushButton#primaryButton:pressed {
                background: #0c6877;
            }

            QPushButton#secondaryButton {
                background: #eaf4f6;
                color: #287180;
                border: 1px solid #d9e9ed;
            }

            QPushButton#secondaryButton:hover {
                background: #d9eeee;
                border-color: #a9d9d7;
            }

            QPushButton#textButton {
                background: transparent;
                color: #168b91;
                border: none;
            }

            QPushButton#textButton:hover {
                background: #e8f5f4;
            }

            QPushButton#dangerButton {
                background: #fff0ef;
                color: #c15d58;
                border: 1px solid #f4d9d6;
            }

            QPushButton#dangerButton:hover {
                background: #ffe3e0;
            }

            QRadioButton {
                color: #567480;
                font-size: 11px;
                font-weight: 800;
                spacing: 5px;
            }

            QRadioButton::indicator {
                width: 16px;
                height: 16px;
            }

            QRadioButton::indicator:checked {
                background: #159eaa;
                border: 3px solid #d5f0ed;
                border-radius: 8px;
            }

            QLabel#optionBadge {
                background: #e5f4f3;
                color: #128d91;
                border-radius: 8px;
                font-size: 12px;
                font-weight: 900;
            }

            QLabel#questionPreview {
                color: #345866;
                font-size: 12px;
                line-height: 1.5;
            }

            QLabel#toast {
                background: #173f4c;
                color: white;
                border-radius: 9px;
                padding: 10px 18px;
                font-size: 11px;
                font-weight: 800;
            }

            QScrollBar:vertical {
                background: #edf4f6;
                width: 8px;
                border-radius: 4px;
            }

            QScrollBar::handle:vertical {
                background: #bdd8dc;
                border-radius: 4px;
                min-height: 30px;
            }

            QScrollBar::handle:vertical:hover {
                background: #159eaa;
            }

            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical {
                height: 0;
            }

            QSplitter::handle {
                background: transparent;
            }
        """)

    def _animate_entry(self):
        effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(effect)

        self._entry_animation = QPropertyAnimation(
            effect, b"opacity", self
        )
        self._entry_animation.setDuration(550)
        self._entry_animation.setStartValue(0.25)
        self._entry_animation.setEndValue(1.0)
        self._entry_animation.setEasingCurve(
            QEasingCurve.Type.OutCubic
        )
        self._entry_animation.start()

    def _show_toast(self, message):
        self._toast.setText(message)
        self._toast.adjustSize()
        self._toast.move(
            self.width() - self._toast.width() - 35,
            self.height() - self._toast.height() - 25
        )
        self._toast.show()
        self._toast.raise_()
        self._toast_timer.stop()
        self._toast_timer.start(2200)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, "_toast") and self._toast.isVisible():
            self._toast.move(
                self.width() - self._toast.width() - 35,
                self.height() - self._toast.height() - 25
            )

    def refresh_data(self):
        topics = self._service.list_topics()
        self._topic_map = dict(topics)

        self._cmb_topic.blockSignals(True)
        self._edit_topic.blockSignals(True)

        self._cmb_topic.clear()
        self._cmb_topic.addItem("All Topics", None)
        self._edit_topic.clear()

        for tid, name in topics:
            self._cmb_topic.addItem(name, tid)
            self._edit_topic.addItem(name, tid)

        self._cmb_topic.blockSignals(False)
        self._edit_topic.blockSignals(False)

        self._refresh_table()

    def _schedule_search(self):
        self._search_timer.start()

    def _refresh_table(self):
        topic_id = self._cmb_topic.currentData()
        difficulty = self._cmb_difficulty.currentData()
        search_text = self._txt_search.text()

        items = self._service.list_questions(
            topic_id=topic_id,
            difficulty=difficulty,
            search_text=search_text,
            active_only=True,
        )

        topic_map = self._topic_map

        self._table.setRowCount(len(items))
        self._lbl_count.setText(f"{len(items)} QUESTIONS")

        for row_idx, question in enumerate(items):
            values = [
                str(question.id),
                topic_map.get(question.topic_id, str(question.topic_id)),
                question.text,
                str(question.difficulty),
            ]

            for column, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                item.setToolTip(str(value))

                if column in (0, 3):
                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignCenter
                    )

                self._table.setItem(row_idx, column, item)

        # Let long question text wrap into readable rows instead of being cut off.
        self._table.resizeRowsToContents()

    def _selected_option_letter(self):
        for letter, radio in zip(
            ("A", "B", "C", "D"),
            (self._rb_a, self._rb_b, self._rb_c, self._rb_d)
        ):
            if radio.isChecked():
                return letter
        return ""

    def _update_preview(self):
        question = escape(self._txt_question.toPlainText().strip())
        options = [
            ("A", escape(self._opt_a.text().strip())),
            ("B", escape(self._opt_b.text().strip())),
            ("C", escape(self._opt_c.text().strip())),
            ("D", escape(self._opt_d.text().strip())),
        ]

        correct = self._selected_option_letter()

        option_html = ""
        for letter, text in options:
            selected = letter == correct
            bg = "#dff4ed" if selected else "#ffffff"
            border = "#55b99a" if selected else "#e3edef"
            color = "#137b66" if selected else "#45636e"

            option_html += f"""
            <div style="
                background:{bg};
                border:1px solid {border};
                border-radius:8px;
                padding:9px;
                margin-top:7px;
                color:{color};
            ">
                <b>{letter}.</b> {text or "Your option will appear here"}
                {"  &#10003; Correct answer" if selected else ""}
            </div>
            """

        self._lbl_preview.setText(f"""
        <div style="font-family:Segoe UI;">
            <div style="
                color:#159eaa;
                font-size:10px;
                font-weight:800;
                letter-spacing:1px;
            ">QUIZFORGE QUESTION</div>

            <div style="
                color:#173b4b;
                font-size:15px;
                font-weight:800;
                margin-top:10px;
                margin-bottom:12px;
            ">
                {question or "Your question will appear here..."}
            </div>

            {option_html}

            <div style="
                color:#78909c;
                font-size:10px;
                margin-top:12px;
            ">
                Correct answer: {correct or "Not selected"}
            </div>
        </div>
        """)

    def _copy_question(self):
        question = self._txt_question.toPlainText().strip()

        if not question:
            self._show_toast("Write a question before copying.")
            return

        lines = [question]
        for letter, widget in zip(
            ("A", "B", "C", "D"),
            (self._opt_a, self._opt_b, self._opt_c, self._opt_d)
        ):
            lines.append(f"{letter}. {widget.text()}")

        lines.append(
            f"Correct answer: {self._selected_option_letter() or 'Not selected'}"
        )

        QApplication.clipboard().setText("\n".join(lines))
        self._show_toast("Question copied successfully!")

    def _clear_editor(self):
        self._selected_question_id = None

        self._txt_question.clear()
        self._opt_a.clear()
        self._opt_b.clear()
        self._opt_c.clear()
        self._opt_d.clear()
        self._txt_explanation.clear()

        self._correct_group.setExclusive(False)
        for radio in (
            self._rb_a, self._rb_b, self._rb_c, self._rb_d
        ):
            radio.setChecked(False)
        self._correct_group.setExclusive(True)

        self._table.clearSelection()
        self._btn_save.setText("Save Question")
        self._update_preview()

    def _on_clear_filters(self):
        self._txt_search.clear()
        self._cmb_topic.setCurrentIndex(0)
        self._cmb_difficulty.setCurrentIndex(0)
        self._refresh_table()

    def _on_row_selected(self):
        selected_rows = self._table.selectionModel().selectedRows()

        if not selected_rows:
            return

        row_idx = selected_rows[0].row()
        id_item = self._table.item(row_idx, 0)

        if not id_item:
            return

        qid = int(id_item.text())

        question = self._service._repository.get_by_id(qid)
        if question is None:
            return
        self._selected_question_id = question.id

        topic_index = self._edit_topic.findData(question.topic_id)
        if topic_index >= 0:
            self._edit_topic.setCurrentIndex(topic_index)

        difficulty_index = self._edit_difficulty.findData(
            question.difficulty
        )
        if difficulty_index >= 0:
            self._edit_difficulty.setCurrentIndex(difficulty_index)

        self._txt_question.setPlainText(question.text)
        self._opt_a.setText(question.option_a)
        self._opt_b.setText(question.option_b)
        self._opt_c.setText(question.option_c)
        self._opt_d.setText(question.option_d)
        self._txt_explanation.setPlainText(question.explanation)

        radio_map = {
            "A": self._rb_a,
            "B": self._rb_b,
            "C": self._rb_c,
            "D": self._rb_d,
        }

        target = radio_map.get(question.correct_option)
        if target:
            target.setChecked(True)

        self._btn_save.setText("Update Question")
        self._update_preview()

    def _on_save(self):
        topic_id = self._edit_topic.currentData()
        difficulty = self._edit_difficulty.currentData()

        question_text = self._txt_question.toPlainText()
        options = (
            self._opt_a.text(),
            self._opt_b.text(),
            self._opt_c.text(),
            self._opt_d.text(),
        )

        correct_option = self._selected_option_letter()
        explanation = self._txt_explanation.toPlainText()

        try:
            if self._selected_question_id is None:
                self._service.create_question(
                    topic_id=int(topic_id),
                    text=question_text,
                    options=options,
                    correct_option=correct_option,
                    difficulty=int(difficulty),
                    explanation=explanation,
                )
            else:
                self._service.update_question(
                    self._selected_question_id,
                    topic_id=int(topic_id),
                    text=question_text,
                    options=options,
                    correct_option=correct_option,
                    difficulty=int(difficulty),
                    explanation=explanation,
                )

            self._refresh_table()
            self._clear_editor()
            self._show_toast("Question saved successfully!")

        except Exception as exc:
            QMessageBox.warning(
                self, "Validation Error", str(exc)
            )

    def _on_deactivate(self):
        if self._selected_question_id is None:
            QMessageBox.information(
                self, "Select Question",
                "Please select a question first."
            )
            return

        reply = QMessageBox.question(
            self,
            "Confirm Deactivate",
            "Mark selected question as inactive?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
        )

        if reply != QMessageBox.StandardButton.Yes:
            return

        try:
            self._service.deactivate_question(
                self._selected_question_id
            )
            self._refresh_table()
            self._clear_editor()
            self._show_toast("Question deactivated.")

        except Exception as exc:
            QMessageBox.warning(self, "Error", str(exc))

    def _on_import(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Import Questions",
            "",
            "CSV or JSON (*.csv *.json)",
        )

        if not file_path:
            return

        try:
            preview = self._service.preview_import(file_path)

            message = (
                f"Valid rows: {len(preview.valid_rows)}\n"
                f"Invalid rows: {len(preview.invalid_rows)}\n\n"
                "Import valid rows now?"
            )

            reply = QMessageBox.question(
                self,
                "Import Preview",
                message,
                QMessageBox.StandardButton.Yes
                | QMessageBox.StandardButton.No,
            )

            if reply == QMessageBox.StandardButton.Yes:
                inserted = self._service.commit_import(preview)
                self.refresh_data()

                QMessageBox.information(
                    self, "Import Complete",
                    f"Successfully imported {inserted} questions."
                )

        except Exception as exc:
            QMessageBox.warning(self, "Import Error", str(exc))

    def _on_export(self):
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Export Questions",
            "questions_export.csv",
            "CSV (*.csv);;JSON (*.json)",
        )

        if not file_path:
            return

        fmt = (
            "json" if file_path.lower().endswith(".json")
            else "csv"
        )

        filters = {
            "topic_id": self._cmb_topic.currentData(),
            "difficulty": self._cmb_difficulty.currentData(),
            "search_text": self._txt_search.text(),
            "active_only": True,
        }

        try:
            count = self._service.export_questions(
                file_path,
                format=fmt,
                filters=filters,
            )

            QMessageBox.information(
                self,
                "Export Complete",
                f"Exported {count} questions."
            )

        except Exception as exc:
            QMessageBox.warning(self, "Export Error", str(exc))
