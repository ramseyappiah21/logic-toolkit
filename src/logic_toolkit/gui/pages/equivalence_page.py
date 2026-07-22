"""Equivalence Checker page."""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from ...engine.reasoning import ReasoningEngine
from ..widgets.common import ExpressionEditor, PageHeader, ResultPane


class EquivalencePage(QWidget):
    history_saved = Signal(str, str, str)

    def __init__(self, engine: ReasoningEngine, parent=None) -> None:
        super().__init__(parent)
        self.engine = engine
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.addWidget(
            PageHeader(
                "Logical Equivalence Checker",
                "Compare two formulas. Example: P → Q  vs  ¬P ∨ Q",
            )
        )
        self.a = ExpressionEditor("Formula A")
        self.b = ExpressionEditor("Formula B")
        root.addWidget(QLabel("Formula A"))
        root.addWidget(self.a)
        root.addWidget(QLabel("Formula B"))
        root.addWidget(self.b)

        row = QHBoxLayout()
        self.run_btn = QPushButton("Check Equivalence")
        self.run_btn.setShortcut("Ctrl+Return")
        row.addWidget(self.run_btn)
        row.addStretch()
        root.addLayout(row)

        self.verdict = QLabel("")
        root.addWidget(self.verdict)
        self.out = ResultPane()
        root.addWidget(self.out, stretch=1)
        self.run_btn.clicked.connect(self.run)

    def run(self) -> None:
        resp = self.engine.equivalence(self.a.text(), self.b.text())
        if not resp.ok:
            self.verdict.setText(resp.message)
            self.verdict.setObjectName("StatusError")
        else:
            data = resp.data
            self.verdict.setText(
                "EQUIVALENT" if data.equivalent else "NOT EQUIVALENT"
            )
            self.verdict.setObjectName("StatusOk" if data.equivalent else "StatusError")
            self.out.setPlainText(data.explanation)
            self.history_saved.emit(
                "equivalence",
                f"{data.formula_a}  |  {data.formula_b}",
                data.explanation,
            )
        self.verdict.style().unpolish(self.verdict)
        self.verdict.style().polish(self.verdict)
