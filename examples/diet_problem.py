"""Classic diet problem — indexed sets and parameters.

Minimize cost of food while meeting nutritional requirements.
"""
from pyomo.environ import (
    ConcreteModel,
    Set,
    Param,
    Var,
    Objective,
    Constraint,
    NonNegativeReals,
    minimize,
    SolverFactory,
    value,
)

model = ConcreteModel(name="Diet Problem")

# Sets
model.foods = Set(initialize=["bread", "milk", "cheese", "potato", "fish", "maize"])
model.nutrients = Set(initialize=["protein", "fat", "carbohydrates", "calories"])

# Cost per unit food
model.cost = Param(model.foods, initialize={
    "bread": 2.0, "milk": 3.5, "cheese": 8.0,
    "potato": 1.5, "fish": 4.2, "maize": 1.0,
})

# Nutrient content: foods × nutrients
_content = {
    ("bread",   "protein"):      3.0,  ("bread",   "fat"):          1.0,
    ("bread",   "carbohydrates"):15.0, ("bread",   "calories"):     80.0,
    ("milk",    "protein"):      8.0,  ("milk",    "fat"):          5.0,
    ("milk",    "carbohydrates"):11.7, ("milk",    "calories"):    120.0,
    ("cheese",  "protein"):     25.0,  ("cheese",  "fat"):         30.0,
    ("cheese",  "carbohydrates"): 2.0, ("cheese",  "calories"):   380.0,
    ("potato",  "protein"):      2.0,  ("potato",  "fat"):          0.1,
    ("potato",  "carbohydrates"):17.0, ("potato",  "calories"):     80.0,
    ("fish",    "protein"):     18.0,  ("fish",    "fat"):          5.0,
    ("fish",    "carbohydrates"): 0.0, ("fish",    "calories"):    120.0,
    ("maize",   "protein"):      9.0,  ("maize",   "fat"):          4.0,
    ("maize",   "carbohydrates"):73.0, ("maize",   "calories"):    360.0,
}
model.content = Param(model.foods, model.nutrients, initialize=_content)

# Minimum daily requirements
model.min_req = Param(model.nutrients, initialize={
    "protein": 55.0, "fat": 33.0, "carbohydrates": 70.0, "calories": 2000.0,
})

# Variables: how much of each food to buy (units per day)
model.buy = Var(model.foods, domain=NonNegativeReals)

# Objective: minimize cost
model.obj = Objective(
    expr=sum(model.cost[f] * model.buy[f] for f in model.foods),
    sense=minimize,
)

# Constraints: meet minimum nutrient requirements
def nutrient_rule(m, n):
    return sum(m.content[f, n] * m.buy[f] for f in m.foods) >= m.min_req[n]

model.nutrient_req = Constraint(model.nutrients, rule=nutrient_rule)

if __name__ == "__main__":
    solver = SolverFactory("glpk")
    results = solver.solve(model, tee=True)
    print(f"\nMinimum daily cost: ${value(model.obj):.2f}")
    for f in model.foods:
        amt = value(model.buy[f])
        if amt and amt > 1e-6:
            print(f"  {f}: {amt:.3f} units")
