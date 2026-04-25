"""Tests for PyomoASTParser — no Qt or Pyomo runtime needed."""
import pytest

from pyomostudio.core.ast_parser import PyomoASTParser


def test_simple_lp_parse(simple_lp_source):
    parser = PyomoASTParser()
    data, err = parser.parse(simple_lp_source)
    assert err == ""
    assert data is not None
    assert data.model_name == "model"
    assert data.model_type == "ConcreteModel"
    assert len(data.variables) == 2
    assert len(data.objectives) == 1
    assert len(data.constraints) == 2
    var_names = {v.name for v in data.variables}
    assert var_names == {"x", "y"}
    assert data.objectives[0].name == "obj"
    con_names = {c.name for c in data.constraints}
    assert con_names == {"c1", "c2"}


def test_abstract_model_parse(abstract_model_source):
    parser = PyomoASTParser()
    data, err = parser.parse(abstract_model_source)
    assert err == ""
    assert data is not None
    assert data.model_name == "m"
    assert data.model_type == "AbstractModel"
    assert len(data.sets) == 1
    assert len(data.params) == 1
    assert len(data.variables) == 1
    assert len(data.objectives) == 1
    assert len(data.constraints) == 1


def test_syntax_error(syntax_error_source):
    parser = PyomoASTParser()
    data, err = parser.parse(syntax_error_source)
    assert data is None
    assert "Syntax error" in err


def test_empty_source():
    parser = PyomoASTParser()
    data, err = parser.parse("")
    assert err == ""
    assert data is not None
    assert data.model_name == "model"  # default
    assert len(data.all_components()) == 0


def test_no_model():
    source = "x = 1\ny = 2\n"
    parser = PyomoASTParser()
    data, err = parser.parse(source)
    assert err == ""
    assert data is not None
    assert len(data.all_components()) == 0


def test_component_line_numbers(simple_lp_source):
    parser = PyomoASTParser()
    data, _ = parser.parse(simple_lp_source)
    assert data is not None
    for comp in data.all_components():
        assert comp.line_no > 0


def test_domain_extraction():
    source = """\
from pyomo.environ import ConcreteModel, Var, NonNegativeReals, Integers
model = ConcreteModel()
model.x = Var(domain=NonNegativeReals)
model.n = Var(domain=Integers)
"""
    parser = PyomoASTParser()
    data, err = parser.parse(source)
    assert err == ""
    assert data is not None
    domains = {v.name: v.domain for v in data.variables}
    assert domains["x"] == "NonNegativeReals"
    assert domains["n"] == "Integers"
