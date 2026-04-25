# PyomoStudio

A desktop IDE for writing, inspecting, and solving [Pyomo](https://www.pyomo.org) optimization models. Built with PyQt6.

![Python](https://img.shields.io/badge/python-3.10%2B-blue) ![PyQt6](https://img.shields.io/badge/PyQt6-6.6%2B-green) ![License](https://img.shields.io/badge/license-MIT-blue)

---

## What It Does

PyomoStudio gives you a purpose-built environment for the Pyomo workflow:

1. Write your model in a syntax-highlighted editor with Pyomo-aware autocomplete
2. See the model structure (Sets, Parameters, Variables, Constraints, Objectives) in a live tree — no need to run it
3. Pick a solver, set options, hit Run
4. Inspect results in a sortable table and bar/scatter chart
5. Export to CSV

Models run in an isolated subprocess — a crash in your model never kills the IDE.

---

## Installation

### Step 1 — Install a solver

PyomoStudio needs at least one external solver on your PATH.

**GLPK** (recommended for getting started — free, handles LP/MIP):

```bash
# macOS
brew install glpk

# Ubuntu / Debian
sudo apt-get install glpk-utils

# conda (any OS)
conda install -c conda-forge glpk
```

Other supported solvers: CBC, IPOPT, CPLEX, Gurobi, HiGHS, SCIP, Bonmin, Couenne.

Verify installation:

```bash
glpsol --version
```

### Step 2 — Install PyomoStudio

From PyPI:

```bash
pip install pyomostudio
```

From source (development):

```bash
git clone https://github.com/your-org/pyomostudio
cd pyomostudio
pip install -e ".[dev]"
```

### Step 3 — Launch

```bash
pyomostudio
```

Or:

```bash
python -m pyomostudio
```

---

## Requirements

- Python 3.10, 3.11, or 3.12
- PyQt6 >= 6.6.0
- PyQt6-QScintilla >= 2.14.1
- Pyomo >= 6.7.0
- matplotlib >= 3.8.0
- numpy >= 1.24.0
- At least one supported solver (see above)

---

## Interface Overview

```
┌─────────────────────────────────────────────────────────────────┐
│  File  Edit  View  Run  Help           [toolbar]                │
├──────────────┬──────────────────────────┬───────────────────────┤
│              │                          │  Model Tree           │
│   File       │   Code Editor            │  ─────────────────    │
│   Explorer   │   (multi-tab)            │  > Variables (2)      │
│              │                          │    x                  │
│   [folder    │   model.x = Var(...)     │    y                  │
│    tree]     │   model.obj = Obj(...)   │  > Constraints (2)    │
│              │                          │    c1, c2             │
│              │                          ├───────────────────────┤
│              │                          │  Solver Panel         │
│              │                          │  Solver: [glpk  ▼]    │
│              │                          │  Options:             │
│              │                          │  [▶ Run] [■ Stop]     │
├──────────────┴──────────────────────────┴───────────────────────┤
│  Console  |  Results                                            │
│  [solver output, color-coded by type]                           │
│  [variable values table]  [bar/scatter chart]                   │
├─────────────────────────────────────────────────────────────────┤
│  Solver: glpk  |  optimal  |  Ln 1, Col 1  |  UTF-8            │
└─────────────────────────────────────────────────────────────────┘
```

### Panels

| Panel | Location | Purpose |
|-------|----------|---------|
| File Explorer | Left dock | Browse folders; double-click to open `.py` files |
| Code Editor | Center | Write models; multi-tab, syntax highlighting, autocomplete |
| Model Tree | Right dock (tab 1) | Live-parsed component tree; click to jump to definition |
| Solver Panel | Right dock (tab 2) | Select solver, set options, Run/Stop |
| Console | Bottom dock (tab 1) | Solver stdout/stderr with type-based color coding |
| Results | Bottom dock (tab 2) | Solution table + matplotlib chart; CSV export |

All panels are toggleable via **View** menu.

---

## Usage

### Basic workflow

1. **Open a file** — `Ctrl+O` or File → Open, or double-click in the File Explorer
2. **Watch the Model Tree** — it parses your model live (500 ms debounce) showing all components
3. **Select a solver** — Solver Panel auto-detects installed solvers; pick one from the dropdown
4. **Set options (optional)** — one `key=value` per line, e.g. `timelimit=60`
5. **Run** — press `F5` or click **▶ Run**
6. **View results** — Results panel raises automatically; Console tab shows solver log

### Clicking components in the Model Tree

Click any component name in the Model Tree → the editor scrolls to and highlights its definition line.

### Solver options

Enter solver-specific options in the Solver Panel text area, one per line:

```
timelimit=60
mipgap=0.01
```

Options persist across sessions.

### Exporting results

Results panel → Solution Table tab → **Export CSV** button. Saves all variable and objective values to a CSV file.

### Zooming the editor

- `Ctrl+=` — zoom in
- `Ctrl+-` — zoom out

Zoom applies to all open tabs simultaneously.

---

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+N` | New file |
| `Ctrl+O` | Open file |
| `Ctrl+Shift+O` | Open folder in Explorer |
| `Ctrl+S` | Save |
| `Ctrl+Shift+S` | Save As |
| `Ctrl+Alt+S` | Save all tabs |
| `F5` | Run model |
| `Shift+F5` | Stop solver |
| `Ctrl+=` | Zoom in |
| `Ctrl+-` | Zoom out |
| `Ctrl+Z` | Undo |
| `Ctrl+Shift+Z` | Redo |

---

## Example Models

Three examples are included in the `examples/` directory. Open them via **File → Open** or the File Explorer.

---

### 1. Simple LP (`examples/simple_lp.py`)

2-variable linear program. Good first test — verifies your solver works.

**Problem:** Maximize `2x + 3y` subject to resource constraints.

```python
from pyomo.environ import (
    ConcreteModel, NonNegativeReals, Objective,
    Constraint, Var, maximize, SolverFactory, value,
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
```

**Expected result:** `x = 2.0`, `y = 2.0`, `Objective = 10.0`

**What to try:**
- Open in PyomoStudio, press `F5`
- Check the Model Tree: should show 2 Variables, 2 Constraints, 1 Objective
- Switch the Results chart between Bar and Horizontal Bar

---

### 2. Diet Problem (`examples/diet_problem.py`)

Classic indexed LP with Sets and Parameters. Demonstrates Pyomo's data modeling.

**Problem:** Minimize food cost while meeting daily nutritional requirements across 6 foods and 4 nutrients.

```python
from pyomo.environ import (
    ConcreteModel, Set, Param, Var, Objective,
    Constraint, NonNegativeReals, minimize, SolverFactory, value,
)

model = ConcreteModel(name="Diet Problem")

model.foods = Set(initialize=["bread", "milk", "cheese", "potato", "fish", "maize"])
model.nutrients = Set(initialize=["protein", "fat", "carbohydrates", "calories"])

model.cost = Param(model.foods, initialize={
    "bread": 2.0, "milk": 3.5, "cheese": 8.0,
    "potato": 1.5, "fish": 4.2, "maize": 1.0,
})

# ... nutrient content and minimum requirements params ...

model.buy = Var(model.foods, domain=NonNegativeReals)

model.obj = Objective(
    expr=sum(model.cost[f] * model.buy[f] for f in model.foods),
    sense=minimize,
)

def nutrient_rule(m, n):
    return sum(m.content[f, n] * m.buy[f] for f in m.foods) >= m.min_req[n]

model.nutrient_req = Constraint(model.nutrients, rule=nutrient_rule)
```

**What to try:**
- Model Tree should list 2 Sets, 3 Parameters, 1 Variable, 1 Constraint, 1 Objective
- Results table shows one row per food item with its optimal purchase quantity
- Use the Scatter chart to see food quantities plotted

---

### 3. Production Planning (`examples/production_planning.py`)

LP with `RangeSet` for machine indices. Shows mixing named Sets with numeric index sets.

**Problem:** A factory makes 3 products (A, B, C) on 3 machines. Maximize profit given machine-hour capacity.

```python
from pyomo.environ import (
    ConcreteModel, RangeSet, Set, Param, Var, Objective,
    Constraint, NonNegativeReals, maximize, SolverFactory, value,
)

model = ConcreteModel(name="Production Planning")

model.products = Set(initialize=["A", "B", "C"])
model.machines = RangeSet(1, 3)

model.profit = Param(model.products, initialize={"A": 25.0, "B": 30.0, "C": 15.0})
model.capacity = Param(model.machines, initialize={1: 100.0, 2: 120.0, 3: 80.0})

model.produce = Var(model.products, domain=NonNegativeReals)

model.obj = Objective(
    expr=sum(model.profit[p] * model.produce[p] for p in model.products),
    sense=maximize,
)

def capacity_rule(m, machine):
    return (
        sum(m.hours[p, machine] * m.produce[p] for p in m.products)
        <= m.capacity[machine]
    )

model.capacity_con = Constraint(model.machines, rule=capacity_rule)
```

**Expected result:** Maximum profit around $2,666. Product mix depends on machine constraints.

**What to try:**
- Edit `model.capacity` values and re-run to see how the optimal mix shifts
- Add a 4th product by extending the `products` Set and `profit`/`hours` params

---

### Writing your own model

PyomoStudio works with any standard Pyomo `ConcreteModel` or `AbstractModel`. Requirements:

- Assign your model to a variable named `model` at module level
- Include `if __name__ == "__main__":` block with `SolverFactory` and `solver.solve(model, tee=True)`
- Use `tee=True` so solver output appears in the Console

Minimal template:

```python
from pyomo.environ import *

model = ConcreteModel()

# Define your components
model.x = Var(domain=NonNegativeReals)
model.obj = Objective(expr=model.x, sense=minimize)
model.c1 = Constraint(expr=model.x >= 5)

if __name__ == "__main__":
    solver = SolverFactory("glpk")
    results = solver.solve(model, tee=True)
    print(f"x = {value(model.x)}")
```

---

## Supported Solvers

| Solver | Type | Install |
|--------|------|---------|
| GLPK (`glpk`) | LP / MIP | `brew install glpk` |
| CBC (`cbc`) | LP / MIP | `brew install cbc` |
| IPOPT (`ipopt`) | NLP | `brew install ipopt` |
| HiGHS (`highs`) | LP / MIP | `pip install highspy` |
| CPLEX (`cplex`) | LP / MIP / NLP | IBM license required |
| Gurobi (`gurobi`) | LP / MIP / NLP | Gurobi license required |
| SCIP (`scip`) | MIP / NLP | `conda install -c conda-forge scip` |
| Bonmin (`bonmin`) | MINLP | `conda install -c conda-forge coinbonmin` |
| Couenne (`couenne`) | MINLP | `conda install -c conda-forge coincouenne` |

PyomoStudio detects installed solvers automatically at startup by checking PATH.

---

## Troubleshooting

**No solvers detected**
- Verify the solver binary is on your PATH: `which glpsol` (macOS/Linux) or `where glpsol` (Windows)
- Restart PyomoStudio after installing a solver

**Model Tree shows "Parse error"**
- The AST parser requires `model = ConcreteModel(...)` or `model = AbstractModel(...)` at module level
- Components must be assigned as `model.<name> = ComponentType(...)` — dynamic assignment via loops is not parsed

**Solver returns "infeasible"**
- Check your constraints don't contradict each other
- Console tab shows the full solver log with more detail

**Results panel is empty after solve**
- Only `optimal` and `feasible` termination conditions populate results
- Check Console for solver error messages

**App won't start on macOS (Qt platform error)**
- Try: `QT_QPA_PLATFORM=cocoa pyomostudio`

**App won't start on Linux (no display)**
- Set: `QT_QPA_PLATFORM=offscreen` for headless/CI environments

---

## Development

```bash
git clone https://github.com/your-org/pyomostudio
cd pyomostudio
pip install -e ".[dev]"

# Run tests
pytest tests/ -v --cov=pyomostudio

# Lint
ruff check src/ tests/

# Format
black src/ tests/

# Type check
mypy src/
```

CI runs on Ubuntu with Python 3.10, 3.11, and 3.12.

---

## Architecture

```
src/pyomostudio/
├── __main__.py              Entry point — sets MPLBACKEND=QtAgg, launches app
├── app.py                   QApplication subclass, loads dark.qss theme
├── main_window.py           MainWindow — menus, toolbar, dock layout, signal wiring
├── settings.py              QSettings singleton (window state, solver, font, recent files)
├── editor/
│   ├── code_editor.py       PyomoEditor (QsciScintilla) — folding, autocomplete, brace match
│   ├── editor_tab.py        Multi-tab widget with dirty tracking and debounced parse
│   └── lexer.py             Python lexer with Pyomo keyword/color overrides
├── panels/
│   ├── file_explorer.py     QFileSystemModel tree filtered to .py/.dat/.json/.csv/.txt
│   ├── model_tree.py        Live component tree, click-to-navigate
│   ├── solver_panel.py      Solver detection, options, Run/Stop
│   ├── console.py           Color-coded output, type filter, 5000-line cap
│   └── results_panel.py     QTableView + matplotlib chart (bar/hbar/scatter)
├── core/
│   ├── ast_parser.py        Pure stdlib AST parser — no Pyomo import needed
│   ├── runner.py            QProcess wrapper, reads prefixed stdout protocol
│   ├── runner_script.py     Subprocess script: exec model, solve, emit PYOMO_* lines
│   └── result_parser.py     Parses JSON payloads into SolverResult dataclass
└── models/
    ├── model_tree_model.py  QAbstractItemModel for the component tree
    └── solution_model.py    QAbstractTableModel for the results table
```

### Subprocess protocol

`runner_script.py` runs in a child process and communicates back via prefixed stdout lines:

| Prefix | Content |
|--------|---------|
| `PYOMO_LOG:` | Normal model output |
| `PYOMO_ERROR:` | Exception tracebacks |
| `PYOMO_RESULT:` | JSON — variable and objective values |
| `PYOMO_STATUS:` | JSON — status, termination condition, solver time |

---

## License

MIT — see [LICENSE](LICENSE)
