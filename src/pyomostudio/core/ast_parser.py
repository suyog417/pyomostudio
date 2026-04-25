"""Pure-Python AST parser for Pyomo model files.

Zero Qt and zero Pyomo dependencies — fully unit-testable in isolation.

Two-pass algorithm:
  Pass 1: find ConcreteModel/AbstractModel assignment → learn model variable name.
  Pass 2: find model.x = ComponentType(...) assignments → build ModelTreeData.
"""
from __future__ import annotations

import ast
from dataclasses import dataclass, field
from typing import Optional


MODEL_TYPES = {"ConcreteModel", "AbstractModel"}

COMPONENT_TYPES = {
    "Set", "RangeSet", "FiniteScalarSet",
    "Param",
    "Var", "ScalarVar",
    "Constraint", "ConstraintList",
    "Objective",
    "Block",
    "Expression",
    "SOS1", "SOS2",
}

OBJECTIVE_SENSE_MAP = {
    "minimize": "minimize",
    "maximize": "maximize",
    "Minimize": "minimize",
    "Maximize": "maximize",
}


@dataclass
class ModelComponent:
    name: str
    component_type: str
    index_sets: list[str] = field(default_factory=list)
    domain: str = ""
    sense: str = ""       # for Objective
    line_no: int = 0


@dataclass
class ModelTreeData:
    file_path: str = ""
    model_name: str = "model"
    model_type: str = "ConcreteModel"
    model_line_no: int = 0
    sets: list[ModelComponent] = field(default_factory=list)
    params: list[ModelComponent] = field(default_factory=list)
    variables: list[ModelComponent] = field(default_factory=list)
    constraints: list[ModelComponent] = field(default_factory=list)
    objectives: list[ModelComponent] = field(default_factory=list)
    blocks: list[ModelComponent] = field(default_factory=list)
    expressions: list[ModelComponent] = field(default_factory=list)

    def all_components(self) -> list[ModelComponent]:
        return (
            self.sets + self.params + self.variables
            + self.constraints + self.objectives
            + self.blocks + self.expressions
        )


class PyomoASTParser:
    """Parse a Pyomo model source string into a ModelTreeData."""

    def parse(self, source: str, file_path: str = "") -> tuple[ModelTreeData | None, str]:
        """Return (ModelTreeData, "") on success or (None, error_msg) on failure."""
        try:
            tree = ast.parse(source)
        except SyntaxError as exc:
            return None, f"Syntax error: {exc}"

        data = ModelTreeData(file_path=file_path)

        # Pass 1: find model variable name
        model_var, model_type, model_line = self._find_model_var(tree)
        if not model_var:
            # No ConcreteModel/AbstractModel found — still return empty data
            return data, ""

        data.model_name = model_var
        data.model_type = model_type
        data.model_line_no = model_line

        # Pass 2: find component assignments
        self._find_components(tree, model_var, data)

        return data, ""

    # ── Pass 1 ────────────────────────────────────────────────────────────────

    def _find_model_var(self, tree: ast.Module) -> tuple[str, str, int]:
        """Return (var_name, model_type, line_no) or ('', '', 0)."""
        for node in ast.walk(tree):
            if not isinstance(node, ast.Assign):
                continue
            if not isinstance(node.value, ast.Call):
                continue
            call_name = self._call_name(node.value)
            if call_name not in MODEL_TYPES:
                continue
            # Take first assignment target that is a simple Name
            for target in node.targets:
                if isinstance(target, ast.Name):
                    return target.id, call_name, node.lineno
        return "", "", 0

    # ── Pass 2 ────────────────────────────────────────────────────────────────

    def _find_components(
        self, tree: ast.Module, model_var: str, data: ModelTreeData
    ) -> None:
        for node in ast.walk(tree):
            if not isinstance(node, ast.Assign):
                continue
            # Target must be model_var.something
            for target in node.targets:
                if not isinstance(target, ast.Attribute):
                    continue
                if not isinstance(target.value, ast.Name):
                    continue
                if target.value.id != model_var:
                    continue
                comp_name = target.attr
                if not isinstance(node.value, ast.Call):
                    continue
                comp_type = self._call_name(node.value)
                if comp_type not in COMPONENT_TYPES:
                    continue

                comp = ModelComponent(
                    name=comp_name,
                    component_type=comp_type,
                    line_no=node.lineno,
                )
                self._extract_call_info(node.value, comp)
                self._bucket(comp, data)

    def _extract_call_info(self, call: ast.Call, comp: ModelComponent) -> None:
        """Extract index sets, domain, sense from Call args/kwargs."""
        # Positional args = index sets (skip last if it looks like a rule/expr)
        for arg in call.args:
            text = self._expr_to_str(arg)
            if text:
                comp.index_sets.append(text)

        for kw in call.keywords:
            if kw.arg == "domain" or kw.arg == "within":
                comp.domain = self._expr_to_str(kw.value)
            elif kw.arg == "sense":
                raw = self._expr_to_str(kw.value)
                comp.sense = OBJECTIVE_SENSE_MAP.get(raw, raw)
            elif kw.arg == "rule":
                # Remove rule arg from index sets if accidentally included
                pass

    def _bucket(self, comp: ModelComponent, data: ModelTreeData) -> None:
        ct = comp.component_type
        if ct in ("Set", "RangeSet", "FiniteScalarSet"):
            data.sets.append(comp)
        elif ct == "Param":
            data.params.append(comp)
        elif ct in ("Var", "ScalarVar"):
            data.variables.append(comp)
        elif ct in ("Constraint", "ConstraintList"):
            data.constraints.append(comp)
        elif ct == "Objective":
            data.objectives.append(comp)
        elif ct == "Block":
            data.blocks.append(comp)
        elif ct == "Expression":
            data.expressions.append(comp)

    # ── Helpers ───────────────────────────────────────────────────────────────

    @staticmethod
    def _call_name(call: ast.Call) -> str:
        """Return the bare function name from a Call node."""
        func = call.func
        if isinstance(func, ast.Name):
            return func.id
        if isinstance(func, ast.Attribute):
            return func.attr
        return ""

    @staticmethod
    def _expr_to_str(node: ast.expr) -> str:
        """Best-effort string repr of an AST expression."""
        try:
            return ast.unparse(node)
        except Exception:
            return ""
