# Implementation Roadmap — `dlott-pdv`

Each milestone below is scoped as a **small, single-PR deliverable** with explicit file targets, MATLAB bugs/UI issues resolved, and mandatory verification exit criteria (`uv run pytest`, `uv run ruff check`, `uv run mypy src`).

---

## Phase 0 — Foundation Docs & Package Skeleton *(Completed)*

- **Scope**: Establish architectural boundaries, coding standards, milestone plan, `uv`-ready `pyproject.toml`, and empty package layout (`src/pdv/{dsp,io,pipeline,ui}/`, `tests/`) with zero DSP or UI logic.
- **Files**: `ARCHITECTURE.md`, `AGENTS.md`, `ROADMAP.md`, `pyproject.toml`, `src/pdv/**/__init__.py`, `tests/__init__.py`.

---

## Phase 1 — Synthetic Test Harness

### PR 1.1: Domain Models & AST Architecture Boundary Guard
- **Scope**: Implement typed dataclasses in `src/pdv/dsp/models.py` (`TimingParams`, `HugoniotEntry`, `RawShot`, `AlignedShot`, `STFTConfig`, `STFTResult`, `PeakAlgConfig`, `PeakAlgResult`, `ROIMask`, `FluenceResult`) and an AST import-scanner test verifying the unidirectional layer DAG (`dsp` $\not\to$ `ui`/`io`/`pipeline`; `io`/`pipeline` $\not\to$ `ui`).
- **Files**: `src/pdv/dsp/models.py`, `tests/test_architecture_boundaries.py`, `tests/test_models.py`.
- **Exit Criteria**: `uv run pytest tests/test_architecture_boundaries.py tests/test_models.py` and `uv run mypy src` pass.

### PR 1.2: Analytical Synthetic PDV Ground-Truth Generator
- **Scope**: Build a deterministic synthetic PDV signal generator in `tests/synthetic.py` producing exact analytical phase $\phi(t) = \frac{4\pi}{\lambda_0}\int v(\tau)\,d\tau$ interferograms for homodyne ($f_0 = 0$) and heterodyne ($f_0 > 0$) regimes, step/ramp/shock-release velocity profiles, multi-channel quadrature/phase-shifted PDV traces, and realistic trigger pulses with known $t_{90}$ and $t_0$.
- **Files**: `tests/synthetic.py`, `tests/test_synthetic.py`.
- **Exit Criteria**: `uv run pytest tests/test_synthetic.py` verifies analytical instantaneous frequency $\frac{1}{2\pi}\frac{d\phi}{dt}$ matches $\frac{2}{\lambda_0}v(t) + f_0$ within floating-point precision.

---

## Phase 2 — DSP Core (`src/pdv/dsp/`)

### PR 2.1: Trigger Alignment, Onset Detection & Auto-$f_0$/$t_0$
- **Scope**: Implement `align_trigger_time`, `find_signal_onset_idx`, and automated pre-shot heterodyne carrier frequency estimation `estimate_carrier_f0` (returning `0.0 Hz` when baseband homodyne) in `src/pdv/dsp/timing.py`, plus `legacy_trigger_bug` parity flag.
- **Files**: `src/pdv/dsp/timing.py`, `tests/test_timing.py`.
- **Issues Resolved**: `B-01` (time-vs-voltage 90% trigger comparison), `B-16` (`abs(t_raw[0])`), `B-18` (uncentered RMS option).
- **Exit Criteria**: `uv run pytest tests/test_timing.py` recovers synthetic $t_{90}$, $t_0$, and $f_0$ to within $\le 1$ sample and matches legacy `index90 == max_idx` when `legacy_trigger_bug=True`.

### PR 2.2: STFT Spectrogram, ROI Masking & Parabolic Peak Extraction
- **Scope**: Implement `detrend_and_equalize`, Hamming-windowed `compute_stft_velocity` (matching unnormalized MATLAB `spectrogram` magnitude and center timestamps), 1D cutoff + 2D `ROIMask` masking, heterodyne $f - f_0$ shift, and guarded 5-point parabolic peak refinement in `src/pdv/dsp/stft.py`.
- **Files**: `src/pdv/dsp/stft.py`, `tests/test_stft.py`.
- **Issues Resolved**: `B-02` (4-ch `timing_vector=4` bug skipping Ch4 & including Trig Ch3), `B-13` (missing lower bound & `p[0] < 0` concavity guard).
- **Exit Criteria**: `uv run pytest tests/test_stft.py` recovers synthetic step/ramp velocities within $\le 0.5\%$ RMSE for both homodyne and heterodyne waveforms.

