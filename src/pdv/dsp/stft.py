"""Hamming-windowed STFT spectrogram and parabolic velocity lineout extraction."""

from __future__ import annotations

from collections.abc import Callable, Sequence

import numpy as np
from scipy.signal import stft, windows

from pdv.dsp.models import AlignedShot, Float1D, Float2D, STFTConfig, STFTResult
from pdv.dsp.postproc import apply_window_correction
from pdv.dsp.timing import find_signal_onset_idx


def detrend_and_equalize(
    time_ns: Float1D,
    voltages_v: Float2D,
    t0_idx: int,
    pdv_cols: Sequence[int],
    *,
    channel_gains: Sequence[float] | None = None,
) -> Float2D:
    """Subtract post-onset linear baseline trend and divide by channel gains.

    Parameters
    ----------
    time_ns : NDArray[np.float64]
        1D time axis of shape ``(N,)`` in ``[ns]``.
    voltages_v : NDArray[np.float64]
        2D voltage array of shape ``(N, C)`` in ``[V]``.
    t0_idx : int
        0-based onset index; linear trend is fitted over ``t0_idx:N``.
    pdv_cols : Sequence[int]
        0-based column indices to detrend and equalize.
    channel_gains : Sequence[float] | None, optional
        Optional per-column gain divisors of length ``C``. Defaults to
        ``(0.35, 0.37, 1.0, 0.34)`` for 4-column data and ``1.0`` otherwise.

    Returns
    -------
    NDArray[np.float64]
        2D detrended and gain-equalized voltage array of shape ``(N, C)``
        in ``[V / gain]``.
    """
    n_samples, n_channels = voltages_v.shape
    if channel_gains is not None:
        if len(channel_gains) != n_channels:
            msg = (
                f"channel_gains length {len(channel_gains)} != n_channels {n_channels}"
            )
            raise ValueError(msg)
        gains = tuple(float(g) for g in channel_gains)
    elif n_channels == 4:
        gains = (0.35, 0.37, 1.0, 0.34)
    else:
        gains = (1.0,) * n_channels

    out = np.array(voltages_v, dtype=np.float64, copy=True)
    fit_start = max(0, min(t0_idx, n_samples - 2))
    t_fit = time_ns[fit_start:]

    for col in pdv_cols:
        coeffs = np.polyfit(t_fit, voltages_v[fit_start:, col], 1)
        trend = np.polyval(coeffs, time_ns)
        out[:, col] = (voltages_v[:, col] - trend) / gains[col]

    return out


def frequency_to_velocity_kms(
    freq_hz: Float1D,
    *,
    wavelength_nm: float = 1550.0,
    f0_hz: float = 0.0,
) -> Float1D:
    """Convert Doppler beat frequencies to apparent PDV velocities.

    Parameters
    ----------
    freq_hz : NDArray[np.float64]
        1D frequency axis of shape ``(F,)`` in hertz ``[Hz]``.
    wavelength_nm : float, optional
        PDV laser wavelength in nanometers ``[nm]``. Default is ``1550.0``.
    f0_hz : float, optional
        Heterodyne baseline carrier frequency in hertz ``[Hz]``. Default ``0.0``.

    Returns
    -------
    NDArray[np.float64]
        1D apparent velocity axis of shape ``(F,)`` in ``[km/s]``.
    """
    scale_kms_per_hz = (wavelength_nm / 2.0) * 1e-12
    return np.asarray((freq_hz - f0_hz) * scale_kms_per_hz, dtype=np.float64)


