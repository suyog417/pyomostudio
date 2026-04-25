"""About dialog."""
from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QDialog, QDialogButtonBox, QLabel, QVBoxLayout

from pyomostudio import __version__


class AboutDialog(QDialog):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("About PyomoStudio")
        self.setFixedSize(380, 220)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowType.WindowContextHelpButtonHint)

        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        title = QLabel("<b style='font-size:18px;'>PyomoStudio</b>")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        version = QLabel(f"Version {__version__}")
        version.setAlignment(Qt.AlignmentFlag.AlignCenter)
        version.setStyleSheet("color: #888888;")
        layout.addWidget(version)

        desc = QLabel(
            "An open-source IDE for <a href='https://www.pyomo.org' style='color:#4A9EFF;'>Pyomo</a> "
            "optimization modeling.<br><br>"
            "Built with PyQt6 and QScintilla.<br>"
            "Licensed under the MIT License."
        )
        desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        desc.setOpenExternalLinks(True)
        desc.setWordWrap(True)
        layout.addWidget(desc)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok)
        buttons.accepted.connect(self.accept)
        layout.addWidget(buttons)
