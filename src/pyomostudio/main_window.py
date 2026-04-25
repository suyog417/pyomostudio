"""MainWindow — PyomoStudio's main application window."""
from __future__ import annotations

import os
from pathlib import Path

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QAction, QIcon, QKeySequence
from PyQt6.QtWidgets import (
    QDockWidget,
    QFileDialog,
    QLabel,
    QMainWindow,
    QMessageBox,
    QStatusBar,
    QToolBar,
)

from pyomostudio.core.ast_parser import PyomoASTParser
from pyomostudio.core.runner import ModelRunner
from pyomostudio.editor.editor_tab import EditorTabWidget
from pyomostudio.panels.console import ConsolePanel
from pyomostudio.panels.file_explorer import FileExplorerPanel
from pyomostudio.panels.model_tree import ModelTreePanel
from pyomostudio.panels.results_panel import ResultsPanel
from pyomostudio.panels.solver_panel import SolverPanel
from pyomostudio.settings import AppSettings


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self._settings = AppSettings()
        self._parser = PyomoASTParser()
        self._runner = ModelRunner(self)

        self._parse_timer = QTimer(self)
        self._parse_timer.setSingleShot(True)
        self._parse_timer.setInterval(600)
        self._parse_timer.timeout.connect(self._do_parse)
        self._pending_parse: tuple[str, str] | None = None

        self._setup_window()
        self._setup_central()
        self._setup_docks()
        self._setup_menu()
        self._setup_toolbar()
        self._setup_statusbar()
        self._connect_signals()
        self._restore_geometry()

    # ── Setup ────────────────────────────────────────────────────────────────

    def _setup_window(self) -> None:
        self.setWindowTitle("PyomoStudio")
        self.setMinimumSize(1000, 700)
        self.resize(1400, 900)

    def _setup_central(self) -> None:
        self._editor_tabs = EditorTabWidget(self)
        self.setCentralWidget(self._editor_tabs)

    def _setup_docks(self) -> None:
        # ── Left: file explorer ──────────────────────────────────
        self._explorer = FileExplorerPanel(self)
        self.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, self._explorer)
        self._explorer.setMinimumWidth(180)

        # ── Right: model tree ────────────────────────────────────
        self._model_tree = ModelTreePanel(self)
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self._model_tree)
        self._model_tree.setMinimumWidth(220)

        # ── Right: solver panel (tabified with model tree) ───────
        self._solver_panel = SolverPanel(self)
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self._solver_panel)
        self.tabifyDockWidget(self._model_tree, self._solver_panel)
        self._model_tree.raise_()   # Model tree on top by default

        # ── Bottom: console ──────────────────────────────────────
        self._console = ConsolePanel(self)
        self.addDockWidget(Qt.DockWidgetArea.BottomDockWidgetArea, self._console)
        self._console.setMinimumHeight(150)

        # ── Bottom: results (tabified with console) ──────────────
        self._results = ResultsPanel(self)
        self.addDockWidget(Qt.DockWidgetArea.BottomDockWidgetArea, self._results)
        self.tabifyDockWidget(self._console, self._results)
        self._console.raise_()      # Console on top initially

        self.setDockOptions(
            QMainWindow.DockOption.AnimatedDocks
            | QMainWindow.DockOption.AllowTabbedDocks
            | QMainWindow.DockOption.AllowNestedDocks
        )

    def _setup_menu(self) -> None:
        mb = self.menuBar()

        # ── File ─────────────────────────────────────────────────
        file_menu = mb.addMenu("&File")

        self._act_new = QAction("&New", self)
        self._act_new.setShortcut(QKeySequence.StandardKey.New)
        self._act_new.triggered.connect(self._on_new)
        file_menu.addAction(self._act_new)

        self._act_open = QAction("&Open…", self)
        self._act_open.setShortcut(QKeySequence.StandardKey.Open)
        self._act_open.triggered.connect(self._on_open)
        file_menu.addAction(self._act_open)

        self._act_open_folder = QAction("Open &Folder…", self)
        self._act_open_folder.triggered.connect(self._on_open_folder)
        file_menu.addAction(self._act_open_folder)

        file_menu.addSeparator()

        self._act_save = QAction("&Save", self)
        self._act_save.setShortcut(QKeySequence.StandardKey.Save)
        self._act_save.triggered.connect(self._on_save)
        file_menu.addAction(self._act_save)

        self._act_save_as = QAction("Save &As…", self)
        self._act_save_as.setShortcut(QKeySequence("Ctrl+Shift+S"))
        self._act_save_as.triggered.connect(self._on_save_as)
        file_menu.addAction(self._act_save_as)

        self._act_save_all = QAction("Save A&ll", self)
        self._act_save_all.setShortcut(QKeySequence("Ctrl+Alt+S"))
        self._act_save_all.triggered.connect(self._editor_tabs.save_all)
        file_menu.addAction(self._act_save_all)

        file_menu.addSeparator()

        self._recent_menu = file_menu.addMenu("Recent Files")
        self._update_recent_menu()

        file_menu.addSeparator()

        act_quit = QAction("&Quit", self)
        act_quit.setShortcut(QKeySequence.StandardKey.Quit)
        act_quit.triggered.connect(self.close)
        file_menu.addAction(act_quit)

        # ── Edit ─────────────────────────────────────────────────
        edit_menu = mb.addMenu("&Edit")

        act_undo = QAction("&Undo", self)
        act_undo.setShortcut(QKeySequence.StandardKey.Undo)
        act_undo.triggered.connect(lambda: self._editor_tabs.currentWidget() and self._editor_tabs.currentWidget().undo())
        edit_menu.addAction(act_undo)

        act_redo = QAction("&Redo", self)
        act_redo.setShortcut(QKeySequence.StandardKey.Redo)
        act_redo.triggered.connect(lambda: self._editor_tabs.currentWidget() and self._editor_tabs.currentWidget().redo())
        edit_menu.addAction(act_redo)

        edit_menu.addSeparator()

        act_cut = QAction("Cu&t", self)
        act_cut.setShortcut(QKeySequence.StandardKey.Cut)
        act_cut.triggered.connect(lambda: self._editor_tabs.currentWidget() and self._editor_tabs.currentWidget().cut())
        edit_menu.addAction(act_cut)

        act_copy = QAction("&Copy", self)
        act_copy.setShortcut(QKeySequence.StandardKey.Copy)
        act_copy.triggered.connect(lambda: self._editor_tabs.currentWidget() and self._editor_tabs.currentWidget().copy())
        edit_menu.addAction(act_copy)

        act_paste = QAction("&Paste", self)
        act_paste.setShortcut(QKeySequence.StandardKey.Paste)
        act_paste.triggered.connect(lambda: self._editor_tabs.currentWidget() and self._editor_tabs.currentWidget().paste())
        edit_menu.addAction(act_paste)

        # ── View ─────────────────────────────────────────────────
        view_menu = mb.addMenu("&View")

        act_zoom_in = QAction("Zoom &In", self)
        act_zoom_in.setShortcut(QKeySequence("Ctrl+="))
        act_zoom_in.triggered.connect(self._editor_tabs.zoom_in_all)
        view_menu.addAction(act_zoom_in)

        act_zoom_out = QAction("Zoom &Out", self)
        act_zoom_out.setShortcut(QKeySequence("Ctrl+-"))
        act_zoom_out.triggered.connect(self._editor_tabs.zoom_out_all)
        view_menu.addAction(act_zoom_out)

        view_menu.addSeparator()

        for dock, name in [
            (self._explorer, "File Explorer"),
            (self._model_tree, "Model Tree"),
            (self._solver_panel, "Solver Panel"),
            (self._console, "Console"),
            (self._results, "Results"),
        ]:
            act = dock.toggleViewAction()
            act.setText(name)
            view_menu.addAction(act)

        # ── Run ──────────────────────────────────────────────────
        run_menu = mb.addMenu("&Run")

        self._act_run = QAction("▶  &Run Model", self)
        self._act_run.setShortcut(QKeySequence("F5"))
        self._act_run.triggered.connect(self._on_run)
        run_menu.addAction(self._act_run)

        self._act_stop = QAction("■  &Stop", self)
        self._act_stop.setShortcut(QKeySequence("Shift+F5"))
        self._act_stop.triggered.connect(self._runner.stop)
        self._act_stop.setEnabled(False)
        run_menu.addAction(self._act_stop)

        # ── Help ─────────────────────────────────────────────────
        help_menu = mb.addMenu("&Help")

        act_about = QAction("&About PyomoStudio", self)
        act_about.triggered.connect(self._on_about)
        help_menu.addAction(act_about)

        act_pyomo_docs = QAction("Pyomo &Documentation", self)
        act_pyomo_docs.triggered.connect(self._on_pyomo_docs)
        help_menu.addAction(act_pyomo_docs)

    def _setup_toolbar(self) -> None:
        tb = QToolBar("Main Toolbar", self)
        tb.setObjectName("MainToolbar")
        tb.setMovable(False)
        self.addToolBar(tb)

        tb.addAction(self._act_new)
        tb.addAction(self._act_open)
        tb.addAction(self._act_save)
        tb.addSeparator()
        tb.addAction(self._act_run)
        tb.addAction(self._act_stop)
        tb.addSeparator()

        zoom_in_act = QAction("A+", self)
        zoom_in_act.setToolTip("Zoom In (Ctrl+=)")
        zoom_in_act.triggered.connect(self._editor_tabs.zoom_in_all)
        tb.addAction(zoom_in_act)

        zoom_out_act = QAction("A-", self)
        zoom_out_act.setToolTip("Zoom Out (Ctrl+-)")
        zoom_out_act.triggered.connect(self._editor_tabs.zoom_out_all)
        tb.addAction(zoom_out_act)

    def _setup_statusbar(self) -> None:
        sb = QStatusBar(self)
        self.setStatusBar(sb)

        self._status_solver_label = QLabel("Solver: —")
        self._status_state_label = QLabel("Ready")
        self._status_pos_label = QLabel("Ln 1, Col 1")
        self._status_enc_label = QLabel("UTF-8")

        for label in [
            self._status_solver_label,
            self._status_state_label,
            self._status_pos_label,
            self._status_enc_label,
        ]:
            label.setStyleSheet("padding: 0 8px;")
            sb.addPermanentWidget(label)

    def _connect_signals(self) -> None:
        # File explorer → editor
        self._explorer.file_double_clicked.connect(self._editor_tabs.open_file)

        # Editor content change → parse debounce
        self._editor_tabs.content_changed.connect(self._on_content_changed)
        self._editor_tabs.active_changed.connect(self._on_content_changed)

        # Model tree → editor goto line
        self._model_tree.node_clicked.connect(self._on_node_clicked)

        # Solver panel → runner
        self._solver_panel.run_requested.connect(self._on_run_requested)
        self._solver_panel.stop_requested.connect(self._runner.stop)

        # Runner → panels
        self._runner.log_line.connect(self._console.append_log)
        self._runner.error_line.connect(self._console.append_error)
        self._runner.result_ready.connect(self._results.show_result)
        self._runner.status_changed.connect(self._on_status_changed)
        self._runner.started.connect(self._on_run_started)
        self._runner.finished.connect(self._on_run_finished)

    # ── Geometry ─────────────────────────────────────────────────────────────

    def _restore_geometry(self) -> None:
        geom = self._settings.load_geometry()
        state = self._settings.load_state()
        if geom:
            self.restoreGeometry(geom)
        if state:
            self.restoreState(state)

    def closeEvent(self, event) -> None:
        self._settings.save_geometry(self.saveGeometry().data())
        self._settings.save_state(self.saveState().data())
        self._settings.sync()
        super().closeEvent(event)

    # ── File actions ──────────────────────────────────────────────────────────

    def _on_new(self) -> None:
        self._editor_tabs.new_file()

    def _on_open(self) -> None:
        last_dir = self._settings.last_open_dir() or os.path.expanduser("~")
        path, _ = QFileDialog.getOpenFileName(
            self, "Open File", last_dir,
            "Python Files (*.py);;All Files (*.*)"
        )
        if path:
            self._editor_tabs.open_file(path)
            self._explorer.set_root(str(Path(path).parent))

    def _on_open_folder(self) -> None:
        last_dir = self._settings.last_open_dir() or os.path.expanduser("~")
        folder = QFileDialog.getExistingDirectory(self, "Open Folder", last_dir)
        if folder:
            self._explorer.set_root(folder)
            self._settings.set_last_open_dir(folder)

    def _on_save(self) -> None:
        path = self._editor_tabs.current_path()
        if not path or not os.path.isabs(path):
            self._on_save_as()
        else:
            self._editor_tabs.save_current()

    def _on_save_as(self) -> None:
        last_dir = self._settings.last_open_dir() or os.path.expanduser("~")
        path, _ = QFileDialog.getSaveFileName(
            self, "Save File As", last_dir,
            "Python Files (*.py);;All Files (*.*)"
        )
        if path:
            # Write and re-open under new path
            text = self._editor_tabs.current_text()
            try:
                Path(path).write_text(text, encoding="utf-8")
                self._editor_tabs.open_file(path)
            except OSError as exc:
                QMessageBox.critical(self, "Save Error", str(exc))

    def _update_recent_menu(self) -> None:
        self._recent_menu.clear()
        for path in self._settings.recent_files():
            act = QAction(path, self)
            act.setData(path)
            act.triggered.connect(lambda checked, p=path: self._editor_tabs.open_file(p))
            self._recent_menu.addAction(act)

    # ── Parse ─────────────────────────────────────────────────────────────────

    def _on_content_changed(self, path: str, text: str) -> None:
        self._pending_parse = (path, text)
        self._parse_timer.start()
        solver = self._solver_panel.current_solver()
        self._status_solver_label.setText(f"Solver: {solver}")

    def _do_parse(self) -> None:
        if not self._pending_parse:
            return
        path, text = self._pending_parse
        self._pending_parse = None
        data, err = self._parser.parse(text, path)
        if err:
            self._model_tree.show_parse_error(err)
        elif data:
            self._model_tree.set_tree(data)

    # ── Node click → goto line ────────────────────────────────────────────────

    def _on_node_clicked(self, line_no: int) -> None:
        self._editor_tabs.goto_line(line_no - 1)  # AST is 1-indexed, editor is 0-indexed

    # ── Run ───────────────────────────────────────────────────────────────────

    def _on_run(self) -> None:
        solver = self._solver_panel.current_solver()
        opts = self._solver_panel.parsed_options()
        self._on_run_requested(solver, opts)

    def _on_run_requested(self, solver: str, opts: dict) -> None:  # type: ignore[type-arg]
        source = self._editor_tabs.current_text()
        if not source.strip():
            self._console.append_warning("No model code to run.")
            return
        self._console.clear()
        self._console.raise_()
        self._runner.run(source, solver, opts)

    def _on_run_started(self) -> None:
        self._act_run.setEnabled(False)
        self._act_stop.setEnabled(True)
        self._solver_panel.on_run_started()
        self._status_state_label.setText("Running…")
        self.statusBar().setStyleSheet("background-color: #007acc; color: #ffffff;")

    def _on_run_finished(self, exit_code: int) -> None:
        self._act_run.setEnabled(True)
        self._act_stop.setEnabled(False)
        self._status_state_label.setText("Ready")
        self.statusBar().setStyleSheet("")

    def _on_status_changed(self, status: str, termination: str) -> None:
        self._solver_panel.on_run_finished(termination)
        color = "#4ec994" if termination in ("optimal", "feasible") else "#f44747"
        self._status_state_label.setText(f"{termination}")
        self._status_state_label.setStyleSheet(f"color: {color}; padding: 0 8px;")
        if termination in ("optimal", "feasible"):
            self._results.raise_()

    # ── About / help ──────────────────────────────────────────────────────────

    def _on_about(self) -> None:
        from pyomostudio.dialogs.about import AboutDialog
        AboutDialog(self).exec()

    def _on_pyomo_docs(self) -> None:
        import webbrowser
        webbrowser.open("https://pyomo.readthedocs.io/")
