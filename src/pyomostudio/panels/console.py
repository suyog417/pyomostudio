"""Console/output panel for model run output."""
from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QFont, QTextCharFormat, QTextCursor
from PyQt6.QtWidgets import (
    QComboBox,
    QDockWidget,
    QHBoxLayout,
    QLabel,
    QPlainTextEdit,
    QPushButton,
    QToolBar,
    QVBoxLayout,
    QWidget,
)

MAX_BLOCKS = 5000

_FORMATS: dict[str, QColor] = {
    "log":     QColor("#d4d4d4"),
    "error":   QColor("#f44747"),
    "warning": QColor("#dcdcaa"),
    "info":    QColor("#4A9EFF"),
}


class ConsolePanel(QDockWidget):
    def __init__(self, parent=None) -> None:
        super().__init__("Output", parent)
        self.setObjectName("ConsolePanel")
        self._current_filter = "all"
        self._all_messages: list[tuple[str, str]] = []  # (type, text)
        self._setup_ui()

    def _setup_ui(self) -> None:
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Toolbar
        toolbar = QWidget()
        toolbar_layout = QHBoxLayout(toolbar)
        toolbar_layout.setContentsMargins(4, 2, 4, 2)
        toolbar_layout.setSpacing(8)

        toolbar_layout.addWidget(QLabel("Filter:"))
        self._filter_combo = QComboBox()
        self._filter_combo.addItems(["All", "Log", "Error", "Warning", "Info"])
        self._filter_combo.currentTextChanged.connect(self._on_filter_changed)
        toolbar_layout.addWidget(self._filter_combo)

        toolbar_layout.addStretch()

        clear_btn = QPushButton("Clear")
        clear_btn.setFixedWidth(60)
        clear_btn.clicked.connect(self.clear)
        toolbar_layout.addWidget(clear_btn)

        layout.addWidget(toolbar)

        # Output area
        self._output = QPlainTextEdit()
        self._output.setReadOnly(True)
        self._output.setMaximumBlockCount(MAX_BLOCKS)
        mono = QFont("Menlo, Cascadia Code, Consolas, Courier New", 12)
        mono.setFixedPitch(True)
        self._output.setFont(mono)
        self._output.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)

        layout.addWidget(self._output)
        self.setWidget(container)

    # ── Public API ─────────────────────────────────────────────────────────

    def append_log(self, text: str) -> None:
        self._append("log", text)

    def append_error(self, text: str) -> None:
        self._append("error", text)

    def append_warning(self, text: str) -> None:
        self._append("warning", text)

    def append_info(self, text: str) -> None:
        self._append("info", text)

    def clear(self) -> None:
        self._all_messages.clear()
        self._output.clear()

    # ── Internal ────────────────────────────────────────────────────────────

    def _append(self, msg_type: str, text: str) -> None:
        self._all_messages.append((msg_type, text))
        if self._current_filter in ("all", msg_type):
            self._write(msg_type, text)

    def _write(self, msg_type: str, text: str) -> None:
        fmt = QTextCharFormat()
        fmt.setForeground(_FORMATS.get(msg_type, QColor("#d4d4d4")))

        cursor = self._output.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        cursor.insertText(text + "\n", fmt)
        self._output.setTextCursor(cursor)
        self._output.ensureCursorVisible()

    def _on_filter_changed(self, text: str) -> None:
        self._current_filter = text.lower()
        self._output.clear()
        for msg_type, msg_text in self._all_messages:
            if self._current_filter == "all" or self._current_filter == msg_type:
                self._write(msg_type, msg_text)