def refine_stft_peaks_quadratic(
    velocity_axis_kms: Float1D,
    spectrogram_avg: Float2D,
    *,
    cutoff_velocity_kms: float = 0.0,
    min_fit_vel_kms: float = 0.1,
    fit_half_width: int = 2,
) -> Float1D:
    """Extract sub-bin STFT velocity lineout via 5-point parabolic fitting.

    Parameters
    ----------
    velocity_axis_kms : NDArray[np.float64]
        1D velocity axis of shape ``(F,)`` in ``[km/s]``.
    spectrogram_avg : NDArray[np.float64]
        2D averaged STFT magnitude matrix of shape ``(F, K)``.
    cutoff_velocity_kms : float, optional
        Minimum velocity ``[km/s]``; bins below this value are masked to zero
        when ``cutoff_velocity_kms > 0`` (or below ``0`` when heterodyne).
    min_fit_vel_kms : float, optional
        Coarse peak velocity floor ``[km/s]`` above which parabolic fitting is
        performed. Default is ``0.1``.
    fit_half_width : int, optional
        Stencil half-width in bins (``2`` gives 5-point quadratic fit).

    Returns
    -------
    NDArray[np.float64]
        1D extracted apparent velocity lineout of shape ``(K,)`` in ``[km/s]``.
    """
    n_freq, n_frames = spectrogram_avg.shape
    work = np.array(spectrogram_avg, dtype=np.float64, copy=True)

    if cutoff_velocity_kms > 0.0:
        work[velocity_axis_kms < cutoff_velocity_kms, :] = 0.0
    elif float(velocity_axis_kms[0]) < 0.0:
        work[velocity_axis_kms < 0.0, :] = 0.0

    locs = np.argmax(work, axis=0)
    coarse = velocity_axis_kms[locs]
    refined = np.zeros(n_frames, dtype=np.float64)
    upper_limit = n_freq - 1 - fit_half_width

    for idx in range(n_frames):
        loc = int(locs[idx])
        if float(coarse[idx]) <= min_fit_vel_kms:
            continue
        if fit_half_width <= loc <= upper_limit:
            x_win = velocity_axis_kms[loc - fit_half_width : loc + fit_half_width + 1]
            y_win = work[loc - fit_half_width : loc + fit_half_width + 1, idx]
            p = np.polyfit(x_win, y_win, 2)
            if p[0] < 0.0:
                refined[idx] = float(-p[1] / (2.0 * p[0]))
            else:
                refined[idx] = float(coarse[idx])
        else:
            refined[idx] = float(coarse[idx])

    return refined


