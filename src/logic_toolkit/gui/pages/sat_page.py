"""SAT Solver page."""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from ...engine.reasoning import ReasoningEngine
from ..widgets.common import ExpressionEditor, PageHeader, ResultPane


class SATPage(QWidget):
    history_saved = Signal(str, str, str)

    def __init__(self, engine: ReasoningEngine, parent=None) -> None:
        super().__init__(parent)
        self.engine = engine
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.addWidget(
            PageHeader(
                "SAT Solver",
                "Decide satisfiability with DPLL. Optional engines: Z3, MiniSAT.",
            )
        )
        self.editor = ExpressionEditor()
        root.addWidget(self.editor)

        row = QHBoxLayout()
        row.addWidget(QLabel("Engine"))
        self.engine_box = QComboBox()
        self.engine_box.addItems(["DPLL", "Z3", "MiniSAT"])
        row.addWidget(self.engine_box)
        self.run_btn = QPushButton("Solve")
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
        formula = self.editor.text()
        eng = self.engine_box.currentText()
        resp = self.engine.sat(formula, engine=eng)
        if not resp.ok:
            self.verdict.setText(resp.message)
            self.verdict.setObjectName("StatusError")
        else:
            data = resp.data
            self.verdict.setText(f"{data.status}  ({data.engine})")
            self.verdict.setObjectName("StatusOk" if data.satisfiable else "StatusError")
            lines = [data.explanation, "", "Trace:"]
            lines.extend(data.steps)
            if data.assignment:
                lines.append("")
                lines.append("Assignment:")
                for k, v in data.assignment.items():
                    lines.append(f"  {k} = {v}")
            self.out.setPlainText("\n".join(lines))
            self.history_saved.emit("sat", formula, data.explanation)
        self.verdict.style().unpolish(self.verdict)
        self.verdict.style().polish(self.verdict)
