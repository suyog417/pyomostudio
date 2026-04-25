"""Tab widget managing multiple PyomoEditor instances."""
from __future__ import annotations

import os
from pathlib import Path

from PyQt6.QtCore import QTimer, pyqtSignal
from PyQt6.QtWidgets import QTabWidget

from pyomostudio.editor.code_editor import PyomoEditor
from pyomostudio.settings import AppSettings


_UNTITLED_COUNTER = 0


def _next_untitled() -> str:
    global _UNTITLED_COUNTER
    _UNTITLED_COUNTER += 1
    return f"Untitled-{_UNTITLED_COUNTER}"


class EditorTabWidget(QTabWidget):
    """Manages open files, dirty-state tracking, and parse debouncing."""

    # Emitted whenever editor content changes (debounced 500ms)
    content_changed = pyqtSignal(str, str)     # (file_path_or_name, text)
    # Emitted when active tab changes
    active_changed = pyqtSignal(str, str)      # (file_path_or_name, text)
    # Emitted on Ctrl+S / File > Save
    file_saved = pyqtSignal(str)               # file_path

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._settings = AppSettings()
        self._editors: dict[str, PyomoEditor] = {}  # key = path or untitled name
        self._dirty: set[str] = set()

        self.setTabsClosable(True)
        self.setMovable(True)
        self.setDocumentMode(True)

        self._debounce_timer = QTimer(self)
        self._debounce_timer.setSingleShot(True)
        self._debounce_timer.setInterval(500)
        self._debounce_timer.timeout.connect(self._emit_content_changed)

        self.tabCloseRequested.connect(self._close_tab)
        self.currentChanged.connect(self._on_current_changed)

    # ── Public API ─────────────────────────────────────────────────────────

    def new_file(self) -> str:
        name = _next_untitled()
        self._open_editor(name, "")
        return name

    def open_file(self, path: str) -> None:
        path = os.path.normpath(path)
        if path in self._editors:
            # Switch to existing tab
            idx = self._index_of(path)
            if idx >= 0:
                self.setCurrentIndex(idx)
            return
        try:
            text = Path(path).read_text(encoding="utf-8")
        except OSError as exc:
            print(f"[EditorTabWidget] Cannot open {path}: {exc}")
            return
        self._open_editor(path, text)
        self._settings.add_recent_file(path)
        self._settings.set_last_open_dir(str(Path(path).parent))

    def save_current(self) -> bool:
        idx = self.currentIndex()
        if idx < 0:
            return False
        key = self._key_at(idx)
        return self._save(key)

    def save_all(self) -> None:
        for key in list(self._editors.keys()):
            if key in self._dirty:
                self._save(key)

    def current_text(self) -> str:
        editor = self._current_editor()
        return editor.get_text() if editor else ""

    def current_path(self) -> str:
        idx = self.currentIndex()
        if idx < 0:
            return ""
        return self._key_at(idx)

    def goto_line(self, line: int) -> None:
        editor = self._current_editor()
        if editor:
            editor.goto_line(line)

    def zoom_in_all(self) -> None:
        for e in self._editors.values():
            e.zoom_in()

    def zoom_out_all(self) -> None:
        for e in self._editors.values():
            e.zoom_out()

    # ── Internal ────────────────────────────────────────────────────────────

    def _open_editor(self, key: str, text: str) -> None:
        editor = PyomoEditor(self)
        editor.set_text(text)
        editor.textChanged.connect(self._on_text_changed)

        label = Path(key).name if os.path.isabs(key) else key
        idx = self.addTab(editor, label)
        self.setTabToolTip(idx, key)
        self.setCurrentIndex(idx)
        self._editors[key] = editor

    def _on_text_changed(self) -> None:
        key = self.current_path()
        if key:
            self._dirty.add(key)
            self._update_tab_title(key)
        self._debounce_timer.start()

    def _emit_content_changed(self) -> None:
        key = self.current_path()
        if key and key in self._editors:
            self.content_changed.emit(key, self._editors[key].get_text())

    def _on_current_changed(self, idx: int) -> None:
        if idx < 0:
            return
        key = self._key_at(idx)
        if key and key in self._editors:
            self.active_changed.emit(key, self._editors[key].get_text())

    def _save(self, key: str) -> bool:
        if not os.path.isabs(key):
            # Untitled — needs Save As (handled by MainWindow)
            return False
        editor = self._editors.get(key)
        if not editor:
            return False
        try:
            Path(key).write_text(editor.get_text(), encoding="utf-8")
            self._dirty.discard(key)
            self._update_tab_title(key)
            self.file_saved.emit(key)
            return True
        except OSError as exc:
            print(f"[EditorTabWidget] Cannot save {key}: {exc}")
            return False

    def _close_tab(self, idx: int) -> None:
        key = self._key_at(idx)
        self.removeTab(idx)
        self._editors.pop(key, None)
        self._dirty.discard(key)

    def _update_tab_title(self, key: str) -> None:
        idx = self._index_of(key)
        if idx < 0:
            return
        label = Path(key).name if os.path.isabs(key) else key
        if key in self._dirty:
            label = "● " + label
        self.setTabText(idx, label)

    def _index_of(self, key: str) -> int:
        for i in range(self.count()):
            if self.tabToolTip(i) == key:
                return i
        return -1

    def _key_at(self, idx: int) -> str:
        return self.tabToolTip(idx)

    def _current_editor(self) -> PyomoEditor | None:
        w = self.currentWidget()
        return w if isinstance(w, PyomoEditor) else None
