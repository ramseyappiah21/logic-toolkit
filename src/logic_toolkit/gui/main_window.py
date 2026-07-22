"""Main application window – VS Code inspired MVC View + Controller."""

from __future__ import annotations

from PySide6.QtCore import QPropertyAnimation, QEasingCurve, Qt, QTimer
from PySide6.QtGui import QAction, QKeySequence
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QStackedWidget,
    QStatusBar,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from ..database.history import HistoryDatabase
from ..engine.reasoning import ReasoningEngine
from .pages import (
    AboutPage,
    CNFPage,
    DashboardPage,
    EquivalencePage,
    HelpPage,
    HistoryPage,
    PredicatePage,
    ProofPage,
    ResolutionPage,
    SATPage,
    SettingsPage,
    TruthTablePage,
)
from .themes import DARK, LIGHT, build_stylesheet

NAV_ITEMS = [
    ("dashboard", "Dashboard"),
    ("truth_table", "Truth Table"),
    ("equivalence", "Equivalence"),
    ("cnf", "CNF Converter"),
    ("resolution", "Resolution"),
    ("sat", "SAT Solver"),
    ("predicate", "Predicate"),
    ("proof", "Proof Assistant"),
    ("history", "History"),
    ("settings", "Settings"),
    ("help", "Help"),
    ("about", "About"),
]


