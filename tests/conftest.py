"""Shared fixtures for PyomoStudio tests."""
import pytest


SIMPLE_LP_SOURCE = """\
from pyomo.environ import (
    ConcreteModel, NonNegativeReals, Objective, Constraint, Var, maximize
)

model = ConcreteModel(name="Simple LP")
model.x = Var(domain=NonNegativeReals)
model.y = Var(domain=NonNegativeReals)
model.obj = Objective(expr=2 * model.x + 3 * model.y, sense=maximize)
model.c1 = Constraint(expr=model.x + model.y <= 4)
model.c2 = Constraint(expr=2 * model.x + model.y <= 6)
"""

ABSTRACT_MODEL_SOURCE = """\
from pyomo.environ import AbstractModel, Set, Param, Var, Objective, Constraint
from pyomo.environ import NonNegativeReals, minimize

m = AbstractModel()
m.nodes = Set()
m.cost = Param(m.nodes)
m.flow = Var(m.nodes, domain=NonNegativeReals)
m.obj = Objective(expr=sum(m.cost[i] * m.flow[i] for i in m.nodes), sense=minimize)
m.cap = Constraint(m.nodes, rule=lambda mdl, i: mdl.flow[i] <= 10)
"""

SYNTAX_ERROR_SOURCE = """\
from pyomo.environ import ConcreteModel
model = ConcreteModel(
model.x = Var()  # missing closing paren above
"""


@pytest.fixture
def simple_lp_source():
    return SIMPLE_LP_SOURCE


@pytest.fixture
def abstract_model_source():
    return ABSTRACT_MODEL_SOURCE


@pytest.fixture
def syntax_error_source():
    return SYNTAX_ERROR_SOURCE
