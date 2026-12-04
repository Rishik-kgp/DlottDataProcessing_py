# PDV Mathematical, Algorithmic & Schema Porting Specification

> **Scope & Provenance**: Complete, read-only mathematical, algorithmic, and schema audit of the isolated **PDV (Photon Doppler Velocimetry)** MATLAB codebase in `DlottDataProcessing_py` (`Main Classes/MainPDVData.m`, `Enum/STFTData.m`, `Enum/PeakFitData.m`, `Enum/Osc_Timing_Properties.m`, `Functions/DisplayStatus.m`, `Functions/TabManager.m`, `Functions/testPeakAlg.m`, `SaveData/*.txt`, `GUI/mainPDV.m`, and `GUI/mainPDV.fig`). All formulas, line references, control defaults, and dataset behaviors were verified directly against source files and the 22 sample waveforms in `Examples/` (shots `103`, `105`, `107`, `111`, `136`, `140`). Zero existing files were modified.

Companion architecture documents:
- [CODEBASE_INVENTORY.md](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/docs/CODEBASE_INVENTORY.md) — full repository classification & MATLAB toolbox mapping
- [PDV_ISOLATION_REPORT.md](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/docs/PDV_ISOLATION_REPORT.md) — call-graph isolation & `.fig` callback parity check
- [MATLAB_UI_ISSUES.md](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/docs/MATLAB_UI_ISSUES.md) — observed UI defects and Command Window warnings (`UI-01`–`UI-07`, `CW-01`–`CW-06`)

---

## 0. Codebase Map, Active Callbacks & UI Control Defaults

### 0.1 PDV-Only Source Inventory & Roles

| File | Lines | Role in MATLAB | Python Port Disposition |
| --- | ---: | --- | --- |
| [MainPDVData.m](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Main%20Classes/MainPDVData.m) | 459 | Central controller & state store (`handle` class): file I/O, trigger alignment, STFT/Peak dispatch, window correction, averaging, Hugoniot fluence, plotting, export, SQL | Split into `pdv.io`, `pdv.timing`, `pdv.postproc`, `pdv.models` |
| [STFTData.m](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Enum/STFTData.m) | 148 | Hamming-windowed STFT spectrogram, channel averaging, cutoff masking, 5-pt quadratic peak refinement | Port pure DSP to `pdv.stft` |
| [PeakFitData.m](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Enum/PeakFitData.m) | 408 | Fringe-counting extrema detection (`PeakDet4`), adaptive smoothing, quadratic vertex fitting (`fFitPeaks`), interactive peak add/delete, unused AMPD (`PeakDet5`) | Port pure DSP to `pdv.peaks` |
| [Osc_Timing_Properties.m](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Enum/Osc_Timing_Properties.m) | 32 | Parses `SaveData/PDVTimingParams.txt` into `TrigOffset` (ns) and 3-element `ChList` | Port to `pdv.io.load_timing_params` |
| [mainPDV.m](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/GUI/mainPDV.m) | 776 | GUIDE callback dispatcher, `.mat` session save/load, `applyOnlineLayoutFix` (lines 630–776) | Superseded by Python CLI/UI |
| [mainPDV.fig](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/GUI/mainPDV.fig) | — | Binary MAT-v5 GUIDE layout defining tabs, edit boxes, axes, and callbacks | Reference only (defaults tabulated below) |
| [DisplayStatus.m](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Functions/DisplayStatus.m) | 26 | Draws blue `[0, 1]` progress rectangle and status text; inserts `pause(0.5)` when `Status == 1` | GUI-only; replace with optional progress callback |
| [TabManager.m](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Functions/TabManager.m) | 184 | Converts `Tab*` GUIDE `uipanel` placeholders into `uitabgroup`/`uitab` containers | GUIDE-only; drop in Python |
| [testPeakAlg.m](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Functions/testPeakAlg.m) | 47 | Standalone scratch prototype for AMPD (`PeakDet5`) on a synthetic 3-sine signal (`clear all`) | Unused prototype; reference only |

### 0.2 Active `mainPDV.m` Callback → `MainPDVData` Dispatch Map

| Callback (`GUI/mainPDV.m`) | Lines | Trigger Widget / Event | Delegated Action / Behavior |
| --- | --- | --- | --- |
| `mainPDV_OpeningFcn` | `67-93` | Figure startup | Renders `Metroid.png`, builds `TabManager`, sets `PDV_Data = []`, `selectedIndex = 0`, calls `applyOnlineLayoutFix` |
| `LoadTab_Callback` | `282-307` | Menu `Load Data` | `uigetfile('*Ch1.txt','multiselect','on')`, calls `FindChannelCount` (lines `309-322`), instantiates `MainPDVData(handles.figure1)` |
| `FileList_Callback` | `249-259` | Listbox selection | Sets `selectedFiles`, `selectedIndex = min(selectedFiles)`, calls `PDV_Data.PlotData(selectedIndex)` |
| `UpdatePlotBtn_Callback` | `393-399` | `Apply` button | Calls `PDV_Data.PlotData(selectedIndex)` (applies `xiEdit`, `xfEdit`, `T0Switch`) |
| `RunPeakAlg_Callback` | `236-246` | `Peak Alg.` → `Calculate Single` | Auto-loads if `selectedIndex == 0`; calls `PDV_Data.PeakAlg(idx)`; enables `Vel_Save` |
| `RunPeakAlgAll_Callback` | `403-411` | `Peak Alg.` → `Calculate All` | Loops `i = 1:length(fileNames)` calling `RunPeakAlg_Callback` |
| `AddPkButton_Callback` | `470-474` | `Peak Alg.` → `Add` | Calls `PDV_Data.AddPeak()` (`ginput(1)` on `WaveformAxis`) |
| `DelPkButton_Callback` | `500-504` | `Peak Alg.` → `Delete` | Calls `PDV_Data.DeletePeak()` (`ginput(1)` on `WaveformAxis`) |
| `RunSTFT_Callback` | `223-233` | `STFT` → `Calculate Single` | Auto-loads if `selectedIndex == 0`; calls `PDV_Data.Transform(idx)`; enables `Vel_Save` |
| `RunSTFTAll_Callback` | `324-332` | `STFT` → `Run All` | Loops `i = 1:length(fileNames)` calling `RunSTFT_Callback` |
| `WindowCorrectionList_Callback` | `508-515` | `Window Correction` dropdown | Calls `PDV_Data.ChangeWCFText()` (updates `WCFText` display only) |
| `TargetMaterialMenu_Callback` | `576-583` | `Calculations` → `Select Material` | Calls `PDV_Data.FillFigureParams()` (populates `A`, `b`, `c`, `rho`, `WCFText`) |
| `RunFluenceButton_Callback` | `562-566` | `Calculations` → `Calculate single` | Calls `PDV_Data.FluenceDurationCalc()` (interactive `ginput(1)` × 2 + Hugoniot integration) |
| `AvgFctn_Callback` | `530-534` | `Average Selected` button | Calls `PDV_Data.AverageSelected()` |
| `Vel_Save_Callback` | `337-343` | Menu `Save Velocity` | Calls `PDV_Data.Vel2Text()` |
| `mSave_Callback` | `415-424` | Menu `Save Session` | `cd(handles.filePath)` → `uiputfile('*.mat')` → `save(string(mFile))` → restores `pwd` |
| `mLoad_Callback` | `427-439` | Menu `Load Previous Session` | `uigetfile('*.mat')` → deletes `figure1` → `load(mFile,'-mat')` (broken; see Bug `B-12`) |
| `SQLTableImport_Callback` | `599-603` | `Send SELECTED data to SQL table` | Calls `PDV_Data.Send2SQL()` |
| `PMTXPort_Callback` | `554-558` | Menu `Export -> PMT` | Calls `PDV_Data.Send2PMT()` (sole cross-pipeline bridge; sever in standalone PDV port) |

**Orphaned / No-Op Callbacks in `GUI/mainPDV.m` (not wired in `GUI/mainPDV.fig`)**:
- `buttonSelectMain_Callback` (`137-143`, references obsolete `TabA`/`TabB` tags instead of `TabC`), `TimeWindow_Callback` / `TimeWindow_CreateFcn` (`154-173`, replaced by `TransWindowEdit`), `Ch1Button_Callback` (`443-448`), `Ch2Button_Callback` (`452-457`), `Ch3Button_Callback` (`461-466`), `pushbutton11_Callback` (`569-572`), and no-op `Callback` stubs (`CutoffEdit_Callback`, `TransWindowEdit_Callback`, `ThreshEdit_Callback`, `xfEdit_Callback`, `xiEdit_Callback`, `ChannelList_Callback`, `T0Switch_Callback`, `dboList_Callback`, `tabChangedCB`, `FileTab_Callback`, `ExportTab_Callback`).

### 0.3 `GUI/mainPDV.fig` Control Defaults & Tab Layout

