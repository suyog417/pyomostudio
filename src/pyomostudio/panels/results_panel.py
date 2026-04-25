"""Results panel: solution table + matplotlib chart."""
from __future__ import annotations

import numpy as np

from PyQt6.QtCore import Qt, QSortFilterProxyModel
from PyQt6.QtWidgets import (
    QComboBox,
    QDockWidget,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTabWidget,
    QTableView,
    QVBoxLayout,
    QWidget,
    QFileDialog,
)

from pyomostudio.core.result_parser import SolverResult
from pyomostudio.models.solution_model import SolutionTableModel


class _SolutionTableWidget(QWidget):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Toolbar
        toolbar = QWidget()
        tl = QHBoxLayout(toolbar)
        tl.setContentsMargins(4, 2, 4, 2)

        tl.addStretch()
        export_btn = QPushButton("Export CSV")
        export_btn.setFixedHeight(24)
        export_btn.clicked.connect(self._export_csv)
        tl.addWidget(export_btn)
        layout.addWidget(toolbar)

        self._source_model = SolutionTableModel()
        self._proxy = QSortFilterProxyModel()
        self._proxy.setSourceModel(self._source_model)
        self._proxy.setSortCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)

        self._table = QTableView()
        self._table.setModel(self._proxy)
        self._table.setSortingEnabled(True)
        self._table.horizontalHeader().setStretchLastSection(False)
        self._table.verticalHeader().setVisible(False)
        self._table.setAlternatingRowColors(True)
        self._table.horizontalHeader().setMinimumSectionSize(80)
        layout.addWidget(self._table)

    def populate(self, result: SolverResult) -> None:
        self._source_model.populate(result)
        self._table.resizeColumnsToContents()

    def _export_csv(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, "Export CSV", "", "CSV Files (*.csv)")
        if not path:
            return
        model = self._source_model
        rows = [",".join(["Component", "Index", "Value", "Type"])]
        for r in range(model.rowCount()):
            row_data = []
            for c in range(model.columnCount()):
                val = model.data(model.index(r, c))
                row_data.append(str(val or ""))
            rows.append(",".join(row_data))
        try:
            import pathlib
            pathlib.Path(path).write_text("\n".join(rows), encoding="utf-8")
        except OSError as exc:
            print(f"[Results] Export failed: {exc}")


class _SolutionChart(QWidget):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Chart type selector
        ctrl = QWidget()
        cl = QHBoxLayout(ctrl)
        cl.setContentsMargins(4, 2, 4, 2)
        cl.addWidget(QLabel("Chart:"))
        self._chart_combo = QComboBox()
        self._chart_combo.addItems(["Bar", "Horizontal Bar", "Scatter"])
        self._chart_combo.currentIndexChanged.connect(self._refresh)
        cl.addWidget(self._chart_combo)
        cl.addStretch()
        layout.addWidget(ctrl)

        # matplotlib canvas
        from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg, NavigationToolbar2QT
        from matplotlib.figure import Figure

        self._fig = Figure(figsize=(6, 4), tight_layout=True)
        self._fig.patch.set_facecolor("#1e1e1e")
        self._canvas = FigureCanvasQTAgg(self._fig)
        self._canvas.setStyleSheet("background-color: #1e1e1e;")
        self._nav = NavigationToolbar2QT(self._canvas, self)
        self._nav.setStyleSheet("background-color: #2d2d2d; color: #d4d4d4;")

        layout.addWidget(self._nav)
        layout.addWidget(self._canvas)

        self._result: SolverResult | None = None

    def show_result(self, result: SolverResult) -> None:
        self._result = result
        self._refresh()

    def _refresh(self) -> None:
        if self._result is None:
            return
        self._fig.clear()
        ax = self._fig.add_subplot(111)
        ax.set_facecolor("#252526")
        ax.tick_params(colors="#888888")
        ax.spines["bottom"].set_color("#3c3c3c")
        ax.spines["top"].set_color("#3c3c3c")
        ax.spines["left"].set_color("#3c3c3c")
        ax.spines["right"].set_color("#3c3c3c")
        ax.title.set_color("#d4d4d4")
        ax.xaxis.label.set_color("#888888")
        ax.yaxis.label.set_color("#888888")

        vars_data = {k: v for k, v in self._result.variables.items() if v is not None}
        if not vars_data:
            ax.text(
                0.5, 0.5, "No variable data",
                ha="center", va="center", color="#888888", transform=ax.transAxes
            )
            self._canvas.draw()
            return

        labels = list(vars_data.keys())
        values = [vars_data[k] for k in labels]
        x = np.arange(len(labels))
        chart_type = self._chart_combo.currentText()

        if chart_type == "Bar":
            bars = ax.bar(x, values, color="#4A9EFF", edgecolor="#1e1e1e", linewidth=0.5)
            ax.set_xticks(x)
            ax.set_xticklabels(labels, rotation=45, ha="right", fontsize=9, color="#888888")
            ax.set_ylabel("Value", color="#888888")
        elif chart_type == "Horizontal Bar":
            ax.barh(x, values, color="#4A9EFF", edgecolor="#1e1e1e", linewidth=0.5)
            ax.set_yticks(x)
            ax.set_yticklabels(labels, fontsize=9, color="#888888")
            ax.set_xlabel("Value", color="#888888")
        elif chart_type == "Scatter":
            ax.scatter(x, values, color="#4A9EFF", s=60, zorder=5)
            ax.plot(x, values, color="#4A9EFF", alpha=0.4, linewidth=1)
            ax.set_xticks(x)
            ax.set_xticklabels(labels, rotation=45, ha="right", fontsize=9, color="#888888")
            ax.set_ylabel("Value", color="#888888")

        ax.set_title("Solution Variables", color="#d4d4d4", fontsize=11)
        self._fig.tight_layout()
        self._canvas.draw()


class ResultsPanel(QDockWidget):
    def __init__(self, parent=None) -> None:
        super().__init__("Results", parent)
        self.setObjectName("ResultsPanel")
        self._setup_ui()

    def _setup_ui(self) -> None:
        self._tabs = QTabWidget()
        self._table_widget = _SolutionTableWidget()
        self._chart_widget = _SolutionChart()

        self._tabs.addTab(self._table_widget, "Solution Table")
        self._tabs.addTab(self._chart_widget, "Chart")

        self.setWidget(self._tabs)

    def show_result(self, result: SolverResult) -> None:
        self._table_widget.populate(result)
        self._chart_widget.show_result(result)
