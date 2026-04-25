"""Tests for ResultParser."""
from pyomostudio.core.result_parser import ResultParser


def test_parse_optimal():
    payload = {
        "status": "ok",
        "termination": "optimal",
        "solver_time": 0.12,
        "variables": {"x": 2.0, "y": 2.0},
        "objectives": {"obj": 10.0},
    }
    result = ResultParser.parse(payload)
    assert result.status == "ok"
    assert result.termination == "optimal"
    assert result.is_optimal
    assert result.variables["x"] == 2.0
    assert result.objective_value == 10.0
    assert result.solver_time == 0.12


def test_parse_infeasible():
    payload = {
        "status": "warning",
        "termination": "infeasibleOrUnbounded",
        "solver_time": 0.0,
        "variables": {},
        "objectives": {},
    }
    result = ResultParser.parse(payload)
    assert not result.is_optimal
    assert result.termination == "infeasibleOrUnbounded"


def test_parse_none_values():
    payload = {
        "status": "error",
        "termination": "error",
        "solver_time": 0.0,
        "variables": {"x": None},
        "objectives": {},
    }
    result = ResultParser.parse(payload)
    assert result.variables["x"] is None
    assert result.objective_value is None
