"""Общее оформление окон Нетлиста и путь к ресурсам приложения."""

from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "assets"

DARK_STYLE = """
QMainWindow, QDialog, QWidget#checkerOptions {
    background: #171b2b; color: #eef0ff;
}
QLabel, QCheckBox, QGroupBox { color: #e9ebfb; }
QMenuBar, QMenu, QToolBar, QStatusBar {
    background: #222638; color: #eef0ff; spacing: 5px;
}
QMenuBar::item { padding: 6px 10px; }
QMenu::item { padding: 6px 24px; }
QMenu::item:selected, QMenuBar::item:selected { background: #41467b; }
QMenu::item:disabled { color: #848aa3; }
QToolBar { padding: 7px; border-bottom: 1px solid #3a4058; }
QPushButton, QToolBar QToolButton {
    background: #292e42; color: #eef0ff; border: 1px solid #454c66;
    border-radius: 6px; padding: 6px 10px;
}
QPushButton:hover, QToolBar QToolButton:hover { background: #393f59; }
QPushButton:disabled, QToolBar QToolButton:disabled { color: #858ca5; }
QToolBar QToolButton:checked, QPushButton#run_button {
    background: #514bd4; border-color: #8178ff; color: white;
}
QLineEdit, QComboBox, QSpinBox, QPlainTextEdit, QListWidget {
    background: #202537; color: #eef0ff; border: 1px solid #424a63;
    border-radius: 6px; padding: 5px; selection-background-color: #4a478f;
}
QListWidget::item { padding: 4px; }
QListWidget::item:selected { background: #474781; color: white; }
QGroupBox {
    background: #202537; border: 1px solid #424a63; border-radius: 9px;
    margin-top: 12px; padding: 11px 8px 6px; font-weight: 600;
}
QGroupBox::title { subcontrol-origin: margin; left: 12px; padding: 0 5px; }
QWidget#editorSidebar, QWidget#diagnosticsPanel {
    background: #24293a; border: 1px solid #414962; border-radius: 8px;
}
QSplitter::handle { background: #171b2b; }
QScrollArea { border: 0; background: #171b2b; }
"""
