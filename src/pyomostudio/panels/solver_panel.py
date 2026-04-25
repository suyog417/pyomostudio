"""Solver configuration and run control panel."""
from __future__ import annotations

import shutil

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import (
    QComboBox,
    QDockWidget,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from pyomostudio.settings import AppSettings

# Solvers to check for
_SOLVER_EXECUTABLES: dict[str, list[str]] = {
    "glpk":   ["glpsol"],
    "cbc":    ["cbc"],
    "ipopt":  ["ipopt"],
    "cplex":  ["cplex"],
    "gurobi": ["gurobi_cl", "gurobi"],
    "highs":  ["highs"],
    "scip":   ["scip"],
    "bonmin": ["bonmin"],
    "couenne":["couenne"],
}


def _detect_solvers() -> list[str]:
    found = []
    for name, exes in _SOLVER_EXECUTABLES.items():
        if any(shutil.which(exe) for exe in exes):
            found.append(name)
    return found if found else list(_SOLVER_EXECUTABLES.keys())


class SolverPanel(QDockWidget):
    run_requested = pyqtSignal(str, dict)   # (solver_name, options_dict)
    stop_requested = pyqtSignal()

    def __init__(self, parent=None) -> None:
        super().__init__("Solver", parent)
        self.setObjectName("SolverPanel")
        self._settings = AppSettings()
        self._running = False
        self._setup_ui()

    def _setup_ui(self) -> None:
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        # ── Solver selection ────────────────────────────────────
        solver_group = QGroupBox("Solver")
        sg_layout = QVBoxLayout(solver_group)

        self._solver_combo = QComboBox()
        detected = _detect_solvers()
        self._solver_combo.addItems(detected)
        last = self._settings.last_solver
        if last in detected:
            self._solver_combo.setCurrentText(last)
        self._solver_combo.currentTextChanged.connect(
            lambda t: setattr(self._settings, "last_solver", t)
        )
        sg_layout.addWidget(self._solver_combo)

        layout.addWidget(solver_group)

        # ── Options ────────────────────────────────────────────
        opts_group = QGroupBox("Options (key=value, one per line)")
        og_layout = QVBoxLayout(opts_group)

        self._opts_edit = QPlainTextEdit()
        self._opts_edit.setPlaceholderText("e.g.\ntimelimit=60\nmipgap=0.01")
        self._opts_edit.setMaximumHeight(100)
        self._opts_edit.setPlainText(self._settings.solver_options)
        self._opts_edit.textChanged.connect(
            lambda: setattr(self._settings, "solver_options", self._opts_edit.toPlainText())
        )
        og_layout.addWidget(self._opts_edit)

        layout.addWidget(opts_group)

        # ── Run / Stop ─────────────────────────────────────────
        btn_widget = QWidget()
        btn_layout = QHBoxLayout(btn_widget)
        btn_layout.setContentsMargins(0, 0, 0, 0)
        btn_layout.setSpacing(8)

        self._run_btn = QPushButton("▶  Run")
        self._run_btn.setObjectName("btnRun")
        self._run_btn.setMinimumHeight(32)
        self._run_btn.clicked.connect(self._on_run_clicked)
        btn_layout.addWidget(self._run_btn)

        self._stop_btn = QPushButton("■  Stop")
        self._stop_btn.setObjectName("btnStop")
        self._stop_btn.setMinimumHeight(32)
        self._stop_btn.setEnabled(False)
        self._stop_btn.clicked.connect(self.stop_requested)
        btn_layout.addWidget(self._stop_btn)

        layout.addWidget(btn_widget)

        # ── Status label ───────────────────────────────────────
        self._status_label = QLabel("Ready")
        self._status_label.setStyleSheet("color: #888888; font-size: 11px;")
        layout.addWidget(self._status_label)

        layout.addStretch()
        self.setWidget(container)

    # ── Public API ─────────────────────────────────────────────────────────

    def on_run_started(self) -> None:
        self._running = True
        self._run_btn.setEnabled(False)
        self._stop_btn.setEnabled(True)
        self._status_label.setText("Running…")
        self._status_label.setStyleSheet("color: #dcdcaa; font-size: 11px;")

    def on_run_finished(self, termination: str = "") -> None:
        self._running = False
        self._run_btn.setEnabled(True)
        self._stop_btn.setEnabled(False)
        if termination:
            color = "#4ec994" if termination in ("optimal", "feasible") else "#f44747"
            self._status_label.setText(f"Done: {termination}")
            self._status_label.setStyleSheet(f"color: {color}; font-size: 11px;")
        else:
            self._status_label.setText("Ready")
            self._status_label.setStyleSheet("color: #888888; font-size: 11px;")

    def current_solver(self) -> str:
        return self._solver_combo.currentText()

    def parsed_options(self) -> dict[str, str]:  # type: ignore[type-arg]
        opts: dict[str, str] = {}
        for line in self._opts_edit.toPlainText().splitlines():
            line = line.strip()
            if "=" in line:
                k, _, v = line.partition("=")
                opts[k.strip()] = v.strip()
        return opts

    # ── Internal ────────────────────────────────────────────────────────────

    def _on_run_clicked(self) -> None:
        solver = self.current_solver()
        opts = self.parsed_options()
        self.run_requested.emit(solver, opts)
