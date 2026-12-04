"""Post-processing corrections for PDV velocity lineouts."""

from __future__ import annotations

import numpy as np

from pdv.dsp.models import Float1D


def apply_window_correction(v_apparent_kms: Float1D, wcf: float) -> Float1D:
    """Convert apparent PDV velocity to true particle velocity via window factor.

    Parameters
    ----------
    v_apparent_kms : NDArray[np.float64]
        1D apparent velocity trace of shape ``(K,)`` in ``[km/s]``.
    wcf : float
        Window refractive-index correction factor (dimensionless, must be ``> 0``).

    Returns
    -------
    NDArray[np.float64]
        1D true particle velocity ``u_p = v_apparent / wcf`` of shape ``(K,)``
        in ``[km/s]``.

    Raises
    ------
    ValueError
        If ``wcf <= 0`` or is non-finite.
    """
    if not np.isfinite(wcf) or wcf <= 0.0:
        msg = f"wcf must be a finite positive scalar, got {wcf}"
        raise ValueError(msg)
    arr = np.asarray(v_apparent_kms, dtype=np.float64)
    return np.asarray(arr / wcf, dtype=np.float64)
