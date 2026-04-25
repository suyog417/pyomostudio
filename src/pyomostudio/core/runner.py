"""ModelRunner — runs Pyomo models in a subprocess via QProcess."""
from __future__ import annotations

import importlib.resources as ir
import json
import os
import sys
import tempfile
from pathlib import Path

from PyQt6.QtCore import QObject, QProcess, pyqtSignal

from pyomostudio.core.result_parser import ResultParser, SolverResult


class ModelRunner(QObject):
    log_line = pyqtSignal(str)
    error_line = pyqtSignal(str)
    result_ready = pyqtSignal(object)    # SolverResult
    status_changed = pyqtSignal(str, str)  # (status, termination)
    started = pyqtSignal()
    finished = pyqtSignal(int)           # exit code

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._process: QProcess | None = None
        self._temp_path: str | None = None
        self._runner_script_path: str = self._locate_runner_script()

    def run(self, source: str, solver: str, options: dict) -> None:  # type: ignore[type-arg]
        if self._process and self._process.state() != QProcess.ProcessState.NotRunning:
            return

        # Write source to temp file
        fd, self._temp_path = tempfile.mkstemp(suffix=".py", prefix="pyomostudio_")
        try:
            os.write(fd, source.encode("utf-8"))
        finally:
            os.close(fd)

        self._process = QProcess(self)
        self._process.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        self._process.readyReadStandardOutput.connect(self._on_stdout)
        self._process.finished.connect(self._on_finished)

        args = [
            self._runner_script_path,
            self._temp_path,
            solver,
            json.dumps(options),
        ]
        self._process.start(sys.executable, args)
        self.started.emit()
        self.log_line.emit(f"[PyomoStudio] Starting {solver} solver…")

    def stop(self) -> None:
        if self._process and self._process.state() != QProcess.ProcessState.NotRunning:
            self._process.terminate()
            if not self._process.waitForFinished(3000):
                self._process.kill()
            self.error_line.emit("[PyomoStudio] Run stopped by user.")

    # ── Internal ────────────────────────────────────────────────────────────

    def _on_stdout(self) -> None:
        if not self._process:
            return
        data = self._process.readAllStandardOutput().data().decode("utf-8", errors="replace")
        for raw_line in data.splitlines():
            self._dispatch_line(raw_line)

    def _dispatch_line(self, line: str) -> None:
        if line.startswith("PYOMO_LOG:"):
            self.log_line.emit(line[len("PYOMO_LOG:"):])
        elif line.startswith("PYOMO_ERROR:"):
            self.error_line.emit(line[len("PYOMO_ERROR:"):])
        elif line.startswith("PYOMO_RESULT:"):
            payload_str = line[len("PYOMO_RESULT:"):]
            try:
                payload = json.loads(payload_str)
                result = ResultParser.parse(payload)
                self.result_ready.emit(result)
            except Exception as exc:
                self.error_line.emit(f"[PyomoStudio] Failed to parse result: {exc}")
        elif line.startswith("PYOMO_STATUS:"):
            payload_str = line[len("PYOMO_STATUS:"):]
            try:
                payload = json.loads(payload_str)
                status = payload.get("status", "unknown")
                termination = payload.get("termination", "unknown")
                self.status_changed.emit(status, termination)
            except Exception:
                pass
        else:
            # Untagged output (solver native output via tee=True)
            self.log_line.emit(line)

    def _on_finished(self, exit_code: int, _exit_status=None) -> None:
        # Drain remaining output
        if self._process:
            remaining = self._process.readAllStandardOutput().data().decode("utf-8", errors="replace")
            for line in remaining.splitlines():
                self._dispatch_line(line)

        # Clean up temp file
        if self._temp_path:
            try:
                os.unlink(self._temp_path)
            except OSError:
                pass
            self._temp_path = None

        self.finished.emit(exit_code)
        if exit_code != 0:
            self.log_line.emit(f"[PyomoStudio] Process exited with code {exit_code}.")

    @staticmethod
    def _locate_runner_script() -> str:
        """Locate runner_script.py — works both installed and from source."""
        try:
            ref = ir.files("pyomostudio.core").joinpath("runner_script.py")
            with ir.as_file(ref) as p:
                return str(p)
        except Exception:
            # Fallback: same directory as this file
            return str(Path(__file__).parent / "runner_script.py")
