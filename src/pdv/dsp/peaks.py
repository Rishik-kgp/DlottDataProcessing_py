"""Fringe-counting PDV peak extraction (`PeakDet4`) and parabolic vertex refinement."""

from __future__ import annotations

from collections.abc import Callable

import numpy as np

from pdv.dsp.models import AlignedShot, Float1D, Float2D, PeakAlgResult
from pdv.dsp.postproc import apply_window_correction
from pdv.dsp.timing import find_signal_onset_idx


def matlab_smooth(y: Float1D, span: int) -> Float1D:
    """Apply symmetric edge-tapered moving average matching MATLAB ``smooth``.

    Parameters
    ----------
    y : NDArray[np.float64]
        1D input array of shape ``(N,)``.
    span : int
        Moving-average window width. Even spans are decremented by 1;
        spans ``<= 1`` return a copy of ``y``.

    Returns
    -------
    NDArray[np.float64]
        Smoothed 1D array of shape ``(N,)``.
    """
    arr = np.asarray(y, dtype=np.float64)
    n = int(arr.size)
    if n == 0 or span <= 1:
        return arr.copy()

    eff_span = min(span, n)
    if eff_span % 2 == 0:
        eff_span -= 1
    if eff_span <= 1:
        return arr.copy()

    half = eff_span // 2
    out = np.empty(n, dtype=np.float64)

    if n > eff_span - 1:
        kernel = np.ones(eff_span, dtype=np.float64) / float(eff_span)
        interior = np.convolve(arr, kernel, mode="valid")
        out[half : n - half] = interior

    for i in range(half):
        w_left = i
        out[i] = float(np.mean(arr[: 2 * w_left + 1]))
        j = n - 1 - i
        out[j] = float(np.mean(arr[j - w_left :]))

    return out


def detect_extrema_hysteresis(
    v: Float1D,
    delta: float,
    x: Float1D | None = None,
) -> tuple[Float2D, Float2D]:
    """Detect local maxima and minima via Billauer hysteresis (``peakdet``).

    Parameters
    ----------
    v : NDArray[np.float64]
        1D signal vector of shape ``(M,)`` in ``[V]``.
    delta : float
        Positive hysteresis prominence threshold in ``[V]``.
    x : NDArray[np.float64] | None, optional
        1D coordinate axis of shape ``(M,)`` in ``[ns]``. Defaults to
        ``0, 1, ..., M - 1``.

    Returns
    -------
    tuple[NDArray[np.float64], NDArray[np.float64]]
        ``(maxtab, mintab)`` each of shape ``(P, 2)`` with columns
        ``[x_val, y_val]``.

    Raises
    ------
    ValueError
        If ``delta <= 0`` or ``x`` and ``v`` shapes differ.
    """
    if delta <= 0.0:
        msg = f"delta must be positive, got {delta}"
        raise ValueError(msg)

    v_arr = np.asarray(v, dtype=np.float64).ravel()
    if x is None:
        x_arr = np.arange(v_arr.size, dtype=np.float64)
    else:
        x_arr = np.asarray(x, dtype=np.float64).ravel()
        if x_arr.size != v_arr.size:
            msg = f"Length mismatch: v={v_arr.size}, x={x_arr.size}"
            raise ValueError(msg)

    max_list: list[tuple[float, float]] = []
    min_list: list[tuple[float, float]] = []

    mn = float("inf")
    mx = float("-inf")
    mn_pos = float("nan")
    mx_pos = float("nan")
    look_for_max = True

    for i in range(v_arr.size):
        val = float(v_arr[i])
        pos = float(x_arr[i])
        if val > mx:
            mx = val
            mx_pos = pos
        if val < mn:
            mn = val
            mn_pos = pos

        if look_for_max:
            if val < mx - delta:
                max_list.append((mx_pos, mx))
                mn = val
                mn_pos = pos
                look_for_max = False
        elif val > mn + delta:
            min_list.append((mn_pos, mn))
            mx = val
            mx_pos = pos
            look_for_max = True

    maxtab = (
        np.array(max_list, dtype=np.float64)
        if max_list
        else np.empty((0, 2), dtype=np.float64)
    )
    mintab = (
        np.array(min_list, dtype=np.float64)
        if min_list
        else np.empty((0, 2), dtype=np.float64)
    )
    return maxtab, mintab