| Tab / Container | Widget Tag | Style | Design-Time Default | Runtime Override (`MainPDVData`) & Label |
| --- | --- | --- | --- | --- |
| **Tab 1 (`TabC01Main`: `Peak Alg.`)** | `Time0Text2` | `text` | `"36.0"` | Overwritten to `33.0` (`TimingParams.TrigOffset`), disabled; label `"Scope Offset (ns)"` (`text8`) |
| | `ThreshEdit` | `edit` | `"5"` | Threshold multiplier $\times \text{RMS}_{2\%}$; label `"Threshold Value (x RMS)"` (`ThreshText`) |
| | `ChannelList` | `popupmenu` | `{"Ch. 1", "Ch. 2", "Ch. 4"}` (`Value=1`) | Channel selector for `Add` / `Delete` |
| | `AddPkButton`, `DelPkButton` | `pushbutton` | `"Add"`, `"Delete"` | Label `"Add/Remove Points"` (`text15`) |
| | `RunPeakAlg`, `RunPeakAlgAll` | `pushbutton` | `"Calculate Single"`, `"Calculate All"` | Runs `PeakAlg(idx)` / all files |
| **Tab 2 (`TabC02Supplementary`: `STFT`)** | `Time0Text` | `text` | `"36.0"` | Overwritten to `33.0` (`TimingParams.TrigOffset`), disabled; label `"Scope Offset (ns)"` (`OffsetTitle`) |
| | `CutoffEdit` | `edit` | `"0"` | Low-velocity cutoff $V_{\text{cut}}$ (km/s); label `"Cutoff Velocity (km/s)"` (`text3`) |
| | `TransWindowEdit` | `edit` | `"5"` | Hamming window width $T_w$ (ns); label `"Hamming Window Width (ns)"` (`text4`) |
| | `RunSTFT`, `RunSTFTAll` | `pushbutton` | `"Calculate Single"`, `"Run All"` | Runs `Transform(idx)` / all files |
| **Tab 3 (`TabC03Supplementary`: `Calculations`)** | `TargetMaterialMenu` | `popupmenu` | `"Pop-up Menu"` | Populated on load with `keys(HugoniotDictionary)` (`CaF2`, `Nitromethane`, `Pyrex`, `Sapphire`); label `"Select Material"` (`text29`) |
| | `HugoniotAEdit`, `HugoniotbEdit`, `HugoniotcEdit`, `DensityEdit` | `text` | `"A"`, `"b"`, `"c"`, `"1"` | Updated by `FillFigureParams()` from `HugoniotDB.txt`; equation `"Us = A + b*up^2 + c*up"` (`text18`), `"density (g/cm^3)"` (`text26`) |
| | `RunFluenceButton` | `pushbutton` | `"Calculate single"` | Runs `FluenceDurationCalc()` |
| | `FluenceEdit`, `DurationEdit`, `PeakEdit` | `text` | `"0"`, `"0"`, `"0"` | Labels `"Fluence"` (`text21`), `"Duration"` (`text22`), `"Peak"` (`text35`) |
| | `SQLTableImport`, `dboList` | `pushbutton`, `popupmenu` | `"Send SELECTED data to SQL table"`, `"SQL Table List"` | Disabled if ODBC `LocalSQLExpress` connection fails |
| **Shared Controls** | `FileList` | `listbox` | `"Listbox"` | Populated with loaded `*Ch1.txt` filenames (multiselect enabled) |
| | `xiEdit`, `xfEdit` | `edit` | `"0"`, `"1000"` | Plot x-axis limits (`X_min`, `X_max`) in ns; applied by `UpdatePlotBtn` (`"Apply"`) |
| | `T0Switch` | `radiobutton` | `"Time 0 at rise"` (`Value=0`) | Shifts plotted x-values by `-DataStorage{idx}.T0` when `1` |
| | `WindowCorrectionList` | `popupmenu` | `{"None","Pyrex","LiF","Quartz","Sapphire"}` (`Value=1`) | Material key into `WindowCorrections`; `WCFText` default `"1.00"` (`"Value"`) |
| | `AvgFctn` | `pushbutton` | `"Average Selected"` | Averages selected `FileList` entries into `"AvgCalc"` |
| | `WaveformAxis`, `LineoutAxis` | `axes` | — | Top: scope voltage vs time; bottom: velocity vs time (x-axes linked) |

---

## 1. Exact Data Ingestion, Configuration & Persistence Schemas

### 1.1 Supported Raw Oscilloscope File Format (`Examples/*_Ch*.txt`)

**Supported Formats**: Tektronix tab-delimited ASCII waveform exports (`*Ch1.txt` plus sibling `*Ch2.txt`–`*Ch4.txt`). No binary oscilloscope parsers (`.wfm`, `.isf`, `.h5`, `.csv`, `.tdms`) exist in the PDV subsystem.

#### File Discovery & Channel Count Probing ([GUI/mainPDV.m:287-322](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/GUI/mainPDV.m#L287-L322))
1. User selects one or more `*Ch1.txt` files via `uigetfile('*Ch1.txt', 'multiselect', 'on', 'Select PDV files')`.
2. Shot prefix is extracted by `strsplit(fname, 'Ch'); name = name{1}` (e.g., `'103_Ch1.txt'` $\to$ `'103_'`).
3. `FindChannelCount(fnames, fpath)` probes `strcat(name, sprintf('Ch%d.txt', i))` for $i \in \{1, 2, 3, 4\}$ on **`fnames{1}` only**, counting how many files open and close without error. This yields `N_ch = 2` or `N_ch = 4`.

#### Exact ASCII Layout (Verified Across All 22 Files in `Examples/`)
Every example file (`103`, `105`, `107`, `111`, `136`, `140`) is **10,000 lines** long with 5 tab-delimited columns on lines 1–6 (3 metadata columns + `time_s` + `voltage_V`) and 3 leading tabs + `time_s` + `voltage_V` on lines 7–10,000:

```text
Line 1: "Record Length"	10000	"Points"	-7.20000000e-008	7.20000023e-002
Line 2: "Sample Interval"	4.00000000e-011	s	-7.19600000e-008	8.40000028e-002
Line 3: "Trigger Point"	1800	"Samples"	-7.19200000e-008	7.20000023e-002
Line 4: "Trigger Time"	1.44632768e-011	s	-7.18800000e-008	7.20000023e-002
Line 5: ""			-7.18400000e-008	9.60000033e-002
Line 6: "Horizontal Offset"	-7.20000000e-008	s	-7.18000000e-008	8.40000028e-002
Line 7: 			-7.17600000e-008	3.60000009e-002
...
Line 10000: ...
```

| Header Field (Lines 1–6) | Observed Example Values | Physical Meaning | Used by MATLAB Parser? |
| --- | --- | --- | --- |
| `"Record Length"` | `10000 "Points"` | Total sample count | No (ignored) |
| `"Sample Interval"` | `4.00000000e-011 s` | $\Delta t = 40\text{ ps}$ ($f_s = 25\text{ GHz}$) | No (derived from `ScopeTime(2) - ScopeTime(1)`) |
| `"Trigger Point"` | `1800 "Samples"` | Pre-trigger sample index ($1800 \times 40\text{ ps} = 72\text{ ns}$) | No (ignored) |
| `"Trigger Time"` | `1.4463e-11` to `2.2780e-11 s` | Sub-sample trigger interpolation | No (ignored) |
| `"Horizontal Offset"` | `-7.20000000e-008 s` | Start time $-72\text{ ns}$ | No (ignored) |

#### Exact Time/Voltage Parsing & Token-Skip Behavior ([MainPDVData.m:357-375](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Main%20Classes/MainPDVData.m#L357-L375))
1. For each channel index `i` in `Ch_List`, `Readtxt` runs `textscan(fid, '%s', 31)`.
2. Because Tektronix places waveform `(time, voltage)` pairs in columns 4–5 **starting on Line 1**, skipping 31 whitespace-delimited tokens consumes:
   - Tokens `1..27`: All of Lines 1–5 **including the first 5 `(time, voltage)` pairs** ($t = -72.00, -71.96, -71.92, -71.88, -71.84\text{ ns}$).
   - Tokens `28..31`: `"Horizontal`, `Offset"`, `-7.20000000e-008`, `s` on Line 6.
