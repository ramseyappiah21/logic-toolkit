"""History, Settings, Help, About pages."""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from ...database.history import HistoryDatabase
from ..widgets.common import PageHeader, ResultPane


class HistoryPage(QWidget):
    def __init__(self, db: HistoryDatabase, parent=None) -> None:
        super().__init__(parent)
        self.db = db
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.addWidget(PageHeader("History", "Saved computations and recent activity."))

        search_row = QHBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText("Search history…")
        self.search_btn = QPushButton("Search")
        self.refresh_btn = QPushButton("Refresh")
        self.refresh_btn.setObjectName("SecondaryButton")
        self.clear_btn = QPushButton("Clear All")
        self.clear_btn.setObjectName("SecondaryButton")
        search_row.addWidget(self.search)
        search_row.addWidget(self.search_btn)
        search_row.addWidget(self.refresh_btn)
        search_row.addWidget(self.clear_btn)
        root.addLayout(search_row)

        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["ID", "Module", "Input", "When"])
        self.table.setAlternatingRowColors(True)
        root.addWidget(self.table, stretch=2)
        self.detail = ResultPane()
        root.addWidget(self.detail, stretch=1)

        self.search_btn.clicked.connect(self.do_search)
        self.refresh_btn.clicked.connect(self.refresh)
        self.clear_btn.clicked.connect(self.clear)
        self.table.itemSelectionChanged.connect(self.show_detail)
        self._entries = []
        self.refresh()

    def refresh(self) -> None:
        self._entries = self.db.list_history(200)
        self._fill(self._entries)

    def do_search(self) -> None:
        q = self.search.text().strip()
        self._entries = self.db.search_history(q) if q else self.db.list_history(200)
        self._fill(self._entries)

    def _fill(self, entries) -> None:
        self.table.setRowCount(len(entries))
        for i, e in enumerate(entries):
            self.table.setItem(i, 0, QTableWidgetItem(str(e.id)))
            self.table.setItem(i, 1, QTableWidgetItem(e.module))
            self.table.setItem(i, 2, QTableWidgetItem(e.input_text[:80]))
            self.table.setItem(i, 3, QTableWidgetItem(e.created_at))
        self.table.resizeColumnsToContents()

    def show_detail(self) -> None:
        rows = self.table.selectionModel().selectedRows()
        if not rows:
            return
        idx = rows[0].row()
        if 0 <= idx < len(self._entries):
            e = self._entries[idx]
            self.detail.setPlainText(
                f"Module: {e.module}\nWhen: {e.created_at}\n\n"
                f"Input:\n{e.input_text}\n\nOutput:\n{e.output_text}"
            )

    def clear(self) -> None:
        self.db.clear_history()
        self.refresh()
        self.detail.clear()


class SettingsPage(QWidget):
    theme_changed = Signal(str)

    def __init__(self, db: HistoryDatabase, parent=None) -> None:
        super().__init__(parent)
        self.db = db
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.addWidget(PageHeader("Settings", "Appearance and behaviour preferences."))

        form = QFormLayout()
        self.theme = QComboBox()
        self.theme.addItems(["Dark", "Light"])
        saved = db.get_setting("theme", "Dark")
        self.theme.setCurrentText(saved.capitalize() if saved else "Dark")
        form.addRow("Theme", self.theme)

        self.animations = QCheckBox("Enable UI animations")
        self.animations.setChecked(db.get_setting("animations", "1") == "1")
        form.addRow("", self.animations)

        self.auto_save = QCheckBox("Auto-save history")
        self.auto_save.setChecked(db.get_setting("auto_save", "1") == "1")
        form.addRow("", self.auto_save)
        root.addLayout(form)

        save = QPushButton("Save Settings")
        save.clicked.connect(self.save)
        root.addWidget(save)
        root.addStretch()

        recent = QLabel("Recent files")
        recent.setStyleSheet("font-weight: 700; margin-top: 12px;")
        root.addWidget(recent)
        self.recent_list = ResultPane()
        root.addWidget(self.recent_list)
        self.reload_recent()

    def save(self) -> None:
        theme = self.theme.currentText()
        self.db.set_setting("theme", theme.lower())
        self.db.set_setting("animations", "1" if self.animations.isChecked() else "0")
        self.db.set_setting("auto_save", "1" if self.auto_save.isChecked() else "0")
        self.theme_changed.emit(theme.lower())

    def reload_recent(self) -> None:
        files = self.db.list_recent_files()
        self.recent_list.setPlainText("\n".join(files) if files else "(none yet)")


class HelpPage(QWidget):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.addWidget(PageHeader("Help", "Keyboard shortcuts and operator reference."))
        browser = QTextBrowser()
        browser.setOpenExternalLinks(True)
        browser.setHtml(
            """
            <h3>Operators</h3>
            <ul>
              <li><b>NOT</b>: ¬  ~  !  not</li>
              <li><b>AND</b>: ∧  &amp;  and</li>
              <li><b>OR</b>: ∨  |  or</li>
              <li><b>XOR</b>: ⊕  ^  xor</li>
              <li><b>Implies</b>: →  -&gt;  =&gt;</li>
              <li><b>Iff</b>: ↔  &lt;-&gt;  &lt;=&gt;</li>
            </ul>
            <h3>Keyboard shortcuts</h3>
            <ul>
              <li><b>Ctrl+Enter</b> — Run current module</li>
              <li><b>Ctrl+1…9</b> — Jump to module pages</li>
              <li><b>Ctrl+,</b> — Settings</li>
              <li><b>Ctrl+H</b> — History</li>
              <li><b>F1</b> — Help</li>
              <li><b>Ctrl+L</b> — Toggle light/dark theme</li>
            </ul>
            <h3>Examples</h3>
            <p>Truth table: <code>(P → Q) ∧ P</code></p>
            <p>Equivalence: <code>P → Q</code> vs <code>¬P ∨ Q</code></p>
            <p>Resolution: premises <code>P → Q</code>, <code>P</code>; conclusion <code>Q</code></p>
            <p>Predicate: <i>Every student passed Logic.</i></p>
            """
        )
        root.addWidget(browser)


class AboutPage(QWidget):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.addWidget(
            PageHeader(
                "About",
                "Intelligent Logic Verification and Automated Reasoning Toolkit",
            )
        )
        body = QLabel(
            "Final-year / CE 474 Group Project 2 style deliverable.\n\n"
            "Architecture: MVC (GUI → Parser → Validator → AST → Reasoning Engine → Modules).\n"
            "Stack: Python 3.12+, PySide6, SymPy-compatible algorithms, SQLite, pytest.\n\n"
            "Modules: Truth Table · Equivalence · CNF · Resolution · SAT · Predicate · Proof.\n\n"
            "Version 1.0.0"
        )
        body.setWordWrap(True)
        root.addWidget(body)
        root.addStretch()
