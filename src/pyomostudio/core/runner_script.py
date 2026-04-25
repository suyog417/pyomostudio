"""Subprocess runner script for PyomoStudio.

Invoked as:
    python runner_script.py <model_path> <solver_name> <options_json>

Emits structured lines to stdout:
    PYOMO_LOG:<text>      — normal print output from the model
    PYOMO_ERROR:<text>    — exception / traceback lines
    PYOMO_RESULT:<json>   — variable + objective values as JSON
    PYOMO_STATUS:<json>   — termination condition + solver time as JSON

All model stdout/stderr is captured and re-emitted with PYOMO_LOG: prefix.
"""
from __future__ import annotations

import io
import json
import os
import sys
import traceback


# ── Output capture ────────────────────────────────────────────────────────────

class _PrefixedWriter(io.TextIOBase):
    """Redirect writes to sys.__stdout__ with a prefix per line."""

    def __init__(self, prefix: str) -> None:
        self._prefix = prefix
        self._buf = ""

    def write(self, s: str) -> int:
        self._buf += s
        while "\n" in self._buf:
            line, self._buf = self._buf.split("\n", 1)
            sys.__stdout__.write(f"{self._prefix}{line}\n")
            sys.__stdout__.flush()
        return len(s)

    def flush(self) -> None:
        if self._buf:
            sys.__stdout__.write(f"{self._prefix}{self._buf}\n")
            sys.__stdout__.flush()
            self._buf = ""


def _emit(prefix: str, text: str) -> None:
    for line in text.splitlines():
        sys.__stdout__.write(f"{prefix}{line}\n")
    sys.__stdout__.flush()


# ── Main ──────────────────────────────────────────────────────────────────────

def run(model_path: str, solver_name: str, options: dict) -> None:  # type: ignore[type-arg]
    # Redirect user model's stdout/stderr
    sys.stdout = _PrefixedWriter("PYOMO_LOG:")
    sys.stderr = _PrefixedWriter("PYOMO_ERROR:")

    try:
        # Load model source
        with open(model_path, "r", encoding="utf-8") as fh:
            source = fh.read()

        namespace: dict = {"__file__": model_path, "__name__": "__main__"}  # type: ignore[type-arg]
        exec(compile(source, model_path, "exec"), namespace)  # noqa: S102

        # Auto-detect model object
        model = _find_model(namespace)
        if model is None:
            _emit("PYOMO_ERROR:", "No ConcreteModel or AbstractModel found in script.")
            _emit("PYOMO_STATUS:", json.dumps({"status": "error", "termination": "error", "solver_time": 0.0}))
            return

        # AbstractModel needs instantiation
        try:
            from pyomo.environ import AbstractModel
            if isinstance(model, AbstractModel):
                model = model.create_instance()
        except Exception:
            pass

        # Solve
        from pyomo.environ import SolverFactory, value, Var, Objective, TerminationCondition

        solver = SolverFactory(solver_name)
        if not solver.available():
            _emit("PYOMO_ERROR:", f"Solver '{solver_name}' not available. Install it and ensure it is on PATH.")
            _emit("PYOMO_STATUS:", json.dumps({"status": "error", "termination": "solver_not_found", "solver_time": 0.0}))
            return

        solver_opts = {k: v for k, v in options.items()}
        results = solver.solve(model, tee=True, options=solver_opts)

        # Parse termination
        tc = str(results.solver.termination_condition)
        status = str(results.solver.status)
        solver_time = float(getattr(results.solver, "time", 0.0) or 0.0)

        # Collect variable values
        variables: dict[str, float | None] = {}
        for comp in model.component_objects(Var, active=True):
            for idx in comp:
                key = f"{comp.name}[{idx}]" if idx is not None else comp.name
                try:
                    variables[key] = value(comp[idx] if idx is not None else comp, exception=False)
                except Exception:
                    variables[key] = None

        # Collect objective values
        objectives: dict[str, float | None] = {}
        for comp in model.component_objects(Objective, active=True):
            try:
                objectives[comp.name] = value(comp, exception=False)
            except Exception:
                objectives[comp.name] = None

        result_payload = {
            "variables": variables,
            "objectives": objectives,
        }
        status_payload = {
            "status": status,
            "termination": tc,
            "solver_time": solver_time,
        }

        _emit("PYOMO_RESULT:", json.dumps(result_payload))
        _emit("PYOMO_STATUS:", json.dumps(status_payload))

    except Exception:
        sys.stdout.flush()
        sys.stderr = sys.__stderr__
        tb = traceback.format_exc()
        _emit("PYOMO_ERROR:", tb)
        _emit("PYOMO_STATUS:", json.dumps({"status": "error", "termination": "error", "solver_time": 0.0}))


def _find_model(namespace: dict):  # type: ignore[type-arg, return]
    """Return first ConcreteModel/AbstractModel found in namespace."""
    try:
        from pyomo.environ import ConcreteModel, AbstractModel
    except ImportError:
        return None

    # Try common names first
    for name in ("model", "m", "prob", "instance", "M"):
        obj = namespace.get(name)
        if isinstance(obj, (ConcreteModel, AbstractModel)):
            return obj

    # Fall back: scan all values
    for obj in namespace.values():
        if isinstance(obj, (ConcreteModel, AbstractModel)):
            return obj

    return None


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: runner_script.py <model_path> <solver> [options_json]", file=sys.__stderr__)
        sys.exit(1)

    _model_path = sys.argv[1]
    _solver = sys.argv[2]
    _opts: dict = {}  # type: ignore[type-arg]
    if len(sys.argv) >= 4:
        try:
            _opts = json.loads(sys.argv[3])
        except json.JSONDecodeError:
            pass

    run(_model_path, _solver, _opts)
