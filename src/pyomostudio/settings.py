"""Application settings via QSettings."""
from __future__ import annotations

from PyQt6.QtCore import QSettings


class AppSettings:
    """Singleton wrapper around QSettings with typed accessors."""

    _instance: AppSettings | None = None

    def __new__(cls) -> AppSettings:
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._qs = QSettings("PyomoStudio", "PyomoStudio")
        return cls._instance

    # ── geometry ──────────────────────────────────────────────────────────────

    def save_geometry(self, data: bytes) -> None:
        self._qs.setValue("window/geometry", data)

    def load_geometry(self) -> bytes | None:
        return self._qs.value("window/geometry")  # type: ignore[return-value]

    def save_state(self, data: bytes) -> None:
        self._qs.setValue("window/state", data)

    def load_state(self) -> bytes | None:
        return self._qs.value("window/state")  # type: ignore[return-value]

    # ── editor ────────────────────────────────────────────────────────────────

    @property
    def font_size(self) -> int:
        return int(self._qs.value("editor/font_size", 13))

    @font_size.setter
    def font_size(self, v: int) -> None:
        self._qs.setValue("editor/font_size", v)

    @property
    def tab_width(self) -> int:
        return int(self._qs.value("editor/tab_width", 4))

    @tab_width.setter
    def tab_width(self, v: int) -> None:
        self._qs.setValue("editor/tab_width", v)

    # ── recent files ──────────────────────────────────────────────────────────

    def recent_files(self) -> list[str]:
        val = self._qs.value("files/recent", [])
        return val if isinstance(val, list) else [val]  # QSettings may return str

    def add_recent_file(self, path: str) -> None:
        files = self.recent_files()
        if path in files:
            files.remove(path)
        files.insert(0, path)
        self._qs.setValue("files/recent", files[:10])

    def last_open_dir(self) -> str:
        return str(self._qs.value("files/last_dir", ""))

    def set_last_open_dir(self, d: str) -> None:
        self._qs.setValue("files/last_dir", d)

    # ── solver ────────────────────────────────────────────────────────────────

    @property
    def last_solver(self) -> str:
        return str(self._qs.value("solver/last", "glpk"))

    @last_solver.setter
    def last_solver(self, v: str) -> None:
        self._qs.setValue("solver/last", v)

    @property
    def solver_options(self) -> str:
        return str(self._qs.value("solver/options", ""))

    @solver_options.setter
    def solver_options(self, v: str) -> None:
        self._qs.setValue("solver/options", v)

    # ── explorer ──────────────────────────────────────────────────────────────

    def explorer_root(self) -> str:
        import os
        return str(self._qs.value("explorer/root", os.path.expanduser("~")))

    def set_explorer_root(self, path: str) -> None:
        self._qs.setValue("explorer/root", path)

    def sync(self) -> None:
        self._qs.sync()
