"""File explorer panel."""
from __future__ import annotations

import os

from PyQt6.QtCore import QDir, QModelIndex, pyqtSignal
from PyQt6.QtGui import QFileSystemModel
from PyQt6.QtWidgets import (
    QDockWidget,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTreeView,
    QVBoxLayout,
    QWidget,
)

from pyomostudio.settings import AppSettings


class FileExplorerPanel(QDockWidget):
    file_double_clicked = pyqtSignal(str)  # absolute path

    def __init__(self, parent=None) -> None:
        super().__init__("Explorer", parent)
        self.setObjectName("FileExplorerPanel")
        self._settings = AppSettings()
        self._setup_ui()
        self._set_root(self._settings.explorer_root())

    def _setup_ui(self) -> None:
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Root path label + change button
        header = QWidget()
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(8, 4, 4, 4)
        header_layout.setSpacing(4)

        self._root_label = QLabel()
        self._root_label.setStyleSheet("color: #888888; font-size: 11px;")
        header_layout.addWidget(self._root_label, 1)

        change_btn = QPushButton("…")
        change_btn.setFixedSize(22, 22)
        change_btn.setToolTip("Change root folder")
        change_btn.clicked.connect(self._browse_root)
        header_layout.addWidget(change_btn)

        layout.addWidget(header)

        # Tree
        self._model = QFileSystemModel()
        self._model.setFilter(
            QDir.Filter.NoDotAndDotDot
            | QDir.Filter.AllDirs
            | QDir.Filter.Files
        )
        self._model.setNameFilters(["*.py", "*.dat", "*.json", "*.csv", "*.txt"])
        self._model.setNameFilterDisables(False)  # hide non-matching files

        self._tree = QTreeView()
        self._tree.setModel(self._model)
        self._tree.setHeaderHidden(True)
        # Hide Size, Type, Date columns
        for col in (1, 2, 3):
            self._tree.hideColumn(col)
        self._tree.setAnimated(True)
        self._tree.setIndentation(16)
        self._tree.doubleClicked.connect(self._on_double_clicked)

        layout.addWidget(self._tree)
        self.setWidget(container)

    def _set_root(self, path: str) -> None:
        path = os.path.normpath(path)
        root_index = self._model.setRootPath(path)
        self._tree.setRootIndex(root_index)
        short = os.path.basename(path) or path
        self._root_label.setText(short)
        self._root_label.setToolTip(path)
        self._settings.set_explorer_root(path)

    def _browse_root(self) -> None:
        from PyQt6.QtWidgets import QFileDialog
        folder = QFileDialog.getExistingDirectory(
            self, "Select Root Folder", self._settings.explorer_root()
        )
        if folder:
            self._set_root(folder)

    def _on_double_clicked(self, index: QModelIndex) -> None:
        path = self._model.filePath(index)
        if os.path.isfile(path):
            self.file_double_clicked.emit(path)

    def set_root(self, path: str) -> None:
        self._set_root(path)
