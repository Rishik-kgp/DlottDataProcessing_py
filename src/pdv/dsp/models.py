"""Typed domain models for pure-Python PDV DSP routines."""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from numpy.typing import NDArray

Float1D = NDArray[np.float64]
Float2D = NDArray[np.float64]


@dataclass(frozen=True)
class TimingParams:
    """Oscilloscope trigger delay and channel configuration.

    Attributes
    ----------
    trig_offset_ns : float
        Calibrated delay from trigger 90% rising edge to PDV signal onset
        in nanoseconds ``[ns]``. Default is ``33.0``.
    pdv_channels_1based : tuple[int, ...]
        1-based oscilloscope channel numbers carrying PDV signals (e.g.,
        ``(1, 2, 4)`` for a 4-channel capture with trigger on channel 3).
    """

    trig_offset_ns: float = 33.0
    pdv_channels_1based: tuple[int, ...] = (1, 2, 4)


@dataclass(frozen=True)
class RawShot:
    """Raw multi-channel oscilloscope capture before trigger alignment.

    Attributes
    ----------
    shot_id : str
        Identifier or filename stem of the shot.
    time_raw_s : NDArray[np.float64]
        1D time axis of shape ``(N,)`` in seconds ``[s]``.
    voltages_v : NDArray[np.float64]
        2D voltage matrix of shape ``(N, C)`` in volts ``[V]``.
    channel_numbers : tuple[int, ...]
        1-based oscilloscope channel numbers of length ``C``.
    timing_col : int
        0-based column index into ``voltages_v`` containing the trigger trace.
    pdv_cols : tuple[int, ...]
        0-based column indices into ``voltages_v`` containing PDV interferograms.
    """

    shot_id: str
    time_raw_s: Float1D
    voltages_v: Float2D
    channel_numbers: tuple[int, ...]
    timing_col: int
    pdv_cols: tuple[int, ...]

    def __post_init__(self) -> None:
        """Validate array dimensions and channel index bounds."""
        if self.time_raw_s.ndim != 1:
            msg = f"time_raw_s must be 1D (N,), got shape {self.time_raw_s.shape}"
            raise ValueError(msg)
        if self.voltages_v.ndim != 2:
            msg = f"voltages_v must be 2D (N, C), got shape {self.voltages_v.shape}"
            raise ValueError(msg)
        n_samples, n_channels = self.voltages_v.shape
        if self.time_raw_s.shape[0] != n_samples:
            msg = (
                f"Length mismatch: time_raw_s has {self.time_raw_s.shape[0]} samples, "
                f"voltages_v has {n_samples}"
            )
            raise ValueError(msg)
        if len(self.channel_numbers) != n_channels:
            msg = (
                f"channel_numbers length {len(self.channel_numbers)} != "
                f"voltages_v columns {n_channels}"
            )
            raise ValueError(msg)
        if not (0 <= self.timing_col < n_channels):
            msg = f"timing_col {self.timing_col} out of range [0, {n_channels})"
            raise ValueError(msg)
        for col in self.pdv_cols:
            if not (0 <= col < n_channels):
                msg = f"pdv_col {col} out of range [0, {n_channels})"
                raise ValueError(msg)


@dataclass(frozen=True)
class AlignedShot:
    """Trigger-aligned multi-channel oscilloscope waveform on a nanosecond grid.

    Attributes
    ----------
    shot_id : str
        Identifier or filename stem of the shot.
    time_ns : NDArray[np.float64]
        1D trigger-aligned time axis of shape ``(N,)`` in nanoseconds ``[ns]``.
    voltages_v : NDArray[np.float64]
        2D voltage matrix of shape ``(N, C)`` in volts ``[V]``.
    t_offset_ns : float
        Net alignment shift ``-t90_ns + trig_offset_ns`` in nanoseconds ``[ns]``.
    t90_ns : float
        Detected trigger 90% rising-edge time on zero-based grid ``[ns]``.
    channel_numbers : tuple[int, ...]
        1-based oscilloscope channel numbers of length ``C``.
    timing_col : int
        0-based column index of the trigger trace.
    pdv_cols : tuple[int, ...]
        0-based column indices of the PDV traces.
    """

    shot_id: str
    time_ns: Float1D
    voltages_v: Float2D
    t_offset_ns: float
    t90_ns: float
    channel_numbers: tuple[int, ...]
    timing_col: int
    pdv_cols: tuple[int, ...]


