"""Basic GUI smoke tests (requires display / offscreen)."""

import os

import pytest

# Prefer offscreen for CI / headless
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

pytest.importorskip("PySide6")


@pytest.fixture
def app(qtbot):
    from PySide6.QtWidgets import QApplication
    import sys

    application = QApplication.instance() or QApplication(sys.argv)
    return application


def test_main_window_starts(qtbot, app):
    from logic_toolkit.gui.main_window import MainWindow

    window = MainWindow()
    qtbot.addWidget(window)
    window.show()
    assert window.stack.count() == 12
    window.navigate("truth_table")
    assert window.stack.currentIndex() == window._page_index["truth_table"]


def test_truth_table_page_run(qtbot, app):
    from logic_toolkit.engine.reasoning import ReasoningEngine
    from logic_toolkit.gui.pages.truth_table_page import TruthTablePage

    page = TruthTablePage(ReasoningEngine())
    qtbot.addWidget(page)
    page.editor.set_text("P ∨ ¬P")
    page.run()
    assert "TAUTOLOGY" in page.class_label.text().upper()
