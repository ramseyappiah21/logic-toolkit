"""Application themes (dark / light) – VS Code inspired."""

from __future__ import annotations

DARK = {
    "name": "dark",
    "bg": "#1e1e1e",
    "bg_sidebar": "#252526",
    "bg_elevated": "#2d2d2d",
    "bg_input": "#3c3c3c",
    "bg_hover": "#2a2d2e",
    "bg_active": "#37373d",
    "fg": "#d4d4d4",
    "fg_muted": "#9d9d9d",
    "fg_bright": "#ffffff",
    "accent": "#007acc",
    "accent_hover": "#1c8ad4",
    "success": "#4ec9b0",
    "warning": "#ce9178",
    "error": "#f44747",
    "border": "#3e3e42",
    "selection": "#264f78",
    "scrollbar": "#424242",
}

LIGHT = {
    "name": "light",
    "bg": "#ffffff",
    "bg_sidebar": "#f3f3f3",
    "bg_elevated": "#f8f8f8",
    "bg_input": "#ffffff",
    "bg_hover": "#e8e8e8",
    "bg_active": "#e4e6f1",
    "fg": "#333333",
    "fg_muted": "#6a6a6a",
    "fg_bright": "#000000",
    "accent": "#0078d4",
    "accent_hover": "#106ebe",
    "success": "#107c10",
    "warning": "#9a6700",
    "error": "#c50f1f",
    "border": "#e0e0e0",
    "selection": "#add6ff",
    "scrollbar": "#c1c1c1",
}


def build_stylesheet(theme: dict[str, str]) -> str:
    """Generate a Qt stylesheet from a theme dictionary."""
    t = theme
    return f"""
    QWidget {{
        background-color: {t['bg']};
        color: {t['fg']};
        font-family: 'Segoe UI', 'Cascadia Code', 'Consolas', sans-serif;
        font-size: 13px;
    }}
    QMainWindow, QDialog {{
        background-color: {t['bg']};
    }}
    #Sidebar {{
        background-color: {t['bg_sidebar']};
        border-right: 1px solid {t['border']};
    }}
    #Sidebar QToolButton {{
        background: transparent;
        color: {t['fg']};
        border: none;
        padding: 10px 14px;
        text-align: left;
        border-radius: 4px;
        margin: 2px 8px;
    }}
    #Sidebar QToolButton:hover {{
        background-color: {t['bg_hover']};
    }}
    #Sidebar QToolButton:checked {{
        background-color: {t['bg_active']};
        color: {t['fg_bright']};
        border-left: 2px solid {t['accent']};
    }}
    #TopBar {{
        background-color: {t['bg_sidebar']};
        border-bottom: 1px solid {t['border']};
    }}
    #BrandLabel {{
        color: {t['fg_bright']};
        font-size: 15px;
        font-weight: 600;
        padding: 8px 12px;
    }}
    QLineEdit, QTextEdit, QPlainTextEdit, QSpinBox, QComboBox {{
        background-color: {t['bg_input']};
        color: {t['fg']};
        border: 1px solid {t['border']};
        border-radius: 4px;
        padding: 6px 8px;
        selection-background-color: {t['selection']};
    }}
    QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus, QComboBox:focus {{
        border: 1px solid {t['accent']};
    }}
    QPushButton {{
        background-color: {t['accent']};
        color: #ffffff;
        border: none;
        border-radius: 4px;
        padding: 8px 16px;
        font-weight: 600;
    }}
    QPushButton:hover {{
        background-color: {t['accent_hover']};
    }}
    QPushButton:disabled {{
        background-color: {t['bg_elevated']};
        color: {t['fg_muted']};
    }}
    QPushButton#SecondaryButton {{
        background-color: {t['bg_elevated']};
        color: {t['fg']};
        border: 1px solid {t['border']};
    }}
    QPushButton#SecondaryButton:hover {{
        background-color: {t['bg_hover']};
    }}
    QTableWidget, QTreeWidget, QListWidget {{
        background-color: {t['bg_elevated']};
        alternate-background-color: {t['bg']};
        border: 1px solid {t['border']};
        border-radius: 4px;
        gridline-color: {t['border']};
    }}
    QHeaderView::section {{
        background-color: {t['bg_sidebar']};
        color: {t['fg']};
        border: none;
        border-bottom: 1px solid {t['border']};
        padding: 6px;
        font-weight: 600;
    }}
    QTabWidget::pane {{
        border: 1px solid {t['border']};
        border-radius: 4px;
    }}
    QTabBar::tab {{
        background: {t['bg_sidebar']};
        color: {t['fg_muted']};
        padding: 8px 14px;
        border: none;
        margin-right: 2px;
    }}
    QTabBar::tab:selected {{
        color: {t['fg_bright']};
        border-bottom: 2px solid {t['accent']};
    }}
    QScrollBar:vertical {{
        background: {t['bg']};
        width: 10px;
        margin: 0;
    }}
    QScrollBar::handle:vertical {{
        background: {t['scrollbar']};
        border-radius: 4px;
        min-height: 30px;
    }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0;
    }}
    QLabel#PageTitle {{
        font-size: 22px;
        font-weight: 700;
        color: {t['fg_bright']};
        padding: 4px 0;
    }}
    QLabel#PageSubtitle {{
        color: {t['fg_muted']};
        padding-bottom: 8px;
    }}
    QLabel#StatusOk {{ color: {t['success']}; font-weight: 600; }}
    QLabel#StatusError {{ color: {t['error']}; font-weight: 600; }}
    QLabel#StatusWarn {{ color: {t['warning']}; font-weight: 600; }}
    QFrame#Card {{
        background-color: {t['bg_elevated']};
        border: 1px solid {t['border']};
        border-radius: 8px;
    }}
    QToolTip {{
        background-color: {t['bg_elevated']};
        color: {t['fg']};
        border: 1px solid {t['border']};
        padding: 6px;
    }}
    QProgressBar {{
        border: 1px solid {t['border']};
        border-radius: 4px;
        text-align: center;
        background: {t['bg_input']};
    }}
    QProgressBar::chunk {{
        background-color: {t['accent']};
        border-radius: 3px;
    }}
    QSplitter::handle {{
        background: {t['border']};
    }}
    QGroupBox {{
        border: 1px solid {t['border']};
        border-radius: 6px;
        margin-top: 12px;
        padding-top: 8px;
        font-weight: 600;
    }}
    QGroupBox::title {{
        subcontrol-origin: margin;
        left: 10px;
        padding: 0 4px;
    }}
    """
