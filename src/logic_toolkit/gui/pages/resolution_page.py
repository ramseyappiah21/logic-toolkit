"""Resolution Prover page."""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from ...engine.reasoning import ReasoningEngine
from ..widgets.common import ExpressionEditor, PageHeader, ResultPane


class ResolutionPage(QWidget):
    history_saved = Signal(str, str, str)

    def __init__(self, engine: ReasoningEngine, parent=None) -> None:
        super().__init__(parent)
        self.engine = engine
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.addWidget(
            PageHeader(
                "Resolution Theorem Prover",
                "Enter premises (one per line) and a conclusion. "
                "The prover attempts a refutation proof.",
            )
        )
        root.addWidget(QLabel("Premises (one formula per line)"))
        self.premises = QPlainTextEdit()
        self.premises.setPlaceholderText("P → Q\nP")
        self.premises.setMaximumHeight(120)
        root.addWidget(self.premises)
        root.addWidget(QLabel("Conclusion"))
        self.conclusion = ExpressionEditor("Conclusion, e.g. Q")
        root.addWidget(self.conclusion)

        row = QHBoxLayout()
        self.run_btn = QPushButton("Prove")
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
        conclusion = self.conclusion.text()
        resp = self.engine.resolution(premises, conclusion)
        if not resp.ok:
            self.verdict.setText(resp.message)
            self.verdict.setObjectName("StatusError")
        else:
            data = resp.data
            self.verdict.setText(f"Status: {data.status}")
            self.verdict.setObjectName("StatusOk" if data.valid else "StatusError")
            text = data.explanation + "\n\n" + data.proof_tree
            self.out.setPlainText(text)
            self.history_saved.emit(
                "resolution",
                f"premises={premises}; conclusion={conclusion}",
                data.explanation,
            )
        self.verdict.style().unpolish(self.verdict)
        self.verdict.style().polish(self.verdict)
