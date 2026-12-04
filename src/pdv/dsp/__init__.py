"""Pure NumPy/SciPy PDV DSP routines (zero UI or I/O imports)."""

from __future__ import annotations

from pdv.dsp.models import (
    AlignedShot,
    Float1D,
    Float2D,
    PeakAlgResult,
    RawShot,
    STFTConfig,
    STFTResult,
    TimingParams,
)
from pdv.dsp.peaks import (
    compute_peak_alg_velocity,
    detect_extrema_hysteresis,
    matlab_smooth,
    refine_peaks_quadratic,
)
from pdv.dsp.postproc import apply_window_correction
from pdv.dsp.stft import (
    compute_stft_velocity,
    detrend_and_equalize,
    frequency_to_velocity_kms,
    refine_stft_peaks_quadratic,
)
from pdv.dsp.timing import (
    align_trigger_time,
    estimate_baseline_f0_hz,
    find_signal_onset_idx,
)

__all__ = [
    "AlignedShot",
    "Float1D",
    "Float2D",
    "PeakAlgResult",
    "RawShot",
    "STFTConfig",
    "STFTResult",
    "TimingParams",
    "align_trigger_time",
    "apply_window_correction",
    "compute_peak_alg_velocity",
    "compute_stft_velocity",
    "detect_extrema_hysteresis",
    "detrend_and_equalize",
    "estimate_baseline_f0_hz",
    "find_signal_onset_idx",
    "frequency_to_velocity_kms",
    "matlab_smooth",
    "refine_peaks_quadratic",
    "refine_stft_peaks_quadratic",
]
