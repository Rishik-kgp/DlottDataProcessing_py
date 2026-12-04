# Software Architecture — `dlott-pdv` (Python PDV Port)

> **Authoritative References**:
> - [docs/CODEBASE_INVENTORY.md](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/docs/CODEBASE_INVENTORY.md) — MATLAB file classification (`Pure Math/DSP`, `GUI/Callback`, `I/O & Utility`, `Mixed (Tangled)`), shared-state audit, and toolbox equivalents.
> - [docs/DSP_SPEC.md](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/docs/DSP_SPEC.md) — mathematical equations, ingestion/export schemas, 20 documented MATLAB bugs (`B-01`–`B-20`), hardcoded constants, and Python function signature blueprint.
> - [docs/MATLAB_UI_ISSUES.md](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/docs/MATLAB_UI_ISSUES.md) — observed GUIDE UI clipping, contrast, and Command Window defects (`UI-01`–`UI-07`, `CW-01`–`CW-06`).

---

## 1. Architectural Vision & Goals

The legacy MATLAB PDV application (`GUI/mainPDV.m`, `Main Classes/MainPDVData.m`, `Enum/STFTData.m`, `Enum/PeakFitData.m`) concentrates file I/O, GUI widget queries, interactive `ginput` prompts, plotting, SQL calls, and numerical DSP inside `Mixed (Tangled)` handle classes. As documented in [docs/DSP_SPEC.md](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/docs/DSP_SPEC.md) and [docs/MATLAB_UI_ISSUES.md](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/docs/MATLAB_UI_ISSUES.md), that coupling caused silent 4-channel STFT bugs (`B-02`), trigger unit-comparison errors (`B-01`), broken session reloads (`B-12`), coordinate-frame mismatches (`B-06`), and severe GUIDE layout clipping (`UI-01`–`UI-07`).

`dlott-pdv` untangles these responsibilities into a **strict, unidirectional layered architecture** under `src/pdv/`:

1. **Pure, Deterministic DSP (`src/pdv/dsp/`)**: Isolated `NumPy`/`SciPy` (and optional `Numba`) mathematics with zero UI, file-system, or database coupling.
2. **Legacy Bug Resolution with Golden-File Parity**: Fixes all 20 MATLAB defects (`B-01`–`B-20`) by default while providing explicit opt-in `legacy_*` parity flags on relevant functions so tests can verify regression behavior against `Examples/`.
3. **Modern PDV Capabilities**: Extends the homodyne-only ($\lambda_0 = 1550\text{ nm}$) MATLAB pipeline to support optional heterodyne carrier ($f_0$) detection/subtraction, automated $t_0$ onset detection, 2D time-frequency ROI masking, command-pattern undo/redo, and declarative headless batch processing.
4. **Responsive Desktop Canvas (`src/pdv/ui/`)**: Replaces fixed-pixel MATLAB GUIDE dialogs with a resizable, dark/light-theme-aware **PySide6 + PyQtGraph** workspace backed by `.pdvproj` versioned project bundles.

---

## 2. Strict Layer Boundaries & Dependency DAG

Dependencies MUST flow strictly downward along the directed acyclic graph below. Upward or cross-cutting imports are forbidden and enforced via AST static checks in `tests/`.

```mermaid
flowchart TD
    UI["src/pdv/ui/<br/>PySide6 + PyQtGraph Canvas, Undo/Redo, .pdvproj"]
    PIPE["src/pdv/pipeline/<br/>YAML/JSON Batch Recipes, Auto f0/t0, CLI"]
    IO["src/pdv/io/<br/>Scope Readers, Legacy .mat, HDF5/CSV, .pdvproj I/O"]
    DSP["src/pdv/dsp/<br/>Pure NumPy/SciPy/Numba Math (Zero UI/I/O)"]
    TESTS["tests/<br/>Pytest Suite + Synthetic Ground-Truth Generator"]

    UI --> PIPE
    UI --> IO
    UI --> DSP
    PIPE --> IO
    PIPE --> DSP
    IO --> DSP

    TESTS -.-> UI
    TESTS -.-> PIPE
    TESTS -.-> IO
    TESTS -.-> DSP
```

### 2.1 Allowed vs. Forbidden Dependency Matrix

