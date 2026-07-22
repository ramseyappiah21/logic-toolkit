"""Predicate Logic Translator page."""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from ...engine.reasoning import ReasoningEngine
from ..widgets.common import PageHeader, ResultPane


class PredicatePage(QWidget):
    history_saved = Signal(str, str, str)

    def __init__(self, engine: ReasoningEngine, parent=None) -> None:
        super().__init__(parent)
        self.engine = engine
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.addWidget(
            PageHeader(
                "Predicate Logic Translator",
                "Translate English into first-order logic. Edit the formula before confirming.",
            )
        )
        root.addWidget(QLabel("English sentence"))
        self.english = QLineEdit()
        self.english.setPlaceholderText("Every student passed Logic.")
        root.addWidget(self.english)

        row = QHBoxLayout()
        self.translate_btn = QPushButton("Translate")
        self.confirm_btn = QPushButton("Confirm")
        self.confirm_btn.setObjectName("SecondaryButton")
        self.confirm_btn.setEnabled(False)
        row.addWidget(self.translate_btn)
        row.addWidget(self.confirm_btn)
        row.addStretch()
        root.addLayout(row)

        root.addWidget(QLabel("Predicate logic (editable)"))
        self.formula = QLineEdit()
        root.addWidget(self.formula)
        self.out = ResultPane()
        root.addWidget(self.out, stretch=1)

        self.translate_btn.clicked.connect(self.translate)
        self.confirm_btn.clicked.connect(self.confirm)
        self._pending = None

    def translate(self) -> None:
        resp = self.engine.predicate(self.english.text())
        if not resp.ok:
            self.out.setPlainText(resp.message)
            return
        data = resp.data
        self._pending = data
        self.formula.setText(data.formula)
        self.confirm_btn.setEnabled(True)
        notes = "\n".join(f"• {n}" for n in data.notes)
        self.out.setPlainText(data.explanation + ("\n\n" + notes if notes else ""))

    def confirm(self) -> None:
        formula = self.formula.text().strip()
        english = self.english.text().strip()
        msg = f"Confirmed translation:\n{english}\n↓\n{formula}"
        self.out.setPlainText(msg)
        self.history_saved.emit("predicate", english, formula)
        self.confirm_btn.setEnabled(False)
