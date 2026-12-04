"""Main PySide6 desktop window for v0.1 PDV analysis."""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
    QFileDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QSplitter,
    QVBoxLayout,
    QWidget,
)

from pdv.dsp.models import (
    AlignedShot,
    Float1D,
    PeakAlgResult,
    RawShot,
    STFTConfig,
    STFTResult,
)
from pdv.dsp.peaks import compute_peak_alg_velocity
from pdv.dsp.stft import compute_stft_velocity
from pdv.dsp.timing import (
    align_trigger_time,
    estimate_baseline_f0_hz,
    find_signal_onset_idx,
)
from pdv.io.config import (
    DEFAULT_WINDOW_CORRECTIONS,
    load_timing_params,
    load_window_corrections,
)
from pdv.io.demo import generate_demo_shot
from pdv.io.tektronix import load_tektronix_shot
from pdv.ui.canvas import PDVCanvasWidget
from pdv.ui.theme import ThemeMode, apply_theme


def _locate_savedata_dir() -> Path | None:
    """Return ``SaveData`` directory if present in CWD or repo root."""
    candidates = [
        Path.cwd() / "SaveData",
        Path(__file__).resolve().parents[3] / "SaveData",
    ]
    for cand in candidates:
        if cand.is_dir():
            return cand
    return None


