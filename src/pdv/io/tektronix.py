"""Tektronix tab-delimited ASCII oscilloscope readers."""

from __future__ import annotations

import re
from pathlib import Path

import numpy as np

from pdv.dsp.models import Float1D, RawShot

_CH_PATTERN = re.compile(r"^(?P<prefix>.+?)Ch(?P<ch>\d+)\.txt$", re.IGNORECASE)


def read_tektronix_channel(
    path: Path,
    *,
    legacy_skip_31_tokens: bool = False,
) -> tuple[Float1D, Float1D, dict[str, str]]:
    """Parse a single Tektronix ASCII channel export file.

    Parameters
    ----------
    path : Path
        Filesystem path to a single Tektronix ``*Ch*.txt`` file.
    legacy_skip_31_tokens : bool, optional
        If ``True``, mimics MATLAB ``MainPDVData.Readtxt`` by skipping the first
        31 whitespace-delimited tokens (which discards the first 5 samples of a
        standard 10,000-line Tektronix export). Default ``False`` preserves all
        waveform samples.

    Returns
    -------
    tuple[NDArray[np.float64], NDArray[np.float64], dict[str, str]]
        ``(time_raw_s, voltage_v, metadata)`` where ``time_raw_s`` has shape
        ``(N,)`` in seconds ``[s]`` and ``voltage_v`` has shape ``(N,)`` in
        volts ``[V]``.

    Raises
    ------
    FileNotFoundError
        If ``path`` does not exist.
    ValueError
        If no numeric ``(time, voltage)`` samples can be parsed.
    """
    if not path.is_file():
        msg = f"Oscilloscope file not found: {path}"
        raise FileNotFoundError(msg)

    raw_text = path.read_text(encoding="utf-8", errors="replace")

    if legacy_skip_31_tokens:
        tokens = raw_text.split()
        if len(tokens) <= 31:
            msg = f"Insufficient tokens ({len(tokens)}) in {path}"
            raise ValueError(msg)
        numeric = np.array([float(tok) for tok in tokens[31:]], dtype=np.float64)
        n_pairs = numeric.size // 2
        if n_pairs == 0:
            msg = f"No waveform pairs parsed after 31-token skip in {path}"
            raise ValueError(msg)
        pairs = numeric[: 2 * n_pairs].reshape(n_pairs, 2)
        return (
            np.asarray(pairs[:, 0], dtype=np.float64),
            np.asarray(pairs[:, 1], dtype=np.float64),
            {},
        )

    times: list[float] = []
    volts: list[float] = []
    metadata: dict[str, str] = {}

    for line_idx, line in enumerate(raw_text.splitlines()):
        stripped = line.strip()
        if not stripped:
            continue
        parts = line.split("\t")
        if line_idx < 6 and len(parts) >= 3:
            key = parts[0].strip().strip('"')
            val = parts[1].strip()
            unit = parts[2].strip().strip('"')
            if key:
                metadata[key] = f"{val} {unit}".strip()
        toks = stripped.split()
        if len(toks) < 2:
            continue
        try:
            t_val = float(toks[-2])
            v_val = float(toks[-1])
        except ValueError:
            continue
        times.append(t_val)
        volts.append(v_val)

    if not times:
        msg = f"No numeric (time, voltage) samples found in {path}"
        raise ValueError(msg)

    return (
        np.array(times, dtype=np.float64),
        np.array(volts, dtype=np.float64),
        metadata,
    )


def load_tektronix_shot(
    ch1_path: Path,
    *,
    legacy_skip_31_tokens: bool = False,
) -> RawShot:
    """Load all sibling oscilloscope channel files belonging to a PDV shot.

    Parameters
    ----------
    ch1_path : Path
        Path to any channel file in the shot (typically ``*Ch1.txt``).
    legacy_skip_31_tokens : bool, optional
        Passed through to :func:`read_tektronix_channel`. Default ``False``.

    Returns
    -------
    RawShot
        Multi-channel capture with ``time_raw_s`` of shape ``(N,)`` ``[s]`` and
        ``voltages_v`` of shape ``(N, C)`` ``[V]``.

    Raises
    ------
    FileNotFoundError
        If ``ch1_path`` does not exist.
    ValueError
        If channel files have mismatched sample counts or unsupported layouts.
    """
    if not ch1_path.is_file():
        msg = f"Shot file not found: {ch1_path}"
        raise FileNotFoundError(msg)

    match = _CH_PATTERN.match(ch1_path.name)
    if match is None:
        time_s, volt_v, _ = read_tektronix_channel(
            ch1_path, legacy_skip_31_tokens=legacy_skip_31_tokens
        )
        return RawShot(
            shot_id=ch1_path.stem,
            time_raw_s=time_s,
            voltages_v=volt_v[:, np.newaxis],
            channel_numbers=(1,),
            timing_col=0,
            pdv_cols=(0,),
        )

    prefix = match.group("prefix")
    parent = ch1_path.parent
    available: dict[int, Path] = {}
    for ch_num in (1, 2, 3, 4):
        candidate = parent / f"{prefix}Ch{ch_num}.txt"
        if candidate.is_file():
            available[ch_num] = candidate

    channels: tuple[int, ...]
    if set(available) >= {1, 2, 3, 4}:
        channels = (1, 2, 3, 4)
    elif set(available) >= {1, 3}:
        channels = (1, 3)
    else:
        channels = tuple(sorted(available))

    time_ref: Float1D | None = None
    volt_cols: list[Float1D] = []

    for ch_num in channels:
        t_s, v_v, _ = read_tektronix_channel(
            available[ch_num], legacy_skip_31_tokens=legacy_skip_31_tokens
        )
        if time_ref is None:
            time_ref = t_s
        elif t_s.shape != time_ref.shape:
            msg = (
                f"Channel {ch_num} sample count {t_s.size} differs from "
                f"channel {channels[0]} count {time_ref.size}"
            )
            raise ValueError(msg)
        volt_cols.append(v_v)

    assert time_ref is not None
    voltages_v = np.column_stack(volt_cols).astype(np.float64, copy=False)

    if channels == (1, 2, 3, 4):
        timing_col = 2
        pdv_cols: tuple[int, ...] = (0, 1, 3)
    elif channels == (1, 3):
        timing_col = 1
        pdv_cols = (0,)
    else:
        timing_col = channels.index(3) if 3 in channels else 0
        pdv_cols = tuple(idx for idx, ch in enumerate(channels) if ch != 3) or (0,)

    shot_id = prefix.rstrip("_- ") or ch1_path.stem
    return RawShot(
        shot_id=shot_id,
        time_raw_s=time_ref,
        voltages_v=voltages_v,
        channel_numbers=channels,
        timing_col=timing_col,
        pdv_cols=pdv_cols,
    )