| Layer | Directory | Allowed Internal Imports | Allowed External Libraries | Explicitly Forbidden Imports & Side Effects |
| --- | --- | --- | --- | --- |
| **DSP Core** | `src/pdv/dsp/` | `pdv.dsp.*` only | Python stdlib (`dataclasses`, `typing`, `math`), `numpy`, `scipy`, optional `numba` | **ZERO UI** (`PySide6`, `PyQt6`, `pyqtgraph`, `matplotlib`, `tkinter`), **ZERO I/O** (`h5py`, `yaml`, `json`, `csv`, `pathlib.Path.open`, `os.chdir`), `pdv.io`, `pdv.pipeline`, `pdv.ui`, global mutable state |
| **I/O & Persistence** | `src/pdv/io/` | `pdv.dsp.models` (domain dataclasses/types only), `pdv.io.*` | Python stdlib (`pathlib`, `csv`, `json`, `re`, `zipfile`), `numpy`, `scipy.io`, `h5py` | **ZERO UI** (`PySide6`, `pyqtgraph`, `matplotlib`), `pdv.pipeline`, `pdv.ui`, interactive file dialogs (`uigetfile` equivalents), `os.chdir` mutations |
| **Batch Pipeline** | `src/pdv/pipeline/` | `pdv.dsp.*`, `pdv.io.*`, `pdv.pipeline.*` | Python stdlib (`argparse`, `json`, `logging`, `pathlib`, `datetime`), `numpy`, `pyyaml` | **ZERO UI** (`PySide6`, `pyqtgraph`, `matplotlib`, `tkinter`), `pdv.ui`, blocking GUI event loops |
| **Desktop UI** | `src/pdv/ui/` | `pdv.dsp.*`, `pdv.io.*`, `pdv.pipeline.*`, `pdv.ui.*` | `PySide6`, `pyqtgraph`, `numpy` (display transforms/slicing only) | Embedded DSP equations (FFT/STFT/polyfit/peakdet/Hugoniot integration MUST live in `pdv.dsp`), raw filesystem parsing (MUST delegate to `pdv.io`) |
| **Test Suite** | `tests/` | All `pdv.*` layers, `tests.*` | `pytest`, `pytest-qt`, `numpy`, `scipy`, `h5py`, `pyyaml` | Mutating files in `Examples/`, `SaveData/`, or legacy MATLAB `.m`/`.fig` sources |

---

## 3. Layer Responsibilities & Planned Module Layout

### 3.1 `src/pdv/dsp/` — Pure Mathematical & Physical Core
Pure, side-effect-free functions operating on explicit `np.float64` arrays with documented shapes and physical units. Progress updates (replacing `Functions/DisplayStatus.m` and `drawnow`) are accepted strictly via an optional `progress_cb: Callable[[float], None] | None = None`.

- `models.py`: Immutable/typed domain dataclasses (`TimingParams`, `HugoniotEntry`, `RawShot`, `AlignedShot`, `STFTConfig`, `STFTResult`, `PeakAlgConfig`, `PeakAlgResult`, `ROIMask`, `FluenceResult`).
- `timing.py`: Raw time zero-basing, 90% trigger rising-edge alignment, signal onset `t0` detection (`5 * RMS`), and automated heterodyne carrier `f0` estimation (returning `0.0 Hz` for baseband homodyne traces).
- `stft.py`: Post-onset linear detrending, channel gain equalization, symmetric Hamming STFT (`scipy.signal.stft` scaled to match unnormalized MATLAB `spectrogram`), 1D cutoff and 2D time-frequency ROI masking, $f \to v$ conversion ($v = \frac{\lambda_0}{2}(f - f_0)$), and 5-point parabolic sub-bin peak refinement.
- `peaks.py`: Edge-tapered moving-average smoothing (`matlab_smooth`), Billauer hysteresis extrema detection (`detect_extrema_hysteresis`), half-neighbor quadratic vertex fitting (`refine_peaks_quadratic`), half-fringe velocity computation ($\lambda_0 / 4$ per half-fringe), multi-channel merge, and stateless add/delete peak recomputation.
- `postproc.py`: Non-destructive window refractive-index correction ($u_p = v_{\text{app}} / \text{WCF}$), uniform-grid multi-shot interpolation/averaging, and piecewise Hugoniot shock velocity & fluence integration.

### 3.2 `src/pdv/io/` — Oscilloscope Readers, Legacy `.mat` & Export Persistence
Handles all disk formats, text/binary parsing, and serialization cleanly without `cd(...)` side effects:

- `tektronix.py`: Tektronix `*Ch*.txt` parser preserving all 10,000 samples (plus `legacy_skip_31_tokens=True` mode matching `MainPDVData.Readtxt`), regex shot-prefix grouping, and per-shot 2-ch / 4-ch validation.
- `config.py`: Schema-validated parsers for `SaveData/PDVTimingParams.txt`, `SaveData/WindowCorrectionDB.txt`, and `SaveData/HugoniotDB.txt` (without fragile word-count skips).
- `mat_legacy.py`: Inspector/loader for legacy MATLAB `.mat` files via `scipy.io.loadmat`; detects and reports opaque MATLAB MCOS objects (produced by `mSave_Callback` in `GUI/mainPDV.m:423`) with actionable diagnostics rather than crashing silently.
- `exporters.py`: HDF5 (`.h5`) structured export, standard CSV export, and 3-row header tab-delimited velocity `.txt` export compatible with `Vel2Text`.
- `project.py`: `.pdvproj` versioned project bundle reader/writer (zero GUI widget handles).

### 3.3 `src/pdv/pipeline/` — Batch Recipes & Automated Detection
Headless automation layer for high-throughput shot analysis and reproducible runs:

- `recipe.py`: YAML/JSON declarative batch recipe schema (`RecipeConfig`), validation, and parameter defaults (wavelength, STFT/PeakAlg mode, $f_0$/$t_0$ strategy, WCF, Hugoniot material, export targets).
- `auto_detect.py`: Orchestrates automated $t_0$ onset and heterodyne $f_0$ carrier pre-estimation across multi-channel shots using `pdv.dsp.timing`.
- `runner.py`: Multi-shot batch execution engine iterating over shot directories, invoking `pdv.io` and `pdv.dsp`, and writing outputs + JSON provenance records (inputs, config hash, package version, timestamps).
- `cli.py`: Headless CLI entrypoint (`pdv`, registered in `pyproject.toml` once implemented in Phase 5).

### 3.4 `src/pdv/ui/` — PySide6 + PyQtGraph Interactive Workbench
Thin presentation and interaction layer resolving `UI-01`–`UI-07` and `CW-01`–`CW-06`:

- `main_window.py`: Responsive `QMainWindow` with dockable/splitter panels, shot list, parameter tabs (`Peak Alg.`, `STFT`, `Calculations`), and status progress bar (never blocking DSP threads).
- `theme.py`: System/user-selectable Dark & Light QSS palettes guaranteeing high contrast on all inputs and dropdowns (fixing `UI-04`).
- `canvas.py`: Hardware-accelerated PyQtGraph `GraphicsLayoutWidget` with X-linked **Waveform**, **Spectrogram** (heatmap + extracted lineout overlay), and **Velocity** plots, plus non-destructive `Time 0 at rise` axis offset view transform (fixing `B-06`).
- `roi.py`: Interactive 2D time-frequency ROI box/polygon overlay (`pg.ROI`) and `[x0, xf]` fluence integration bounds selector.
- `peak_overlay.py`: Interactive scatter markers for per-channel extrema and click-to-add/delete peak actions routed through `QUndoStack`.
- `commands.py`: `QUndoCommand` implementations for reversible Add Peak, Delete Peak, ROI edits, Window Correction changes, and Parameter updates.
- `workers.py`: `QRunnable` / `QThreadPool` background task wrappers forwarding `progress_cb` signals to the status bar.

### 3.5 `tests/` — Verification & Synthetic Ground-Truth Harness
- `synthetic.py`: Analytical PDV interferogram generator producing exact known ground-truth $v(t)$, phase $\phi(t) = \frac{4\pi}{\lambda_0}\int v(\tau)\,d\tau$, homodyne ($f_0 = 0$) or heterodyne ($f_0 > 0$) signals, realistic 2-ch/4-ch amplitude/noise, and trigger pulses.
- `test_architecture_boundaries.py`: AST import scanner verifying the layer DAG (`dsp/` has zero UI/I/O/pipeline imports; `io/` and `pipeline/` have zero UI imports).
- Layer-specific unit, MATLAB parity, `pytest-qt` UI, and end-to-end batch tests.

---

## 4. Canonical Data Contracts, Units & `.pdvproj` Schema

### 4.1 Canonical Physical Units & Indexing Conventions

