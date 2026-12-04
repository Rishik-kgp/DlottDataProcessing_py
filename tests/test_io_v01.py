"""Integration tests for Tektronix ASCII and SaveData config loaders."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from pdv.dsp.stft import compute_stft_velocity
from pdv.dsp.timing import align_trigger_time
from pdv.io.config import load_timing_params, load_window_corrections
from pdv.io.tektronix import load_tektronix_shot

REPO_ROOT = Path(__file__).resolve().parents[1]
EXAMPLES_DIR = REPO_ROOT / "Examples"
SAVEDATA_DIR = REPO_ROOT / "SaveData"


def test_load_savedata_configs() -> None:
    """Verify ``PDVTimingParams.txt`` and ``WindowCorrectionDB.txt`` parsing."""
    timing = load_timing_params(SAVEDATA_DIR / "PDVTimingParams.txt")
    assert timing.trig_offset_ns == pytest.approx(33.0)
    assert timing.pdv_channels_1based == (1, 2, 4)

    wcf = load_window_corrections(SAVEDATA_DIR / "WindowCorrectionDB.txt")
    assert wcf["None"] == pytest.approx(1.0)
    assert wcf["Pyrex"] == pytest.approx(1.0627)
    assert wcf["LiF"] == pytest.approx(1.264)
    assert wcf["Sapphire"] == pytest.approx(1.729)
    assert wcf["Quartz"] == pytest.approx(1.076)


def test_load_examples_4ch_and_2ch_and_run_stft() -> None:
    """Verify real 4-ch (103) and 2-ch (105) Tektronix files load and process."""
    shot_103 = load_tektronix_shot(EXAMPLES_DIR / "103_Ch1.txt")
    assert shot_103.time_raw_s.shape == (10000,)
    assert shot_103.voltages_v.shape == (10000, 4)
    assert shot_103.timing_col == 2
    assert shot_103.pdv_cols == (0, 1, 3)

    shot_103_legacy = load_tektronix_shot(
        EXAMPLES_DIR / "103_Ch1.txt", legacy_skip_31_tokens=True
    )
    assert shot_103_legacy.time_raw_s.shape == (9995,)
    assert np.allclose(shot_103_legacy.time_raw_s, shot_103.time_raw_s[5:])

    shot_105 = load_tektronix_shot(EXAMPLES_DIR / "105_Ch1.txt")
    assert shot_105.time_raw_s.shape == (10000,)
    assert shot_105.voltages_v.shape == (10000, 2)
    assert shot_105.timing_col == 1
    assert shot_105.pdv_cols == (0,)

    aligned = align_trigger_time(shot_103, trig_offset_ns=33.0)
    stft_res = compute_stft_velocity(aligned)
    assert stft_res.spectrogram_avg.ndim == 2
    assert stft_res.vel_time_ns.shape[0] == stft_res.spectrogram_avg.shape[1]
    assert np.all(np.isfinite(stft_res.velocity_kms))
