"""Proof Assistant page."""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QLabel,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from ...engine.reasoning import ReasoningEngine
from ..widgets.common import ExpressionEditor, PageHeader, ResultPane


class ProofPage(QWidget):
    history_saved = Signal(str, str, str)

    def __init__(self, engine: ReasoningEngine, parent=None) -> None:
        super().__init__(parent)
        self.engine = engine
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.addWidget(
            PageHeader(
                "Proof Assistant",
                "Direct proof, proof by contradiction, contrapositive, and natural deduction.",
            )
        )
        root.addWidget(QLabel("Premises (one per line)"))
        self.premises = QPlainTextEdit()
        self.premises.setMaximumHeight(100)
        self.premises.setPlaceholderText("P → Q\nP")
        root.addWidget(self.premises)
        root.addWidget(QLabel("Conclusion / Goal"))
        self.goal = ExpressionEditor("Goal formula")
        root.addWidget(self.goal)

        row = QHBoxLayout()
        row.addWidget(QLabel("Method"))
        self.method = QComboBox()
        self.method.addItems(
            ["Direct", "Contradiction", "Contrapositive", "Natural Deduction"]
        )
        row.addWidget(self.method)
        self.run_btn = QPushButton("Generate Proof")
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
        premises = [
            line.strip()
            for line in self.premises.toPlainText().splitlines()
            if line.strip()
        ]
        goal = self.goal.text()
        method = self.method.currentText().lower().replace(" ", "_")
        resp = self.engine.proof(premises, goal, method=method)
        if not resp.ok:
            self.verdict.setText(resp.message)
            self.verdict.setObjectName("StatusError")
        else:
            data = resp.data
            self.verdict.setText(
                "Proof succeeded" if data.success else "Proof incomplete"
            )
            self.verdict.setObjectName("StatusOk" if data.success else "StatusWarn")
            self.out.setPlainText(data.explanation + "\n\n" + data.proof_tree)
            self.history_saved.emit("proof", f"{premises} ⊢ {goal}", data.explanation)
        self.verdict.style().unpolish(self.verdict)
        self.verdict.style().polish(self.verdict)