def refine_peaks_quadratic(
    time_ns: Float1D,
    raw_volt_v: Float1D,
    high: Float2D,
    low: Float2D,
    *,
    max_shift_ns: float = 1.0,
) -> tuple[Float2D, Float2D]:
    """Refine extremum timestamps via quadratic fitting on raw voltage.

    Parameters
    ----------
    time_ns : NDArray[np.float64]
        1D time axis of shape ``(N,)`` in ``[ns]``.
    raw_volt_v : NDArray[np.float64]
        1D unsmoothed channel voltage of shape ``(N,)`` in ``[V]``.
    high : NDArray[np.float64]
        Detected maxima of shape ``(P_hi, 2)`` ``[time_ns, volt_v]``.
    low : NDArray[np.float64]
        Detected minima of shape ``(P_lo, 2)`` ``[time_ns, volt_v]``.
    max_shift_ns : float, optional
        Maximum allowed vertex adjustment ``|t_peak - t_old|`` in ``[ns]``
        before reverting to the discrete extremum. Default is ``1.0``.

    Returns
    -------
    tuple[NDArray[np.float64], NDArray[np.float64]]
        Refined ``(new_high, new_low)`` arrays each of shape ``(P, 2)``.
    """
    n_hi = high.shape[0]
    n_lo = low.shape[0]
    if n_hi + n_lo < 2:
        return high.copy(), low.copy()

    tagged_hi = np.column_stack([high, np.ones(n_hi, dtype=np.float64)])
    tagged_lo = np.column_stack([low, np.zeros(n_lo, dtype=np.float64)])
    old_peaks = np.vstack([tagged_hi, tagged_lo])
    order = np.argsort(old_peaks[:, 0], kind="mergesort")
    old_peaks = old_peaks[order]

    m_peaks = old_peaks.shape[0]
    new_high: list[tuple[float, float]] = []
    new_low: list[tuple[float, float]] = []

    for k in range(m_peaks):
        t_k = float(old_peaks[k, 0])
        v_k = float(old_peaks[k, 1])
        is_high_orig = bool(old_peaks[k, 2] > 0.5)

        if k == 0:
            t_next = float(old_peaks[1, 0])
            a = t_k - 0.5 * (t_next - t_k)
            b = t_k + 0.5 * (t_next - t_k)
        elif k == m_peaks - 1:
            t_prev = float(old_peaks[k - 1, 0])
            a = 0.5 * (t_prev + t_k)
            b = t_k + 0.5 * (t_k - t_prev)
        else:
            t_prev = float(old_peaks[k - 1, 0])
            t_next = float(old_peaks[k + 1, 0])
            a = 0.5 * (t_prev + t_k)
            b = 0.5 * (t_k + t_next)

        c_idx = max(0, int(np.searchsorted(time_ns, a, side="right")) - 1)
        d_idx = min(
            int(time_ns.size) - 1,
            int(np.searchsorted(time_ns, b, side="right")) - 1,
        )
        if d_idx - c_idx < 2:
            if is_high_orig:
                new_high.append((t_k, v_k))
            else:
                new_low.append((t_k, v_k))
            continue

        x_seg = time_ns[c_idx : d_idx + 1]
        y_seg = raw_volt_v[c_idx : d_idx + 1]
        # Shift x around segment center to maintain Vandermonde conditioning
        x_mid = float(x_seg[0])
        p = np.polyfit(x_seg - x_mid, y_seg, 2)
        if abs(p[0]) <= 1e-18:
            if is_high_orig:
                new_high.append((t_k, v_k))
            else:
                new_low.append((t_k, v_k))
            continue

        peak_pos = x_mid - float(p[1] / (2.0 * p[0]))
        if abs(peak_pos - t_k) < max_shift_ns:
            if peak_pos > float(time_ns[-1]):
                y_idx = 0
            else:
                y_idx = int(np.searchsorted(time_ns, peak_pos, side="left"))
                y_idx = min(y_idx, int(time_ns.size) - 1)
            pair = (peak_pos, float(raw_volt_v[y_idx]))
            if p[0] <= 0.0:
                new_high.append(pair)
            else:
                new_low.append(pair)
        elif is_high_orig:
            new_high.append((t_k, v_k))
        else:
            new_low.append((t_k, v_k))

    hi_arr = (
        np.array(new_high, dtype=np.float64)
        if new_high
        else np.empty((0, 2), dtype=np.float64)
    )
    lo_arr = (
        np.array(new_low, dtype=np.float64)
        if new_low
        else np.empty((0, 2), dtype=np.float64)
    )
    return hi_arr, lo_arr


