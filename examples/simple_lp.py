"""Simple LP example for PyomoStudio.

Maximize: 2x + 3y
Subject to:
    x + y  <= 4
    2x + y <= 6
    x, y >= 0
"""
from pyomo.environ import (
    ConcreteModel,
    NonNegativeReals,
    Objective,
    Constraint,
    Var,
    maximize,
    SolverFactory,
    value,
)

model = ConcreteModel(name="Simple LP")

model.x = Var(domain=NonNegativeReals)
model.y = Var(domain=NonNegativeReals)

model.obj = Objective(expr=2 * model.x + 3 * model.y, sense=maximize)

model.c1 = Constraint(expr=model.x + model.y <= 4)
model.c2 = Constraint(expr=2 * model.x + model.y <= 6)

if __name__ == "__main__":
    solver = SolverFactory("glpk")
    results = solver.solve(model, tee=True)
    print(f"\nObjective = {value(model.obj):.4f}")
    print(f"x = {value(model.x):.4f}")
    print(f"y = {value(model.y):.4f}")
