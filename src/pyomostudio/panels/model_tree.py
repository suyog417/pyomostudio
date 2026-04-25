"""Model tree panel — shows parsed Pyomo components."""
from __future__ import annotations

from PyQt6.QtCore import QModelIndex, Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QDockWidget,
    QLabel,
    QTreeView,
    QVBoxLayout,
    QWidget,
)

from pyomostudio.core.ast_parser import ModelTreeData
from pyomostudio.models.model_tree_model import ModelTreeQModel


class ModelTreePanel(QDockWidget):
    node_clicked = pyqtSignal(int)  # line number (1-indexed)

    def __init__(self, parent=None) -> None:
        super().__init__("Model Tree", parent)
        self.setObjectName("ModelTreePanel")
        self._setup_ui()

    def _setup_ui(self) -> None:
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self._status_label = QLabel("Open a Pyomo model to see components.")
        self._status_label.setStyleSheet("color: #888888; padding: 8px; font-size: 11px;")
        self._status_label.setWordWrap(True)
        layout.addWidget(self._status_label)

        self._tree_model = ModelTreeQModel()

        self._tree = QTreeView()
        self._tree.setModel(self._tree_model)
        self._tree.setHeaderHidden(False)
        self._tree.setIndentation(16)
        self._tree.setAnimated(True)
        self._tree.setAlternatingRowColors(False)
        self._tree.clicked.connect(self._on_item_clicked)
        self._tree.setColumnWidth(0, 160)
        layout.addWidget(self._tree)

        self.setWidget(container)

    def set_tree(self, data: ModelTreeData) -> None:
        self._tree_model.set_tree(data)
        self._tree.expandAll()
        n = len(data.all_components())
        model_info = f"{data.model_type} '{data.model_name}' — {n} component(s)"
        self._status_label.setText(model_info)
        self._status_label.setStyleSheet("color: #4A9EFF; padding: 8px; font-size: 11px;")

    def show_parse_error(self, msg: str) -> None:
        self._tree_model.set_tree(None)
        self._status_label.setText(f"Parse error: {msg}")
        self._status_label.setStyleSheet("color: #f44747; padding: 8px; font-size: 11px;")

    def clear(self) -> None:
        self._tree_model.set_tree(None)
        self._status_label.setText("Open a Pyomo model to see components.")
        self._status_label.setStyleSheet("color: #888888; padding: 8px; font-size: 11px;")

    def _on_item_clicked(self, index: QModelIndex) -> None:
        line_no = self._tree_model.data(index, Qt.ItemDataRole.UserRole)
        if isinstance(line_no, int) and line_no > 0:
            self.node_clicked.emit(line_no)