def compute_peak_alg_velocity(
    aligned: AlignedShot,
    *,
    thresh_rms_mult: float = 5.0,
    wavelength_nm: float = 1550.0,
    wcf: float = 1.0,
    legacy_endpoint_bug: bool = False,
    progress_cb: Callable[[float], None] | None = None,
) -> PeakAlgResult:
    """Extract PDV velocity using multi-channel half-fringe peak counting.

    Parameters
    ----------
    aligned : AlignedShot
        Trigger-aligned waveform with ``time_ns`` shape ``(N,)`` ``[ns]`` and
        ``voltages_v`` shape ``(N, C)`` ``[V]``.
    thresh_rms_mult : float, optional
        Hysteresis prominence threshold in multiples of 2% pre-signal RMS.
        Default is ``5.0``.
    wavelength_nm : float, optional
        PDV laser wavelength in nanometers ``[nm]``. Default is ``1550.0``
        (giving ``0.3875`` ``[km*ns/s]`` per half-fringe).
    wcf : float, optional
        Window correction factor (dimensionless, ``> 0``). Default is ``1.0``.
    legacy_endpoint_bug : bool, optional
        If ``True``, reproduces the MATLAB ``PeakFitData.m:74`` timestamp
        deletion bug; ``False`` assigns half-fringe velocities to segment
        midpoints.
    progress_cb : Callable[[float], None] | None, optional
        Optional progress callback receiving values in ``[0.0, 1.0]``.

    Returns
    -------
    PeakAlgResult
        Non-uniform velocity timestamps ``(M,)`` ``[ns]``, apparent/corrected
        velocities ``(M,)`` ``[km/s]``, and per-channel extrema dictionary.
    """
    if progress_cb is not None:
        progress_cb(0.0)

    t0_idx = find_signal_onset_idx(aligned.voltages_v[:, 0])
    x0 = max(0, t0_idx - 2)
    t0_ns = float(aligned.time_ns[x0])
    half_fringe_um = (wavelength_nm / 4.0) * 1e-3  # 0.3875 um at 1550 nm

    peaks_per_channel: dict[int, Float2D] = {}
    vel_blocks: list[Float2D] = []
    n_pdv = len(aligned.pdv_cols)

    for idx_ch, col in enumerate(aligned.pdv_cols, start=1):
        raw_col = aligned.voltages_v[:, col]
        s_amp = matlab_smooth(raw_col, 5)

        raw_rms_count = 0.02 * raw_col.size
        n_rms = max(1, int(raw_rms_count))
        denom = raw_rms_count if raw_rms_count >= 1.0 else float(n_rms)
        rms = float(np.sqrt(np.sum(raw_col[:n_rms] ** 2) / denom))
        delta = max(1e-12, rms * thresh_rms_mult)

        high, low = detect_extrema_hysteresis(s_amp[x0:], delta, aligned.time_ns[x0:])
        high_ref, low_ref = refine_peaks_quadratic(aligned.time_ns, raw_col, high, low)

        anchor = np.array([[t0_ns, float(s_amp[x0])]], dtype=np.float64)
        parts = [anchor]
        if high_ref.size > 0:
            parts.append(high_ref)
        if low_ref.size > 0:
            parts.append(low_ref)
        xy_peaks = np.vstack(parts)
        xy_peaks = xy_peaks[np.argsort(xy_peaks[:, 0], kind="mergesort")]
        peaks_per_channel[col] = xy_peaks

        after = xy_peaks[xy_peaks[:, 0] > t0_ns]
        if after.shape[0] >= 2:
            dt = np.diff(after[:, 0])
            valid_dt = dt > 0.0
            if np.any(valid_dt):
                vel = half_fringe_um / dt[valid_dt]
                if legacy_endpoint_bug and not np.any(~valid_dt):
                    t_vel = np.delete(after[:, 0], vel.size - 1)
                else:
                    t_left = after[:-1, 0][valid_dt]
                    t_right = after[1:, 0][valid_dt]
                    t_vel = 0.5 * (t_left + t_right)
                vel_blocks.append(np.column_stack([t_vel, vel]))

        if progress_cb is not None:
            progress_cb(0.85 * (idx_ch / max(1, n_pdv)))

    anchor_vel = np.array([[t0_ns, 0.0]], dtype=np.float64)
    merged = np.vstack([anchor_vel, *vel_blocks]) if vel_blocks else anchor_vel
    merged = merged[np.argsort(merged[:, 0], kind="mergesort")]

    vel_time_ns = np.asarray(merged[:, 0], dtype=np.float64)
    v_apparent_kms = np.asarray(merged[:, 1], dtype=np.float64)
    if v_apparent_kms.size > 2:
        v_apparent_kms[2:] = matlab_smooth(v_apparent_kms[2:], 3)

    velocity_kms = apply_window_correction(v_apparent_kms, wcf)
    if progress_cb is not None:
        progress_cb(1.0)

    return PeakAlgResult(
        vel_time_ns=vel_time_ns,
        velocity_kms=velocity_kms,
        v_apparent_kms=v_apparent_kms,
        t0_ns=t0_ns,
        wcf_applied=wcf,
        peaks_per_channel=peaks_per_channel,
    )
