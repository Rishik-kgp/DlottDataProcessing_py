"""Parsers for ``SaveData/*.txt`` PDV timing and window-correction tables."""

from __future__ import annotations

import re
from pathlib import Path

from pdv.dsp.models import TimingParams

DEFAULT_WINDOW_CORRECTIONS: dict[str, float] = {
    "None": 1.0000,
    "Pyrex": 1.0627,
    "LiF": 1.264,
    "Sapphire": 1.729,
    "Quartz": 1.076,
}

_TIMING_OFFSET_RE = re.compile(
    r"Current\s+Timing\s*:\s*([+-]?\d+(?:\.\d+)?)\s*ns",
    re.IGNORECASE,
)
_TIMING_CH_RE = re.compile(
    r"PDV\s+Channels\s+in\s+Use[^:]*:\s*([\d,\s]+)",
    re.IGNORECASE,
)
_WCF_ROW_RE = re.compile(r"^\s*([A-Za-z][A-Za-z0-9_]*)\s+([+-]?\d+(?:\.\d+)?)\s*$")


def load_timing_params(path: Path) -> TimingParams:
    """Parse ``SaveData/PDVTimingParams.txt`` into :class:`TimingParams`.

    Parameters
    ----------
    path : Path
        Path to ``PDVTimingParams.txt``.

    Returns
    -------
    TimingParams
        Parsed ``trig_offset_ns`` ``[ns]`` and 1-based ``pdv_channels_1based``.

    Raises
    ------
    FileNotFoundError
        If ``path`` does not exist.
    ValueError
        If timing offset or channel list cannot be extracted.
    """
    if not path.is_file():
        msg = f"Timing parameters file not found: {path}"
        raise FileNotFoundError(msg)

    text = path.read_text(encoding="utf-8", errors="replace")
    offset_match = _TIMING_OFFSET_RE.search(text)
    if offset_match is None:
        msg = f"Could not parse trigger offset in {path}"
        raise ValueError(msg)
    trig_offset_ns = float(offset_match.group(1))

    ch_match = _TIMING_CH_RE.search(text)
    if ch_match is None:
        msg = f"Could not parse PDV channel list in {path}"
        raise ValueError(msg)
    channels = tuple(
        int(tok.strip()) for tok in ch_match.group(1).split(",") if tok.strip()
    )
    if not channels:
        msg = f"Empty PDV channel list in {path}"
        raise ValueError(msg)

    return TimingParams(trig_offset_ns=trig_offset_ns, pdv_channels_1based=channels)


def load_window_corrections(path: Path) -> dict[str, float]:
    """Parse ``SaveData/WindowCorrectionDB.txt`` into material-to-WCF mapping.

    Parameters
    ----------
    path : Path
        Path to ``WindowCorrectionDB.txt``.

    Returns
    -------
    dict[str, float]
        Mapping from window material name to dimensionless correction factor.

    Raises
    ------
    FileNotFoundError
        If ``path`` does not exist.
    ValueError
        If no valid ``Material Value`` entries are found.
    """
    if not path.is_file():
        msg = f"Window correction file not found: {path}"
        raise FileNotFoundError(msg)

    table: dict[str, float] = {}
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        match = _WCF_ROW_RE.match(line)
        if match is not None:
            table[match.group(1)] = float(match.group(2))

    if not table:
        msg = f"No window correction entries parsed from {path}"
        raise ValueError(msg)
    return table
