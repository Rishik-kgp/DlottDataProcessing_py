"""Headless PySide6 + PyQtGraph smoke tests for PDVMainWindow."""

from __future__ import annotations

import os
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from pytestqt.qtbot import QtBot

from pdv.ui.main_window import PDVMainWindow

EXAMPLES_DIR = Path(__file__).resolve().parents[1] / "Examples"


def test_main_window_initializes_and_interacts(qtbot: QtBot) -> None:
    """Verify Demo Shot startup, parameter updates, theme toggle, and file load."""
    win = PDVMainWindow(auto_load_demo=True)
    qtbot.addWidget(win)
    win.show()
    win.resize(1280, 720)

    assert win.current_shot is not None
    assert win.current_aligned is not None
    assert win.current_stft is not None
    assert win.current_stft.velocity_kms.size > 100

    # Switch to Peak Alg. and verify computation succeeds
    win.alg_combo.setCurrentText("Peak Alg.")
    assert win.current_peaks is not None
    assert win.current_peaks.velocity_kms.size > 20

    # Toggle Time 0 at rise, WCF, and Light/Dark theme
    win.t0_shift_check.setChecked(True)
    win.wcf_combo.setCurrentText("LiF")
    assert win.wcf_value_label.text() == "1.2640"
    win.theme_combo.setCurrentText("Light")
    win.theme_combo.setCurrentText("Dark")

    # Load real oscilloscope file from Examples/
    win.alg_combo.setCurrentText("STFT")
    win.load_scope_file(EXAMPLES_DIR / "103_Ch1.txt")
    assert win.current_shot.shot_id == "103"
    assert win.current_shot.time_raw_s.size == 10000
    assert win.current_stft is not None

    win.close()