### PR 2.3: Fringe-Counting Peak Extraction (`PeakDet4`) & Interactive Recomputation
- **Scope**: Implement `matlab_smooth`, `detect_extrema_hysteresis` (Billauer `peakdet`), fixed adaptive smoothing, `refine_peaks_quadratic` (`< 1 ns` shift guard), `compute_peak_alg_velocity` ($\lambda_0 / 4$ per half-fringe), and stateless `update_peak_and_recompute` in `src/pdv/dsp/peaks.py`.
- **Files**: `src/pdv/dsp/peaks.py`, `tests/test_peaks.py`.
- **Issues Resolved**: `B-04` (`fSmoothData2` `-10` loop truncation), `B-05` (`xPeaks` deleting `end-1`), `B-07` (`AddPeak` channel mapping), `B-08` (preserving WCF on peak edit), `B-14`, `B-15`.
- **Exit Criteria**: `uv run pytest tests/test_peaks.py` recovers synthetic constant/ramp fringe velocities and verifies add/delete peak invariance under `wcf_applied`.

### PR 2.4: Window Correction, Multi-Shot Averaging & Hugoniot Fluence
- **Scope**: Implement `apply_window_correction`, uniform-grid `average_velocity_traces` (`np.interp`, plus `legacy_resample` parity option), and `compute_hugoniot_fluence` (quadratic $U_s$, Pyrex piecewise branch, `np.trapezoid` in $\text{kJ/m}^2$) in `src/pdv/dsp/postproc.py`.
- **Files**: `src/pdv/dsp/postproc.py`, `tests/test_postproc.py`.
- **Issues Resolved**: `B-06` (canonical time bounds), `B-09` (non-uniform grid `resample` averaging), `B-17` (pre-`x0` zeroing ramp & unpreallocated loop).
- **Exit Criteria**: `uv run pytest tests/test_postproc.py` matches analytical fluence integrals ($\Phi = \int \frac{1}{2}\rho U_s u_p^2\,dt$) to $< 10^{-4}$ relative error.

---

## Phase 3 — I/O Readers & Persistence (`src/pdv/io/`)

### PR 3.1: Tektronix ASCII Reader & `SaveData/*.txt` Config Parsers
- **Scope**: Implement `load_tektronix_shot` (preserving all 10,000 samples by default, with `legacy_skip_31_tokens=True` option) and config loaders (`load_timing_params`, `load_window_corrections`, `load_hugoniot_db`) in `src/pdv/io/tektronix.py` and `src/pdv/io/config.py`.
- **Files**: `src/pdv/io/tektronix.py`, `src/pdv/io/config.py`, `tests/test_io_readers.py`.
- **Issues Resolved**: `B-03` (2-ch timing column consistency), `B-10` (dropping first 5 samples), `B-19` (regex shot prefix & per-shot channel validation).
- **Exit Criteria**: `uv run pytest tests/test_io_readers.py` loads all 6 shots in `Examples/` (`103`, `105`, `107`, `111`, `136`, `140`) and all 3 `SaveData/*.txt` tables cleanly.

### PR 3.2: Legacy `.mat` Inspector/Loader & HDF5/CSV/Text Exporters
- **Scope**: Implement `load_legacy_mat` in `src/pdv/io/mat_legacy.py` (gracefully handling opaque MATLAB MCOS objects vs plain struct `.mat` files) and `export_velocity_txt`, `export_csv`, `export_hdf5` in `src/pdv/io/exporters.py`.
- **Files**: `src/pdv/io/mat_legacy.py`, `src/pdv/io/exporters.py`, `tests/test_io_exporters.py`.
- **Issues Resolved**: `B-11` (`Vel2Text` cell-array bug), `B-12` (broken `.mat` reload diagnostics).
- **Exit Criteria**: `uv run pytest tests/test_io_exporters.py` verifies HDF5/CSV/tab-TXT roundtrips and MCOS `.mat` warning handling.