def compute_stft_velocity(
    aligned: AlignedShot,
    config: STFTConfig | None = None,
    *,
    progress_cb: Callable[[float], None] | None = None,
) -> STFTResult:
    """Compute Hamming-windowed STFT spectrogram and velocity profile.

    Parameters
    ----------
    aligned : AlignedShot
        Trigger-aligned waveform with ``time_ns`` shape ``(N,)`` ``[ns]`` and
        ``voltages_v`` shape ``(N, C)`` ``[V]``.
    config : STFTConfig | None, optional
        STFT configuration parameters. Uses ``STFTConfig()`` defaults if ``None``.
    progress_cb : Callable[[float], None] | None, optional
        Optional progress callback receiving values in ``[0.0, 1.0]``.

    Returns
    -------
    STFTResult
        Averaged spectrogram ``(F, K)``, frame times ``(K,)`` ``[ns]``, and
        apparent/window-corrected velocity lineouts ``(K,)`` ``[km/s]``.

    Raises
    ------
    ValueError
        If ``time_window_ns <= 0``, ``zero_pad_factor < 1``, or signal is shorter
        than one STFT segment.
    """
    cfg = config if config is not None else STFTConfig()
    if cfg.time_window_ns <= 0.0:
        msg = f"time_window_ns must be > 0, got {cfg.time_window_ns}"
        raise ValueError(msg)
    if cfg.zero_pad_factor < 1:
        msg = f"zero_pad_factor must be >= 1, got {cfg.zero_pad_factor}"
        raise ValueError(msg)

    dt_ns = float(aligned.time_ns[1] - aligned.time_ns[0])
    if dt_ns <= 0.0:
        msg = f"time_ns must be strictly increasing, got dt_ns={dt_ns}"
        raise ValueError(msg)

    fs_hz = 1.0 / (dt_ns * 1e-9)
    nperseg = max(4, int(round(fs_hz * cfg.time_window_ns * 1e-9)))
    if aligned.time_ns.size < nperseg:
        msg = (
            f"Signal length {aligned.time_ns.size} is shorter than STFT window "
            f"{nperseg} samples"
        )
        raise ValueError(msg)

    if cfg.overlap_fraction is not None:
        if not (0.0 <= cfg.overlap_fraction < 1.0):
            msg = f"overlap_fraction must be in [0, 1), got {cfg.overlap_fraction}"
            raise ValueError(msg)
        hop = max(1, int(round(nperseg * (1.0 - cfg.overlap_fraction))))
    else:
        hop = max(1, int(round(cfg.target_step_ns / dt_ns)))

    hop = min(hop, nperseg)
    noverlap = nperseg - hop
    nfft = cfg.zero_pad_factor * nperseg
    win = np.asarray(windows.hamming(nperseg, sym=True), dtype=np.float64)
    win_sum = float(np.sum(win))

    if progress_cb is not None:
        progress_cb(0.0)

    t0_idx = find_signal_onset_idx(aligned.voltages_v[:, 0])
    t0_ns = float(aligned.time_ns[t0_idx])

    if cfg.legacy_4ch_timing_bug and aligned.voltages_v.shape[1] == 4:
        active_cols: tuple[int, ...] = (0, 1, 2)
    else:
        active_cols = aligned.pdv_cols

    c_amp = detrend_and_equalize(
        aligned.time_ns,
        aligned.voltages_v,
        t0_idx,
        active_cols,
        channel_gains=cfg.channel_gains,
    )

    stft_sum: Float2D | None = None
    freq_axis_hz: Float1D | None = None
    n_active = len(active_cols)

    for idx_ch, col in enumerate(active_cols, start=1):
        f_hz, _, zxx = stft(
            c_amp[:, col],
            fs=fs_hz,
            window=win,
            nperseg=nperseg,
            noverlap=noverlap,
            nfft=nfft,
            detrend=False,
            return_onesided=True,
            boundary=None,
            padded=False,
            scaling="spectrum",
        )
        mag = np.asarray(np.abs(zxx) * win_sum, dtype=np.float64)
        if stft_sum is None:
            stft_sum = mag
            freq_axis_hz = np.asarray(f_hz, dtype=np.float64)
        else:
            stft_sum = stft_sum + mag
        if progress_cb is not None:
            progress_cb(0.75 * (idx_ch / n_active))

    assert stft_sum is not None and freq_axis_hz is not None
    spectrogram_avg = np.asarray(stft_sum / float(n_active), dtype=np.float64)

    n_frames = spectrogram_avg.shape[1]
    t_center_s = (
        np.arange(n_frames, dtype=np.float64) * hop + (nperseg - 1) / 2.0
    ) / fs_hz
    vel_time_ns = np.asarray(t_center_s * 1e9 + aligned.t_offset_ns, dtype=np.float64)

    velocity_axis_kms = frequency_to_velocity_kms(
        freq_axis_hz,
        wavelength_nm=cfg.wavelength_nm,
        f0_hz=cfg.f0_hz,
    )

    v_apparent_kms = refine_stft_peaks_quadratic(
        velocity_axis_kms,
        spectrogram_avg,
        cutoff_velocity_kms=cfg.cutoff_velocity_kms,
        min_fit_vel_kms=cfg.min_fit_vel_kms,
        fit_half_width=cfg.fit_half_width,
    )
    velocity_kms = apply_window_correction(v_apparent_kms, cfg.wcf)

    if progress_cb is not None:
        progress_cb(1.0)

    return STFTResult(
        vel_time_ns=vel_time_ns,
        velocity_kms=velocity_kms,
        v_apparent_kms=v_apparent_kms,
        t0_ns=t0_ns,
        wcf_applied=cfg.wcf,
        spectrogram_avg=spectrogram_avg,
        velocity_axis_kms=velocity_axis_kms,
        freq_axis_hz=freq_axis_hz,
    )
