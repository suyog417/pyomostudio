"""Parse structured JSON results emitted by runner_script.py."""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class SolverResult:
    status: str = "unknown"             # ok / warning / error / aborted
    termination: str = "unknown"        # optimal / infeasible / unbounded / ...
    solver_time: float = 0.0
    objective_value: float | None = None
    variables: dict[str, float | None] = field(default_factory=dict)
    objectives: dict[str, float | None] = field(default_factory=dict)
    raw_output: str = ""

    @property
    def is_optimal(self) -> bool:
        return self.termination in ("optimal", "feasible")


class ResultParser:
    @staticmethod
    def parse(payload: dict) -> SolverResult:  # type: ignore[type-arg]
        result = SolverResult()
        result.status = payload.get("status", "unknown")
        result.termination = payload.get("termination", "unknown")
        result.solver_time = float(payload.get("solver_time", 0.0))
        result.variables = {
            str(k): (float(v) if v is not None else None)
            for k, v in payload.get("variables", {}).items()
        }
        result.objectives = {
            str(k): (float(v) if v is not None else None)
            for k, v in payload.get("objectives", {}).items()
        }
        if result.objectives:
            result.objective_value = next(iter(result.objectives.values()))
        return result
