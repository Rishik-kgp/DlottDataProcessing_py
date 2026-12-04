"""Unit and ground-truth verification tests for v0.1 DSP routines."""

from __future__ import annotations

import numpy as np
import pytest

from pdv.dsp.models import STFTConfig
from pdv.dsp.peaks import compute_peak_alg_velocity
from pdv.dsp.postproc import apply_window_correction
from pdv.dsp.stft import compute_stft_velocity
from pdv.dsp.timing import (
    align_trigger_time,
    estimate_baseline_f0_hz,
    find_signal_onset_idx,
)
from pdv.io.demo import generate_demo_shot


def test_trigger_alignment_and_legacy_parity() -> None:
    """Verify 90% rising-edge alignment and legacy unit-mismatch parity flag."""
    shot, _ = generate_demo_shot(t_trig_ns=80.0, noise_std_v=0.0)
    aligned = align_trigger_time(shot, trig_offset_ns=33.0, legacy_trigger_bug=False)
    aligned_bug = align_trigger_time(shot, trig_offset_ns=33.0, legacy_trigger_bug=True)

    assert np.isclose(aligned.time_ns[1] - aligned.time_ns[0], 0.04, atol=1e-9)
    # Fixed trigger alignment aligns 90% rise (~79.7 ns) strictly earlier than peak
    assert aligned.t90_ns < aligned_bug.t90_ns
    assert aligned.t90_ns == pytest.approx(80.0, abs=1.5)


def test_onset_and_auto_f0_homodyne_vs_heterodyne() -> None:
    """Verify onset detection and auto-f0 recovery for baseband vs 2 GHz carrier."""
    shot_hom, _ = generate_demo_shot(f0_hz=0.0, t_onset_ns=130.0, noise_std_v=0.01)
    aligned_hom = align_trigger_time(shot_hom, trig_offset_ns=33.0)
    t0_hom = find_signal_onset_idx(aligned_hom.voltages_v[:, 0])
    f0_hom = estimate_baseline_f0_hz(
        aligned_hom.time_ns, aligned_hom.voltages_v[:, 0], t0_hom
    )
    assert aligned_hom.time_ns[t0_hom] == pytest.approx(
        130.0 + aligned_hom.t_offset_ns, abs=2.0
    )
    assert f0_hom == 0.0

    shot_het, _ = generate_demo_shot(f0_hz=2.0e9, t_onset_ns=130.0, noise_std_v=0.01)
    aligned_het = align_trigger_time(shot_het, trig_offset_ns=33.0)
    # Use known pre-onset region (first 2500 samples = 100 ns) since carrier is active
    f0_het = estimate_baseline_f0_hz(
        aligned_het.time_ns, aligned_het.voltages_v[:, 0], 2500
    )
    assert f0_het == pytest.approx(2.0e9, abs=5.0e6)


def test_stft_recovers_homodyne_and_heterodyne_velocity() -> None:
    """Verify STFT recovers constant-to-ramp synthetic velocity profile accurately."""
    for f0_hz in (0.0, 2.0e9):
        shot, v_true = generate_demo_shot(f0_hz=f0_hz, noise_std_v=0.01)
        aligned = align_trigger_time(shot, trig_offset_ns=33.0)
        cfg = STFTConfig(
            time_window_ns=5.0,
            overlap_fraction=0.984,
            zero_pad_factor=10,
            f0_hz=f0_hz,
            wcf=1.0,
        )
        res = compute_stft_velocity(aligned, cfg)

        t_true = aligned.time_ns
        v_interp = np.interp(res.vel_time_ns, t_true, v_true)
        # Evaluate inside plateau + ramp after window settles past onset
        t_onset_aligned = 130.0 + aligned.t_offset_ns + 4.0
        mask = res.vel_time_ns >= t_onset_aligned
        rmse = float(np.sqrt(np.mean((res.velocity_kms[mask] - v_interp[mask]) ** 2)))
        assert rmse < 0.04, f"RMSE too high ({rmse:.4f} km/s) for f0={f0_hz}"


def test_peak_alg_recovers_fringe_velocity_and_wcf() -> None:
    """Verify Peak Alg. recovers constant-to-ramp velocity and respects WCF."""
    shot, v_true = generate_demo_shot(f0_hz=0.0, noise_std_v=0.005)
    aligned = align_trigger_time(shot, trig_offset_ns=33.0)
    res = compute_peak_alg_velocity(aligned, thresh_rms_mult=5.0, wcf=1.0)
    res_wcf = compute_peak_alg_velocity(aligned, thresh_rms_mult=5.0, wcf=1.264)

    assert res.vel_time_ns.size > 50
    assert np.allclose(res_wcf.velocity_kms, res.v_apparent_kms / 1.264)

    v_interp = np.interp(res.vel_time_ns, aligned.time_ns, v_true)
    mask = res.vel_time_ns >= (135.0 + aligned.t_offset_ns)
    median_err = float(np.median(np.abs(res.velocity_kms[mask] - v_interp[mask])))
    assert median_err < 0.08


def test_apply_window_correction_validation() -> None:
    """Verify WCF division and invalid-factor rejection."""
    v = np.array([1.0, 2.0, 3.0], dtype=np.float64)
    np.testing.assert_allclose(apply_window_correction(v, 2.0), [0.5, 1.0, 1.5])
    with pytest.raises(ValueError, match="wcf"):
        apply_window_correction(v, 0.0)
