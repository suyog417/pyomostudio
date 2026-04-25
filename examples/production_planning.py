"""Production planning MIP example.

A factory produces two products using three machines.
Maximize profit subject to machine time constraints.
"""
from pyomo.environ import (
    ConcreteModel,
    RangeSet,
    Set,
    Param,
    Var,
    Objective,
    Constraint,
    NonNegativeReals,
    maximize,
    SolverFactory,
    value,
)

model = ConcreteModel(name="Production Planning")

model.products = Set(initialize=["A", "B", "C"])
model.machines = RangeSet(1, 3)

# Profit per unit
model.profit = Param(model.products, initialize={"A": 25.0, "B": 30.0, "C": 15.0})

# Machine hours required per product unit
_hours = {
    ("A", 1): 2.0, ("A", 2): 1.0, ("A", 3): 0.5,
    ("B", 1): 1.0, ("B", 2): 3.0, ("B", 3): 2.0,
    ("C", 1): 0.5, ("C", 2): 1.5, ("C", 3): 3.0,
}
model.hours = Param(model.products, model.machines, initialize=_hours)

# Available machine hours
model.capacity = Param(model.machines, initialize={1: 100.0, 2: 120.0, 3: 80.0})

# Variables: units produced
model.produce = Var(model.products, domain=NonNegativeReals)

# Objective: maximize total profit
model.obj = Objective(
    expr=sum(model.profit[p] * model.produce[p] for p in model.products),
    sense=maximize,
)

# Machine capacity constraints
def capacity_rule(m, machine):
    return (
        sum(m.hours[p, machine] * m.produce[p] for p in m.products)
        <= m.capacity[machine]
    )

model.capacity_con = Constraint(model.machines, rule=capacity_rule)

if __name__ == "__main__":
    solver = SolverFactory("glpk")
    results = solver.solve(model, tee=True)
    print(f"\nMaximum profit: ${value(model.obj):.2f}")
    for p in model.products:
        print(f"  Product {p}: {value(model.produce[p]):.2f} units")
