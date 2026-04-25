"""QAbstractItemModel for the Pyomo model component tree."""
from __future__ import annotations

from PyQt6.QtCore import QAbstractItemModel, QModelIndex, Qt
from PyQt6.QtGui import QColor, QFont

from pyomostudio.core.ast_parser import ModelComponent, ModelTreeData

# Section names in display order
SECTIONS = [
    ("Sets", "sets"),
    ("Parameters", "params"),
    ("Variables", "variables"),
    ("Constraints", "constraints"),
    ("Objectives", "objectives"),
    ("Blocks", "blocks"),
    ("Expressions", "expressions"),
]

SECTION_COLOR = QColor("#4A9EFF")
COMP_TYPE_COLOR = QColor("#888888")


class _Node:
    """Internal tree node."""

    def __init__(
        self,
        label: str,
        comp: ModelComponent | None = None,
        parent: _Node | None = None,
        is_section: bool = False,
    ) -> None:
        self.label = label
        self.comp = comp
        self.parent = parent
        self.is_section = is_section
        self.children: list[_Node] = []

    def row(self) -> int:
        if self.parent:
            return self.parent.children.index(self)
        return 0


class ModelTreeQModel(QAbstractItemModel):
    """Two-level tree: section headers → component leaves."""

    COLUMNS = ["Name", "Type"]

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._root = _Node("root")
        self._section_nodes: list[_Node] = []
        self._bold_font = QFont()
        self._bold_font.setBold(True)

    def set_tree(self, data: ModelTreeData | None) -> None:
        self.beginResetModel()
        self._root = _Node("root")
        self._section_nodes = []

        if data is not None:
            for title, attr in SECTIONS:
                comps: list[ModelComponent] = getattr(data, attr)
                section_node = _Node(title, parent=self._root, is_section=True)
                self._root.children.append(section_node)
                self._section_nodes.append(section_node)
                for comp in comps:
                    child = _Node(comp.name, comp=comp, parent=section_node)
                    section_node.children.append(child)

        self.endResetModel()

    # ── QAbstractItemModel interface ──────────────────────────────────────────

    def index(self, row: int, column: int, parent: QModelIndex = QModelIndex()) -> QModelIndex:
        if not self.hasIndex(row, column, parent):
            return QModelIndex()
        parent_node = self._node_from_index(parent)
        child = parent_node.children[row]
        return self.createIndex(row, column, child)

    def parent(self, index: QModelIndex = QModelIndex()) -> QModelIndex:  # type: ignore[override]
        if not index.isValid():
            return QModelIndex()
        node: _Node = index.internalPointer()  # type: ignore[assignment]
        parent_node = node.parent
        if parent_node is None or parent_node is self._root:
            return QModelIndex()
        return self.createIndex(parent_node.row(), 0, parent_node)

    def rowCount(self, parent: QModelIndex = QModelIndex()) -> int:
        parent_node = self._node_from_index(parent)
        return len(parent_node.children)

    def columnCount(self, parent: QModelIndex = QModelIndex()) -> int:
        return len(self.COLUMNS)

    def data(self, index: QModelIndex, role: int = Qt.ItemDataRole.DisplayRole):  # type: ignore[override]
        if not index.isValid():
            return None
        node: _Node = index.internalPointer()  # type: ignore[assignment]

        if role == Qt.ItemDataRole.DisplayRole:
            if node.is_section:
                count = len(node.children)
                return f"{node.label} ({count})" if index.column() == 0 else ""
            if index.column() == 0:
                return node.label
            if index.column() == 1 and node.comp:
                return node.comp.component_type
            return ""

        if role == Qt.ItemDataRole.ForegroundRole:
            if node.is_section:
                return SECTION_COLOR
            if index.column() == 1:
                return COMP_TYPE_COLOR

        if role == Qt.ItemDataRole.FontRole:
            if node.is_section:
                return self._bold_font

        if role == Qt.ItemDataRole.UserRole:
            # Return line number for navigation
            if node.comp:
                return node.comp.line_no

        return None

    def headerData(self, section: int, orientation: Qt.Orientation, role: int = Qt.ItemDataRole.DisplayRole):  # type: ignore[override]
        if orientation == Qt.Orientation.Horizontal and role == Qt.ItemDataRole.DisplayRole:
            return self.COLUMNS[section]
        return None

    def flags(self, index: QModelIndex) -> Qt.ItemFlag:
        if not index.isValid():
            return Qt.ItemFlag.NoItemFlags
        node: _Node = index.internalPointer()  # type: ignore[assignment]
        if node.is_section:
            return Qt.ItemFlag.ItemIsEnabled
        return Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable

    # ── Internal helpers ──────────────────────────────────────────────────────

    def _node_from_index(self, index: QModelIndex) -> _Node:
        if index.isValid():
            return index.internalPointer()  # type: ignore[return-value]
        return self._root
