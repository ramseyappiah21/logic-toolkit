"""Truth Table page."""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from ...engine.reasoning import ReasoningEngine
from ...utils.export import export_csv, truth_table_pdf
from ..widgets.common import ExpressionEditor, PageHeader, ResultPane


class TruthTablePage(QWidget):
    history_saved = Signal(str, str, str)

    def __init__(self, engine: ReasoningEngine, parent=None) -> None:
        super().__init__(parent)
        self.engine = engine
        self._last = None

        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.addWidget(
            PageHeader(
                "Truth Table Generator",
                "Enter a propositional formula. Operators: ¬ ∧ ∨ ⊕ → ↔ (ASCII: ~ & | ^ -> <->).",
            )
        )

        self.editor = ExpressionEditor()
        root.addWidget(self.editor)

        row = QHBoxLayout()
        self.run_btn = QPushButton("Generate Truth Table")
        self.run_btn.setShortcut("Ctrl+Return")
        self.run_btn.setToolTip("Generate truth table (Ctrl+Enter)")
        self.csv_btn = QPushButton("Export CSV")
        self.csv_btn.setObjectName("SecondaryButton")
        self.pdf_btn = QPushButton("Export PDF")
        self.pdf_btn.setObjectName("SecondaryButton")
        self.csv_btn.setEnabled(False)
        self.pdf_btn.setEnabled(False)
        row.addWidget(self.run_btn)
        row.addWidget(self.csv_btn)
        row.addWidget(self.pdf_btn)
        row.addStretch()
        root.addLayout(row)

        self.class_label = QLabel("")
        root.addWidget(self.class_label)

        self.table = QTableWidget()
        self.table.setAlternatingRowColors(True)
        root.addWidget(self.table, stretch=2)

        self.explain = ResultPane()
        root.addWidget(self.explain, stretch=1)

        self.run_btn.clicked.connect(self.run)
        self.csv_btn.clicked.connect(self.export_csv)
        self.pdf_btn.clicked.connect(self.export_pdf)

    def run(self) -> None:
        formula = self.editor.text()
        resp = self.engine.truth_table(formula)
        if not resp.ok:
            self.class_label.setText(resp.message)
            self.class_label.setObjectName("StatusError")
            self.class_label.style().unpolish(self.class_label)
            self.class_label.style().polish(self.class_label)
            return
        data = resp.data
        self._last = data
        cls = data.classification.upper()
        color_map = {
            "TAUTOLOGY": "StatusOk",
            "CONTRADICTION": "StatusError",
            "CONTINGENCY": "StatusWarn",
        }
        self.class_label.setText(f"Classification: {cls}")
        self.class_label.setObjectName(color_map.get(cls, "StatusOk"))
        self.class_label.style().unpolish(self.class_label)
        self.class_label.style().polish(self.class_label)

        headers = data.variables + [data.formula]
        self.table.clear()
        self.table.setColumnCount(len(headers))
        self.table.setRowCount(len(data.rows))
        self.table.setHorizontalHeaderLabels(headers)
        for r, row in enumerate(data.rows):
            for c, var in enumerate(data.variables):
                self.table.setItem(r, c, QTableWidgetItem("T" if row[var] else "F"))
            self.table.setItem(
                r, len(data.variables), QTableWidgetItem("T" if row["result"] else "F")
            )
        self.table.resizeColumnsToContents()
        self.explain.setPlainText(data.explanation)
        self.csv_btn.setEnabled(True)
        self.pdf_btn.setEnabled(True)
        self.history_saved.emit("truth_table", formula, data.explanation)

    def export_csv(self) -> None:
        if not self._last:
            return
        path, _ = QFileDialog.getSaveFileName(self, "Export CSV", "truth_table.csv", "CSV (*.csv)")
        if path:
            export_csv(self._last, path)

    def export_pdf(self) -> None:
        if not self._last:
            return
        path, _ = QFileDialog.getSaveFileName(self, "Export PDF", "truth_table.pdf", "PDF (*.pdf)")
        if path:
            truth_table_pdf(self._last, path)
