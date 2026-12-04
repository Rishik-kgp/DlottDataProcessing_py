"""PyQtGraph 3-panel synchronized PDV visualization canvas."""

from __future__ import annotations

import numpy as np
import pyqtgraph as pg
from PySide6.QtCore import QRectF, Qt
from PySide6.QtWidgets import QVBoxLayout, QWidget

from pdv.dsp.models import AlignedShot, Float1D, PeakAlgResult, STFTResult
from pdv.ui.theme import ThemeMode, get_plot_colors


class PDVCanvasWidget(QWidget):
    """Three-panel X-synchronized PyQtGraph canvas for PDV analysis.

    Displays stacked plots sharing a linked nanosecond time axis:
    1. Raw / Trigger-Aligned Oscilloscope Trace (``[ns]`` vs ``[V]``)
    2. STFT Spectrogram Heatmap + Lineout Overlay (``[ns]`` vs ``[km/s]``)
    3. Extracted Particle Velocity Profile (``[ns]`` vs ``[km/s]``)
    """

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._theme: ThemeMode = "dark"
        self._colors = get_plot_colors(self._theme)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)

        pg.setConfigOptions(antialias=True)
        self._glw = pg.GraphicsLayoutWidget()
        layout.addWidget(self._glw)

        self._raw_plot = self._glw.addPlot(row=0, col=0, title="Raw / Aligned Trace")
        self._spec_plot = self._glw.addPlot(row=1, col=0, title="STFT Spectrogram")
        self._vel_plot = self._glw.addPlot(
            row=2, col=0, title="Extracted Velocity Profile"
        )

        # Synchronize X-axes across all three stacked plots
        self._spec_plot.setXLink(self._raw_plot)
        self._vel_plot.setXLink(self._raw_plot)

        self._raw_plot.setLabel("left", "Voltage", units="V")
        self._spec_plot.setLabel("left", "Velocity", units="km/s")
        self._vel_plot.setLabel("left", "Velocity", units="km/s")
        self._vel_plot.setLabel("bottom", "Time", units="ns")

        for plot in (self._raw_plot, self._spec_plot, self._vel_plot):
            plot.showGrid(x=True, y=True, alpha=0.25)

        self._raw_legend = self._raw_plot.addLegend(offset=(10, 10))
        self._vel_legend = self._vel_plot.addLegend(offset=(10, 10))

        self._spec_image = pg.ImageItem()
        self._spec_plot.addItem(self._spec_image)
        cmap = pg.colormap.get("viridis")
        self._spec_image.setColorMap(cmap)

        self._t0_lines = [
            pg.InfiniteLine(angle=90, movable=False),
            pg.InfiniteLine(angle=90, movable=False),
            pg.InfiniteLine(angle=90, movable=False),
        ]
        for line in self._t0_lines:
            line.setVisible(False)
        self._raw_plot.addItem(self._t0_lines[0])
        self._spec_plot.addItem(self._t0_lines[1])
        self._vel_plot.addItem(self._t0_lines[2])

        self._spec_overlay_curve = self._spec_plot.plot([], [])
        self._apply_theme_to_plots()

    def apply_theme(self, mode: ThemeMode) -> None:
        """Update canvas background, axis colors, and pen styles for a theme.

        Parameters
        ----------
        mode : {"dark", "light"}
            Target UI color theme.
        """
        self._theme = mode
        self._colors = get_plot_colors(mode)
        self._apply_theme_to_plots()

    def _apply_theme_to_plots(self) -> None:
        self._glw.setBackground(self._colors["background"])
        fg = self._colors["foreground"]
        for plot in (self._raw_plot, self._spec_plot, self._vel_plot):
            plot.setTitle(plot.titleLabel.text, color=fg)
            for axis_name in ("left", "bottom"):
                axis = plot.getAxis(axis_name)
                axis.setPen(fg)
                axis.setTextPen(fg)
        t0_pen = pg.mkPen(self._colors["t0"], width=1.5, style=Qt.PenStyle.DashLine)
        for line in self._t0_lines:
            line.setPen(t0_pen)
        self._spec_overlay_curve.setPen(pg.mkPen(self._colors["lineout"], width=2.0))

    def update_plots(
        self,
        aligned: AlignedShot,
        *,
        stft_result: STFTResult | None = None,
        peak_result: PeakAlgResult | None = None,
        active_mode: str = "STFT",
        zero_at_t0: bool = False,
        v_true_kms: Float1D | None = None,
        wcf: float = 1.0,
    ) -> None:
        """Render aligned waveform, STFT spectrogram, and extracted velocity.

        Parameters
        ----------
        aligned : AlignedShot
            Trigger-aligned shot with ``time_ns`` shape ``(N,)`` ``[ns]`` and
            ``voltages_v`` shape ``(N, C)`` ``[V]``.
        stft_result : STFTResult | None, optional
            Latest STFT computation result (rendered in spectrogram plot).
        peak_result : PeakAlgResult | None, optional
            Latest Peak Alg. computation result (used when ``active_mode`` is
            ``"Peak Alg."``).
        active_mode : str, optional
            Active extraction mode (``"STFT"`` or ``"Peak Alg."``).
        zero_at_t0 : bool, optional
            When ``True``, visually shifts all time axes by ``-t0_ns`` without
            mutating underlying DSP arrays.
        v_true_kms : NDArray[np.float64] | None, optional
            Optional ground-truth velocity curve of shape ``(N,)`` ``[km/s]``
            for Demo Shot visual comparison.
        wcf : float, optional
            Window correction factor applied to ``v_true_kms`` reference.
        """
        t0_ns = 0.0
        if active_mode == "Peak Alg." and peak_result is not None:
            t0_ns = peak_result.t0_ns
        elif stft_result is not None:
            t0_ns = stft_result.t0_ns

        x_shift = t0_ns if zero_at_t0 else 0.0
        t_axis = aligned.time_ns - x_shift

        # 1. Raw / Aligned Trace plot
        self._raw_plot.clear()
        self._raw_legend.clear()
        self._raw_plot.addItem(self._t0_lines[0])

        ch_palette = [
            self._colors["ch1"],
            self._colors["ch2"],
            self._colors["ch4"],
        ]
        for idx_p, col in enumerate(aligned.pdv_cols):
            ch_num = aligned.channel_numbers[col]
            pen = pg.mkPen(ch_palette[idx_p % len(ch_palette)], width=1.4)
            self._raw_plot.plot(
                t_axis,
                aligned.voltages_v[:, col],
                pen=pen,
                name=f"PDV Ch.{ch_num}",
            )

        if active_mode == "Peak Alg." and peak_result is not None:
            peak_pen = pg.mkPen(self._colors["peaks"], width=1.2)
            peak_brush = pg.mkBrush(self._colors["peaks"])
            for col, pts in peak_result.peaks_per_channel.items():
                if pts.size == 0:
                    continue
                ch_num = aligned.channel_numbers[col]
                self._raw_plot.plot(
                    pts[:, 0] - x_shift,
                    pts[:, 1],
                    pen=None,
                    symbol="o",
                    symbolSize=5,
                    symbolPen=peak_pen,
                    symbolBrush=peak_brush,
                    name=f"Peaks Ch.{ch_num}",
                )

        # 2. STFT Spectrogram plot
        if stft_result is not None and stft_result.spectrogram_avg.size > 0:
            spec_db = np.log10(np.maximum(stft_result.spectrogram_avg, 1e-9))
            t_spec = stft_result.vel_time_ns - x_shift
            v_axis = stft_result.velocity_axis_kms / max(wcf, 1e-12)
            t_min = float(t_spec[0])
            t_span = max(1e-6, float(t_spec[-1] - t_spec[0]))
            v_min = float(v_axis[0])
            v_span = max(1e-6, float(v_axis[-1] - v_axis[0]))

            # ImageItem expects shape (X=time, Y=velocity) in default col-major mode
            self._spec_image.setImage(spec_db.T, autoLevels=True)
            self._spec_image.setRect(QRectF(t_min, v_min, t_span, v_span))
            self._spec_image.setVisible(True)
            self._spec_overlay_curve.setData(t_spec, stft_result.velocity_kms)
            v_hi_cand = max(4.5, float(np.max(stft_result.velocity_kms)) * 1.4)
            self._spec_plot.setYRange(
                max(-0.5, v_min), min(v_hi_cand, float(v_axis[-1]))
            )
        else:
            self._spec_image.setVisible(False)
            self._spec_overlay_curve.setData([], [])

        # 3. Extracted Velocity Profile plot
        self._vel_plot.clear()
        self._vel_legend.clear()
        self._vel_plot.addItem(self._t0_lines[2])

        vel_pen = pg.mkPen(self._colors["velocity"], width=2.2)
        if active_mode == "Peak Alg." and peak_result is not None:
            self._vel_plot.plot(
                peak_result.vel_time_ns - x_shift,
                peak_result.velocity_kms,
                pen=vel_pen,
                symbol="o",
                symbolSize=4,
                name="Peak Alg. Velocity",
            )
        elif stft_result is not None:
            self._vel_plot.plot(
                stft_result.vel_time_ns - x_shift,
                stft_result.velocity_kms,
                pen=vel_pen,
                name="STFT Velocity",
            )

        if v_true_kms is not None and v_true_kms.shape == aligned.time_ns.shape:
            truth_pen = pg.mkPen(
                self._colors["truth"], width=1.6, style=Qt.PenStyle.DashLine
            )
            self._vel_plot.plot(
                t_axis,
                v_true_kms / max(wcf, 1e-12),
                pen=truth_pen,
                name="Demo Ground Truth",
            )

        # Update T0 marker across all 3 plots
        t0_pos = t0_ns - x_shift
        for line in self._t0_lines:
            line.setPos(t0_pos)
            line.setVisible(True)

        self._raw_plot.setXRange(float(t_axis[0]), float(t_axis[-1]), padding=0.01)
