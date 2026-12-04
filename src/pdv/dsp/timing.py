"""Trigger alignment, signal onset detection, and carrier frequency estimation."""

from __future__ import annotations

import numpy as np
from scipy.signal import windows

from pdv.dsp.models import AlignedShot, Float1D, RawShot


def align_trigger_time(
    shot: RawShot,
    trig_offset_ns: float = 33.0,
    *,
    legacy_trigger_bug: bool = False,
) -> AlignedShot:
    """Zero-base raw scope time and align trigger 90% rising edge to offset.

    Parameters
    ----------
    shot : RawShot
        Raw oscilloscope shot with ``time_raw_s`` shape ``(N,)`` ``[s]`` and
        ``voltages_v`` shape ``(N, C)`` ``[V]``.
    trig_offset_ns : float, optional
        Calibrated scope delay assigned to the trigger 90% rising edge ``[ns]``.
        Default is ``33.0``.
    legacy_trigger_bug : bool, optional
        If ``True``, reproduces the MATLAB ``MainPDVData.m:377-378`` unit-mismatch
        comparison (``time_s <= 0.9 * max_v``) for golden-file parity. Default
        ``False``.

    Returns
    -------
    AlignedShot
        Trigger-aligned waveform with ``time_ns`` of shape ``(N,)`` in ``[ns]``.
    """
    if legacy_trigger_bug:
        t_shift_s = shot.time_raw_s + abs(float(shot.time_raw_s[0]))
    else:
        t_shift_s = shot.time_raw_s - float(shot.time_raw_s[0])

    v_trig = shot.voltages_v[:, shot.timing_col]
    max_idx = int(np.argmax(v_trig))
    max_v = float(v_trig[max_idx])

    if legacy_trigger_bug:
        mask = t_shift_s[: max_idx + 1] <= 0.9 * max_v
        count = int(np.count_nonzero(mask))
        idx90 = max(0, count - 1)
    else:
        mask = v_trig[: max_idx + 1] <= 0.9 * max_v
        idx90 = int(np.flatnonzero(mask)[-1]) if np.any(mask) else max_idx

    t90_ns = float(t_shift_s[idx90] * 1e9)
    t_offset_ns = -t90_ns + float(trig_offset_ns)
    time_ns = np.asarray(t_shift_s * 1e9 + t_offset_ns, dtype=np.float64)

    return AlignedShot(
        shot_id=shot.shot_id,
        time_ns=time_ns,
        voltages_v=shot.voltages_v,
        t_offset_ns=t_offset_ns,
        t90_ns=t90_ns,
        channel_numbers=shot.channel_numbers,
        timing_col=shot.timing_col,
        pdv_cols=shot.pdv_cols,
    )


def find_signal_onset_idx(
    volt_ch1_v: Float1D,
    *,
    rms_fraction: float = 0.05,
    snr_threshold: float = 5.0,
    fallback_idx: int = 999,
    center_rms: bool = False,
) -> int:
    """Detect signal onset sample index using pre-signal RMS threshold.

    Parameters
    ----------
    volt_ch1_v : NDArray[np.float64]
        1D Channel 1 PDV voltage trace of shape ``(N,)`` in ``[V]``.
    rms_fraction : float, optional
        Fraction of leading samples used to estimate baseline noise RMS.
        Default is ``0.05``.
    snr_threshold : float, optional
        Multiplier applied to baseline RMS to detect onset. Default is ``5.0``.
    fallback_idx : int, optional
        0-based fallback index returned if threshold is never exceeded.
        Default is ``999`` (matching MATLAB 1-based ``1000``).
    center_rms : bool, optional
        If ``True``, subtracts pre-signal mean before computing RMS. Default
        ``False`` matches MATLAB ``STFTData.findT0`` / ``PeakFitData.findT0``.

    Returns
    -------
    int
        0-based sample index of signal onset in ``[0, N - 1]``.

    Raises
    ------
    ValueError
        If ``volt_ch1_v`` is empty or not 1D.
    """
    arr = np.asarray(volt_ch1_v, dtype=np.float64)
    if arr.ndim != 1 or arr.size == 0:
        msg = f"volt_ch1_v must be non-empty 1D array, got shape {arr.shape}"
        raise ValueError(msg)

    n_samples = int(arr.size)
    raw_count = rms_fraction * n_samples
    n_rms = max(1, int(raw_count))
    seg = arr[:n_rms]
    if center_rms:
        seg = seg - float(np.mean(seg))
        denom = float(n_rms)
    else:
        denom = raw_count if raw_count >= 1.0 else float(n_rms)

    rms = float(np.sqrt(np.sum(seg * seg) / denom))
    hits = np.flatnonzero(np.abs(arr) >= snr_threshold * rms)
    if hits.size > 0:
        return int(hits[0])
    return min(fallback_idx, n_samples - 1)


def estimate_baseline_f0_hz(
    time_ns: Float1D,
    volt_v: Float1D,
    t0_idx: int,
    *,
    min_snr: float = 8.0,
) -> float:
    """Estimate heterodyne carrier baseline frequency ``f0`` from pre-onset data.

    Parameters
    ----------
    time_ns : NDArray[np.float64]
        1D time axis of shape ``(N,)`` in ``[ns]``.
    volt_v : NDArray[np.float64]
        1D PDV voltage trace of shape ``(N,)`` in ``[V]``.
    t0_idx : int
        0-based signal onset index; samples ``0:t0_idx`` are inspected.
    min_snr : float, optional
        Minimum peak-to-median spectral magnitude ratio to declare a heterodyne
        carrier present. Default is ``8.0``.

    Returns
    -------
    float
        Estimated carrier baseline frequency ``f0`` in hertz ``[Hz]``. Returns
        ``0.0`` when the pre-onset segment is baseband homodyne or too short.
    """
    if time_ns.size < 2 or t0_idx < 32:
        return 0.0

    dt_s = float(time_ns[1] - time_ns[0]) * 1e-9
    if dt_s <= 0.0:
        return 0.0

    seg = np.asarray(volt_v[:t0_idx], dtype=np.float64)
    seg = seg - float(np.mean(seg))
    win = windows.hann(seg.size, sym=False)
    nfft = max(4096, 1 << int(np.ceil(np.log2(seg.size * 4))))

    mag = np.abs(np.fft.rfft(seg * win, n=nfft))
    freqs_hz = np.fft.rfftfreq(nfft, d=dt_s)

    min_freq_hz = 3.0 / (seg.size * dt_s)
    valid = freqs_hz >= min_freq_hz
    if not np.any(valid):
        return 0.0

    valid_idx = np.flatnonzero(valid)
    mag_valid = mag[valid_idx]
    median_mag = float(np.median(mag_valid))
    if median_mag <= 0.0:
        return 0.0

    rel_peak = int(np.argmax(mag_valid))
    if float(mag_valid[rel_peak]) < min_snr * median_mag:
        return 0.0

    peak_bin = int(valid_idx[rel_peak])
    if 1 <= peak_bin < mag.size - 1:
        y0 = float(mag[peak_bin - 1])
        y1 = float(mag[peak_bin])
        y2 = float(mag[peak_bin + 1])
        denom = y0 - 2.0 * y1 + y2
        if denom < 0.0:
            delta = 0.5 * (y0 - y2) / denom
            df_hz = float(freqs_hz[1] - freqs_hz[0])
            return float(freqs_hz[peak_bin] + delta * df_hz)

    return float(freqs_hz[peak_bin])