class MainWindow(QMainWindow):
    """Primary application shell."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Logic Toolkit — Intelligent Logic Verification")
        self.resize(1280, 800)
        self.setMinimumSize(960, 640)

        self.engine = ReasoningEngine()
        self.db = HistoryDatabase()
        self.theme_name = self.db.get_setting("theme", "dark")
        self._nav_buttons: dict[str, QToolButton] = {}
        self._page_index: dict[str, int] = {}

        self._build_ui()
        self._wire_shortcuts()
        self.apply_theme(self.theme_name)
        self.navigate("dashboard")

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------

    def _build_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)
        outer = QHBoxLayout(central)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # Sidebar
        self.sidebar = QFrame()
        self.sidebar.setObjectName("Sidebar")
        self.sidebar.setFixedWidth(200)
        side_layout = QVBoxLayout(self.sidebar)
        side_layout.setContentsMargins(0, 8, 0, 8)
        brand = QLabel("Logic Toolkit")
        brand.setObjectName("BrandLabel")
        side_layout.addWidget(brand)

        for key, label in NAV_ITEMS:
            btn = QToolButton()
            btn.setText(label)
            btn.setCheckable(True)
            btn.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextOnly)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setMinimumHeight(36)
            btn.clicked.connect(lambda checked=False, k=key: self.navigate(k))
            side_layout.addWidget(btn)
            self._nav_buttons[key] = btn
        side_layout.addStretch()
        outer.addWidget(self.sidebar)

        # Main column
        main_col = QVBoxLayout()
        main_col.setContentsMargins(0, 0, 0, 0)
        main_col.setSpacing(0)

        top = QFrame()
        top.setObjectName("TopBar")
        top.setFixedHeight(48)
        top_l = QHBoxLayout(top)
        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("Search modules & history…")
        self.search_box.setClearButtonEnabled(True)
        self.search_box.returnPressed.connect(self._global_search)
        top_l.addWidget(self.search_box, stretch=1)
        self.theme_btn = QToolButton()
        self.theme_btn.setText("Theme")
        self.theme_btn.setToolTip("Toggle light/dark theme (Ctrl+L)")
        self.theme_btn.clicked.connect(self.toggle_theme)
        top_l.addWidget(self.theme_btn)
        main_col.addWidget(top)

        self.progress = QProgressBar()
        self.progress.setFixedHeight(3)
        self.progress.setTextVisible(False)
        self.progress.setRange(0, 0)
        self.progress.hide()
        main_col.addWidget(self.progress)

        self.stack = QStackedWidget()
        main_col.addWidget(self.stack, stretch=1)

        # Pages
        self.dashboard = DashboardPage()
        self.dashboard.navigate.connect(self.navigate)
        self.truth_page = TruthTablePage(self.engine)
        self.equiv_page = EquivalencePage(self.engine)
        self.cnf_page = CNFPage(self.engine)
        self.res_page = ResolutionPage(self.engine)
        self.sat_page = SATPage(self.engine)
        self.pred_page = PredicatePage(self.engine)
        self.proof_page = ProofPage(self.engine)
        self.history_page = HistoryPage(self.db)
        self.settings_page = SettingsPage(self.db)
        self.settings_page.theme_changed.connect(self.apply_theme)
        self.help_page = HelpPage()
        self.about_page = AboutPage()

        pages = [
            ("dashboard", self.dashboard),
            ("truth_table", self.truth_page),
            ("equivalence", self.equiv_page),
            ("cnf", self.cnf_page),
            ("resolution", self.res_page),
            ("sat", self.sat_page),
            ("predicate", self.pred_page),
            ("proof", self.proof_page),
            ("history", self.history_page),
            ("settings", self.settings_page),
            ("help", self.help_page),
            ("about", self.about_page),
        ]
        for key, page in pages:
            idx = self.stack.addWidget(page)
            self._page_index[key] = idx

        for page in (
            self.truth_page,
            self.equiv_page,
            self.cnf_page,
            self.res_page,
            self.sat_page,
            self.pred_page,
            self.proof_page,
        ):
            page.history_saved.connect(self._save_history)

        outer.addLayout(main_col, stretch=1)

        status = QStatusBar()
        self.setStatusBar(status)
        status.showMessage("Ready — CE 474 Logic Toolkit")

    def _wire_shortcuts(self) -> None:
        mapping = [
            ("Ctrl+1", "dashboard"),
            ("Ctrl+2", "truth_table"),
            ("Ctrl+3", "equivalence"),
            ("Ctrl+4", "cnf"),
            ("Ctrl+5", "resolution"),
            ("Ctrl+6", "sat"),
            ("Ctrl+7", "predicate"),
            ("Ctrl+8", "proof"),
            ("Ctrl+H", "history"),
            ("Ctrl+,", "settings"),
            ("F1", "help"),
        ]
        for seq, key in mapping:
            act = QAction(self)
            act.setShortcut(QKeySequence(seq))
            act.triggered.connect(lambda _=False, k=key: self.navigate(k))
            self.addAction(act)

        theme_act = QAction(self)
        theme_act.setShortcut(QKeySequence("Ctrl+L"))
        theme_act.triggered.connect(self.toggle_theme)
        self.addAction(theme_act)

    # ------------------------------------------------------------------
    # Navigation / theme
    # ------------------------------------------------------------------

    def navigate(self, key: str) -> None:
        if key not in self._page_index:
            return
        self._flash_progress()
        self.stack.setCurrentIndex(self._page_index[key])
        for k, btn in self._nav_buttons.items():
            btn.setChecked(k == key)
        if key == "history":
            self.history_page.refresh()
        if key == "settings":
            self.settings_page.reload_recent()
        # Subtle fade-like width animation on sidebar accent
        if self.db.get_setting("animations", "1") == "1":
            anim = QPropertyAnimation(self.sidebar, b"minimumWidth")
            anim.setDuration(120)
            anim.setStartValue(190)
            anim.setEndValue(200)
            anim.setEasingCurve(QEasingCurve.Type.OutCubic)
            anim.start()
            self._nav_anim = anim  # keep reference
        self.statusBar().showMessage(f"Opened: {dict(NAV_ITEMS).get(key, key)}")

    def apply_theme(self, name: str) -> None:
        self.theme_name = name.lower()
        theme = DARK if self.theme_name == "dark" else LIGHT
        self.setStyleSheet(build_stylesheet(theme))
        self.db.set_setting("theme", self.theme_name)
        dark = self.theme_name == "dark"
        for page in (
            self.truth_page,
            self.equiv_page,
            self.cnf_page,
            self.res_page,
            self.sat_page,
            self.proof_page,
        ):
            if hasattr(page, "editor"):
                page.editor.set_dark(dark)
            if hasattr(page, "a"):
                page.a.set_dark(dark)
            if hasattr(page, "b"):
                page.b.set_dark(dark)
            if hasattr(page, "conclusion"):
                page.conclusion.set_dark(dark)
            if hasattr(page, "goal"):
                page.goal.set_dark(dark)

    def toggle_theme(self) -> None:
        self.apply_theme("light" if self.theme_name == "dark" else "dark")

    def _flash_progress(self) -> None:
        self.progress.show()
        QTimer.singleShot(400, self.progress.hide)

    def _save_history(self, module: str, input_text: str, output_text: str) -> None:
        if self.db.get_setting("auto_save", "1") != "1":
            return
        self.db.add_history(module, input_text, output_text)

    def _global_search(self) -> None:
        q = self.search_box.text().strip().lower()
        if not q:
            return
        # Jump to matching nav item or history search
        for key, label in NAV_ITEMS:
            if q in key or q in label.lower():
                self.navigate(key)
                return
        self.navigate("history")
        self.history_page.search.setText(self.search_box.text().strip())
        self.history_page.do_search()
