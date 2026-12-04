"""Built-in synthetic constant-to-ramp PDV Demo Shot generator."""

from __future__ import annotations

import numpy as np

from pdv.dsp.models import Float1D, RawShot


def generate_demo_shot(
    *,
    duration_ns: float = 400.0,
    dt_ns: float = 0.04,
    wavelength_nm: float = 1550.0,
    f0_hz: float = 0.0,
    t_trig_ns: float = 80.0,
    t_onset_ns: float = 130.0,
    t_ramp_start_ns: float = 220.0,
    v_plateau_kms: float = 1.2,
    v_ramp_end_kms: float = 2.6,
    noise_std_v: float = 0.015,
    seed: int = 42,
) -> tuple[RawShot, Float1D]:
    """Generate a synthetic 4-channel constant-to-ramp PDV Demo Shot.

    Creates a realistic 4-channel capture (PDV Ch1, Ch2, Ch4 at 120-degree
    quadrature phase offsets, plus a Trigger pulse on Ch3) for immediate UI and
    DSP testing without external oscilloscope files.

    Parameters
    ----------
    duration_ns : float, optional
        Total capture duration in nanoseconds ``[ns]``. Default is ``400.0``.
    dt_ns : float, optional
        Sample interval in nanoseconds ``[ns]``. Default is ``0.04`` (25 GS/s).
    wavelength_nm : float, optional
        PDV laser wavelength in nanometers ``[nm]``. Default is ``1550.0``.
    f0_hz : float, optional
        Heterodyne carrier frequency in hertz ``[Hz]``. Default ``0.0``
        produces a baseband homodyne signal.
    t_trig_ns : float, optional
        Trigger rising-edge midpoint in zero-based raw time ``[ns]``. Default
        is ``80.0``.
    t_onset_ns : float, optional
        Shock velocity onset time in zero-based raw time ``[ns]``. Default is
        ``130.0``.
    t_ramp_start_ns : float, optional
        Time at which the constant plateau begins ramping upward ``[ns]``.
        Default is ``220.0``.
    v_plateau_kms : float, optional
        Constant plateau velocity in ``[km/s]``. Default is ``1.2``.
    v_ramp_end_kms : float, optional
        Final velocity at the end of the ramp in ``[km/s]``. Default ``2.6``.
    noise_std_v : float, optional
        Gaussian voltage noise standard deviation in ``[V]``. Default ``0.015``.
    seed : int, optional
        Random seed for reproducible noise. Default is ``42``.

    Returns
    -------
    tuple[RawShot, NDArray[np.float64]]
        ``(raw_shot, v_true_kms)`` where ``raw_shot.time_raw_s`` has shape
        ``(N,)`` ``[s]``, ``raw_shot.voltages_v`` has shape ``(N, 4)`` ``[V]``,
        and ``v_true_kms`` has shape ``(N,)`` ``[km/s]``.
    """
    n_samples = int(round(duration_ns / dt_ns))
    t_zero_ns = np.arange(n_samples, dtype=np.float64) * dt_ns
    # Emulate Tektronix negative pre-trigger offset (-72 ns)
    time_raw_s = np.asarray((t_zero_ns - 72.0) * 1e-9, dtype=np.float64)

    v_true_kms = np.zeros(n_samples, dtype=np.float64)
    in_plateau = (t_zero_ns >= t_onset_ns) & (t_zero_ns < t_ramp_start_ns)
    in_ramp = t_zero_ns >= t_ramp_start_ns
    v_true_kms[in_plateau] = v_plateau_kms
    if np.any(in_ramp):
        ramp_frac = (t_zero_ns[in_ramp] - t_ramp_start_ns) / max(
            dt_ns, duration_ns - t_ramp_start_ns
        )
        v_true_kms[in_ramp] = v_plateau_kms + ramp_frac * (
            v_ramp_end_kms - v_plateau_kms
        )

    # Instantaneous beat frequency: f(t) = f0 + 2 * v(t) / lambda0
    v_m_s = v_true_kms * 1e3
    lambda_m = wavelength_nm * 1e-9
    freq_inst_hz = f0_hz + (2.0 * v_m_s) / lambda_m
    dt_s = dt_ns * 1e-9
    phase_rad = 2.0 * np.pi * np.cumsum(freq_inst_hz) * dt_s

    rng = np.random.default_rng(seed)
    active_envelope = np.where(t_zero_ns >= t_onset_ns, 1.0, 0.0)
    envelope = np.ones(n_samples, dtype=np.float64) if f0_hz > 0.0 else active_envelope

    drift = 0.04 * (t_zero_ns / duration_ns)
    pdv_amps = (0.35, 0.37, 0.34)
    pdv_phases = (0.0, 2.0 * np.pi / 3.0, 4.0 * np.pi / 3.0)

    ch1 = (
        pdv_amps[0] * envelope * np.sin(phase_rad + pdv_phases[0])
        + 0.03
        + drift
        + rng.normal(0.0, noise_std_v, n_samples)
    )
    ch2 = (
        pdv_amps[1] * envelope * np.sin(phase_rad + pdv_phases[1])
        - 0.02
        + 0.5 * drift
        + rng.normal(0.0, noise_std_v, n_samples)
    )
    ch4 = (
        pdv_amps[2] * envelope * np.sin(phase_rad + pdv_phases[2])
        + 0.01
        - 0.4 * drift
        + rng.normal(0.0, noise_std_v, n_samples)
    )

    # Smooth step trigger pulse on Ch3 rising through 90% near t_trig_ns
    trig_pulse = 0.115 * 0.5 * (1.0 + np.tanh((t_zero_ns - (t_trig_ns - 1.2)) / 0.8))
    decay = np.exp(-(t_zero_ns - (t_trig_ns + 40.0)) / 30.0)
    trig_pulse = np.where(t_zero_ns > t_trig_ns + 40.0, trig_pulse * decay, trig_pulse)
    ch3 = trig_pulse + rng.normal(0.0, 0.001, n_samples)

    voltages_v = np.column_stack([ch1, ch2, ch3, ch4]).astype(np.float64)
    raw_shot = RawShot(
        shot_id="DEMO_ConstantToRamp",
        time_raw_s=time_raw_s,
        voltages_v=voltages_v,
        channel_numbers=(1, 2, 3, 4),
        timing_col=2,
        pdv_cols=(0, 1, 3),
    )
    return raw_shot, v_true_kms