| Quantity | Canonical Unit | Symbol / Suffix | Notes |
| --- | --- | --- | --- |
| Raw oscilloscope time | seconds (`s`) | `time_raw_s` | Converted to `ns` immediately upon trigger alignment |
| Aligned time & velocity time | nanoseconds (`ns`) | `time_ns`, `vel_time_ns` | `t_offset_ns` aligns 90% trigger edge to `trig_offset_ns` (`33.0 ns`) |
| Signal amplitude | volts (`V`) | `voltages_v` | Shape `(N, C)` `np.float64`, `C` $\in \{2, 4\}$ |
| Beat / carrier frequency | hertz (`Hz`) | `freq_hz`, `f0_hz` | `f0_hz = 0.0` for homodyne PDV |
| Laser wavelength | nanometers (`nm`) | `wavelength_nm` | Default `1550.0 nm` ($\lambda_0/2 = 775\text{ nm} = 0.775\text{ km/s per GHz}$) |
| Particle / shock velocity | kilometers per second (`km/s`) | `velocity_kms`, `up_kms`, `us_kms` | $\text{km/s} \equiv \text{mm}/\mu\text{s} \equiv \mu\text{m}/\text{ns}$ |
| Material initial density | grams per $\text{cm}^3$ (`g/cm^3`) | `rho_g_cm3` | Loaded from `HugoniotDB.txt` |
| Shock energy fluence | kilojoules per $\text{m}^2$ (`kJ/m^2`) | `fluence_kj_m2` | $\int \frac{1}{2}\rho U_s u_p^2\,dt$ with $\rho$ [$\text{g/cm}^3$], $v$ [$\text{km/s}$], $t$ [$\text{ns}$] $\implies 1\text{ kJ/m}^2 = 0.1\text{ J/cm}^2$ |
| Channel indexing | 0-based integer | `timing_col`, `pdv_cols` | Converted at `pdv.io` boundary from 1-based `Ch1..Ch4` filenames |

### 4.2 `.pdvproj` Session Schema (GUI-Free)
Replacing MATLAB's unportable workspace dump (`GUI/mainPDV.m:423`), a `.pdvproj` file is a self-contained ZIP archive (or HDF5 container) with two parts:
1. `manifest.json`: `schema_version` (e.g., `"1.0"`), `created_utc`, `app_version`, shot list metadata, active processing parameters (`STFTConfig`, `PeakAlgConfig`, `TimingParams`), selected WCF material, Hugoniot parameters, 2D ROI bounds, and `display_t0_shifted` boolean (purely a view preference).
2. `arrays.h5` (or `.npz`): Raw/aligned waveforms, extracted `v_apparent_kms`, `vel_time_ns`, `t0_ns`, per-channel `peaks_per_channel` arrays, and optional averaged trace (`AvgCalc`). Zero UI widget state or graphics handles are ever persisted.

---

## 5. MATLAB Defect & UI Issue Resolution Mapping

| Legacy ID(s) | Summary | Owning Python Layer | Resolution Strategy |
| --- | --- | --- | --- |
| `B-01`, `B-16`, `B-18` | Trigger time-vs-voltage comparison (`index90 == max_idx`), `abs(t0)` bug, uncentered RMS | `src/pdv/dsp/timing.py` | Compare `V_trig <= 0.9 * max_v`, subtract `t_raw[0]`, offer `center_rms` & `legacy_trigger_bug` parity flag |
| `B-02`, `B-13` | 4-ch STFT skips Ch4 & includes Trig Ch3; missing lower peak-fit bounds | `src/pdv/dsp/stft.py` | Explicit `timing_col` / `pdv_cols`, proper stencil bounds `2 <= loc <= F - 3` and concavity check `p[0] < 0` |
| `B-04`, `B-05`, `B-07`, `B-08`, `B-14`, `B-15` | `fSmoothData2` discarded, `xPeaks` deletes `end-1`, `AddPeak` reads Trig Ch3, WCF lost on edit, `CW-02` non-int index, `fFitPeaks` bounds | `src/pdv/dsp/peaks.py` | Explicit 0-based `pdv_col`, midpoint timestamps, store `v_apparent_kms` + `wcf_applied`, clean boundary guards |
| `B-06`, `B-09`, `B-17` | `T0Switch` vs `Fluence` frame mismatch, invalid `resample` averaging, pre-`x0` zero ramp | `src/pdv/dsp/postproc.py` & `src/pdv/ui/canvas.py` | Canonical aligned time everywhere in `dsp`; `T0` shift applied strictly as visual axis transform in `ui`; `np.interp` onto common time grid |
| `B-03`, `B-10`, `B-11`, `B-12`, `B-19` | `PlotData` 2-ch timing col, 31-token skip drops 5 samples, `Vel2Text` cell bug, broken `.mat` reload, `Ch` split bug | `src/pdv/io/` | Parse all 10,000 samples by default, regex shot prefixing, clean `.pdvproj`/HDF5/CSV exporters |
| `UI-01`–`UI-07`, `CW-01`, `CW-03` | Fixed oversized GUIDE layout clipping, dark-theme contrast, tiny buttons, filter/legend warnings | `src/pdv/ui/` | Responsive PySide6 layouts/docks, explicit QSS Dark/Light themes, PyQtGraph axes |
