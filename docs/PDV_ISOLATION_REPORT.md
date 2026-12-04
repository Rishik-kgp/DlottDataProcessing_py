# PDV Dependency & Isolation Audit Report

> **Scope & Provenance**: Complete, read-only dependency and isolation audit of `DlottDataProcessing_py` assessing whether the **PDV** (Photon Doppler Velocimetry) pipeline can be cleanly separated from the **PMT** (pyrometry) and **iCMOS / Cooke Camera** pipelines. Zero existing files were modified or deleted. All file counts, call-graph edges, `.fig` callback parity checks, and dynamic-call audits were verified directly from source and binary `.fig` inspection.

---

## 1. Executive Summary & Feasibility Verdict

### Verdict: **FEASIBLE — Clean Separation Confirmed**

The **PDV** pipeline can be completely separated from both **PMT** and **iCMOS / Cooke Camera** with minimal decoupling:

1. **Zero inbound dependencies**: Neither `GUI/mainPMT.m`, `Main Classes/MainPMTData.m`, `GUI/CMOS_Processor.m`, nor `Main Classes/mainCMOScontroller.m` calls any PDV class or callback.
2. **Zero PDV → Camera edges**: PDV never references `CMOS_Processor`, `mainCMOScontroller`, `CMOSFiles`, `SifFile`, `CookeFiles`, or `atsif_*`.
3. **Exactly one optional PDV → PMT edge**: `PMTXPort_Callback` ([GUI/mainPDV.m:553-557](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/GUI/mainPDV.m#L553-L557)) → `MainPDVData.Send2PMT()` ([Main Classes/MainPDVData.m:247-253](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Main%20Classes/MainPDVData.m#L247-L253)) → `mainPMT(PassedData, fileNames)`. Removing or disabling this single menu export cleanly severs all ties to PMT.
4. **Minimal launcher glue**: `GUI/mainPDV.m` depends on `launcher.m` solely for `addpath(genpath(...))` path setup (so MATLAB resolves `MainPDVData`, `STFTData`, `PeakFitData`, `Osc_Timing_Properties`, `TabManager`, `DisplayStatus`, `Metroid.png`, and three `SaveData/*.txt` files). Extracting a 5–6 line `addpath` bootstrap makes PDV standalone.

### Repository Classification Summary (115 Pre-Existing Files, Excl. `.git/`)

*(Counts reflect 100% of the 115 files present in the repository prior to writing this report.)*

| Bucket | Count | Percentage | Scope |
| --- | ---: | ---: | --- |
| `KEEP (PDV-Only)` | 32 | 27.8% | PDV GUI, PDV DSP/model classes, `DisplayStatus.m`, 3 PDV `SaveData/*.txt` tables, 22 PDV `Examples/*_Ch*.txt` traces |
| `KEEP & DECOUPLE (Shared)` | 8 | 7.0% | `launcher.m`, `launcher.fig`, `Functions/TabManager.m`, `Image/launcher/Metroid.png`, `.gitattributes`, `README.md`, `AGENTS.md`, `docs/CODEBASE_INVENTORY.md` |
| `SAFE TO DROP (PMT / Camera-Only)` | 64 | 55.7% | 26 PMT-only files + 38 Camera/CMOS-only files (including `.tdms`, `.b16`, `.tiff`, `atsif_*` MEX/DLLs, and filter tables) |
| `MANUAL REVIEW` | 11 | 9.6% | Unreferenced/prototype/backup scripts (`databaseAccess.m`, `GUI/mainPDV.asv`, `Functions/progressbar.m`, `test*.m`) and 5 unreferenced `Image/` assets |
| **Total** | **115** | **100.0%** | **100% of non-`.git` repository files classified** |

---

## 2. Entry-Point & Initialization Audit (`launcher.m`)

`launcher.m` (paired with `launcher.fig`) is the top-level GUIDE singleton router (`gui_Singleton = 1`, lines 28–43). When launched, it configures global MATLAB search paths, renders the launcher logo, and routes the user to one of three independent diagnostic GUIs.

### Line-by-Line Initialization & Dispatch Trace

| Lines | Symbol / Block | Behavior | PDV Impact |
| --- | --- | --- | --- |
| `28-43` | GUIDE boilerplate (`gui_mainfcn`, `str2func(varargin{1})`) | Standard GUIDE entry & callback dispatch | Required by `launcher.fig` only |
| `48-56` | `launcher_OpeningFcn` | Receives figure `hObject` and `handles` | Setup entry |
| `58-66` | `if (~isdeployed)` `addpath(genpath(...))` | Adds `./Enum`, `./Functions`, `./GUI`, `./Image`, `./Main Classes`, `./Help`, `./SaveData` recursively to MATLAB path | **CRITICAL**: `mainPDV` relies on `./Enum`, `./Functions`, `./GUI`, `./Main Classes`, `./SaveData`, and `./Image` being on the path. Note: `./Help` does **not** exist in the repository (`addpath(genpath('./Help'))` is a harmless no-op / warning). |
| `68-72` | Logo rendering (`imread('Metroid.png', ...)`, `imshow`) | Loads `Image/launcher/Metroid.png` onto `handles.Logo` | Same pattern duplicated in `GUI/mainPDV.m:76-80` |
| `74` | `guidata(hObject, handles)` | Stores launcher figure handles | Local to launcher figure |
| `92-97` | `PDVbutton_Callback` | Calls `mainPDV(); delete(handles.figure1);` | **Exact PDV entry point** |
| `100-105` | `PMTbutton_Callback` | Calls `mainPMT(); delete(handles.figure1);` | PMT-only (unreachable from PDV) |
| `109-131` | `figure1_SizeChangedFcn` | Entire body commented out (`%{ ... %}`) referencing `mario.ico`, `yoshi.png`, `imresize` | Dead/commented code |
| `135-140` | `iCMOSlauncher_Callback` | Calls `CMOS_Processor(); delete(handles.figure1);` | Camera-only (unreachable from PDV) |

### Implicit Path Dependencies Inherited by PDV from `launcher.m`

If `mainPDV()` is invoked directly from a fresh MATLAB session without first running `launcher.m`, it fails unless those subdirectories are added to the MATLAB path:

- `./Main Classes` → resolves `MainPDVData` (`GUI/mainPDV.m:305`).
- `./Enum` → resolves `STFTData` (`MainPDVData.m:144`), `PeakFitData` (`MainPDVData.m:90, 151`), `Osc_Timing_Properties` (`MainPDVData.m:8`).
- `./Functions` → resolves `TabManager` (`GUI/mainPDV.m:82`) and `DisplayStatus` (`MainPDVData.m:387`, `Enum/STFTData.m:103`).
- `./SaveData` → resolves bare filenames `'PDVTimingParams.txt'` (`MainPDVData.m:8`), `'WindowCorrectionDB.txt'` (`MainPDVData.m:30`), and `'HugoniotDB.txt'` (`MainPDVData.m:31`).
- `./Image` → resolves bare filename `'Metroid.png'` (`GUI/mainPDV.m:77`).
- `./GUI` → resolves `mainPDV` itself when launched from the repo root.

---

## 3. Complete Transitive PDV Call Graph

### Visual Call Graph

```mermaid
flowchart TD
    classDef pdvOnly fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    classDef shared fill:#fff8e1,stroke:#f57f17,stroke-width:2px,color:#e65100
    classDef config fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    classDef crossPipeline fill:#ffebee,stroke:#c62828,stroke-width:2px,stroke-dasharray: 5 5,color:#b71c1c

    LAUNCH["launcher.m + launcher.fig (KEEP & DECOUPLE - Shared)"]:::shared
    ADDP["addpath(genpath): ./Enum ./Functions ./GUI ./Image ./Main Classes ./SaveData"]:::shared

    PDV_M["GUI/mainPDV.m + GUI/mainPDV.fig (KEEP - PDV-Only)"]:::pdvOnly
    TAB["Functions/TabManager.m (KEEP & DECOUPLE - Shared w/ PMT)"]:::shared
    METROID["Image/launcher/Metroid.png (KEEP & DECOUPLE - Shared Asset)"]:::shared

    PDV_CTRL["Main Classes/MainPDVData.m (KEEP - PDV-Only)"]:::pdvOnly
    OSC["Enum/Osc_Timing_Properties.m (KEEP - PDV-Only)"]:::pdvOnly
    STFT["Enum/STFTData.m (KEEP - PDV-Only)"]:::pdvOnly
    PEAK["Enum/PeakFitData.m (KEEP - PDV-Only)"]:::pdvOnly
    DSTAT["Functions/DisplayStatus.m (KEEP - PDV-Only)"]:::pdvOnly

    TIMING["SaveData/PDVTimingParams.txt (KEEP - PDV-Only)"]:::config
    WCF["SaveData/WindowCorrectionDB.txt (KEEP - PDV-Only)"]:::config
    HUG["SaveData/HugoniotDB.txt (KEEP - PDV-Only)"]:::config
    SQL["External ODBC: LocalSQLExpress / XTX8003_Data.dbo.PDV_Data (Optional)"]:::config

    PMT_BRIDGE["GUI/mainPMT.m + MainPMTData.m (SAFE TO DROP - Optional Export Edge)"]:::crossPipeline

    LAUNCH -->|"launcher_OpeningFcn"| ADDP
    LAUNCH -->|"PDVbutton_Callback"| PDV_M
    PDV_M -->|"OpeningFcn"| TAB
    PDV_M -->|"OpeningFcn: imread"| METROID
    PDV_M -->|"LoadTab_Callback"| PDV_CTRL
    PDV_M -->|"Callbacks: Transform / PeakAlg / Plot / Avg / Fluence / Save / SQL"| PDV_CTRL

    PDV_CTRL -->|"Property init"| OSC
    OSC -->|"ReadTiming"| TIMING
    PDV_CTRL -->|"WindowCorrectionDB"| WCF
    PDV_CTRL -->|"getHugoniotDictionary"| HUG
    PDV_CTRL -->|"Transform"| STFT
    PDV_CTRL -->|"PeakAlg / AddPeak / DeletePeak"| PEAK
    PDV_CTRL -->|"ProgressBar"| DSTAT
    STFT -->|"ProgressBar"| DSTAT
    PDV_CTRL -.->|"try/catch ODBC (optional)"| SQL

    PDV_M -.->|"PMTXPort_Callback (Line 557)"| PDV_CTRL
    PDV_CTRL -.->|"Send2PMT (Line 249) — SEVER TO ISOLATE"| PMT_BRIDGE
```

### Reachability Breakdown from `PDVbutton_Callback`

| Resource Kind | Reachable Items | Notes |
| --- | --- | --- |
| **Entry & GUI `.m` / `.fig`** | `launcher.m`, `launcher.fig`, `GUI/mainPDV.m`, `GUI/mainPDV.fig` | `GUI/mainPDV.fig` pairs 1:1 with `GUI/mainPDV.m`. |
| **Controller & Model `.m`** | `Main Classes/MainPDVData.m`, `Enum/STFTData.m`, `Enum/PeakFitData.m`, `Enum/Osc_Timing_Properties.m` | All four are exclusive to PDV (`MainPDVData` also has the optional `Send2PMT()` call). |
| **Function Helpers `.m`** | `Functions/TabManager.m`, `Functions/DisplayStatus.m` | `TabManager` is shared with `mainPMT`; `DisplayStatus` is used by PDV (`MainPDVData`, `STFTData`) and `Functions/testStatus.m` (unused by PMT/CMOS). |
| **Config Files (`SaveData/`)** | `SaveData/PDVTimingParams.txt`, `SaveData/WindowCorrectionDB.txt`, `SaveData/HugoniotDB.txt` | Zero overlap with PMT's `EmissionFilterData*.txt`. |
| **Image Assets (`Image/`)** | `Image/launcher/Metroid.png` | Shared logo displayed in `OpeningFcn` of all 4 GUIs. |
| **Cross-Pipeline Outbound Edge** | `GUI/mainPMT.m` (invoked by `MainPDVData.Send2PMT()` at line 249) | Only reached if the user clicks the `Export -> PMT` menu item (`PMTXPort`). |
| **Unreachable Pipelines** | `GUI/CMOS_Processor.*`, `mainCMOScontroller.m`, `CMOSFiles.m`, `SifFile.m`, `CookeFiles.m`, `atsif_*` (all 16 + DLLs/MEX), `Enum/PMTData.m`, `Enum/PyroFrame.m`, `Functions/AVG_Data.m`, `Functions/convertTDMS.m`, `Functions/progressbar.m` | Zero code paths reach any of these during normal PDV operation. |

### `.fig` ↔ `.m` Callback Parity Check

Extracting every callback string from the compressed MAT-v5 object tree of `GUI/mainPDV.fig` and `launcher.fig` yielded:

- **`launcher.fig` ↔ `launcher.m`**: 100% parity (0 callbacks missing in `.m`, 0 orphaned callbacks in `.m`).
- **`GUI/mainPDV.fig` ↔ `GUI/mainPDV.m`**:
  - **39 callback/lifecycle references** in `GUI/mainPDV.fig`: **100% exist in `GUI/mainPDV.m`** (0 missing definitions, 0 hidden references to PMT/CMOS functions or external files).
  - **7 orphaned callbacks** exist in `GUI/mainPDV.m` that are **not wired** in `GUI/mainPDV.fig`:
    - `buttonSelectMain_Callback` (lines 136–143, references obsolete `TabA`/`TabB` while `mainPDV.fig` uses `TabC*`)
    - `TimeWindow_Callback` / `TimeWindow_CreateFcn` (lines 153–172; replaced by `TransWindowEdit`)
    - `Ch1Button_Callback`, `Ch2Button_Callback`, `Ch3Button_Callback` (lines 442–466; empty stubs)
    - `pushbutton11_Callback` (lines 568–571; empty stub)

---

## 4. Shared State, Hidden Coupling & Dynamic Call Audit

### Shared-State & Cross-Pipeline Coupling Matrix

| Mechanism | `launcher.m` | PDV (`mainPDV` / `MainPDVData` / `Enum`) | PMT (`mainPMT` / `MainPMTData`) | CMOS (`CMOS_Processor` / `mainCMOScontroller`) | Isolation Risk |
| --- | --- | --- | --- | --- | --- |
| `global` variables | None (0) | None (0) | None (0) | None (0) | **None** |
| `persistent` variables | None (0) | None (0) | None (0) | None (0) *(only in unused `progressbar.m:123`)* | **None** |
| `getappdata` / `setappdata` | None (0) | None (0) | None (0) | None (0) | **None** |
| `handles` / `guidata` / `guihandles` | Per-figure `guidata`; deletes `figure1` on launch | Per-figure `guidata` (`PDV_Data`, `fileNames`, `filePath`, `selectedIndex`, `ChCount`, `tabManager`); `TabManager` uses `guihandles` | Per-figure `guidata` (`MainData`, `selectedFiles`, `tabManager`) | Per-figure `guidata` (`CMOSController`) | **Low** — figure-scoped; `Send2PMT()` passes `DataStorage` & `fileNames` as function args, not shared `guidata` |
| MATLAB Search Path (`addpath`) | Calls `addpath(genpath(...))` on 7 dirs (`lines 59-65`) | Relies on `launcher.m` having added `./Enum`, `./Functions`, `./GUI`, `./Image`, `./Main Classes`, `./SaveData` | Relies on `launcher.m` | Relies on `launcher.m` | **Moderate** — must extract `addpath` if `launcher.m` is removed |
| Working Directory `cd(...)` | None | `GUI/mainPDV.m:419, 423` (`mSave_Callback`); `MainPDVData.m:185, 188, 201` (`Vel2Text`) | `GUI/mainPMT.m:629, 633`; `MainPMTData.m:355, 357` | None | **Low** — temporarily `cd`s into user data dir for file dialogs and restores `pwd` |
| `.mat` Session `save`/`load` | None | `GUI/mainPDV.m:422` (`save(string(mFile))`), `436` (`load(mFile,'-mat')`) | `GUI/mainPMT.m:632, 644` | None | **Low** — PDV `.mat` sessions serialize `MainPDVData` / `STFTData` / `PeakFitData` handles (independent of PMT) |
| `SaveData/*.txt` Configs | None | `PDVTimingParams.txt`, `WindowCorrectionDB.txt`, `HugoniotDB.txt` | `EmissionFilterData_Interpolated.txt` (`EmissionFilterData.txt`) | None | **None** — completely disjoint config files |
| `Image/` Assets | `Metroid.png` (and commented `mario.ico`, `yoshi.png`) | `Metroid.png` (`GUI/mainPDV.m:77`) | `Metroid.png` (`GUI/mainPMT.m:127`) | `Metroid.png` (`GUI/CMOS_Processor.m:59`) | **Low** — single shared decorative PNG |
| External SQL Server | None | `MainPDVData.m:39-51, 298-333` (`LocalSQLExpress` / `XTX8003_Data.dbo.PDV_Data`) | None | None | **None** — PDV-only (`try/catch` disables UI controls if SQL unavailable) |

### Dynamic & Indirect Call Audit (All PDV-Reachable `.m` Files)

Scanned `launcher.m`, `GUI/mainPDV.m`, `Main Classes/MainPDVData.m`, `Enum/STFTData.m`, `Enum/PeakFitData.m`, `Enum/Osc_Timing_Properties.m`, `Functions/TabManager.m`, and `Functions/DisplayStatus.m` for `eval`, `evalc`, `evalin`, `assignin`, `feval`, `str2func`, `func2str`, `run`, `load`, `save`, `open`, `openfig`, `imread`, `fopen`, `guihandles`, `fieldnames`, and dynamic struct indexing:

- **0 occurrences** across all PDV-reachable files of: `eval`, `evalc`, `evalin`, `assignin`, `feval`, `run`, `open`, `openfig`, `global`, `persistent`, `getappdata`, `setappdata`.
- **Verified dynamic / indirect references**:

| `file:line` | Construct | Purpose & Risk Assessment |
| --- | --- | --- |
| `launcher.m:36, 40, 42` | `str2func(varargin{1})`, `gui_mainfcn(...)` | Standard GUIDE callback dispatcher; only dispatches functions local to `launcher.m`. |
| `GUI/mainPDV.m:55, 59, 61` | `str2func(varargin{1})`, `gui_mainfcn(...)` | Standard GUIDE callback dispatcher; only dispatches functions local to `GUI/mainPDV.m`. |
| `GUI/mainPDV.m:77` | `imread('Metroid.png', ...)` | Path-resolved image load of `Image/launcher/Metroid.png`. |
| `GUI/mainPDV.m:422, 436` | `save(string(mFile))`, `load(mFile, '-mat')` | Saves/reloads `mainPDV` workspace variables to user-selected `.mat` session file. |
| `Main Classes/MainPDVData.m:249` | `mainPMT(PassedData, obj.handles.fileNames)` | Direct static call to PMT GUI (`Send2PMT`) — the single cross-pipeline bridge. |
| `Main Classes/MainPDVData.m:426, 434, 441` | `fopen(txt)`, `WindowDB.(Name)` | Dynamic struct field assignment from `WindowCorrectionDB.txt` material names; safe and PDV-only. |
| `Enum/Osc_Timing_Properties.m:22` | `fopen(sprintf(obj.fName))` | Opens `'PDVTimingParams.txt'` via MATLAB search path. |
| `Functions/TabManager.m:76, 87, 95, 142, 178` | `guihandles(...)`, `fieldnames(...)`, `self.Handles.(...)` | Dynamically discovers `Tab*` UI panels on whichever GUIDE figure instantiates it. |

---

## 5. Complete Repository File Classification (100% — All 115 Files)

Every non-`.git` file in the repository (115 files total) is assigned to exactly one of the four required buckets:

- **`KEEP (PDV-Only)`** — **32 files**: Used exclusively by PDV.
- **`KEEP & DECOUPLE (Shared)`** — **8 files**: Shared by PDV and at least one other pipeline/repo concern; notes specify what must be preserved or decoupled if `launcher.m` and PMT/CMOS are removed.
- **`SAFE TO DROP (PMT / Camera-Only)`** — **64 files**: Completely unreachable from PDV.
- **`MANUAL REVIEW`** — **11 files**: Unreferenced test/prototype/backup scripts and unused image assets.

| # | File Path | Bucket | Pipeline / Role | Evidence & Decoupling Notes |
| ---: | --- | --- | --- | --- |
| 1 | `.gitattributes` | `KEEP & DECOUPLE (Shared)` | Repo Git config | Keep repo-wide LFS/line-ending settings intact. |
| 2 | `AGENTS.md` | `KEEP & DECOUPLE (Shared)` | Project AI rules | Keep workspace rules; update only if repo layout changes later. |
| 3 | `databaseAccess.m` | `MANUAL REVIEW` | Standalone SQL script | Unreferenced test script querying `XTX8003_Data.dbo.PDV_Data`; likely PDV-related, safe to archive or drop after verifying external DB workflows. |
| 4 | `docs/CODEBASE_INVENTORY.md` | `KEEP & DECOUPLE (Shared)` | Documentation | Authoritative full-repo inventory covering all pipelines. |
| 5 | `Enum/CookeFiles.m` | `SAFE TO DROP (PMT / Camera-Only)` | CMOS / Camera | `.b16` camera loader; called only by `mainCMOScontroller`. |
| 6 | `Enum/Osc_Timing_Properties.m` | `KEEP (PDV-Only)` | PDV | Parses `SaveData/PDVTimingParams.txt` for `MainPDVData`. |
| 7 | `Enum/PeakFitData.m` | `KEEP (PDV-Only)` | PDV | Fringe-counting / parabolic peak PDV velocity extractor. |
| 8 | `Enum/PMTData.m` | `SAFE TO DROP (PMT / Camera-Only)` | PMT | 32-ch radiance binning & Planck graybody fitting; called only by `MainPMTData`. |
| 9 | `Enum/PyroFrame.m` | `SAFE TO DROP (PMT / Camera-Only)` | Two-color Pyrometry | Standalone two-color camera pyrometry class; unreachable from PDV. |
| 10 | `Enum/SifFile.m` | `SAFE TO DROP (PMT / Camera-Only)` | CMOS / Camera | Andor `.sif` loader; called only by `mainCMOScontroller`. |
| 11 | `Enum/STFTData.m` | `KEEP (PDV-Only)` | PDV | Hamming-windowed STFT PDV velocity extractor. |
| 12 | `Examples/103_Ch1.txt` | `KEEP (PDV-Only)` | PDV Sample Data | 4-ch oscilloscope PDV trace (`Record Length 10000`, 40 ps interval). |
| 13 | `Examples/103_Ch2.txt` | `KEEP (PDV-Only)` | PDV Sample Data | PDV oscilloscope Ch2 trace (`103`). |
| 14 | `Examples/103_Ch3.txt` | `KEEP (PDV-Only)` | PDV Sample Data | PDV oscilloscope timing Ch3 trace (`103`). |
| 15 | `Examples/103_Ch4.txt` | `KEEP (PDV-Only)` | PDV Sample Data | PDV oscilloscope Ch4 trace (`103`). |
| 16 | `Examples/105_Ch1.txt` | `KEEP (PDV-Only)` | PDV Sample Data | 2-ch PDV oscilloscope Ch1 trace (`105`). |
| 17 | `Examples/105_Ch3.txt` | `KEEP (PDV-Only)` | PDV Sample Data | 2-ch PDV oscilloscope timing Ch3 trace (`105`). |
| 18 | `Examples/107_Ch1.txt` | `KEEP (PDV-Only)` | PDV Sample Data | PDV oscilloscope Ch1 trace (`107`). |
| 19 | `Examples/107_Ch2.txt` | `KEEP (PDV-Only)` | PDV Sample Data | PDV oscilloscope Ch2 trace (`107`). |
| 20 | `Examples/107_Ch3.txt` | `KEEP (PDV-Only)` | PDV Sample Data | PDV oscilloscope Ch3 trace (`107`). |
| 21 | `Examples/107_Ch4.txt` | `KEEP (PDV-Only)` | PDV Sample Data | PDV oscilloscope Ch4 trace (`107`). |
| 22 | `Examples/111_Ch1.txt` | `KEEP (PDV-Only)` | PDV Sample Data | PDV oscilloscope Ch1 trace (`111`). |
| 23 | `Examples/111_Ch2.txt` | `KEEP (PDV-Only)` | PDV Sample Data | PDV oscilloscope Ch2 trace (`111`). |
| 24 | `Examples/111_Ch3.txt` | `KEEP (PDV-Only)` | PDV Sample Data | PDV oscilloscope Ch3 trace (`111`). |
| 25 | `Examples/111_Ch4.txt` | `KEEP (PDV-Only)` | PDV Sample Data | PDV oscilloscope Ch4 trace (`111`). |
| 26 | `Examples/132B.tiff` | `SAFE TO DROP (PMT / Camera-Only)` | Camera Sample Data | Exported CMOS TIFF sample image. |
| 27 | `Examples/136_Ch1.txt` | `KEEP (PDV-Only)` | PDV Sample Data | PDV oscilloscope Ch1 trace (`136`). |
| 28 | `Examples/136_Ch2.txt` | `KEEP (PDV-Only)` | PDV Sample Data | PDV oscilloscope Ch2 trace (`136`). |
| 29 | `Examples/136_Ch3.txt` | `KEEP (PDV-Only)` | PDV Sample Data | PDV oscilloscope Ch3 trace (`136`). |
| 30 | `Examples/136_Ch4.txt` | `KEEP (PDV-Only)` | PDV Sample Data | PDV oscilloscope Ch4 trace (`136`). |
| 31 | `Examples/140_Ch1.txt` | `KEEP (PDV-Only)` | PDV Sample Data | PDV oscilloscope Ch1 trace (`140`). |
| 32 | `Examples/140_Ch2.txt` | `KEEP (PDV-Only)` | PDV Sample Data | PDV oscilloscope Ch2 trace (`140`). |
| 33 | `Examples/140_Ch3.txt` | `KEEP (PDV-Only)` | PDV Sample Data | PDV oscilloscope Ch3 trace (`140`). |
| 34 | `Examples/140_Ch4.txt` | `KEEP (PDV-Only)` | PDV Sample Data | PDV oscilloscope Ch4 trace (`140`). |
| 35 | `Examples/15C1.b16` | `SAFE TO DROP (PMT / Camera-Only)` | Camera Sample Data | PCO/Cooke `.b16` raw frame (`15C1`). |
| 36 | `Examples/15C2.b16` | `SAFE TO DROP (PMT / Camera-Only)` | Camera Sample Data | PCO/Cooke `.b16` raw frame (`15C2`). |
| 37 | `Examples/15C3.b16` | `SAFE TO DROP (PMT / Camera-Only)` | Camera Sample Data | PCO/Cooke `.b16` raw frame (`15C3`). |
| 38 | `Examples/15C4.b16` | `SAFE TO DROP (PMT / Camera-Only)` | Camera Sample Data | PCO/Cooke `.b16` raw frame (`15C4`). |
| 39 | `Examples/17C1.b16` | `SAFE TO DROP (PMT / Camera-Only)` | Camera Sample Data | PCO/Cooke `.b16` raw frame (`17C1`). |
| 40 | `Examples/17C2.b16` | `SAFE TO DROP (PMT / Camera-Only)` | Camera Sample Data | PCO/Cooke `.b16` raw frame (`17C2`). |
| 41 | `Examples/17C3.b16` | `SAFE TO DROP (PMT / Camera-Only)` | Camera Sample Data | PCO/Cooke `.b16` raw frame (`17C3`). |
| 42 | `Examples/17C4.b16` | `SAFE TO DROP (PMT / Camera-Only)` | Camera Sample Data | PCO/Cooke `.b16` raw frame (`17C4`). |
| 43 | `Examples/19C1.b16` | `SAFE TO DROP (PMT / Camera-Only)` | Camera Sample Data | PCO/Cooke `.b16` raw frame (`19C1`). |
| 44 | `Examples/65.tdms` | `SAFE TO DROP (PMT / Camera-Only)` | PMT Sample Data | 32-ch PMT LabVIEW `.tdms` shot file (`65`). |
| 45 | `Examples/65.tdms_SpecRad.txt` | `SAFE TO DROP (PMT / Camera-Only)` | PMT Sample Data | PMT spectral radiance export (`65.tdms`). |
| 46 | `Examples/65_SpecRad.txt` | `SAFE TO DROP (PMT / Camera-Only)` | PMT Sample Data | PMT spectral radiance export (`65`). |
| 47 | `Examples/67.tdms` | `SAFE TO DROP (PMT / Camera-Only)` | PMT Sample Data | 32-ch PMT LabVIEW `.tdms` shot file (`67`). |
| 48 | `Examples/67.tdms_SpecRad.txt` | `SAFE TO DROP (PMT / Camera-Only)` | PMT Sample Data | PMT spectral radiance export (`67.tdms`). |
| 49 | `Examples/67_SpecRad.txt` | `SAFE TO DROP (PMT / Camera-Only)` | PMT Sample Data | PMT spectral radiance export (`67`). |
| 50 | `Examples/Cal-Flat-200umap-nofilt-60um2.tdms` | `SAFE TO DROP (PMT / Camera-Only)` | PMT Sample Data | PMT integrating-sphere calibration `.tdms`. |
| 51 | `Examples/caltargetC1.tiff` | `SAFE TO DROP (PMT / Camera-Only)` | Camera Sample Data | Camera spatial calibration target TIFF. |
| 52 | `Examples/PMT/2.tdms` | `SAFE TO DROP (PMT / Camera-Only)` | PMT Sample Data | PMT `.tdms` shot trace (`2`). |
| 53 | `Examples/PMT/3.tdms` | `SAFE TO DROP (PMT / Camera-Only)` | PMT Sample Data | PMT `.tdms` shot trace (`3`). |
| 54 | `Examples/PMT/4.tdms` | `SAFE TO DROP (PMT / Camera-Only)` | PMT Sample Data | PMT `.tdms` shot trace (`4`). |
| 55 | `Examples/PMT/cal_400umslit_120umapp_200mv.tdms` | `SAFE TO DROP (PMT / Camera-Only)` | PMT Sample Data | PMT calibration `.tdms`. |
| 56 | `Examples/PMT_short/2_short.txt` | `SAFE TO DROP (PMT / Camera-Only)` | PMT Sample Data | 33-col binned PMT spectral radiance (`time` + 32 ch). |
| 57 | `Examples/PMT_short/3_short.txt` | `SAFE TO DROP (PMT / Camera-Only)` | PMT Sample Data | 33-col binned PMT spectral radiance. |
| 58 | `Examples/PMT_short/4_short.txt` | `SAFE TO DROP (PMT / Camera-Only)` | PMT Sample Data | 33-col binned PMT spectral radiance. |
| 59 | `Examples/Test_grayPhi.txt` | `SAFE TO DROP (PMT / Camera-Only)` | PMT Sample Data | PMT graybody emissivity export (`65.tdms`, `67.tdms`). |
| 60 | `Examples/Test_grayTemp.txt` | `SAFE TO DROP (PMT / Camera-Only)` | PMT Sample Data | PMT graybody temperature export (`65.tdms`, `67.tdms`). |
| 61 | `Examples/Test_radiance.txt` | `SAFE TO DROP (PMT / Camera-Only)` | PMT Sample Data | PMT total radiance export (`65.tdms`, `67.tdms`). |
| 62 | `Functions/atsif_closefile.m` | `SAFE TO DROP (PMT / Camera-Only)` | CMOS / Andor SDK | MEX wrapper used only by `SifFile`. |
| 63 | `Functions/atsif_getallframes.m` | `SAFE TO DROP (PMT / Camera-Only)` | CMOS / Andor SDK | MEX wrapper used only by `SifFile`. |
| 64 | `Functions/atsif_getdatastartbyteposition.m` | `SAFE TO DROP (PMT / Camera-Only)` | CMOS / Andor SDK | MEX wrapper used only by `SifFile`. |
| 65 | `Functions/atsif_getframe.m` | `SAFE TO DROP (PMT / Camera-Only)` | CMOS / Andor SDK | MEX wrapper used only by `SifFile`. |
| 66 | `Functions/atsif_getframesize.m` | `SAFE TO DROP (PMT / Camera-Only)` | CMOS / Andor SDK | MEX wrapper used only by `SifFile`. |
| 67 | `Functions/atsif_getnumberframes.m` | `SAFE TO DROP (PMT / Camera-Only)` | CMOS / Andor SDK | MEX wrapper used only by `SifFile`. |
| 68 | `Functions/atsif_getnumbersubimages.m` | `SAFE TO DROP (PMT / Camera-Only)` | CMOS / Andor SDK | MEX wrapper used only by `SifFile`. |
| 69 | `Functions/atsif_getpixelcalibration.m` | `SAFE TO DROP (PMT / Camera-Only)` | CMOS / Andor SDK | MEX wrapper used only by `SifFile`. |
| 70 | `Functions/atsif_getpropertytype.m` | `SAFE TO DROP (PMT / Camera-Only)` | CMOS / Andor SDK | MEX wrapper used only by `SifFile`. |
| 71 | `Functions/atsif_getpropertyvalue.m` | `SAFE TO DROP (PMT / Camera-Only)` | CMOS / Andor SDK | MEX wrapper used only by `SifFile`. |
| 72 | `Functions/atsif_getstructureversion.m` | `SAFE TO DROP (PMT / Camera-Only)` | CMOS / Andor SDK | MEX wrapper used only by `SifFile`. |
| 73 | `Functions/atsif_getsubimageinfo.m` | `SAFE TO DROP (PMT / Camera-Only)` | CMOS / Andor SDK | MEX wrapper used only by `SifFile`. |
| 74 | `Functions/atsif_isdatasourcepresent.m` | `SAFE TO DROP (PMT / Camera-Only)` | CMOS / Andor SDK | MEX wrapper used only by `SifFile`. |
| 75 | `Functions/atsif_isloaded.m` | `SAFE TO DROP (PMT / Camera-Only)` | CMOS / Andor SDK | MEX wrapper used only by `SifFile`. |
| 76 | `Functions/atsif_readfromfile.m` | `SAFE TO DROP (PMT / Camera-Only)` | CMOS / Andor SDK | MEX wrapper used only by `SifFile`. |
| 77 | `Functions/atsif_setfileaccessmode.m` | `SAFE TO DROP (PMT / Camera-Only)` | CMOS / Andor SDK | MEX wrapper used only by `SifFile`. |
| 78 | `Functions/ATSIFIO.dll` | `SAFE TO DROP (PMT / Camera-Only)` | CMOS / Andor SDK | 32-bit Andor SIF native DLL; unreachable from PDV. |
| 79 | `Functions/ATSIFIO64.dll` | `SAFE TO DROP (PMT / Camera-Only)` | CMOS / Andor SDK | 64-bit Andor SIF native DLL; unreachable from PDV. |
| 80 | `Functions/atsifiomex.mexw32` | `SAFE TO DROP (PMT / Camera-Only)` | CMOS / Andor SDK | 32-bit MATLAB MEX binary; unreachable from PDV. |
| 81 | `Functions/atsifiomex.mexw64` | `SAFE TO DROP (PMT / Camera-Only)` | CMOS / Andor SDK | 64-bit MATLAB MEX binary; unreachable from PDV. |
| 82 | `Functions/AVG_Data.m` | `SAFE TO DROP (PMT / Camera-Only)` | PMT | 3D PMT spectral radiance averaging; called only by `MainPMTData.TempAverage`. |
| 83 | `Functions/convertTDMS.m` | `SAFE TO DROP (PMT / Camera-Only)` | PMT | LabVIEW `.tdms` parser; called only by `MainPMTData`. |
| 84 | `Functions/DisplayStatus.m` | `KEEP (PDV-Only)` | PDV (UI Progress) | Called only by `MainPDVData.ProgressBar`, `STFTData.ProgressBar`, and unused `testStatus.m`. |
| 85 | `Functions/license-atsif.txt` | `SAFE TO DROP (PMT / Camera-Only)` | CMOS / Andor SDK | License for Andor SIF SDK wrappers. |
| 86 | `Functions/progressbar.m` | `MANUAL REVIEW` | Unused 3rd-party UI | Never called by PDV, PMT, or CMOS; holds `persistent` state. Safe to drop unless retained as a generic utility. |
| 87 | `Functions/TabManager.m` | `KEEP & DECOUPLE (Shared)` | Shared UI (PDV + PMT) | Converts `TabC*` panels in `mainPDV.fig` into `uitabgroup`; also used by `mainPMT.m`. **Must be kept** if keeping GUIDE `mainPDV.fig`. |
| 88 | `Functions/testFileRead.m` | `MANUAL REVIEW` | PDV Test Script | Unreferenced scratch test reading `PDVTimingParams.txt`; useful only as a tiny reference check. |
| 89 | `Functions/testPeakAlg.m` | `MANUAL REVIEW` | PDV Prototype | Unreferenced AMPD peak-detection scratch script (prototype for `PeakFitData.PeakDet5`). |
| 90 | `Functions/testStatus.m` | `MANUAL REVIEW` | UI Test Script | Unreferenced 6-line test exercising `DisplayStatus`. |
| 91 | `GUI/CMOS_Processor.fig` | `SAFE TO DROP (PMT / Camera-Only)` | CMOS / Camera | Camera processor GUIDE figure. |
| 92 | `GUI/CMOS_Processor.m` | `SAFE TO DROP (PMT / Camera-Only)` | CMOS / Camera | Camera processor GUIDE callbacks. |
| 93 | `GUI/mainPDV.asv` | `MANUAL REVIEW` | PDV Backup | Stale 634-line MATLAB GUIDE autosave alongside 629-line `GUI/mainPDV.m`; unexecuted. |
| 94 | `GUI/mainPDV.fig` | `KEEP (PDV-Only)` | PDV | PDV GUIDE figure layout (`39` verified callbacks, zero PMT/CMOS widgets other than `PMTXPort` menu item). |
| 95 | `GUI/mainPDV.m` | `KEEP (PDV-Only)` | PDV | PDV GUIDE callbacks; sever `PMTXPort_Callback` (`line 557`) to eliminate the sole outbound PMT edge. |
| 96 | `GUI/mainPMT.fig` | `SAFE TO DROP (PMT / Camera-Only)` | PMT | PMT pyrometry GUIDE figure. |
| 97 | `GUI/mainPMT.m` | `SAFE TO DROP (PMT / Camera-Only)` | PMT | PMT pyrometry GUIDE callbacks. |
| 98 | `Image/launcher/1UPIcon.ico` | `MANUAL REVIEW` | Unused Asset | Referenced by 0 `.m` and 0 `.fig` files. |
| 99 | `Image/launcher/mario.ico` | `MANUAL REVIEW` | Unused Asset | Referenced only inside commented-out `launcher.m:114`. |
| 100 | `Image/launcher/Metroid.png` | `KEEP & DECOUPLE (Shared)` | Shared UI Asset | Loaded by `launcher`, `mainPDV`, `mainPMT`, `CMOS_Processor`. Keep (or remove `imshow` lines in `GUI/mainPDV.m:76-80` to drop `Image/` entirely). |
| 101 | `Image/main/10x_mew.tif` | `MANUAL REVIEW` | Unused Asset | Referenced by 0 `.m` and 0 `.fig` files. |
| 102 | `Image/main/MarioLogo.png` | `MANUAL REVIEW` | Unused Asset | Referenced by 0 `.m` and 0 `.fig` files. |
| 103 | `Image/main/yoshi.png` | `MANUAL REVIEW` | Unused Asset | Referenced only inside commented-out `launcher.m:114`. |
| 104 | `launcher.fig` | `KEEP & DECOUPLE (Shared)` | Shared Entrypoint | Multi-diagnostic launcher figure; drop once `addpath` bootstrap is moved into PDV entrypoint. |
| 105 | `launcher.m` | `KEEP & DECOUPLE (Shared)` | Shared Entrypoint | Provides `addpath(genpath(...))` setup (`lines 58-66`) and launches `mainPDV()`; extract path setup before removing. |
| 106 | `Main Classes/CMOSFiles.m` | `SAFE TO DROP (PMT / Camera-Only)` | CMOS / Camera | Base class for `SifFile` and `CookeFiles`. |
| 107 | `Main Classes/mainCMOScontroller.m` | `SAFE TO DROP (PMT / Camera-Only)` | CMOS / Camera | Camera GUI controller & TIFF exporter. |
| 108 | `Main Classes/MainPDVData.m` | `KEEP (PDV-Only)` | PDV | Core PDV controller/data model; sever `Send2PMT()` (`lines 247-253`) to isolate from `mainPMT`. |
| 109 | `Main Classes/MainPMTData.m` | `SAFE TO DROP (PMT / Camera-Only)` | PMT | PMT GUI controller & TDMS/calibration pipeline. |
| 110 | `README.md` | `KEEP & DECOUPLE (Shared)` | Documentation | Documents both PDV and PMT and instructs running `launcher.m`; update if PMT/launcher are removed. |
| 111 | `SaveData/EmissionFilterData.txt` | `SAFE TO DROP (PMT / Camera-Only)` | PMT Config | Uninterpolated PMT emission/calibration filter data. |
| 112 | `SaveData/EmissionFilterData_Interpolated.txt` | `SAFE TO DROP (PMT / Camera-Only)` | PMT Config | Read only by `MainPMTData.ReadFilterData`. |
| 113 | `SaveData/HugoniotDB.txt` | `KEEP (PDV-Only)` | PDV Config | Read by `MainPDVData.getHugoniotDictionary` for fluence calculation. |
| 114 | `SaveData/PDVTimingParams.txt` | `KEEP (PDV-Only)` | PDV Config | Read by `Osc_Timing_Properties` (`MainPDVData`) for trigger offset & channel list. |
| 115 | `SaveData/WindowCorrectionDB.txt` | `KEEP (PDV-Only)` | PDV Config | Read by `MainPDVData.WindowCorrectionDB` for window refractive-index scaling. |

---

## 6. Feasibility Verdict & Standalone Extraction Blueprint

### Verdict
**PMT and iCMOS/Cooke Camera can be cleanly and completely removed.** The PDV subsystem is self-contained aside from `launcher.m`'s path initialization, `Functions/TabManager.m`, `Image/launcher/Metroid.png`, and a single optional menu export (`Export -> PMT` via `Send2PMT()`).

### Minimal Glue Code Needed to Replace `launcher.m`

To run PDV standalone in MATLAB without `launcher.m`, extract only the path bootstrap (omitting the nonexistent `./Help` directory and, optionally, `./Image` if the decorative logo is removed):

```matlab
% Minimal standalone PDV bootstrap (replaces launcher.m lines 58-66 & 96)
if (~isdeployed)
    addpath(genpath('./Enum'));
    addpath(genpath('./Functions'));
    addpath(genpath('./GUI'));
    addpath(genpath('./Image'));        % Optional: only needed for Metroid.png in mainPDV.m:77
    addpath(genpath('./Main Classes'));
    addpath(genpath('./SaveData'));
end
mainPDV();
```

Alternatively, placing those `addpath` lines at the top of `mainPDV_OpeningFcn` (`GUI/mainPDV.m:67`) eliminates the need for a separate launcher script altogether.

### Minimal Decoupling Checklist (Future Cleanup / Python Port)

1. **Sever the sole PDV → PMT edge**:
   - Remove or disable `PMTXPort_Callback` ([GUI/mainPDV.m:553-557](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/GUI/mainPDV.m#L553-L557)) and the `PMTXPort` menu item in `GUI/mainPDV.fig`.
   - Remove `MainPDVData.Send2PMT()` ([Main Classes/MainPDVData.m:247-253](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Main%20Classes/MainPDVData.m#L247-L253)).
2. **Optional logo removal**:
   - Remove `Metroid.png` rendering at `GUI/mainPDV.m:76-80` to drop the entire `Image/` directory cleanly.
3. **Retain `Functions/TabManager.m` only for MATLAB GUIDE**:
   - In the MATLAB codebase, `TabManager.m` must be kept for `GUI/mainPDV.fig` tab layout (`TabC01Main`, `TabC02Supplementary`, `TabC03Supplementary`).
   - For the **Python port** (see [CODEBASE_INVENTORY.md](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/docs/CODEBASE_INVENTORY.md)), only the core PDV DSP, timing, window-correction, averaging, and Hugoniot logic in `Enum/STFTData.m`, `Enum/PeakFitData.m`, `Enum/Osc_Timing_Properties.m`, and `Main Classes/MainPDVData.m` (plus the 3 `SaveData/*.txt` tables) are needed—`launcher.m`, `TabManager.m`, `DisplayStatus.m`, and `Metroid.png` are completely superseded by native Python packaging and UI/CLI tooling.
