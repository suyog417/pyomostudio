"""QAbstractTableModel for solver solution values."""
from __future__ import annotations

from PyQt6.QtCore import QAbstractTableModel, QModelIndex, Qt
from PyQt6.QtGui import QColor

from pyomostudio.core.result_parser import SolverResult

ACCENT = QColor("#4A9EFF")
OBJ_BG = QColor("#1a2a3a")

HEADERS = ["Component", "Index", "Value", "Type"]


class SolutionTableModel(QAbstractTableModel):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._rows: list[tuple[str, str, str, str]] = []

    def populate(self, result: SolverResult) -> None:
        self.beginResetModel()
        self._rows = []

        for name, val in result.objectives.items():
            val_str = f"{val:.6g}" if val is not None else "—"
            self._rows.append((name, "—", val_str, "Objective"))

        for key, val in result.variables.items():
            val_str = f"{val:.6g}" if val is not None else "—"
            # Split key into name + index if present
            if "[" in key and key.endswith("]"):
                comp_name, idx = key[:-1].split("[", 1)
            else:
                comp_name, idx = key, "—"
            self._rows.append((comp_name, idx, val_str, "Variable"))

        self.endResetModel()

    def rowCount(self, parent: QModelIndex = QModelIndex()) -> int:
        return len(self._rows)

    def columnCount(self, parent: QModelIndex = QModelIndex()) -> int:
        return len(HEADERS)

    def data(self, index: QModelIndex, role: int = Qt.ItemDataRole.DisplayRole):  # type: ignore[override]
        if not index.isValid() or index.row() >= len(self._rows):
            return None
        row = self._rows[index.row()]

        if role == Qt.ItemDataRole.DisplayRole:
            return row[index.column()]

        if role == Qt.ItemDataRole.ForegroundRole:
            if row[3] == "Objective":
                return ACCENT

        if role == Qt.ItemDataRole.BackgroundRole:
            if row[3] == "Objective":
                return OBJ_BG

        if role == Qt.ItemDataRole.TextAlignmentRole:
            if index.column() == 2:  # Value column
                return Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter

        return None

    def headerData(self, section: int, orientation: Qt.Orientation, role: int = Qt.ItemDataRole.DisplayRole):  # type: ignore[override]
        if orientation == Qt.Orientation.Horizontal and role == Qt.ItemDataRole.DisplayRole:
            return HEADERS[section]
        return None