class PDVMainWindow(QMainWindow):
    """Responsive PySide6 + PyQtGraph main window for PDV velocity analysis.

    Parameters
    ----------
    auto_load_demo : bool, optional
        If ``True`` (default), automatically generates and processes the
        built-in Demo Shot at startup for immediate interaction.
    parent : QWidget | None, optional
        Optional parent widget.
    """

    def __init__(
        self,
        *,
        auto_load_demo: bool = True,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Dlott PDV Processor — v0.1")
        self.resize(1320, 820)
        self.setMinimumSize(920, 620)

        self.current_shot: RawShot | None = None
        self.current_aligned: AlignedShot | None = None
        self.current_stft: STFTResult | None = None
        self.current_peaks: PeakAlgResult | None = None
        self.demo_truth_kms: Float1D | None = None

        self._wcf_table = self._load_wcf_table()
        self._default_trig_offset_ns = self._load_default_trig_offset()
        self._theme_mode: ThemeMode = "dark"

        self._build_ui()
        apply_theme(self, self._theme_mode)
        self._canvas.apply_theme(self._theme_mode)

        if auto_load_demo:
            self.load_demo_shot()

    def _load_wcf_table(self) -> dict[str, float]:
        save_dir = _locate_savedata_dir()
        if save_dir is not None:
            wcf_path = save_dir / "WindowCorrectionDB.txt"
            if wcf_path.is_file():
                try:
                    return load_window_corrections(wcf_path)
                except ValueError:
                    pass
        return dict(DEFAULT_WINDOW_CORRECTIONS)

    def _load_default_trig_offset(self) -> float:
        save_dir = _locate_savedata_dir()
        if save_dir is not None:
            tp_path = save_dir / "PDVTimingParams.txt"
            if tp_path.is_file():
                try:
                    return load_timing_params(tp_path).trig_offset_ns
                except ValueError:
                    pass
        return 33.0

    def _build_ui(self) -> None:
        splitter = QSplitter(Qt.Orientation.Horizontal, self)
        self.setCentralWidget(splitter)

        # Left scrollable sidebar
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setMinimumWidth(310)
        scroll.setMaximumWidth(420)

        sidebar = QWidget()
        side_layout = QVBoxLayout(sidebar)
        side_layout.setContentsMargins(10, 10, 10, 10)
        side_layout.setSpacing(8)

        # 1. Data Source group
        src_group = QGroupBox("Data Source")
        src_layout = QVBoxLayout(src_group)
        btn_row = QHBoxLayout()
        self.load_file_btn = QPushButton("Load Scope File...")
        self.load_demo_btn = QPushButton("Load Demo Shot")
        btn_row.addWidget(self.load_file_btn)
        btn_row.addWidget(self.load_demo_btn)
        src_layout.addLayout(btn_row)
        self.shot_info_label = QLabel("No shot loaded")
        self.shot_info_label.setWordWrap(True)
        src_layout.addWidget(self.shot_info_label)
        side_layout.addWidget(src_group)

        # 2. Timing & Alignment group
        time_group = QGroupBox("Timing & Alignment")
        time_form = QFormLayout(time_group)
        self.trig_offset_spin = QDoubleSpinBox()
        self.trig_offset_spin.setRange(-500.0, 500.0)
        self.trig_offset_spin.setDecimals(2)
        self.trig_offset_spin.setValue(self._default_trig_offset_ns)
        self.t0_shift_check = QCheckBox("Time 0 at rise")
        self.legacy_trig_check = QCheckBox("Legacy 90% trigger bug")
        time_form.addRow("Scope Offset (ns):", self.trig_offset_spin)
        time_form.addRow(self.t0_shift_check)
        time_form.addRow(self.legacy_trig_check)
        side_layout.addWidget(time_group)

        # 3. Analysis & STFT Parameters group
        dsp_group = QGroupBox("Analysis & STFT Tuning")
        dsp_form = QFormLayout(dsp_group)
        self.alg_combo = QComboBox()
        self.alg_combo.addItems(["STFT", "Peak Alg."])
        self.window_ns_spin = QDoubleSpinBox()
        self.window_ns_spin.setRange(0.2, 50.0)
        self.window_ns_spin.setDecimals(2)
        self.window_ns_spin.setSingleStep(0.5)
        self.window_ns_spin.setValue(5.0)

        self.overlap_pct_spin = QDoubleSpinBox()
        self.overlap_pct_spin.setRange(0.0, 99.5)
        self.overlap_pct_spin.setDecimals(1)
        self.overlap_pct_spin.setSingleStep(1.0)
        self.overlap_pct_spin.setValue(98.4)

        self.zero_pad_spin = QSpinBox()
        self.zero_pad_spin.setRange(1, 32)
        self.zero_pad_spin.setValue(10)

        self.cutoff_vel_spin = QDoubleSpinBox()
        self.cutoff_vel_spin.setRange(0.0, 20.0)
        self.cutoff_vel_spin.setDecimals(3)
        self.cutoff_vel_spin.setSingleStep(0.05)
        self.cutoff_vel_spin.setValue(0.0)

        self.peak_thresh_spin = QDoubleSpinBox()
        self.peak_thresh_spin.setRange(0.5, 50.0)
        self.peak_thresh_spin.setDecimals(1)
        self.peak_thresh_spin.setValue(5.0)

        dsp_form.addRow("Algorithm:", self.alg_combo)
        dsp_form.addRow("Window Width (ns):", self.window_ns_spin)
        dsp_form.addRow("Overlap (%):", self.overlap_pct_spin)
        dsp_form.addRow("Zero-Pad Factor:", self.zero_pad_spin)
        dsp_form.addRow("Cutoff Vel (km/s):", self.cutoff_vel_spin)
        dsp_form.addRow("Peak Thresh (x RMS):", self.peak_thresh_spin)
        side_layout.addWidget(dsp_group)

        # 4. Optics & Window Correction group
        opt_group = QGroupBox("Optics & Window Correction")
        opt_form = QFormLayout(opt_group)
        self.wavelength_spin = QDoubleSpinBox()
        self.wavelength_spin.setRange(400.0, 2500.0)
        self.wavelength_spin.setDecimals(2)
        self.wavelength_spin.setValue(1550.0)

        f0_row = QHBoxLayout()
        self.f0_ghz_spin = QDoubleSpinBox()
        self.f0_ghz_spin.setRange(0.0, 25.0)
        self.f0_ghz_spin.setDecimals(4)
        self.f0_ghz_spin.setSingleStep(0.1)
        self.f0_ghz_spin.setValue(0.0)
        self.auto_f0_btn = QPushButton("Auto f0")
        f0_row.addWidget(self.f0_ghz_spin, stretch=1)
        f0_row.addWidget(self.auto_f0_btn)

        self.wcf_combo = QComboBox()
        self.wcf_combo.addItems(list(self._wcf_table.keys()))
        self.wcf_value_label = QLabel(f"{self._current_wcf():.4f}")

        opt_form.addRow("Wavelength (nm):", self.wavelength_spin)
        opt_form.addRow("Baseline f0 (GHz):", f0_row)
        opt_form.addRow("Window Material:", self.wcf_combo)
        opt_form.addRow("WCF Value:", self.wcf_value_label)
        side_layout.addWidget(opt_group)

        # 5. Run & Theme group
        act_group = QGroupBox("Actions & View")
        act_layout = QVBoxLayout(act_group)
        self.recompute_btn = QPushButton("Recompute")
        self.recompute_btn.setObjectName("primaryButton")
        self.auto_update_check = QCheckBox("Auto-recompute on change")
        self.auto_update_check.setChecked(True)
        theme_row = QHBoxLayout()
        theme_row.addWidget(QLabel("Theme:"))
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Dark", "Light"])
        theme_row.addWidget(self.theme_combo, stretch=1)

        act_layout.addWidget(self.recompute_btn)
        act_layout.addWidget(self.auto_update_check)
        act_layout.addLayout(theme_row)
        side_layout.addWidget(act_group)
        side_layout.addStretch(1)

        scroll.setWidget(sidebar)
        splitter.addWidget(scroll)

        # Right 3-plot synchronized PyQtGraph canvas
        self._canvas = PDVCanvasWidget()
        splitter.addWidget(self._canvas)
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)
        splitter.setSizes([340, 980])

        # Status bar with non-blocking progress bar
        status_bar = self.statusBar()
        self.status_label = QLabel("Ready")
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setFixedWidth(180)
        self.progress_bar.setValue(0)
        status_bar.addWidget(self.status_label, stretch=1)
        status_bar.addPermanentWidget(self.progress_bar)

        self._connect_signals()

    def _connect_signals(self) -> None:
        self.load_file_btn.clicked.connect(self._on_load_file_clicked)
        self.load_demo_btn.clicked.connect(self.load_demo_shot)
        self.recompute_btn.clicked.connect(self.recompute)
        self.auto_f0_btn.clicked.connect(self.auto_detect_f0)
        self.theme_combo.currentTextChanged.connect(self._on_theme_changed)
        self.t0_shift_check.toggled.connect(self._refresh_plot_only)
        self.wcf_combo.currentTextChanged.connect(self._on_wcf_changed)

        for spin in (
            self.trig_offset_spin,
            self.window_ns_spin,
            self.overlap_pct_spin,
            self.zero_pad_spin,
            self.cutoff_vel_spin,
            self.peak_thresh_spin,
            self.wavelength_spin,
            self.f0_ghz_spin,
        ):
            spin.valueChanged.connect(self._on_param_changed)

        self.alg_combo.currentTextChanged.connect(self._on_param_changed)
        self.legacy_trig_check.toggled.connect(self._on_param_changed)

    def _current_wcf(self) -> float:
        mat = self.wcf_combo.currentText() if hasattr(self, "wcf_combo") else "None"
        return float(self._wcf_table.get(mat, 1.0))

    def _on_wcf_changed(self, _text: str) -> None:
        self.wcf_value_label.setText(f"{self._current_wcf():.4f}")
        self._on_param_changed()

    def _on_param_changed(self) -> None:
        if self.auto_update_check.isChecked() and self.current_shot is not None:
            self.recompute()

    def _on_theme_changed(self, text: str) -> None:
        mode: ThemeMode = "light" if text.lower() == "light" else "dark"
        self._theme_mode = mode
        apply_theme(self, mode)
        self._canvas.apply_theme(mode)
        self._refresh_plot_only()

    def _on_load_file_clicked(self) -> None:
        ex_dir = Path.cwd() / "Examples"
        start_dir = str(ex_dir) if ex_dir.is_dir() else str(Path.cwd())
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select PDV Oscilloscope File",
            start_dir,
            "Tektronix Scope (*Ch1.txt);;Text Files (*.txt);;All Files (*)",
        )
        if not file_path:
            return
        self.load_scope_file(Path(file_path))

    def load_scope_file(self, path: Path) -> None:
        """Load a Tektronix scope file (plus sibling channels) and recompute.

        Parameters
        ----------
        path : Path
            Path to ``*Ch1.txt`` or single-channel ASCII trace.
        """
        try:
            shot = load_tektronix_shot(path)
        except Exception as exc:  # noqa: BLE001
            QMessageBox.critical(self, "Failed to Load Scope File", str(exc))
            return

        self.current_shot = shot
        self.demo_truth_kms = None
        self.shot_info_label.setText(
            f"Loaded: {shot.shot_id}\n"
            f"Samples: {shot.time_raw_s.size} | Channels: {shot.channel_numbers}"
        )
        self.recompute()

    def load_demo_shot(self) -> None:
        """Load the built-in synthetic constant-to-ramp Demo Shot and compute."""
        shot, v_true_kms = generate_demo_shot()
        self.current_shot = shot
        self.demo_truth_kms = v_true_kms
        self.shot_info_label.setText(
            f"Loaded: {shot.shot_id} (1.2 -> 2.6 km/s)\n"
            f"Samples: {shot.time_raw_s.size} | Channels: {shot.channel_numbers}"
        )
        self.recompute()

    def auto_detect_f0(self) -> None:
        """Estimate baseline carrier frequency ``f0`` from pre-onset Ch1 data."""
        if self.current_shot is None:
            return
        aligned = align_trigger_time(
            self.current_shot,
            trig_offset_ns=float(self.trig_offset_spin.value()),
            legacy_trigger_bug=self.legacy_trig_check.isChecked(),
        )
        t0_idx = find_signal_onset_idx(aligned.voltages_v[:, 0])
        f0_hz = estimate_baseline_f0_hz(
            aligned.time_ns, aligned.voltages_v[:, 0], t0_idx
        )
        self.f0_ghz_spin.setValue(f0_hz * 1e-9)
        self.status_label.setText(f"Auto f0 estimated: {f0_hz * 1e-9:.4f} GHz")

    def _set_progress(self, frac: float) -> None:
        self.progress_bar.setValue(int(round(max(0.0, min(1.0, frac)) * 100.0)))

    def recompute(self) -> None:
        """Execute trigger alignment and active DSP pipeline on current shot."""
        if self.current_shot is None:
            return

        wcf = self._current_wcf()
        aligned = align_trigger_time(
            self.current_shot,
            trig_offset_ns=float(self.trig_offset_spin.value()),
            legacy_trigger_bug=self.legacy_trig_check.isChecked(),
        )
        self.current_aligned = aligned

        stft_cfg = STFTConfig(
            time_window_ns=float(self.window_ns_spin.value()),
            overlap_fraction=float(self.overlap_pct_spin.value()) / 100.0,
            zero_pad_factor=int(self.zero_pad_spin.value()),
            cutoff_velocity_kms=float(self.cutoff_vel_spin.value()),
            f0_hz=float(self.f0_ghz_spin.value()) * 1e9,
            wavelength_nm=float(self.wavelength_spin.value()),
            wcf=wcf,
        )
        self.current_stft = compute_stft_velocity(
            aligned, stft_cfg, progress_cb=self._set_progress
        )

        active_mode = self.alg_combo.currentText()
        if active_mode == "Peak Alg.":
            self.current_peaks = compute_peak_alg_velocity(
                aligned,
                thresh_rms_mult=float(self.peak_thresh_spin.value()),
                wavelength_nm=float(self.wavelength_spin.value()),
                wcf=wcf,
                progress_cb=self._set_progress,
            )
            peak_vel = (
                float(np.max(self.current_peaks.velocity_kms))
                if self.current_peaks.velocity_kms.size > 0
                else 0.0
            )
            t0_ns = self.current_peaks.t0_ns
        else:
            self.current_peaks = None
            peak_vel = (
                float(np.max(self.current_stft.velocity_kms))
                if self.current_stft.velocity_kms.size > 0
                else 0.0
            )
            t0_ns = self.current_stft.t0_ns

        self._refresh_plot_only()
        self.status_label.setText(
            f"{self.current_shot.shot_id} | Mode: {active_mode} | "
            f"T0: {t0_ns:.2f} ns | Peak u_p: {peak_vel:.3f} km/s | WCF: {wcf:.4f}"
        )

    def _refresh_plot_only(self) -> None:
        if self.current_aligned is None:
            return
        self._canvas.update_plots(
            self.current_aligned,
            stft_result=self.current_stft,
            peak_result=self.current_peaks,
            active_mode=self.alg_combo.currentText(),
            zero_at_t0=self.t0_shift_check.isChecked(),
            v_true_kms=self.demo_truth_kms,
            wcf=self._current_wcf(),
        )