3. `file = fscanf(fid, '%f', [2, 1])'` reads Token 32 & 33 (Line 6's `-7.18000000e-008` s and voltage), followed by `while ~feof(fid)` appending `[2, 5000]'` float chunks.
4. **Result**: Exactly **9,995 samples** per file (samples 6–10,000), with `file(1,1) == -7.18e-8` s.
5. Only `i == 1` (`Ch1.txt`) populates `ScopeTime = file(:,1) + abs(file(1,1))` (seconds, zero-based at sample 6); channels 2–4 discard their time column and assign `ScopeVolt(:, j) = file(:, 2)`.

#### Channel Mapping ([MainPDVData.m:348-355](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Main%20Classes/MainPDVData.m#L348-L355))

| `ChCount` | `Ch_List` (File Suffixes Read) | `ScopeVolt` Shape | Column 1 | Column 2 | Column 3 | Column 4 | Timing Column (`Readtxt`) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `2` | `[1, 3]` (`Ch1.txt`, `Ch3.txt`) | `(N, 2)` | PDV Ch. 1 (V) | Trigger Ch. 3 (V) | — | — | Col `2` (Ch. 3) |
| `4` | `[1, 2, 3, 4]` (`Ch1..Ch4.txt`) | `(N, 4)` | PDV Ch. 1 (V) | PDV Ch. 2 (V) | Trigger Ch. 3 (V) | PDV Ch. 4 (V) | Col `3` (Ch. 3) |

*(Note: In `STFTData.m:44`, 4-channel mode erroneously sets `obj.timing_vector = 4` instead of `3`, and `MainPDVData.PlotData` keeps `obj.timing_vector = 3` for 2-channel mode; see Bugs `B-02` and `B-03`.)*

---

### 1.2 Configuration & Lookup Tables in `./SaveData`

There are **zero `.mat` files** in `./SaveData`; all three PDV configuration files are plain-text tables:

#### 1. `SaveData/PDVTimingParams.txt` ([Osc_Timing_Properties.m:21-30](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Enum/Osc_Timing_Properties.m#L21-L30))
- **Parsing**: Opens file $\to$ skips 34 whitespace tokens (`textscan(fid,'%s',34)`) $\to$ reads `TrigOffset` (`%f`) $\to$ skips 7 whitespace tokens $\to$ reads 3 comma-separated floats (`%f,%f,%f`) into `ChList`.
- **Current Contents**:
  - `TrigOffset = 33.0` **ns** (defined in file comment as *"Time BTWN 90% Rise of Trig and PDV Ch1 Rise above 5 RMS on 10 nm Chrome Window"*, last updated `2019/08/09`, initials `LS`).
  - `ChList = [1, 2, 4]` (1-based column indices into 4-channel `ScopeVolt`).
- **Schema Fragility**: Hardcoded token skips (`34`, `7`) break if any word is added/removed in the comment header; `ChList` is fixed to 3 values.

#### 2. `SaveData/WindowCorrectionDB.txt` ([MainPDVData.m:425-439](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Main%20Classes/MainPDVData.m#L425-L439))
- **Parsing**: Skips 34 whitespace tokens (`textscan(fileID,'%s',34)`), then loops reading `(Name, Val)` pairs into dynamic struct `WindowDB.(Name)`.
- **Exact Contents**:

| Material Key | Window Correction Factor ($\text{WCF}$) | Physical Meaning |
| --- | ---: | --- |
| `None` | `1.0000` | Uncorrected / free surface |
| `Pyrex` | `1.0627` | Compressed Pyrex window refractive-index factor |
| `LiF` | `1.264` | Compressed LiF window refractive-index factor |
| `Sapphire` | `1.729` | Compressed Sapphire window refractive-index factor |
| `Quartz` | `1.076` | Compressed Quartz window refractive-index factor |

#### 3. `SaveData/HugoniotDB.txt` ([MainPDVData.m:440-455](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Main%20Classes/MainPDVData.m#L440-L455))
- **Parsing**: Skips 12 whitespace tokens (`textscan(fileID,'%s',12)`), then reads `%s %f %f %f %f` into `containers.Map` mapping `Material -> [A, b, c, rho]` for the quadratic shock Hugoniot:
  $$U_s(u_p) = A + b\,u_p^2 + c\,u_p$$
- **Exact Contents**:

| Material Key | $A$ (km/s) | $b$ ($\text{s}/\text{km}$) | $c$ (dimensionless) | $\rho$ ($\text{g}/\text{cm}^3$) | Special Runtime Override |
| --- | ---: | ---: | ---: | ---: | --- |
| `Pyrex` | `5.359` | `0.417` | `-0.97` | `2.230` | Hardcoded piecewise branch for $u_p < 0.568\text{ km/s}$ in [MainPDVData.m:280-284](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Main%20Classes/MainPDVData.m#L280-L284) |
| `Nitromethane` | `1.65` | `0` | `1.64` | `1.125` | — |
| `Sapphire` | `8.74` | `0` | `0.957` | `4.0` | — |
| `CaF2` | `5.15` | `0` | `1.180` | `3.18` | — |

---

### 1.3 `.mat` Session Save/Load, Velocity Export & SQL Schemas

#### `.mat` Session Serialization ([GUI/mainPDV.m:415-439](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/GUI/mainPDV.m#L415-L439))
- **`mSave_Callback`**: Temporarily `cd`s into `handles.filePath`, prompts `uiputfile('*.mat', 'Save Session')`, and calls bare `save(string(mFile))` — which dumps the **entire local workspace** of `mSave_Callback`:
  - `hObject`, `eventdata`, `curr_dir`, `mName`, `mPath`, `mFile`
  - `handles` struct: all GUIDE graphics handles (`figure1`, `WaveformAxis`, `LineoutAxis`, `FileList`, edits, buttons), `tabManager` (`TabManager` MCOS handle), `fileNames` (`1×T` cell of char), `filePath` (char), `selectedIndex` (scalar), `selectedFiles` (vector), `ChCount` (`2` or `4`), and `PDV_Data` (`MainPDVData` MCOS handle).
- **Internal MCOS Properties Serialized Inside `PDV_Data` (`MainPDVData`)**:
  - `ScopeTime`: `{T×1}` cell of `(N, 1)` `double` [ns]
  - `ScopeVolt`: `{T×1}` cell of `(N, C)` `double` [V]
  - `Toffset`: `{T×1}` cell of scalar `double` [ns]
  - `TimingParams`: `Osc_Timing_Properties` (`TrigOffset` [ns], `ChList` `[1, 2, 4]`, `fName`)
  - `WindowCorrections`: `struct` (`None`, `Pyrex`, `LiF`, `Sapphire`, `Quartz`)
  - `HugoniotDictionary`: `containers.Map` (`Material -> [A, b, c, rho]`)
  - `DataStorage`: `{T×1}` cell where each processed entry is one of:
    - `STFTData`: `VelTime` `(K, 1)` [ns], `Velocity` `(1, K)` [km/s], `T0` (scalar) [ns], `Peak`/`Duration`/`Fluence` (default `NaN`), plus private `ScopeTime`, `ScopeVolt`, `STFTParams` `{Vcut, TimeWindow, Toffset}`, `ProgHandles`, `Prog`, `TParams`, `ChCount`, `timing_vector`.
    - `PeakFitData`: `VelTime` `(M, 1)` [ns], `Velocity` `(M, 1)` [km/s], `T0` (scalar) [ns], `PeakVolt` `{1×1}` or `{1×3}` cell of `(P_k, 2)` `[time_ns, voltage_V]`, `Peak`/`Duration`/`Fluence` (default `[]`), plus private `ScopeTime`, `ScopeVolt`, `Thresh`, `TParams`, `ProgHandles`, `Prog`.
    - Averaged `struct`: `Velocity` `(maxSize, 1)` [km/s], `VelTime` `(maxSize, 1)` [ns], `T0` (scalar) [ns].
- **`mLoad_Callback` & Python Portability**: `mLoad_Callback` is broken (`if exist(handles.PDV_Data)` throws an error because `exist` expects a string, `delete(handles.figure1)` destroys the GUI before loading, and `load(mFile, '-mat')` binds variables only to the callback's local scope). Furthermore, MATLAB MCOS objects (`MainPDVData`, `STFTData`, `PeakFitData`) serialize as opaque `MCOS` subsystems that **`scipy.io.loadmat` cannot decode**. Python sessions should use a clean, GUI-free HDF5/NPZ+JSON schema (specified in Section 4).

#### Velocity `.txt` Export Schema ([MainPDVData.m:156-203](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Main%20Classes/MainPDVData.m#L156-L203))
- Prompts `'Rising Edge as 0 ns?'` (`Yes` $\implies \text{Offset} = \text{DataStorage}\{i\}.\text{T0}$; `No` $\implies \text{Offset} = 0$).
- Writes 3 tab-delimited header lines for $N_{\text{shots}}$ shots ($2 N_{\text{shots}}$ columns):
  1. `Time\t Velocity\t Time\t Velocity\t ...`
  2. `ns\t km/s\t ns\t km/s\t ...`
  3. `<fileNames{1}>\t <fileNames{1}>\t <fileNames{2}>\t <fileNames{2}>\t ...`
- Appends `max_vector_size × (2 * N_shots)` numeric matrix (`NaN`-padded where `curr_size < max_vector_size`) via `dlmwrite(..., '-append', 'delimiter', '\t')` (note: passing cell array `full_save` directly without `cell2mat` errors in modern MATLAB; see Bug `B-11`).

#### SQL Server Export Schema ([MainPDVData.m:298-333](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Main%20Classes/MainPDVData.m#L298-L333))
- Connects via ODBC `database('LocalSQLExpress', '', '')` to `XTX8003_Data.dbo.PDV_Data`.
- Prompts user via `inputdlg` for 7 strings: `{Day, Month, Year, Flyer Thickness, XTX Depth, Plate Number, Flyer Velocity}`.
- Constructs 9-column MATLAB `table` per selected shot (deriving `Position = str2double(Name_parts{1})` from `<Position>_Ch1.txt` and `ID = str2double([Month, Day, PlateNumber, Position])`):
  `{'ID', 'CollectionDate', 'FlyerSize', 'ChargeDepth', 'FlyerVelocity', 'PeakVelocity', 'Duration', 'Fluence', 'Spot'}`.
- Overwrites table non-atomically via `TempPDV` $\to$ `DROP TABLE dbo.PDV_Data` $\to$ `EXEC sp_rename 'dbo.TempPDV','PDV_Data'`.

---

## 2. Exact DSP Pipeline in Execution Order

```mermaid
flowchart TD
    ING["1. Ingest *_Ch*.txt<br/>(skip 31 tokens -> 9995 pts, 40 ps)"] --> TALIGN["2. Zero-base & Trigger Align<br/>(ScopeTime = t_shift*1e9 - t90 + 33.0 ns)"]
    TALIGN --> MODE{"3. User Selects<br/>Processing Tab"}

    MODE -->|"STFT Tab"| STFT_T0["4a. findT0 on Ch1 (5*RMS_5%)<br/>& Linear Detrend (t0:end) / A"]
    STFT_T0 --> STFT_SPEC["5a. Hamming STFT (Tw=5 ns, r=125,<br/>hop=2, nfft=1250, sym=True)"]
    STFT_SPEC --> STFT_AVG["6a. Avg |STFT| across non-timing ch<br/>Convert f -> v = f * 0.775 / 1e9"]
    STFT_AVG --> STFT_PK["7a. Mask v < Vcut, argmax,<br/>5-pt polyfit2 peak refinement"]

    MODE -->|"Peak Alg. Tab"| PK_T0["4b. x0 = findT0 - 2<br/>5-pt smooth & 2% pre-trig RMS"]
    PK_T0 --> PK_DET1["5b. Pass-1 peakdet (delta=Thresh*RMS)<br/>& fSmoothData2 (adaptive)"]
    PK_DET1 --> PK_DET2["6b. Pass-2 peakdet & fFitPeaks<br/>(quadratic vertex on raw V, <1 ns guard)"]
    PK_DET2 --> PK_VEL["7b. Half-fringe v = 0.3875 / dt<br/>Merge channels & 3-pt smooth"]

    STFT_PK --> WCF["8. Apply Window Correction<br/>(up = v_apparent / WCF)"]
    PK_VEL --> WCF
    WCF --> POST["9. Display (T0Switch), Avg,<br/>Hugoniot Fluence, Export"]
```

---

### 2.1 Scope Offset, Trigger Alignment & Time-Zero (`Time 0 at rise`)

#### Step 1 — Raw Time Zero-Basing ([MainPDVData.m:370](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Main%20Classes/MainPDVData.m#L370))
$$t_{\text{shift}}[n] = t_{\text{raw}}[n] + |t_{\text{raw}}[0]| \quad [\text{s}]$$
For the example datasets (`file(1,1) = -7.18e-8` s), $t_{\text{shift}}[0] = 0\text{ s}$ and $\Delta t = 40\text{ ps}$.

#### Step 2 — Trigger Alignment & Scope Offset ([MainPDVData.m:376-383](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Main%20Classes/MainPDVData.m#L376-L383))
Given the trigger waveform $V_{\text{trig}}[n]$ (column 3 for 4-ch, column 2 for 2-ch):
$$v_{\max} = \max_{n} V_{\text{trig}}[n], \qquad n_{\max} = \arg\max_{n} V_{\text{trig}}[n]$$

- **Intended equation** (per `PDVTimingParams.txt` description): find the 90% rising-edge index on voltage prior to $n_{\max}$:
  $$n_{90,\text{intended}} = \max\{n \le n_{\max} : V_{\text{trig}}[n] \le 0.9\,v_{\max}\}$$
- **Actual MATLAB code** (`MainPDVData.m:377-378`):
  ```matlab
  time_vector = ScopeTime(1:maximum_index);
  index90 = length(time_vector(time_vector <= maximum*0.9));
  ```
  This compares **time in seconds** ($\sim 8 \times 10^{-8}\text{ s}$) against **$0.9 \times$ peak trigger voltage in volts** ($\sim 0.104\text{ V}$). Because $t \ll 0.104$ everywhere, **every sample up to `maximum_index` satisfies the condition**, forcing `index90 == maximum_index` on every shot!

| Example Shot | $v_{\max}$ (V) | $n_{\max}$ (1-based) | MATLAB `index90` / $t_{90}$ (ns) | True 90% V index / $t_{90,\text{true}}$ (ns) | Systematic Timing Error |
| --- | ---: | ---: | --- | --- | ---: |
| `103` | `0.1152` | `2001` | `2001` / `80.00 ns` | `1964` / `78.52 ns` | `+1.48 ns` |
| `105` | `0.1152` | `2005` | `2005` / `80.16 ns` | `1966` / `78.60 ns` | `+1.56 ns` |
| `107` | `0.1140` | `1990` | `1990` / `79.56 ns` | `1962` / `78.44 ns` | `+1.12 ns` |
| `111` | `0.1152` | `1983` | `1983` / `79.28 ns` | `1954` / `78.12 ns` | `+1.16 ns` |
| `136` | `0.1176` | `2003` | `2003` / `80.08 ns` | `1969` / `78.72 ns` | `+1.36 ns` |
| `140` | `0.1152` | `1989` | `1989` / `79.52 ns` | `1965` / `78.56 ns` | `+0.96 ns` |

Then `Readtxt` shifts the time grid into nanoseconds:
$$t_{90} = t_{\text{shift}}[n_{90}] \times 10^9 \quad [\text{ns}], \qquad t_{\text{offset}} = -t_{90} + t_{\text{scope\_offset}} \quad [\text{ns}]$$
$$t_{\text{scope}}[n] = t_{\text{shift}}[n] \times 10^9 + t_{\text{offset}} \quad [\text{ns}]$$
where $t_{\text{scope\_offset}} = \text{TimingParams.TrigOffset} = 33.0\text{ ns}$. Thus, in the aligned frame, $t_{\text{scope}}[n_{90}] = 33.0\text{ ns}$ (note: `MainPDVData.Toffset{idx}` stores $t_{\text{offset}}$, typically $\approx -46.5\text{ to }-47.2\text{ ns}$).

#### Step 3 — Signal Onset Detection `findT0` ([STFTData.m:129-145](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Enum/STFTData.m#L129-L145), [PeakFitData.m:389-405](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Enum/PeakFitData.m#L389-L405))
Both `STFTData` and `PeakFitData` define an identical static `findT0(ScopeTime, ScopeVolt)` using **Channel 1** (`ScopeVolt(:, 1)`) only:
1. Compute uncentered pre-signal RMS over the first $5\%$ of samples ($N = \text{length}(t_{\text{scope}})$):
   $$\text{RMS}_{5\%} = \sqrt{\frac{1}{0.05\,N} \sum_{j=1}^{\lfloor 0.05\,N \rfloor} V_1[j]^2}$$
   *(Note: MATLAB uses the integer-truncated `for j = 1:(0.05*N)` upper bound but divides by the unrounded float `0.05*N`; for $N = 9995$, $\lfloor 499.75 \rfloor = 499$ terms are summed and divided by $499.75$. Also note the stale header comment in [mainPDV.m:10](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/GUI/mainPDV.m#L10) says `2x RMS` while the code uses `5*rMS`.)*
2. Find the first 1-based index $i \ge 1$ such that $|V_1[i]| \ge 5\,\text{RMS}_{5\%}$. If no sample exceeds threshold before $i > N$, `catch` sets fallback $t_0 = 1000$.
3. Mode-specific `T0` assignment:
   - **`STFTData`**: $T_0 = t_{\text{scope}}[t_0]$ [ns] ([STFTData.m:121](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Enum/STFTData.m#L121)).
   - **`PeakFitData`**: $x_0 = t_0 - 2$, $T_0 = t_{\text{scope}}[x_0]$ [ns] ([PeakFitData.m:45-47](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Enum/PeakFitData.m#L45-L47)) — 80 ps earlier at 25 GS/s.

#### Step 4 — `Time 0 at rise` (`T0Switch`) Logic ([MainPDVData.m:56-65, 168-180](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Main%20Classes/MainPDVData.m#L56-L65))
- **Display-only offset**: `DataStorage{idx}.VelTime` and `ScopeTime{idx}` are **never mutated** by `T0Switch`. In `PlotData(idx)`:
  $$\text{Offset} = \begin{cases} \text{DataStorage}\{\text{idx}\}.T_0, & \text{if } \texttt{T0Switch.Value == 1} \text{ and } \text{DataStorage}\{\text{idx}\} \neq \emptyset \\ 0, & \text{otherwise} \end{cases}$$
  and `PlotData` plots `ScopeTime - Offset`, `VelTime - Offset`, and `PeakVolt(:,1) - Offset`.
- **Inconsistencies**: `PlotSingleChannel` (`118`), `PlotAvg` (`342`), and `FluenceDurationCalc` (`259-273`) do **not** apply `Offset`, whereas `Vel2Text` (`164-173`) ignores `T0Switch` and asks via a separate `questdlg('Rising Edge as 0 ns?')`.

---

### 2.2 STFT Pipeline ([Enum/STFTData.m](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Enum/STFTData.m))

#### Step 1 — Linear Detrending & Channel Equalization (`STFTData.Detrend`, lines `108-126`)
Let $C = \text{size}(V, 2)$ be the channel count (`2` or `4`).
- Channel equalization weights $A$:
  $$A = \begin{cases} [0.35,\; 0.37,\; 1,\; 0.34], & C = 4 \\ [1,\; 1], & C = 2 \end{cases}$$
- For each channel $i \in \{1, \dots, C\}$:
  - If $i == i_{\text{timing}}$, copy raw column: $c_{\text{Amp}}[:, i] = V[:, i]$.
  - **Bug (`B-02`)**: `STFTData.Transform` lines `40-45` set `timing_vector = 2` for $C=2$, but **`timing_vector = 4` for $C=4$**! Because Trigger Ch. 3 is column 3 and PDV Ch. 4 is column 4, 4-channel STFT **skips PDV Ch. 4 and detrends/averages Trigger Ch. 3**.
  - For $i \ne i_{\text{timing}}$: fit a degree-1 linear polynomial on the post-onset segment $t_{\text{scope}}[t_0 : N]$ vs $V[t_0 : N, i]$, evaluate over the full record `1:N`, subtract, and divide by $A[i]$:
    $$(p_1, p_0) = \arg\min_{p_1, p_0} \sum_{n=t_0}^{N} \big(V[n, i] - (p_1 t_{\text{scope}}[n] + p_0)\big)^2$$
    $$c_{\text{Amp}}[n, i] = \frac{V[n, i] - (p_1 t_{\text{scope}}[n] + p_0)}{A[i]}, \quad n = 1, \dots, N$$

#### Step 2 — STFT Parameters & Execution ([STFTData.Transform:32-72](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Enum/STFTData.m#L32-L72))

| Parameter | MATLAB Formula / Value | Default (25 GS/s, $T_w = 5\text{ ns}$) |
| --- | --- | --- |
| Sample spacing $\Delta t$ | `ScopeTime(2) - ScopeTime(1)` [ns] | `0.04 ns` ($40\text{ ps}$) |
| Sampling frequency $f_s$ | `(SampleSpacing * 1e-9)^(-1)` [Hz] | $2.5 \times 10^{10}\text{ Hz}$ ($25\text{ GHz}$) |
| Window duration $T_w$ | `STFTParams{2}` (`TransWindowEdit`) [ns] | `5 ns` |
| Segment length $r$ | `round(SampleFreq * TimeWindow * 1e-9)` | `125` samples |
| Window function $w[m]$ | Symmetric Hamming: `hamming(r)` | $w[m] = 0.54 - 0.46\cos\!\left(\frac{2\pi m}{r - 1}\right)$, $0 \le m < r$ |
| Target hop duration | Hardcoded `SampleRate = 0.08` [ns] | `0.08 ns` ($80\text{ ps}$) |
| Hop size $H$ | `test = max(1, round(SampleRate / SampleSpacing))` | `2` samples ($80\text{ ps}$) |
| Overlap `noverlap` | `r - test` | `123` samples ($98.4\%$ overlap) |
| Zero-padded FFT length $N_{\text{fft}}$ | `10 * r` | `1250` points ($626$ one-sided bins, $\Delta f = 20\text{ MHz}$) |
| Boundary padding | None (`spectrogram` slides only complete $r$-sample segments) | $K = \lfloor (N - (r - H)) / H \rfloor = 4936$ frames |

For each non-timing channel $i$, MATLAB computes:
```matlab
[STFT, f, t] = spectrogram(cAmp(:,i), hamming(r), r-test, 10*r, SampleFreq);
```
- **STFT Normalization**: The first output `STFT` of MATLAB `spectrogram` is the **unnormalized one-sided complex windowed DFT** (no $1/\sqrt{f_s \sum w^2}$ or $1/\sum w$ normalization):
  $$S_i[k, m] = \sum_{n=0}^{r-1} c_{\text{Amp}}[mH + n,\, i]\, w[n]\, e^{-j 2\pi k n / N_{\text{fft}}}, \qquad k = 0, \dots, \left\lfloor \frac{N_{\text{fft}}}{2} \right\rfloor$$
  *(In SciPy, `scipy.signal.stft(..., window=w, nperseg=r, noverlap=r-H, nfft=10*r, boundary=None, padded=False, scaling='spectrum')` divides by $\sum_{n=0}^{r-1} w[n]$, so `STFT_matlab == stft_scipy * w.sum()`.)*
- **Time-Bin Centering**: MATLAB `spectrogram` returns frame center timestamps $t[m]$ in seconds:
  $$t_{\text{center}}[m] = \frac{mH + \frac{r - 1}{2}}{f_s} \quad [\text{s}], \qquad m = 0, \dots, K-1$$
  *(Note: `scipy.signal.stft(..., boundary=None)` shifts `t` relative to sample 0; verify `t_scipy` vs `(np.arange(K) * H + (r - 1) / 2) / fs` — for $r = 125$ at $25\text{ GHz}$ a half-sample difference is $20\text{ ps}$. See Section 4.)*
  `STFTData` then converts `t` to nanoseconds and **adds `Toffset` a second time** (`STFTParams{3}`):
  $$\text{VelTime}[m] = t_{\text{center}}[m] \times 10^9 + t_{\text{offset}} \quad [\text{ns}]$$
  Because `t_center[0]` starts at $(r-1)/(2 f_s)$ relative to `ScopeTime(1)` (which already includes `Toffset`), adding `STFTParams{3}` aligns `VelTime` with `ScopeTime` in the trigger-aligned frame!
- **Multi-Channel Combination**: Arithmetic mean of magnitudes across $C - 1$ channels:
  $$\bar{S}[k, m] = \frac{1}{C - 1} \sum_{i \ne i_{\text{timing}}} \big|S_i[k, m]\big|$$

#### Step 3 — Baseline / Carrier Frequency ($f_0$) & Frequency-to-Velocity Conversion ([STFTData.m:71](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Enum/STFTData.m#L71))
- **No Heterodyne Carrier ($f_0$)**: The codebase implements **homodyne (baseband) PDV exclusively**. There is **no** reference-beat carrier frequency $f_0$ parameter, estimator, or subtraction (`f - f_0`) anywhere in `STFTData.m`, `PeakFitData.m`, `MainPDVData.m`, or `SaveData/`. Baseline removal consists solely of time-domain linear detrending in `STFTData.Detrend`.
- **Frequency-to-Velocity Conversion**:
  $$v[k] = \frac{\lambda_0}{2}\, f[k] = f[k] \times \frac{0.775}{10^9} \quad [\text{km/s}]$$
  using hardcoded laser wavelength **$\lambda_0 = 1550\text{ nm}$** ($\lambda_0/2 = 775\text{ nm} \implies 0.775\text{ km/s per GHz}$).
  - At $f_s = 25\text{ GHz}$ and $N_{\text{fft}} = 1250$: velocity bin spacing is $\Delta v = 0.02\text{ GHz} \times 0.775 = 0.0155\text{ km/s}$ ($15.5\text{ m/s}$), and Nyquist velocity is $12.5 \times 0.775 = 9.6875\text{ km/s}$.

#### Step 4 — Low-Velocity Cutoff & 5-Point Parabolic Peak Extraction ([STFTData.m:76-98](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Enum/STFTData.m#L76-L98))
1. **Cutoff Masking**: If $V_{\text{cut}} = \texttt{STFTParams\{1\}} > 0$ (km/s), set $\bar{S}[1 : K_{\text{cut}},\, :] = 0$ where $K_{\text{cut}} = \#\{k : v[k] < V_{\text{cut}}\}$.
2. **Column Argmax**: For each time bin $m \in \{1, \dots, K\}$:
   $$\text{locs}[m] = \arg\max_{k} \bar{S}[k, m], \qquad v_0[m] = v[\text{locs}[m]]$$
3. **Sub-Bin 5-Point Parabolic Fit**:
   For each frame $m$:
   - **If** $v_0[m] > 0.1\text{ km/s}$ **and** $\text{locs}[m] + 2 < F$ (where $F = \text{length}(v)$; note missing lower guard $\text{locs}[m] - 2 \ge 1$):
     Fit a degree-2 polynomial $P(v) = p_1 v^2 + p_2 v + p_3$ in least squares over the 5 adjacent bins $k \in \{\text{locs}[m]-2,\dots,\text{locs}[m]+2\}$:
     $$v_{\text{fit}}[m] = -\frac{p_2}{2\,p_1}$$
   - **Else**: $v_{\text{fit}}[m] = 0$.

---

### 2.3 Peak-Extraction Algorithms in `Peak Alg.` Tab ([Enum/PeakFitData.m](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Enum/PeakFitData.m))

The `Peak Alg.` tab executes **`PeakDet4`** (fringe-counting via half-period extrema + quadratic vertex fitting). An incomplete/unused AMPD prototype **`PeakDet5`** also exists in `PeakFitData.m` (`102-160`) and `Functions/testPeakAlg.m`.

#### Algorithm 1 (Active): `PeakDet4` ([PeakFitData.m:43-101](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Enum/PeakFitData.m#L43-L101))

1. **Onset Index**: $x_0 = \text{findT0}(t_{\text{scope}}, V) - 2$, $T_0 = t_{\text{scope}}[x_0]$ [ns].
2. **Active Channels**:
   - If $C = 2$: $\text{ChList} = [1]$.
   - Else ($C = 4$): $\text{ChList} = \text{TParams.ChList} = [1, 2, 4]$.
3. **Per-Channel Processing** (for each $i \in \text{ChList}$, index $k = 1 \dots |\text{ChList}|$):
   - **(a) Initial 5-Point Moving Average**: $s_{\text{Amp}}[:, k] = \text{smooth}(V[:, i], 5)$.
     MATLAB's `smooth(y, span)` uses a **symmetric edge-tapered moving average** (forcing odd span $2h+1$):
     $$y_s[n] = \frac{1}{2 w_n + 1} \sum_{m = n - w_n}^{n + w_n} y[m], \qquad w_n = \min(h,\; n - 1,\; N - n)$$
     *(Endpoints $n=1$ and $n=N$ are unsmoothed $y[1], y[N]$; $n=2$ averages 3 points, etc.)*
   - **(b) 2% Pre-Signal RMS & Hysteresis Threshold (`fRMS`, lines `185-191`)**:
     $$\text{RMS}_{2\%}(k) = \sqrt{\frac{1}{0.02\,N} \sum_{m=1}^{\lfloor 0.02\,N \rfloor} V[m, i]^2}, \qquad \delta_k = \text{RMS}_{2\%}(k) \cdot \text{Thresh}$$
     where `Thresh` defaults to `5` (`ThreshEdit`).
   - **(c) Pass-1 Extrema Detection (`peakdet`, lines `324-388`)**:
     Runs Eli Billauer's hysteresis extrema detector on `sAmp(x0 - 0.001*N : end, k)` with threshold $\delta_k$ (triggers `CW-02` non-integer colon index warning when `0.001*N` is non-integer).
     **`peakdet(v, delta, x)` exact state machine**:
     Initialize `mn = +inf, mx = -inf, lookformax = True`. For each sample $(x[n], v[n])$:
     - If $v[n] > \text{mx}$: $\text{mx} \leftarrow v[n]$, $\text{mxpos} \leftarrow x[n]$.
     - If $v[n] < \text{mn}$: $\text{mn} \leftarrow v[n]$, $\text{mnpos} \leftarrow x[n]$.
     - If `lookformax`: if $v[n] < \text{mx} - \delta$, record `(mxpos, mx)` in `maxtab`, set `mn = v[n], mnpos = x[n], lookformax = False`.
     - Else: if $v[n] > \text{mn} + \delta$, record `(mnpos, mn)` in `mintab`, set `mx = v[n], mxpos = x[n], lookformax = True`.
     Prepends `(t_scope[x0], V[x0, i])` and sorts rows into `peakPositions{k}`.
   - **(d) Adaptive Smoothing (`fSmoothData2`, lines `192-228`)**:
     Intended to smooth raw `V(:, i)` with a locally varying span `num * (indexDifference)` ($\text{num} = 0.1$) clamped to $\pm 25\%$ per fringe step (`round((1 ± 0.25) * smoothDistance)`), and tail `smooth(..., 50)` over `[peakPositionsIndex(end)-99 : end]`.
     **Critical Bug (`B-04`)**: Line `212` loops `for i = 2:(length(peakPositions(:,1))-10)`, omitting the last 10 peaks before jumping to `peakPositionsIndex(end)` on line `226`. Because `length(sAmp_test) < length(ScopeTime)`, the guard `if length(sAmp_test) == length(ScopeTime)` on line `61` **always evaluates false** on shots with $\ge 12$ peaks, silently keeping the Step (a) 5-point moving average!
   - **(e) Pass-2 Extrema Detection**:
     Re-runs `peakdet(sAmp(x0:end, k), delta_k, ScopeTime(x0:end))` and builds `peakPositions{k}`.
   - **(f) Parabolic Vertex Refinement on Raw Voltage (`fFitPeaks`, lines `232-321`)**:
     Combines `high{k}` and `low{k}` sorted by time into `oldPeaks` (length $M$). For each extremum $k = 1 \dots M$, defines fitting interval $[a, b]$ spanning halfway to neighboring extrema:
     $$a = \begin{cases} t_1 - \frac{t_2 - t_1}{2}, & k = 1 \\ \frac{t_{k-1} + t_k}{2}, & k > 1 \end{cases} \qquad b = \begin{cases} \frac{t_k + t_{k+1}}{2}, & k < M \\ t_M + \frac{t_M - t_{M-1}}{2}, & k = M \end{cases}$$
     Selects raw `(ScopeTime, ScopeVolt(:, i))` indices `c = count(xData <= a)` to `d = count(xData <= b)` and fits quadratic $P(t) = p_1 t^2 + p_2 t + p_3$:
     $$t_{\text{peak}} = -\frac{p_2}{2\,p_1}$$
     - **Shift guard**: If $|t_{\text{peak}} - t_k| < 1\text{ ns}$, accepts `[t_peak, yData(idx_nearest_ge)]`; otherwise reverts to `[oldPeaks(k,1), oldPeaks(k,2)]`.
     - **Re-classification**: If $p_1 \le 0$, appends to `newHigh`; else appends to `newLow`.
   - **(g) Half-Fringe Velocity Calculation ([PeakFitData.m:71-75](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Enum/PeakFitData.m#L71-L75))**:
     Merges `(t_scope[x0], sAmp[x0, k])`, `high{k}`, and `low{k}` sorted by time into `xyPeaks{k}`. Filters points strictly after $t_{\text{scope}}[x_0]$ (`idx_0 + 1 : end`, $P$ points) and computes velocity between adjacent extrema (one half-fringe = $\lambda_0 / 4$ displacement for $\lambda_0 = 1550\text{ nm}$):
     $$v_k[m] = \frac{\lambda_0 / 4}{t_k[m+1] - t_k[m]} = \frac{0.3875}{t_k[m+1] - t_k[m]} \quad [\text{km/s}], \qquad m = 1, \dots, P-1$$
     **Timestamp Bug (`B-05`)**: Line `74` executes `xPeaks{k}(length(velocity{k})) = []` — which deletes the **second-to-last** timestamp ($P-1$) instead of the last ($P$)!
4. **Multi-Channel Merge & Final Smoothing ([PeakFitData.m:78-91](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Enum/PeakFitData.m#L78-L91))**:
   - Stacks `[xPeaks{k}, velocity{k}]` across channels plus anchor `(ScopeTime(x0), 0)`, sorts ascending by time (`sortrows` $\to$ `XYMAT`).
   - Applies 3-point moving average to indices `3:end` of the merged velocity vector: `smooth(velocity_final(3:end), 3)`.

#### Interactive Peak Editing (`AddPeak`, `DeletePeak`, `CalcVelocity`) ([PeakFitData.m:28-39, 161-182](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Enum/PeakFitData.m#L28-L39))
- **`AddPeak(Xnew, Ch)`**: Snaps `Xnew` to nearest `ScopeTime(Xidx)`, takes `Ynew = ScopeVolt(Xidx, Ch)`, appends `[Tnew, Ynew]` to `PeakVolt{Ch}`, sorts rows, and calls `CalcVelocity()`. *(Bug `B-07`: `Ch` is `ChannelList.Value` $\in \{1,2,3\}$, so selecting `"Ch. 4"` (`Ch=3`) reads Trigger Ch. 3 voltage instead of Col 4!)*
- **`DeletePeak(Xdel, Ch)`**: Removes row in `PeakVolt{Ch}` closest in time to `Xdel` and calls `CalcVelocity()`.
- **`CalcVelocity()`**: Recomputes `0.3875 ./ diff(...)` and 3-pt smooth across `PeakVolt{1..end}` — **without** re-applying window correction (`B-08`).

#### Algorithm 2 (Unused / Prototype): AMPD (`PeakFitData.PeakDet5` & `Functions/testPeakAlg.m`)
- Slices `Volt = ScopeVolt(4000:end, 1)` into blocks of `Ns = 100` samples; linearly detrends each block $Y$.
- Builds Local Maxima Scalogram $m \in \mathbb{R}^{L \times N}$ ($L = \lceil N/2 \rceil - 1$) for scales $k = 1 \dots L$: $m[k, i] = 0$ if $Y[i-1] > Y[i-k-1]$ and $Y[i-1] > Y[i+k-1]$, else $U(0,1) + 1$.
- Sums rows $\gamma[k] = \sum_i m[k, i]$, finds scale $\lambda = \arg\min_k \text{detrend}(\gamma[k])$, computes column deviation $\sigma[i] = \frac{1}{\lambda - 1} \sum_{k=1}^{\lambda} |m[k, i] - \frac{1}{\lambda}\sum_{r=1}^\lambda m[r, i]|$, and selects peaks where $\sigma[i] == 0$ (dropping `p(1:2)`).
- Never wired to UI; return values `[T, V, pV]` are never assigned, `p` is not cleared between blocks, and it opens `figure(3)`.

---

### 2.4 Window Correction & `Calculations` Tab Post-Processing

#### 1. Window Correction ([MainPDVData.ApplyWindowCorrection:396-401](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Main%20Classes/MainPDVData.m#L396-L401))
Immediately after `Transform(idx)` or `PeakAlg(idx)` completes, apparent velocity $v_{\text{app}}$ is divided in-place by the selected `WindowCorrectionDB.txt` factor $\text{WCF}$:
$$u_p(t) = \frac{v_{\text{app}}(t)}{\text{WCF}}$$
*(Note: Changing `WindowCorrectionList` later only updates `WCFText` via `ChangeWCFText()` and does **not** recompute stored velocities.)*

#### 2. Multi-Shot Averaging ([MainPDVData.AverageSelected:224-246](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Main%20Classes/MainPDVData.m#L224-L246))
- Finds shot `maxidx` with largest `length(Velocity)` (`maxSize`).
- Resamples each selected shot's `Velocity` vector using `scipy.signal.resample` equivalent (`resample(v_i, maxSize, length(v_i))`), ignoring `VelTime` spacing, then takes arithmetic mean across shots and assigns `VelTime = DataStorage{maxidx}.VelTime` and `T0 = mean(T0_i)`. Appends synthetic struct as `'AvgCalc'`.

#### 3. Hugoniot Shock Flux, Fluence, Duration & Peak ([MainPDVData.FluenceDurationCalc:254-297](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Main%20Classes/MainPDVData.m#L254-L297))
1. User clicks start $x_0$ and end $x_f$ on `WaveformAxis` via `ginput(1)` twice; $\text{Duration} = x_f - x_0$ [ns].
2. Fetches $[A, b, c, \rho]$ for `TargetMaterialMenu` from `HugoniotDB.txt`.
3. Masks stored velocity $u_p = \text{Velocity}$ and time $t = \text{VelTime}$:
   - `up(time < x0) = 0`
   - Truncates both arrays to `time < xf`.
4. Evaluates shock velocity $U_s(u_p)$ [km/s] and kinetic energy flux $F(t)$:
   $$U_s(u_p) = \begin{cases} 3.879 + 1.861\,u_p, & \text{Material} = \text{Pyrex and } u_p < 0.568\text{ km/s} \\ A + b\,u_p^2 + c\,u_p, & \text{otherwise} \end{cases}$$
   $$F(t) = \frac{1}{2}\,\rho\,U_s(u_p(t))\,u_p(t)^2$$
   *(Physical note: $\frac{1}{2}\rho U_s u_p^2$ is the shock kinetic energy flux; total shock work flux is $P u_p = \rho U_s u_p^2$. The Pyrex piecewise branch also has a $\sim 0.0065\text{ km/s}$ discontinuity at $u_p = 0.568\text{ km/s}$: $4.9360$ vs $4.9425\text{ km/s}$.)*
5. Integrates fluence via trapezoidal rule and extracts peak velocity:
   $$\Phi = \int_{t < x_f} F(t)\,dt \approx \texttt{trapz(time, Flux)}, \qquad u_{p,\max} = \max(u_p)$$

**Dimensional Analysis of Fluence $\Phi$**:
$$\left[\rho\right]\cdot\left[U_s\right]\cdot\left[u_p^2\right]\cdot\left[t\right] = \left(\frac{\text{g}}{\text{cm}^3}\right)\cdot\left(\frac{\text{km}}{\text{s}}\right)^3\cdot\text{ns} = \left(10^3\;\frac{\text{kg}}{\text{m}^3}\right)\cdot\left(10^9\;\frac{\text{m}^3}{\text{s}^3}\right)\cdot\left(10^{-9}\;\text{s}\right) = 10^3\;\frac{\text{J}}{\text{m}^2} = \mathbf{1\;\text{kJ/m}^2} = \mathbf{0.1\;\text{J/cm}^2}$$

---

## 3. Known Bugs, Edge Cases & Hardcoded Constants

### 3.1 Defect & Edge-Case Registry

| ID | Severity | Exact Location | Defect / Edge Case | Impact | Python Port Fix |
| --- | --- | --- | --- | --- | --- |
| `B-01` | **Critical** | [MainPDVData.m:377-378](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Main%20Classes/MainPDVData.m#L377-L378) | Compares `ScopeTime` [s] `<= 0.9 * max(ScopeVolt)` [V] | `index90 == maximum_index` on all shots (`0.96–1.56 ns` systematic time shift); crashes if `maxV <= 0` | Compare `V_trig[:max_idx+1] <= 0.9 * max_v` (with `legacy_trigger_bug` option for parity) |
| `B-02` | **Critical** | [STFTData.m:44](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Enum/STFTData.m#L44) | Sets `obj.timing_vector = 4` for 4-ch data | Skips PDV Ch. 4 and averages Trigger Ch. 3 into STFT | Use `timing_col = 2` (0-based) for 4-ch (`Ch3`), `1` for 2-ch |
| `B-03` | **Critical** | [MainPDVData.m:16, 67, 351](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Main%20Classes/MainPDVData.m#L16) | `Readtxt` uses local `timing_vector = 2` for 2-ch, leaving `obj.timing_vector = 3` | `PlotData` plots Trigger Ch. 3 in 2-ch mode | Store `timing_col` explicitly per shot |
| `B-04` | **Critical** | [PeakFitData.m:212, 61](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Enum/PeakFitData.m#L212) | `fSmoothData2` stops loop at `length(peakPositions) - 10` | `length(sAmp_test) < N`, so adaptive smoothing is silently discarded | Smooth through all peaks or fix `sAmp_test` span indexing |
| `B-05` | **Critical** | [PeakFitData.m:74, 167](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Enum/PeakFitData.m#L74) | `xPeaks{k}(length(velocity{k})) = []` | Deletes `end - 1` instead of `end`, corrupting last velocity timestamp; uses left endpoints instead of midpoints | Use `(t[:-1] + t[1:]) / 2` (or `t[:-1]` in legacy mode) |
| `B-06` | **High** | [MainPDVData.m:259-273](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Main%20Classes/MainPDVData.m#L259-L273) | `FluenceDurationCalc` reads `ginput` from `T0`-shifted plot when `T0Switch==1`, slices unshifted `VelTime` | Integration bounds shifted by `T0` ($\sim 100\text{–}280\text{ ns}$), often returning 0 fluence | Pass explicit time bounds in canonical aligned frame |
| `B-07` | **High** | [PeakFitData.m:31](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Enum/PeakFitData.m#L31) & [MainPDVData.m:129](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Main%20Classes/MainPDVData.m#L129) | `AddPeak` indexes `ScopeVolt(Xidx, Ch)` using `ChannelList.Value` `3` | Selecting `Ch. 4` reads Trigger Ch. 3 voltage instead of Ch. 4 | Map UI channel index `3 -> col 3 (0-based)` (`Ch4`) |
| `B-08` | **High** | [MainPDVData.m:125-140](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Main%20Classes/MainPDVData.m#L125-L140) | `AddPeak`/`DeletePeak` call `CalcVelocity` without `ApplyWindowCorrection` | Reverts peak-edited velocity from $u_p$ back to uncorrected $v_{\text{app}}$ | Store `v_apparent` separately from `wcf` |
| `B-09` | **High** | [MainPDVData.m:224-245](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Main%20Classes/MainPDVData.m#L224-L245) | `AverageSelected` uses `resample` by sample count | Invalid for non-uniform `PeakFitData` and misaligned `T0`; doesn't persist `handles.fileNames` | Interpolate onto common uniform time grid (`np.interp`) |
| `B-10` | **High** | [MainPDVData.m:360](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Main%20Classes/MainPDVData.m#L360) | `textscan(fid,'%s',31)` skips first 5 `(t, V)` pairs | Drops samples 1–5 (`9995` instead of `10000` pts); brittle to header changes | Parse metadata lines explicitly & preserve all `10,000` samples |
| `B-11` | **High** | [MainPDVData.m:159-200](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Main%20Classes/MainPDVData.m#L159-L200) | `Vel2Text` passes cell array `full_save` to `dlmwrite` without `cell2mat` | Fails on export and crashes if any shot in `DataStorage` is empty | Format table cleanly with `np.savetxt` / pandas |
| `B-12` | **High** | [mainPDV.m:415-439](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/GUI/mainPDV.m#L415-L439) | `mSave` dumps GUIDE handles & lacks cancel guard; `mLoad` crashes on `exist(PDV_Data)` | Unportable `.mat` sessions; broken reload | Use pure-data HDF5/NPZ+JSON session format |
| `B-13` | **Medium** | [STFTData.m:90-91](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Enum/STFTData.m#L90-L91) | Missing `locs(i)-2 >= 1` lower check; `< length` skips `length-2`; no `p(1) < 0` check | IndexError if peak bin $\le 2$ with $v > 0.1$; concave-up fit can extrapolate wildly near `Vcut` | Enforce `2 <= loc <= F - 3` and `p[0] < 0` |
| `B-14` | **Medium** | [PeakFitData.m:46, 58](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Enum/PeakFitData.m#L58) | Non-integer index `x0 - 0.001*N` (`CW-02`); crashes if `x0 <= 2` or `x0 <= 0.001*N` | Index/truncation errors on early triggers | Clamp `max(0, x0 - round(0.001 * N))` |
| `B-15` | **Medium** | [PeakFitData.m:265-315](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Enum/PeakFitData.m#L265-L315) | `fFitPeaks` checks `c < 0` instead of `c < 1`; crashes if `M < 2`; uses rejected `p(1)` on fallback | Crash on `xData(0:d)` or 0/1-peak traces; mislabels reverted peaks | Guard `c = max(0, c)`, `M < 2`, and preserve original polarity on fallback |
| `B-16` | **Medium** | [MainPDVData.m:370](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Main%20Classes/MainPDVData.m#L370) | `file(:,1) + abs(file(1,1))` assumes `file(1,1) <= 0` | Doubles positive start times instead of zero-basing | Use `t_raw - t_raw[0]` |
| `B-17` | **Medium** | [MainPDVData.m:271-292](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Main%20Classes/MainPDVData.m#L271-L292) | Pre-`x0` zeroing causes trapezoidal ramp; unpreallocated `Flux` in Pyrex loop; no `xf > x0` check | Slight fluence inflation at $x_0$; crash on empty slice or multi-select | Slice `mask = (t >= x0) & (t <= xf)` directly |
| `B-18` | **Medium** | [STFTData.m:122-145](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Enum/STFTData.m#L122-L145) | Uncentered RMS (`0.05*N` float divisor vs `floor` sum); `Detrend` extrapolates post-onset fit pre-trigger | Biased RMS if DC offset $\ne 0$; distorted pre-trigger baseline | Support optional DC-centered RMS & full-record detrend |
| `B-19` | **Medium** | [mainPDV.m:309-322, 347](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/GUI/mainPDV.m#L309-L322) | `FindChannelCount` checks `fnames{1}` only; `strsplit(name,'Ch')` breaks if prefix contains `'Ch'` | Fails on mixed 2-ch/4-ch batches or filenames like `ShotCh_Ch1.txt` | Probe per-shot via regex `r"^(?P<prefix>.+)_?Ch1\.txt$"` |
| `B-20` | **Low** | Various | `Send2SQL` `'yyy-MM-dd'` format & `DROP TABLE`; `PeakDet5` unfinished; `DisplayStatus` `pause(0.5)`; `mainPDV.m:10` stale `2x RMS` comment; `mainPDV.fig` stale `36.0` placeholder; `CW-01`, `CW-03` | UI/logging glitches & SQL risk | Clean up in Python API/UI |

### 3.2 Hardcoded Constants Catalog

| Constant / Magic Number | Value & Units | Location(s) | Meaning | Python Port Recommendation |
| --- | --- | --- | --- | --- |
| Laser wavelength factor ($\lambda_0 / 2$) | `0.775 / 1e9` ($\text{km/s}/\text{Hz}$, $\lambda_0 = 1550\text{ nm}$) | [STFTData.m:71](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Enum/STFTData.m#L71) | Doppler velocity per unit beat frequency | Parameter `wavelength_nm: float = 1550.0` |
| Half-fringe displacement ($\lambda_0 / 4$) | `0.3875` ($\mu\text{m}$ = $\text{km}\cdot\text{ns}/\text{s}$) | [PeakFitData.m:73, 166](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Enum/PeakFitData.m#L73) | Displacement between adjacent extremum pairs | Derive as `(wavelength_nm / 4.0) * 1e-3` |
| STFT target step `SampleRate` | `0.08` ns | [STFTData.m:36](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Enum/STFTData.m#L36) | Target spectrogram time step (hop $\approx 2$ samples) | Parameter `time_step_ns: float = 0.08` |
| STFT zero-padding multiplier | `10` ($\text{nfft} = 10 r$) | [STFTData.m:56](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Enum/STFTData.m#L56) | Zero-padding factor for frequency interpolation | Parameter `zero_pad_factor: int = 10` |
| STFT 4-ch gain divisors `A` | `[0.35, 0.37, 1, 0.34]` | [STFTData.m:111](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Enum/STFTData.m#L111) | Empirical per-channel optical power equalization | Parameter `channel_gains: Sequence[float] \| None` |
| STFT parabolic-fit floor & span | `0.1` km/s, `±2` bins (`5` pts) | [STFTData.m:90-91](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Enum/STFTData.m#L90-L91) | Minimum peak velocity for sub-bin fit & stencil half-width | Parameters `min_fit_vel_kms: float = 0.1`, `fit_half_width: int = 2` |
| Onset `findT0` window, mult, fallback | `0.05` (5%), `5 * rMS`, `1000` | [STFTData.m:132-142](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Enum/STFTData.m#L132-L142), [PeakFitData.m:392-402](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Enum/PeakFitData.m#L392-L402) | Pre-signal RMS fraction, detection SNR, fallback index | Configurable in `OnsetConfig` |
| `PeakDet4` pre-RMS, lookback, backstep | `0.02` (2%), `0.001*N`, `x0 - 2`, `span=5` | [PeakFitData.m:46, 56, 58, 187](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Enum/PeakFitData.m#L46) | PeakFit onset backstep, pass-1 lookback, initial smooth span | Configurable in `PeakAlgConfig` |
| `fSmoothData2` adaptive constants | `num=0.1`, rate limit `±0.25`, stop `-10`, tail `100`/`50` | [PeakFitData.m:60, 212-226](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Enum/PeakFitData.m#L212-L226) | Adaptive fringe-smoothing span & tail parameters | Configurable in `PeakAlgConfig` |
| `fFitPeaks` max shift & final smooth | `1.0` ns, `smooth(3:end, 3)` | [PeakFitData.m:85, 304](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Enum/PeakFitData.m#L304) | Rejects quadratic vertex shifts $\ge 1\text{ ns}$; 3-pt velocity smooth | Parameters `max_vertex_shift_ns = 1.0`, `vel_smooth_span = 3` |
| Pyrex low-$u_p$ Hugoniot branch | `up < 0.568` km/s ($A_g=3.879, b_g=0, c_g=1.861$) | [MainPDVData.m:280-284](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Main%20Classes/MainPDVData.m#L280-L284) | Low-pressure Pyrex glass Hugoniot segment | Move into structured `HugoniotModel` config |
| Default `PDVTimingParams.txt` offset | `33.0` ns (vs `.fig` `36.0` ns) | [PDVTimingParams.txt:4](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/SaveData/PDVTimingParams.txt#L4) | Trigger-to-Ch1 delay calibration | Loaded from config file |
| `PeakDet5` AMPD block constants | Start `4000`, block `Ns = 100` | [PeakFitData.m:104-105](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Enum/PeakFitData.m#L104-L105) | Unused AMPD prototype framing | Omit or isolate in experimental module |

---

## 4. Python (`NumPy` / `SciPy`) Function Signature Blueprint

All arrays use `np.float64` (`NDArray[np.float64]`). Where MATLAB has verified bugs (`B-01`–`B-05`, `B-10`), `legacy_parity: bool = False` parameters allow deterministic golden-file regression verification against MATLAB before enabling corrected physics defaults.

```python
from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal, Sequence
import numpy as np
from numpy.typing import NDArray

Float1D = NDArray[np.float64]  # shape (N,)
Float2D = NDArray[np.float64]  # shape (N, M)


# =============================================================================
# 1. Domain Data Models (pdv/models.py)
# =============================================================================

@dataclass(frozen=True)
class TimingParams:
    trig_offset_ns: float          # e.g., 33.0 [ns]
    pdv_channels_1based: tuple[int, ...]  # e.g., (1, 2, 4) for 4-ch scope


@dataclass(frozen=True)
class HugoniotEntry:
    material: str
    a: float                       # A [km/s]
    b: float                       # b [s/km]
    c: float                       # c [dimensionless]
    rho_g_cm3: float               # initial density [g/cm^3]
    low_up_threshold_kms: float | None = None  # Pyrex: 0.568 [km/s]
    low_a: float | None = None                 # Pyrex: 3.879 [km/s]
    low_b: float | None = None                 # Pyrex: 0.0   [s/km]
    low_c: float | None = None                 # Pyrex: 1.861 [dimensionless]


@dataclass
class RawShot:
    shot_id: str
    time_raw_s: Float1D            # shape (N,), [s]
    voltages_v: Float2D            # shape (N, C), C in {2, 4}, [V]
    channel_numbers: tuple[int, ...]  # e.g., (1, 3) or (1, 2, 3, 4)
    timing_col: int                # 0-based column index of trigger channel
    pdv_cols: tuple[int, ...]      # 0-based column indices of PDV channels


@dataclass
class AlignedShot:
    shot_id: str
    time_ns: Float1D               # shape (N,), trigger-aligned [ns]
    voltages_v: Float2D            # shape (N, C), [V]
    t_offset_ns: float             # -t90_ns + trig_offset_ns [ns]
    t90_ns: float                  # trigger 90%-rise time in zero-based grid [ns]
    timing_col: int
    pdv_cols: tuple[int, ...]


@dataclass
class STFTResult:
    vel_time_ns: Float1D           # shape (K,), [ns]
    velocity_kms: Float1D          # shape (K,), [km/s] (WCF-corrected if applied)
    v_apparent_kms: Float1D        # shape (K,), [km/s] (pre-WCF)
    t0_ns: float                   # Ch1 signal onset time [ns]
    wcf_applied: float             # window correction factor (>= 1.0)
    spectrogram_avg: Float2D | None = None  # shape (F, K), unnormalized |STFT| avg
    velocity_axis_kms: Float1D | None = None  # shape (F,), [km/s]


@dataclass
class PeakAlgResult:
    vel_time_ns: Float1D           # shape (M,), non-uniform [ns]
    velocity_kms: Float1D          # shape (M,), [km/s] (WCF-corrected if applied)
    v_apparent_kms: Float1D        # shape (M,), [km/s] (pre-WCF)
    t0_ns: float                   # ScopeTime[x0] [ns]
    wcf_applied: float
    peaks_per_channel: dict[int, Float2D] = field(default_factory=dict)
    # keys = 0-based PDV channel col; values = shape (P_k, 2) [time_ns, volt_V]


@dataclass
class FluenceResult:
    duration_ns: float             # xf - x0 [ns]
    fluence_kj_m2: float           # integral(0.5 * rho * Us * up^2 dt) [kJ/m^2]
    peak_velocity_kms: float       # max(up) within [x0, xf] [km/s]


# =============================================================================
# 2. Data Ingestion & Config Parsers (pdv/io.py)
# =============================================================================

def load_timing_params(path: Path) -> TimingParams: ...
def load_window_corrections(path: Path) -> dict[str, float]: ...
def load_hugoniot_db(path: Path) -> dict[str, HugoniotEntry]: ...

def load_tektronix_shot(
    ch1_path: Path,
    *,
    legacy_skip_31_tokens: bool = False,
) -> RawShot:
    """Load Tektronix Ch1..Ch4 ASCII files for a single shot.
    - legacy_skip_31_tokens=True reproduces MATLAB's 31-token skip (9995 pts).
    - legacy_skip_31_tokens=False parses all 10,000 samples from lines 1..10000.
    Returns RawShot with time_raw_s shape (N,) [s] and voltages_v shape (N, C) [V].
    """

def export_velocity_txt(
    out_path: Path,
    results: Sequence[tuple[str, STFTResult | PeakAlgResult]],
    *,
    zero_at_t0: bool = False,
) -> None:
    """Write 3-row tab-delimited header (Time/Velocity, ns/km/s, filenames) + NaN-padded columns."""

def save_session_npz(out_path: Path, shots: dict[str, object]) -> None: ...
def load_session_npz(in_path: Path) -> dict[str, object]: ...


# =============================================================================
# 3. Trigger Alignment & Onset Detection (pdv/timing.py)
# =============================================================================

def align_trigger_time(
    shot: RawShot,
    trig_offset_ns: float = 33.0,
    *,
    legacy_trigger_bug: bool = False,
) -> AlignedShot:
    """Zero-base time_raw_s and align trigger 90% rising edge to trig_offset_ns.
    - legacy_trigger_bug=False: finds last index <= max_idx where V_trig <= 0.9 * max(V_trig).
    - legacy_trigger_bug=True: reproduces time_s <= 0.9 * max(V_trig) (index90 == max_idx).
    """

def find_signal_onset_idx(
    volt_ch1_v: Float1D,           # shape (N,), [V]
    *,
    rms_fraction: float = 0.05,
    snr_threshold: float = 5.0,
    fallback_idx: int = 999,       # 0-based equivalent of MATLAB 1000
    center_rms: bool = False,      # MATLAB uses uncentered RMS
) -> int:
    """Return 0-based onset index i where |V_1[i]| >= snr_threshold * RMS."""


# =============================================================================
# 4. STFT Velocity Extraction (pdv/stft.py)
# =============================================================================

def detrend_and_equalize(
    time_ns: Float1D,              # shape (N,), [ns]
    voltages_v: Float2D,           # shape (N, C), [V]
    t0_idx: int,
    timing_col: int,
    channel_gains: Sequence[float] | None = None,
) -> Float2D:
    """Linearly fit V[t0_idx:, col] vs time_ns[t0_idx:], subtract over 0:N, divide by gains.
    Returns c_amp of shape (N, C) [V / gain].
    """

def compute_stft_velocity(
    aligned: AlignedShot,
    *,
    time_window_ns: float = 5.0,
    cutoff_velocity_kms: float = 0.0,
    target_step_ns: float = 0.08,
    zero_pad_factor: int = 10,
    wavelength_nm: float = 1550.0,
    min_fit_vel_kms: float = 0.1,
    fit_half_width: int = 2,
    wcf: float = 1.0,
    channel_gains: Sequence[float] | None = None,
    legacy_4ch_timing_bug: bool = False,
) -> STFTResult:
    """Compute Hamming-windowed STFT spectrogram and 5-pt quadratic peak lineout.
    SciPy mapping:
      win = scipy.signal.windows.hamming(r, sym=True)
      f, t_s, Zxx = scipy.signal.stft(
          c_amp[:, col], fs=fs_hz, window=win, nperseg=r,
          noverlap=r - hop, nfft=zero_pad_factor * r,
          detrend=False, boundary=None, padded=False, scaling='spectrum',
      )
      STFT_mag = np.abs(Zxx) * win.sum()   # matches unnormalized MATLAB |STFT|
      # Verify center time grid: t_center_s = (np.arange(K) * hop + (r - 1) / 2.0) / fs_hz
      vel_time_ns = t_center_s * 1e9 + aligned.t_offset_ns
      velocity_axis_kms = f * (wavelength_nm / 2.0) * 1e-12  # [m/s -> km/s via nm*Hz*1e-12]
    """


# =============================================================================
# 5. Peak-Counting Velocity Extraction (pdv/peaks.py)
# =============================================================================

def matlab_smooth(y: Float1D, span: int) -> Float1D:
    """Symmetric edge-tapered moving average matching MATLAB Curve Fitting `smooth(y, span)`."""

def detect_extrema_hysteresis(
    v: Float1D,                    # shape (M,), [V]
    delta: float,                  # [V], > 0
    x: Float1D | None = None,      # shape (M,), [ns]
) -> tuple[Float2D, Float2D]:
    """Billauer `peakdet`: returns (maxtab, mintab) each shape (P, 2) [x_val, y_val]."""

def refine_peaks_quadratic(
    time_ns: Float1D,              # shape (N,), [ns]
    raw_volt_v: Float1D,           # shape (N,), [V]
    high: Float2D,                 # shape (P_hi, 2)
    low: Float2D,                  # shape (P_lo, 2)
    *,
    max_shift_ns: float = 1.0,
) -> tuple[Float2D, Float2D]:
    """Fit quadratic polynomial over half-neighbor intervals on raw voltage; reject |dt| >= 1 ns."""

def compute_peak_alg_velocity(
    aligned: AlignedShot,
    *,
    thresh_rms_mult: float = 5.0,
    wavelength_nm: float = 1550.0,
    wcf: float = 1.0,
    use_adaptive_smooth: bool = False,
    legacy_endpoint_bug: bool = False,
) -> PeakAlgResult:
    """Run multi-channel fringe-counting (PeakDet4) and return velocity in [km/s]."""

def update_peak_and_recompute(
    aligned: AlignedShot,
    result: PeakAlgResult,
    action: Literal["add", "delete"],
    click_time_ns: float,
    pdv_col: int,                  # explicit 0-based column index (fixes B-07)
    *,
    wavelength_nm: float = 1550.0,
) -> PeakAlgResult:
    """Add or delete an extremum on pdv_col and recompute velocity with result.wcf_applied preserved."""


# =============================================================================
# 6. Post-Processing & Hugoniot Calculations (pdv/postproc.py)
# =============================================================================

def apply_window_correction(v_apparent_kms: Float1D, wcf: float) -> Float1D:
    """Return true particle velocity up = v_apparent / wcf [km/s]."""

def average_velocity_traces(
    traces: Sequence[STFTResult | PeakAlgResult],
    *,
    common_grid_ns: Float1D | None = None,
    method: Literal["interp", "legacy_resample"] = "interp",
) -> tuple[Float1D, Float1D, float]:
    """Average selected traces onto common_grid_ns; returns (vel_time_ns, avg_vel_kms, mean_t0_ns)."""

def compute_hugoniot_fluence(
    vel_time_ns: Float1D,          # shape (K,), [ns]
    up_kms: Float1D,               # shape (K,), particle velocity [km/s]
    hugoniot: HugoniotEntry,
    x0_ns: float,                  # integration start in same frame as vel_time_ns [ns]
    xf_ns: float,                  # integration end [ns]
    *,
    legacy_zero_ramp: bool = False,
) -> FluenceResult:
    """Compute Duration [ns], Fluence [kJ/m^2] = trapz(t_ns, 0.5*rho*Us*up^2), and Peak [km/s]."""
```
