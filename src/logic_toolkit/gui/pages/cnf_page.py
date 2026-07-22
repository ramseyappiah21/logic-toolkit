"""CNF Converter page."""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from ...engine.reasoning import ReasoningEngine
from ..widgets.common import ExpressionEditor, PageHeader, ResultPane


class CNFPage(QWidget):
    history_saved = Signal(str, str, str)

    def __init__(self, engine: ReasoningEngine, parent=None) -> None:
        super().__init__(parent)
        self.engine = engine
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.addWidget(
            PageHeader(
                "CNF / DNF Converter",
                "Shows every transformation step from the input formula to CNF (and DNF).",
            )
        )
        self.editor = ExpressionEditor()
        root.addWidget(self.editor)
        row = QHBoxLayout()
        self.run_btn = QPushButton("Convert")
        self.run_btn.setShortcut("Ctrl+Return")
        row.addWidget(self.run_btn)
        row.addStretch()
        root.addLayout(row)

        self.cnf_label = QLabel("")
        self.dnf_label = QLabel("")
        root.addWidget(self.cnf_label)
        root.addWidget(self.dnf_label)

        self.steps = QTreeWidget()
        self.steps.setHeaderLabels(["Step", "Before → After"])
        root.addWidget(self.steps, stretch=2)
        self.out = ResultPane()
        root.addWidget(self.out, stretch=1)
        self.run_btn.clicked.connect(self.run)

    def run(self) -> None:
        formula = self.editor.text()
        resp = self.engine.cnf(formula)
        if not resp.ok:
            self.cnf_label.setText(resp.message)
            self.cnf_label.setObjectName("StatusError")
            self.cnf_label.style().unpolish(self.cnf_label)
            self.cnf_label.style().polish(self.cnf_label)
            return
        data = resp.data
        self.cnf_label.setText(f"CNF: {data.cnf}")
        self.cnf_label.setObjectName("StatusOk")
        self.dnf_label.setText(f"DNF: {data.dnf}")
        self.steps.clear()
        for i, step in enumerate(data.steps, 1):
            item = QTreeWidgetItem(
                [f"{i}. {step.description}", f"{step.before}  ↓  {step.after}"]
            )
            self.steps.addTopLevelItem(item)
        self.steps.resizeColumnToContents(0)
        self.out.setPlainText(data.explanation)
        self.history_saved.emit("cnf", formula, data.explanation)
        self.cnf_label.style().unpolish(self.cnf_label)
        self.cnf_label.style().polish(self.cnf_label)
