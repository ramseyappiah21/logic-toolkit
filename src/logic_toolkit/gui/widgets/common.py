"""Shared GUI widgets."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal, QTimer
from PySide6.QtGui import QColor, QFont, QSyntaxHighlighter, QTextCharFormat
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPlainTextEdit,
    QVBoxLayout,
    QWidget,
)

from ...parser.validator import validate_formula


class LogicHighlighter(QSyntaxHighlighter):
    """Highlight propositional operators and variables."""

    def __init__(self, document, dark: bool = True) -> None:
        super().__init__(document)
        self.dark = dark
        self._formats = self._build_formats()

    def _build_formats(self) -> dict[str, QTextCharFormat]:
        def fmt(color: str, bold: bool = False) -> QTextCharFormat:
            f = QTextCharFormat()
            f.setForeground(QColor(color))
            if bold:
                f.setFontWeight(QFont.Weight.Bold)
            return f

        if self.dark:
            return {
                "op": fmt("#569cd6", True),
                "var": fmt("#9cdcfe"),
                "paren": fmt("#ffd700"),
                "error": fmt("#f44747"),
            }
        return {
            "op": fmt("#0000ff", True),
            "var": fmt("#001080"),
            "paren": fmt("#af00db"),
            "error": fmt("#c50f1f"),
        }

    def highlightBlock(self, text: str) -> None:  # noqa: N802
        ops = set("¬∧∨→↔⊕~!&|^")
        i = 0
        while i < len(text):
            ch = text[i]
            if text.startswith("<->", i) or text.startswith("<=>", i):
                self.setFormat(i, 3, self._formats["op"])
                i += 3
                continue
            if text.startswith("->", i) or text.startswith("=>", i):
                self.setFormat(i, 2, self._formats["op"])
                i += 2
                continue
            if ch in ops:
                self.setFormat(i, 1, self._formats["op"])
            elif ch in "()":
                self.setFormat(i, 1, self._formats["paren"])
            elif ch.isalpha() or ch == "_":
                j = i + 1
                while j < len(text) and (text[j].isalnum() or text[j] == "_"):
                    j += 1
                word = text[i:j]
                if word.upper() in {"AND", "OR", "NOT", "XOR"}:
                    self.setFormat(i, j - i, self._formats["op"])
                else:
                    self.setFormat(i, j - i, self._formats["var"])
                i = j
                continue
            i += 1


class ExpressionEditor(QWidget):
    """Formula input with live validation and syntax highlighting."""

    textChanged = Signal(str)
    validated = Signal(bool, str)

    def __init__(self, placeholder: str = "Enter formula, e.g. (P → Q) ∧ R", parent=None) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.editor = QPlainTextEdit()
        self.editor.setPlaceholderText(placeholder)
        self.editor.setMaximumHeight(90)
        self.editor.setTabChangesFocus(True)
        font = QFont("Cascadia Code", 12)
        font.setStyleHint(QFont.StyleHint.Monospace)
        self.editor.setFont(font)
        self.highlighter = LogicHighlighter(self.editor.document())
        layout.addWidget(self.editor)

        status_row = QHBoxLayout()
        self.status = QLabel("Ready")
        self.status.setObjectName("StatusOk")
        self.suggestion = QLabel("")
        self.suggestion.setObjectName("PageSubtitle")
        status_row.addWidget(self.status)
        status_row.addStretch()
        status_row.addWidget(self.suggestion)
        layout.addLayout(status_row)

        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.setInterval(250)
        self._timer.timeout.connect(self._validate)
        self.editor.textChanged.connect(self._on_change)

    def _on_change(self) -> None:
        self.textChanged.emit(self.text())
        self._timer.start()

    def _validate(self) -> None:
        text = self.text().strip()
        if not text:
            self.status.setText("Ready")
            self.status.setObjectName("StatusOk")
            self.status.style().unpolish(self.status)
            self.status.style().polish(self.status)
            self.suggestion.setText("")
            self.validated.emit(True, "")
            return
        result = validate_formula(text)
        if result.ok:
            vars_ = ", ".join(result.variables or [])
            self.status.setText(f"Valid · vars: {{{vars_}}}")
            self.status.setObjectName("StatusOk")
            self.suggestion.setText("")
            self.validated.emit(True, "")
        else:
            self.status.setText(f"Error: {result.error}")
            self.status.setObjectName("StatusError")
            self.suggestion.setText(result.suggestion)
            self.validated.emit(False, result.error)
        self.status.style().unpolish(self.status)
        self.status.style().polish(self.status)

    def text(self) -> str:
        return self.editor.toPlainText().strip()

    def set_text(self, value: str) -> None:
        self.editor.setPlainText(value)

    def set_dark(self, dark: bool) -> None:
        self.highlighter = LogicHighlighter(self.editor.document(), dark=dark)


class PageHeader(QWidget):
    """Standard page title + subtitle."""

    def __init__(self, title: str, subtitle: str = "", parent=None) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 8)
        t = QLabel(title)
        t.setObjectName("PageTitle")
        layout.addWidget(t)
        if subtitle:
            s = QLabel(subtitle)
            s.setObjectName("PageSubtitle")
            s.setWordWrap(True)
            layout.addWidget(s)


class ResultPane(QPlainTextEdit):
    """Read-only multi-line result display."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setReadOnly(True)
        font = QFont("Cascadia Code", 11)
        font.setStyleHint(QFont.StyleHint.Monospace)
        self.setFont(font)
        self.setPlaceholderText("Results will appear here…")