@dataclass(frozen=True)
class STFTConfig:
    """Configuration for Hamming-windowed STFT PDV velocity extraction.

    Attributes
    ----------
    time_window_ns : float
        STFT analysis window duration in nanoseconds ``[ns]``. Default ``5.0``.
    target_step_ns : float
        Target frame hop duration in nanoseconds ``[ns]`` used when
        ``overlap_fraction`` is ``None``. Default ``0.08``.
    overlap_fraction : float | None
        Optional explicit fractional overlap in ``[0.0, 1.0)``. When provided,
        overrides ``target_step_ns``.
    zero_pad_factor : int
        FFT zero-padding multiplier ``nfft = zero_pad_factor * r``. Default ``10``.
    cutoff_velocity_kms : float
        Low-velocity mask threshold in ``[km/s]`` (bins below are zeroed).
    f0_hz : float
        Heterodyne baseline carrier frequency in hertz ``[Hz]``. ``0.0`` for
        homodyne (baseband) PDV.
    wavelength_nm : float
        PDV probe laser wavelength in nanometers ``[nm]``. Default ``1550.0``.
    min_fit_vel_kms : float
        Minimum coarse peak velocity ``[km/s]`` required for 5-point parabolic
        sub-bin refinement. Default ``0.1``.
    fit_half_width : int
        Half-width (in frequency bins) for quadratic peak refinement. Default ``2``.
    wcf : float
        Window refractive-index correction factor ``v_apparent / u_p``
        (dimensionless, ``>= 1.0``). Default ``1.0``.
    channel_gains : tuple[float, ...] | None
        Optional per-column equalization divisors of length ``C``. When ``None``,
        defaults to ``(0.35, 0.37, 1.0, 0.34)`` for 4-channel captures and
        ``1.0`` otherwise.
    legacy_4ch_timing_bug : bool
        If ``True``, reproduces the MATLAB ``STFTData.m:44`` defect that skips
        column 3 (Ch4) and averages trigger column 2 (Ch3) in 4-channel mode.
    """

    time_window_ns: float = 5.0
    target_step_ns: float = 0.08
    overlap_fraction: float | None = None
    zero_pad_factor: int = 10
    cutoff_velocity_kms: float = 0.0
    f0_hz: float = 0.0
    wavelength_nm: float = 1550.0
    min_fit_vel_kms: float = 0.1
    fit_half_width: int = 2
    wcf: float = 1.0
    channel_gains: tuple[float, ...] | None = None
    legacy_4ch_timing_bug: bool = False


@dataclass
class STFTResult:
    """Output of Hamming-windowed STFT PDV velocity extraction.

    Attributes
    ----------
    vel_time_ns : NDArray[np.float64]
        1D frame center timestamps of shape ``(K,)`` in nanoseconds ``[ns]``.
    velocity_kms : NDArray[np.float64]
        1D window-corrected particle velocity of shape ``(K,)`` in ``[km/s]``.
    v_apparent_kms : NDArray[np.float64]
        1D uncorrected apparent velocity of shape ``(K,)`` in ``[km/s]``.
    t0_ns : float
        Detected Channel 1 signal onset time in nanoseconds ``[ns]``.
    wcf_applied : float
        Window correction factor applied to produce ``velocity_kms``.
    spectrogram_avg : NDArray[np.float64]
        2D channel-averaged unnormalized STFT magnitude of shape ``(F, K)``.
    velocity_axis_kms : NDArray[np.float64]
        1D spectrogram velocity bin axis of shape ``(F,)`` in ``[km/s]``.
    freq_axis_hz : NDArray[np.float64]
        1D spectrogram frequency bin axis of shape ``(F,)`` in hertz ``[Hz]``.
    """

    vel_time_ns: Float1D
    velocity_kms: Float1D
    v_apparent_kms: Float1D
    t0_ns: float
    wcf_applied: float
    spectrogram_avg: Float2D
    velocity_axis_kms: Float1D
    freq_axis_hz: Float1D


@dataclass
class PeakAlgResult:
    """Output of fringe-counting half-period peak extraction (`PeakDet4`).

    Attributes
    ----------
    vel_time_ns : NDArray[np.float64]
        1D non-uniform velocity timestamps of shape ``(M,)`` in ``[ns]``.
    velocity_kms : NDArray[np.float64]
        1D window-corrected particle velocity of shape ``(M,)`` in ``[km/s]``.
    v_apparent_kms : NDArray[np.float64]
        1D uncorrected apparent velocity of shape ``(M,)`` in ``[km/s]``.
    t0_ns : float
        Signal onset anchor time in nanoseconds ``[ns]``.
    wcf_applied : float
        Window correction factor applied to produce ``velocity_kms``.
    peaks_per_channel : dict[int, NDArray[np.float64]]
        Mapping from 0-based PDV column index to refined extrema arrays of
        shape ``(P_k, 2)`` with columns ``[time_ns, volt_v]``.
    """

    vel_time_ns: Float1D
    velocity_kms: Float1D
    v_apparent_kms: Float1D
    t0_ns: float
    wcf_applied: float
    peaks_per_channel: dict[int, Float2D] = field(default_factory=dict)
