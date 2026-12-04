# Project Rules — DlottDataProcessing (MATLAB to Python Port)

## Pre-Porting & Architecture Reference

- Always read `docs/CODEBASE_INVENTORY.md` before porting any MATLAB routines (`.m` / `.fig`) to Python or drafting/updating `ARCHITECTURE.md`.
- Use `docs/CODEBASE_INVENTORY.md` as the authoritative reference for file classifications (`Pure Math/DSP`, `GUI/Callback`, `I/O & Utility`, `Mixed (Tangled)`), core PDV algorithm locations, shared GUI state, and MATLAB toolbox-to-Python equivalents when planning or implementing refactors.
- Consult `docs/DSP_SPEC.md`, `docs/MATLAB_UI_ISSUES.md`, `ARCHITECTURE.md`, and `ROADMAP.md` before implementing any Python module.

## Python Engineering Standards (`src/pdv/` & `tests/`)

### 1. Code Style & Formatting (PEP 8)
- Follow **PEP 8** across all Python files (`88`-character max line length, `snake_case` functions/variables/modules, `PascalCase` classes, `UPPER_SNAKE_CASE` constants).
- All code must pass `uv run ruff check` and `uv run ruff format --check` with zero warnings or errors.

### 2. Strict Type Hints
- Every Python file MUST start with `from __future__ import annotations`.
- Every function, method, and dataclass field MUST carry complete, strict type annotations (`NDArray[np.float64]` from `numpy.typing` for arrays, `Path` for filesystem paths, explicit union/return types).
- Avoid `Any` unless genuinely required at an untyped third-party boundary (and document why). All `src/` code must pass `uv run mypy src`.

### 3. NumPy-Style Docstrings, Array Shapes & Physical Units
- Every public module, dataclass, function, and method MUST have a **NumPy-style docstring** (`Parameters`, `Returns`, `Raises`, and `Notes` where applicable).
- Every numerical array parameter, return value, and dataclass field MUST explicitly declare:
  1. **Exact array shape** in brackets/comments and docstrings (e.g., `(N,)`, `(N, C)`, `(F, K)`, `(P, 2)`).
  2. **Physical units** in parameter/field names and docstrings (e.g., `[s]`, `[ns]`, `[V]`, `[Hz]`, `[nm]`, `[km/s]`, `[g/cm^3]`, `[kJ/m^2]`). Use unit-suffixed identifiers (`time_ns`, `voltages_v`, `velocity_kms`, `wavelength_nm`, `f0_hz`).

### 4. Strict Layer Boundaries (Zero UI Imports in `dsp/`)
- **`src/pdv/dsp/` MUST have ZERO UI and ZERO I/O imports**:
  - Forbidden in `dsp/`: `PySide6`, `PyQt6`, `PyQt5`, `pyqtgraph`, `matplotlib`, `tkinter`, `h5py`, `yaml`, `pdv.ui`, `pdv.io`, `pdv.pipeline`, interactive dialogs, or direct filesystem reads/writes.
  - Progress reporting in `dsp/` MUST use an optional callback (`progress_cb: Callable[[float], None] | None = None`) only.
- **`src/pdv/io/` and `src/pdv/pipeline/` MUST have ZERO UI imports** (`PySide6`, `pyqtgraph`, `matplotlib`, `tkinter`, `pdv.ui`).
- **`src/pdv/ui/` MUST NOT implement numerical DSP equations** (FFTs, STFTs, peak detection, polynomial fits, Hugoniot integrals); it must delegate all math to `pdv.dsp` and all persistence to `pdv.io`.
- Layer boundaries are enforced automatically by `tests/test_architecture_boundaries.py`.

### 5. Mandatory `pytest` Verification
- **Every** code change in `src/` MUST include corresponding unit/integration tests in `tests/`.
- Run `uv run pytest` after every change and verify all tests pass before completing a task or PR.
- Never relax tolerances or skip assertions in `tests/` to mask a numerical regression; DSP functions must pass against both synthetic analytical ground-truth signals (`tests/synthetic.py`) and MATLAB parity benchmarks on `Examples/`.

### 6. Legacy MATLAB Fixtures
- Treat all legacy `.m`, `.fig`, `SaveData/*.txt`, and `Examples/*.txt` files as **read-only reference fixtures** unless the user explicitly asks to modify them.
