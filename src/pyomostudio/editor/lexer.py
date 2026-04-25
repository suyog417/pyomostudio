"""Pyomo-aware Python lexer for QScintilla."""
from __future__ import annotations

from PyQt6.Qsci import QsciAPIs, QsciLexerPython
from PyQt6.QtGui import QColor, QFont

# fmt: off
PYOMO_KEYWORDS: list[str] = [
    # Model
    "ConcreteModel", "AbstractModel",
    # Components
    "Set", "RangeSet", "SetInitializer",
    "Param",
    "Var", "ScalarVar",
    "Constraint", "ConstraintList",
    "Objective",
    "Block", "AbstractBlock",
    "Expression", "ExpressionList",
    "SOS1", "SOS2",
    # Variable domains
    "Binary", "Boolean", "Integers", "NonNegativeIntegers", "PositiveIntegers",
    "NonNegativeReals", "PositiveReals", "NonPositiveReals", "NegativeReals",
    "Reals", "UnitInterval", "PercentFraction",
    # Objective sense
    "minimize", "maximize", "Minimize", "Maximize",
    # Solver
    "SolverFactory", "SolverManagerFactory",
    # Utility
    "value", "pprint", "display",
    "summation", "sum_product",
    # Transforms
    "TransformationFactory",
    # Common functions
    "sin", "cos", "tan", "asin", "acos", "atan",
    "exp", "log", "log10", "sqrt", "ceil", "floor", "abs",
    # Pyomo environ
    "environ",
]
# fmt: on


class PyomoLexer(QsciLexerPython):
    """Python lexer configured for Pyomo dark theme."""

    # Scintilla style indices for Python
    _STYLE_DEFAULT = 0
    _STYLE_COMMENT = 1
    _STYLE_NUMBER = 2
    _STYLE_STRING = 3
    _STYLE_STRING3 = 4
    _STYLE_KEYWORD = 5
    _STYLE_TRIPLE = 6
    _STYLE_TRIPLE_DOUBLE = 7
    _STYLE_CLASS_NAME = 8
    _STYLE_DEF_NAME = 9
    _STYLE_OPERATOR = 10
    _STYLE_IDENTIFIER = 11
    _STYLE_COMMENT_BLOCK = 12
    _STYLE_STRING_EOL = 13
    _STYLE_UNCLOSED_STRING = 14
    _STYLE_HIGHLIGHTED_ID = 15
    _STYLE_DECORATOR = 16

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._setup_colors()
        self._setup_apis()

    def _setup_colors(self) -> None:
        bg = QColor("#1e1e1e")
        self.setDefaultPaper(bg)
        self.setPaper(bg)

        # Default text
        self.setColor(QColor("#d4d4d4"), self._STYLE_DEFAULT)
        self.setColor(QColor("#d4d4d4"), self._STYLE_IDENTIFIER)
        # Comments
        self.setColor(QColor("#6a9955"), self._STYLE_COMMENT)
        self.setColor(QColor("#6a9955"), self._STYLE_COMMENT_BLOCK)
        # Strings
        self.setColor(QColor("#ce9178"), self._STYLE_STRING)
        self.setColor(QColor("#ce9178"), self._STYLE_STRING3)
        self.setColor(QColor("#ce9178"), self._STYLE_TRIPLE)
        self.setColor(QColor("#ce9178"), self._STYLE_TRIPLE_DOUBLE)
        self.setColor(QColor("#ce9178"), self._STYLE_STRING_EOL)
        self.setColor(QColor("#f44747"), self._STYLE_UNCLOSED_STRING)
        # Keywords
        self.setColor(QColor("#569cd6"), self._STYLE_KEYWORD)
        # Numbers
        self.setColor(QColor("#b5cea8"), self._STYLE_NUMBER)
        # Class / function names
        self.setColor(QColor("#4ec9b0"), self._STYLE_CLASS_NAME)
        self.setColor(QColor("#dcdcaa"), self._STYLE_DEF_NAME)
        # Operators
        self.setColor(QColor("#d4d4d4"), self._STYLE_OPERATOR)
        # Decorators
        self.setColor(QColor("#c586c0"), self._STYLE_DECORATOR)
        # Highlighted identifiers (Pyomo keywords will show here via API completion)
        self.setColor(QColor("#4A9EFF"), self._STYLE_HIGHLIGHTED_ID)

        # Apply bg to all styles
        for i in range(17):
            self.setPaper(bg, i)

        # Font
        mono = QFont("Menlo, Cascadia Code, Consolas, Courier New", 13)
        mono.setFixedPitch(True)
        self.setFont(mono)
        for i in range(17):
            self.setFont(mono, i)

    def _setup_apis(self) -> None:
        api = QsciAPIs(self)
        for kw in PYOMO_KEYWORDS:
            api.add(kw)
        # Standard Python builtins
        for builtin in dir(__builtins__):  # type: ignore[arg-type]
            api.add(str(builtin))
        api.prepare()
        self.setAPIs(api)

    def language(self) -> str:
        return "Python"
