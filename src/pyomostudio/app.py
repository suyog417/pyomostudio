"""PyomoStudioApp — QApplication subclass."""
from __future__ import annotations

import importlib.resources as ir
from pathlib import Path

from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QApplication


class PyomoStudioApp(QApplication):
    def __init__(self, argv: list[str]) -> None:
        super().__init__(argv)
        self.setApplicationName("PyomoStudio")
        self.setOrganizationName("PyomoStudio")
        self.setOrganizationDomain("pyomostudio.io")
        self.setApplicationVersion("0.1.0")

        self._apply_theme()
        self._set_font()

    def _apply_theme(self) -> None:
        try:
            styles_ref = ir.files("pyomostudio.resources.styles").joinpath("dark.qss")
            with ir.as_file(styles_ref) as qss_path:
                qss = Path(qss_path).read_text(encoding="utf-8")
            self.setStyleSheet(qss)
        except Exception as exc:
            print(f"[PyomoStudio] Could not load theme: {exc}")

    def _set_font(self) -> None:
        import platform
        system = platform.system()
        if system == "Darwin":
            family = ".AppleSystemUIFont"
        elif system == "Windows":
            family = "Segoe UI"
        else:
            family = "Ubuntu"
        font = QFont(family, 13)
        self.setFont(font)
