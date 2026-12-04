"""High-contrast Dark and Light QSS themes and PyQtGraph color palettes."""

from __future__ import annotations

from typing import Literal

from PySide6.QtWidgets import QWidget

ThemeMode = Literal["dark", "light"]

DARK_QSS = """
QMainWindow, QWidget {
    background-color: #16181d;
    color: #e6e9ef;
    font-family: "Segoe UI", "Inter", sans-serif;
    font-size: 13px;
}
QScrollArea {
    border: none;
    background-color: #1b1e25;
}
QGroupBox {
    background-color: #1f232b;
    border: 1px solid #303642;
    border-radius: 6px;
    margin-top: 12px;
    padding: 10px 8px 8px 8px;
    font-weight: 600;
    color: #cfd6e3;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 4px;
    color: #8ab4f8;
}
QLabel {
    background-color: transparent;
    color: #dfe4ed;
}
QPushButton {
    background-color: #29303d;
    color: #f0f3f8;
    border: 1px solid #3d4657;
    border-radius: 5px;
    padding: 6px 10px;
    font-weight: 500;
}
QPushButton:hover {
    background-color: #354052;
    border-color: #5b8def;
}
QPushButton:pressed {
    background-color: #232a36;
}
QPushButton#primaryButton {
    background-color: #2563eb;
    color: #ffffff;
    border: 1px solid #3b82f6;
    font-weight: 600;
}
QPushButton#primaryButton:hover {
    background-color: #1d4ed8;
}
QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox {
    background-color: #111318;
    color: #f3f6fb;
    border: 1px solid #3a4150;
    border-radius: 4px;
    padding: 4px 6px;
    selection-background-color: #2563eb;
    selection-color: #ffffff;
}
QComboBox QAbstractItemView {
    background-color: #181b22;
    color: #f3f6fb;
    selection-background-color: #2563eb;
    selection-color: #ffffff;
}
QCheckBox {
    spacing: 6px;
    color: #e6e9ef;
}
QStatusBar {
    background-color: #111318;
    color: #cbd5e1;
    border-top: 1px solid #2b303b;
}
QProgressBar {
    background-color: #232833;
    border: 1px solid #3a4150;
    border-radius: 4px;
    text-align: center;
    color: #f3f6fb;
}
QProgressBar::chunk {
    background-color: #3b82f6;
    border-radius: 3px;
}
"""

LIGHT_QSS = """
QMainWindow, QWidget {
    background-color: #f4f6f9;
    color: #111827;
    font-family: "Segoe UI", "Inter", sans-serif;
    font-size: 13px;
}
QScrollArea {
    border: none;
    background-color: #eef1f5;
}
QGroupBox {
    background-color: #ffffff;
    border: 1px solid #d1d5db;
    border-radius: 6px;
    margin-top: 12px;
    padding: 10px 8px 8px 8px;
    font-weight: 600;
    color: #1f2937;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 4px;
    color: #1d4ed8;
}
QLabel {
    background-color: transparent;
    color: #111827;
}
QPushButton {
    background-color: #ffffff;
    color: #111827;
    border: 1px solid #cbd5e1;
    border-radius: 5px;
    padding: 6px 10px;
    font-weight: 500;
}
QPushButton:hover {
    background-color: #f1f5f9;
    border-color: #2563eb;
}
QPushButton:pressed {
    background-color: #e2e8f0;
}
QPushButton#primaryButton {
    background-color: #2563eb;
    color: #ffffff;
    border: 1px solid #1d4ed8;
    font-weight: 600;
}
QPushButton#primaryButton:hover {
    background-color: #1d4ed8;
}
QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox {
    background-color: #ffffff;
    color: #111827;
    border: 1px solid #cbd5e1;
    border-radius: 4px;
    padding: 4px 6px;
    selection-background-color: #2563eb;
    selection-color: #ffffff;
}
QComboBox QAbstractItemView {
    background-color: #ffffff;
    color: #111827;
    selection-background-color: #2563eb;
    selection-color: #ffffff;
}
QCheckBox {
    spacing: 6px;
    color: #111827;
}
QStatusBar {
    background-color: #e5e7eb;
    color: #1f2937;
    border-top: 1px solid #d1d5db;
}
QProgressBar {
    background-color: #e5e7eb;
    border: 1px solid #cbd5e1;
    border-radius: 4px;
    text-align: center;
    color: #111827;
}
QProgressBar::chunk {
    background-color: #2563eb;
    border-radius: 3px;
}
"""


def apply_theme(widget: QWidget, mode: ThemeMode) -> None:
    """Apply high-contrast Dark or Light QSS stylesheet to a Qt widget tree.

    Parameters
    ----------
    widget : QWidget
        Root widget (typically :class:`PDVMainWindow`) to style.
    mode : {"dark", "light"}
        Target color theme.
    """
    widget.setStyleSheet(DARK_QSS if mode == "dark" else LIGHT_QSS)


def get_plot_colors(mode: ThemeMode) -> dict[str, str]:
    """Return PyQtGraph background, foreground, and trace hex colors for a theme.

    Parameters
    ----------
    mode : {"dark", "light"}
        Active UI theme mode.

    Returns
    -------
    dict[str, str]
        Color palette dictionary for canvas styling.
    """
    if mode == "dark":
        return {
            "background": "#111318",
            "foreground": "#dbe2ee",
            "grid": "#394150",
            "ch1": "#60a5fa",
            "ch2": "#34d399",
            "ch4": "#fbbf24",
            "trig": "#a78bfa",
            "lineout": "#f97316",
            "velocity": "#38bdf8",
            "truth": "#f43f5e",
            "t0": "#facc15",
            "peaks": "#fb7185",
        }
    return {
        "background": "#ffffff",
        "foreground": "#1f2937",
        "grid": "#cbd5e1",
        "ch1": "#1d4ed8",
        "ch2": "#059669",
        "ch4": "#d97706",
        "trig": "#7c3aed",
        "lineout": "#ef4444",
        "velocity": "#0284c7",
        "truth": "#be123c",
        "t0": "#ca8a04",
        "peaks": "#e11d48",
    }