### PR 3.3: `.pdvproj` Versioned Session Persistence
- **Scope**: Implement `save_project` and `load_project` for `.pdvproj` (`manifest.json` + HDF5/NPZ numeric arrays, zero UI handles) in `src/pdv/io/project.py`.
- **Files**: `src/pdv/io/project.py`, `tests/test_project_io.py`.
- **Issues Resolved**: `B-12` (portable session save/load).
- **Exit Criteria**: `uv run pytest tests/test_project_io.py` passes full-precision shot/STFT/PeakAlg/ROI roundtrip tests.

---

## Phase 4 — Desktop UI Canvas (`src/pdv/ui/`)

### PR 4.1: PySide6 Main Window Shell, Responsive Layout & Dark/Light Theme
- **Scope**: Build responsive `MainWindow` (`QSplitter` / `QDockWidget`), shot list, tabbed controls (`Peak Alg.`, `STFT`, `Calculations`), status progress bar, and Dark/Light QSS theme switcher in `src/pdv/ui/main_window.py` and `src/pdv/ui/theme.py`.
- **Files**: `src/pdv/ui/main_window.py`, `src/pdv/ui/theme.py`, `tests/test_ui_window.py`.
- **Issues Resolved**: `UI-01`–`UI-07` (layout clipping, dark-theme contrast, tiny buttons), `CW-01`, `CW-03`.
- **Exit Criteria**: `uv run pytest tests/test_ui_window.py` (`pytest-qt`) verifies startup, resizing down to `1280×720`, theme toggling, and control visibility.

### PR 4.2: PyQtGraph Linked Canvas, 2D ROI & Interactive Peak Editing
- **Scope**: Build X-linked Waveform / Spectrogram / Velocity plots (`src/pdv/ui/canvas.py`), non-destructive visual `Time 0 at rise` axis offset, 2D time-frequency `ROIMask` overlay (`src/pdv/ui/roi.py`), and click-to-add/delete peak overlay (`src/pdv/ui/peak_overlay.py`).
- **Files**: `src/pdv/ui/canvas.py`, `src/pdv/ui/roi.py`, `src/pdv/ui/peak_overlay.py`, `tests/test_ui_canvas.py`.
- **Issues Resolved**: `B-06` (`T0Switch` coordinate mismatch), `B-07`, `B-08`.
- **Exit Criteria**: `uv run pytest tests/test_ui_canvas.py` verifies `T0Switch` preserves canonical `dsp` bounds during fluence selection and peak edits preserve WCF.

### PR 4.3: `QUndoStack` Undo/Redo, Background Workers & `.pdvproj` Integration
- **Scope**: Implement `QUndoCommand` classes (`src/pdv/ui/commands.py`), `QThreadPool` async DSP workers (`src/pdv/ui/workers.py`), and `.pdvproj` open/save menu actions.
- **Files**: `src/pdv/ui/commands.py`, `src/pdv/ui/workers.py`, `tests/test_ui_commands.py`.
- **Exit Criteria**: `uv run pytest tests/test_ui_commands.py` verifies multi-step undo/redo across peak edits, ROI changes, and WCF switches.

---

## Phase 5 — Batch Pipeline (`src/pdv/pipeline/`)

### PR 5.1: YAML/JSON Batch Recipe Schema & Automated $f_0$/$t_0$ Runner
- **Scope**: Implement `RecipeConfig` (`recipe.py`), automated $f_0$/$t_0$ pre-estimation (`auto_detect.py`), and batch execution + provenance output (`runner.py`).
- **Files**: `src/pdv/pipeline/recipe.py`, `src/pdv/pipeline/auto_detect.py`, `src/pdv/pipeline/runner.py`, `tests/test_pipeline_batch.py`.
- **Exit Criteria**: `uv run pytest tests/test_pipeline_batch.py` executes headless YAML/JSON recipes on synthetic multi-shot batches and verifies provenance JSON + HDF5/CSV outputs.

### PR 5.2: Headless CLI Entrypoint & End-to-End `Examples/` Verification
- **Scope**: Implement `src/pdv/pipeline/cli.py`, register `pdv = "pdv.pipeline.cli:main"` in `pyproject.toml`, and add end-to-end integration tests running both STFT and PeakAlg recipes across `Examples/` shots `103`–`140`.
- **Files**: `src/pdv/pipeline/cli.py`, `pyproject.toml`, `tests/test_e2e_examples.py`.
- **Exit Criteria**: Full `uv run pytest`, `uv run ruff check`, `uv run ruff format --check`, and `uv run mypy src` pass with zero errors.
