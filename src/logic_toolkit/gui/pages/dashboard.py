"""Dashboard page."""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QGridLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from ..widgets.common import PageHeader

MODULES = [
    ("Truth Table", "truth_table", "Generate complete truth tables and classify formulas."),
    ("Equivalence", "equivalence", "Check whether two formulas are logically equivalent."),
    ("CNF Converter", "cnf", "Convert formulas to CNF/DNF with transformation steps."),
    ("Resolution", "resolution", "Prove validity via resolution refutation."),
    ("SAT Solver", "sat", "Decide SAT/UNSAT with DPLL (optional Z3/MiniSAT)."),
    ("Predicate", "predicate", "Translate English sentences into FOL."),
    ("Proof Assistant", "proof", "Direct, contradiction, contrapositive, and ND proofs."),
    ("History", "history", "Browse saved computations and recent files."),
]


class DashboardPage(QWidget):
    navigate = Signal(str)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.addWidget(
            PageHeader(
                "Intelligent Logic Verification Toolkit",
                "Automated reasoning for propositional and predicate logic — "
                "UMaT CE 474 Logic of Computer Science.",
            )
        )

        grid = QGridLayout()
        grid.setSpacing(12)
        for i, (title, key, desc) in enumerate(MODULES):
            card = QWidget()
            card.setObjectName("Card")
            card.setMinimumHeight(110)
            cl = QVBoxLayout(card)
            t = QLabel(title)
            t.setStyleSheet("font-size: 15px; font-weight: 700;")
            d = QLabel(desc)
            d.setObjectName("PageSubtitle")
            d.setWordWrap(True)
            btn = QPushButton("Open")
            btn.setCursor(btn.cursor())
            btn.clicked.connect(lambda _=False, k=key: self.navigate.emit(k))
            cl.addWidget(t)
            cl.addWidget(d)
            cl.addStretch()
            cl.addWidget(btn)
            grid.addWidget(card, i // 2, i % 2)
        root.addLayout(grid)
        root.addStretch()
