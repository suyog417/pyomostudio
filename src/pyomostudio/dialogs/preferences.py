"""Preferences dialog."""
from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QGroupBox,
    QLabel,
    QSpinBox,
    QVBoxLayout,
)

from pyomostudio.settings import AppSettings


class PreferencesDialog(QDialog):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Preferences")
        self.setMinimumWidth(360)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowType.WindowContextHelpButtonHint)
        self._settings = AppSettings()
        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)

        # Editor group
        editor_group = QGroupBox("Editor")
        form = QFormLayout(editor_group)

        self._font_size_spin = QSpinBox()
        self._font_size_spin.setRange(8, 32)
        self._font_size_spin.setValue(self._settings.font_size)
        form.addRow("Font size:", self._font_size_spin)

        self._tab_width_spin = QSpinBox()
        self._tab_width_spin.setRange(2, 8)
        self._tab_width_spin.setValue(self._settings.tab_width)
        form.addRow("Tab width:", self._tab_width_spin)

        layout.addWidget(editor_group)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._on_accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _on_accept(self) -> None:
        self._settings.font_size = self._font_size_spin.value()
        self._settings.tab_width = self._tab_width_spin.value()
        self.accept()
