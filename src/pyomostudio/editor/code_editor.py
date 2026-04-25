"""QScintilla-based code editor for Pyomo models."""
from __future__ import annotations

from PyQt6.Qsci import QsciScintilla
from PyQt6.QtGui import QColor, QFont

from pyomostudio.editor.lexer import PyomoLexer
from pyomostudio.settings import AppSettings


class PyomoEditor(QsciScintilla):
    """Full-featured code editor with Python/Pyomo syntax highlighting."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._settings = AppSettings()
        self._setup_lexer()
        self._setup_margins()
        self._setup_caret()
        self._setup_indentation()
        self._setup_misc()

    def _setup_lexer(self) -> None:
        self._lexer = PyomoLexer(self)
        self.setLexer(self._lexer)

    def _setup_margins(self) -> None:
        # Margin 0: line numbers
        self.setMarginType(0, QsciScintilla.MarginType.NumberMargin)
        self.setMarginWidth(0, "00000")
        self.setMarginsForegroundColor(QColor("#858585"))
        self.setMarginsBackgroundColor(QColor("#1e1e1e"))

        # Margin 1: symbol margin (breakpoints, bookmarks)
        self.setMarginType(1, QsciScintilla.MarginType.SymbolMargin)
        self.setMarginWidth(1, 16)
        self.setMarginSensitivity(1, True)

        # Margin 2: folding
        self.setMarginType(2, QsciScintilla.MarginType.SymbolMarginDefaultForegroundColor)
        self.setMarginWidth(2, 12)
        self.setFolding(QsciScintilla.FoldStyle.BoxedTreeFoldStyle, 2)
        self.setFoldMarginColors(QColor("#1e1e1e"), QColor("#1e1e1e"))

    def _setup_caret(self) -> None:
        self.setCaretForegroundColor(QColor("#aeafad"))
        self.setCaretLineVisible(True)
        self.setCaretLineBackgroundColor(QColor("#282828"))
        self.setCaretWidth(2)

    def _setup_indentation(self) -> None:
        tab_width = self._settings.tab_width
        self.setIndentationsUseTabs(False)
        self.setTabWidth(tab_width)
        self.setIndentationWidth(tab_width)
        self.setAutoIndent(True)
        self.setBackspaceUnindents(True)
        self.setIndentationGuides(True)
        self.setIndentationGuidesForegroundColor(QColor("#3c3c3c"))

    def _setup_misc(self) -> None:
        # Matching braces
        self.setBraceMatching(QsciScintilla.BraceMatch.SloppyBraceMatch)
        self.setMatchedBraceForegroundColor(QColor("#d4d4d4"))
        self.setMatchedBraceBackgroundColor(QColor("#094771"))
        self.setUnmatchedBraceForegroundColor(QColor("#f44747"))
        self.setUnmatchedBraceBackgroundColor(QColor("#3c0000"))

        # Auto-complete
        self.setAutoCompletionSource(QsciScintilla.AutoCompletionSource.AcsAll)
        self.setAutoCompletionThreshold(2)
        self.setAutoCompletionCaseSensitivity(False)

        # Wrap
        self.setWrapMode(QsciScintilla.WrapMode.WrapNone)

        # Edge line at col 100
        self.setEdgeMode(QsciScintilla.EdgeMode.EdgeLine)
        self.setEdgeColumn(100)
        self.setEdgeColor(QColor("#3c3c3c"))

        # Background / selection
        self.setColor(QColor("#d4d4d4"))
        self.setPaper(QColor("#1e1e1e"))
        self.setSelectionBackgroundColor(QColor("#264f78"))
        self.setSelectionForegroundColor(QColor("#d4d4d4"))

        # EOL
        self.setEolMode(QsciScintilla.EolMode.EolUnix)
        self.setEolVisibility(False)

        # Scroll past end
        self.SendScintilla(QsciScintilla.SCI_SETSCROLLWIDTHTRACKING, 1)

    # ── Public API ────────────────────────────────────────────────────────────

    def goto_line(self, line: int) -> None:
        """Scroll to and highlight line (0-indexed)."""
        self.setCursorPosition(line, 0)
        self.ensureLineVisible(line)
        self.setFirstVisibleLine(max(0, line - 5))

    def get_text(self) -> str:
        return self.text()

    def set_text(self, text: str) -> None:
        self.setText(text)
        self.setModified(False)

    def zoom_in(self) -> None:
        self.zoomIn(1)

    def zoom_out(self) -> None:
        self.zoomOut(1)

    def update_font_size(self, size: int) -> None:
        font = QFont("Menlo, Cascadia Code, Consolas, Courier New", size)
        font.setFixedPitch(True)
        self._lexer.setFont(font)
        for i in range(17):
            self._lexer.setFont(font, i)
