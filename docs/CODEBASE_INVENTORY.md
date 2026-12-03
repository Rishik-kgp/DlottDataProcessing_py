# MATLAB Codebase Inventory — `DlottDataProcessing`

> **Scope & Provenance**: Complete, read-only inventory of the MATLAB codebase in `DlottDataProcessing_py` covering **100% of `.m`, `.fig`, and `.mlapp` files** (44 files total: 40 `.m`, 4 `.fig`, 0 `.mlapp`). All file paths, symbol names, line numbers, shared-state mechanisms, and toolbox dependencies were verified directly from source inspection and terminal enumeration.

---

## 1. Executive Summary & Repository Statistics

`DlottDataProcessing` is a legacy **MATLAB GUIDE** desktop suite (no App Designer `.mlapp` files) built around three experimental shock-compression diagnostic pipelines—**PDV** (Photon Doppler Velocimetry), **PMT** (32-channel optical pyrometry / graybody temperature fitting), and **iCMOS/Cooke Camera** imaging (`.sif` / `.b16` frame viewer and TIFF exporter)—launched from a shared `launcher` window.

### File & Category Summary

| Metric | Count | Notes |
| --- | ---: | --- |
| `.m` source files | 40 | Across root, `Enum/`, `Functions/`, `GUI/`, and `Main Classes/` |
| `.fig` GUIDE layout files | 4 | `launcher.fig`, `GUI/mainPDV.fig`, `GUI/mainPMT.fig`, `GUI/CMOS_Processor.fig` |
| `.mlapp` App Designer files | 0 | Repository uses legacy GUIDE `.fig`/`.m` exclusively |
| **Total inventoried MATLAB files** | **44** | **100% covered in Sections 2 and 3** |

| Category | `.m` Files | `.fig` Files | Total | Architectural Meaning |
| --- | ---: | ---: | ---: | --- |
| `Pure Math/DSP` | 2 | 0 | 2 | Numerical/physics routines free of GUI handles, plotting, or dialogs |
| `GUI/Callback` | 8 | 4 | 12 | GUIDE figure/callback wrappers and pure UI layout/progress helpers |
| `I/O & Utility` | 20 | 0 | 20 | File parsers, SQL probe, SDK wrappers (`atsif_*`), and minimal test scripts |
| `Mixed (Tangled)` | 10 | 0 | 10 | Combines math/DSP or core data logic with `handles`, `guidata`, `ginput`, `uigetfile`, `DisplayStatus`, or direct plotting |

| Subsystem | Files | Entry / Key Modules |
| --- | ---: | --- |
| Launcher & Shared UI | 6 | `launcher.m`, `launcher.fig`, `Functions/DisplayStatus.m`, `Functions/TabManager.m`, `Functions/progressbar.m`, `Functions/testStatus.m` |
| PDV (Velocimetry) | 8 | `GUI/mainPDV.m`, `GUI/mainPDV.fig`, `Main Classes/MainPDVData.m`, `Enum/STFTData.m`, `Enum/PeakFitData.m`, `Enum/Osc_Timing_Properties.m`, `Functions/testFileRead.m`, `Functions/testPeakAlg.m` |
| PMT & Two-Color Pyrometry | 7 | `GUI/mainPMT.m`, `GUI/mainPMT.fig`, `Main Classes/MainPMTData.m`, `Enum/PMTData.m`, `Enum/PyroFrame.m`, `Functions/AVG_Data.m`, `Functions/convertTDMS.m` |
| CMOS / Frame Processing | 6 | `GUI/CMOS_Processor.m`, `GUI/CMOS_Processor.fig`, `Main Classes/mainCMOScontroller.m`, `Main Classes/CMOSFiles.m`, `Enum/SifFile.m`, `Enum/CookeFiles.m` |
| Andor SIF SDK Wrappers | 16 | `Functions/atsif_*.m` (16 thin wrappers around `atsifiomex`) |
| Standalone Database Utility | 1 | `databaseAccess.m` |

### Non-`.m`/`.fig` Companion Artifacts (Context Only)

These files are outside the 44 `.m`/`.fig`/`.mlapp` count but are required at runtime by the MATLAB code:

- **Autosave backup**: `GUI/mainPDV.asv` (stale MATLAB GUIDE autosave; not executed).
- **Native Windows Andor SDK binaries** (`Functions/`): `ATSIFIO.dll`, `ATSIFIO64.dll`, `atsifiomex.mexw32`, `atsifiomex.mexw64`, `license-atsif.txt`.
- **Calibration & Lookup Tables** (`SaveData/`):
  - `SaveData/PDVTimingParams.txt` (trigger offset `33.0 ns` and active PDV channels `1,2,4`).
  - `SaveData/WindowCorrectionDB.txt` (window refractive-index correction factors: `None`, `Pyrex`, `LiF`, `Sapphire`, `Quartz`).
  - `SaveData/HugoniotDB.txt` (shock Hugoniot $U_s = A + b u_p^2 + c u_p$ and density $\rho$ for `Pyrex`, `Nitromethane`, `Sapphire`, `CaF2`).
  - `SaveData/EmissionFilterData.txt` & `SaveData/EmissionFilterData_Interpolated.txt` (32-channel emission/calibration filter curves).
- **Example datasets & icons**: `Examples/` (`.txt`, `.tdms`, `.sif`, `.b16`, `.tiff`) and `Image/` (UI button/logo assets).

---

## 2. Complete File Enumeration (100% Coverage)

Generated from recursive PowerShell enumeration (`Get-ChildItem -Recurse -File -Include *.m,*.fig,*.mlapp`), with `.m` line counts measured via `[System.IO.File]::ReadAllLines($_.FullName).Length` (1-based line count matching editor line numbers).

| # | File Path | Ext | Lines | Subsystem | Category |
| ---: | --- | --- | ---: | --- | --- |
| 1 | `databaseAccess.m` | `.m` | 7 | Database Utility | `I/O & Utility` |
| 2 | `Enum/CookeFiles.m` | `.m` | 135 | CMOS Imaging | `Mixed (Tangled)` |
| 3 | `Enum/Osc_Timing_Properties.m` | `.m` | 32 | PDV | `I/O & Utility` |
| 4 | `Enum/PeakFitData.m` | `.m` | 408 | PDV | `Mixed (Tangled)` |
| 5 | `Enum/PMTData.m` | `.m` | 225 | PMT / Pyrometry | `Pure Math/DSP` |
| 6 | `Enum/PyroFrame.m` | `.m` | 79 | Two-Color Pyrometry | `Mixed (Tangled)` |
| 7 | `Enum/SifFile.m` | `.m` | 71 | CMOS Imaging | `Mixed (Tangled)` |
| 8 | `Enum/STFTData.m` | `.m` | 148 | PDV | `Mixed (Tangled)` |
| 9 | `Functions/atsif_closefile.m` | `.m` | 14 | Andor SIF SDK | `I/O & Utility` |
| 10 | `Functions/atsif_getallframes.m` | `.m` | 23 | Andor SIF SDK | `I/O & Utility` |
| 11 | `Functions/atsif_getdatastartbyteposition.m` | `.m` | 23 | Andor SIF SDK | `I/O & Utility` |
| 12 | `Functions/atsif_getframe.m` | `.m` | 24 | Andor SIF SDK | `I/O & Utility` |
| 13 | `Functions/atsif_getframesize.m` | `.m` | 22 | Andor SIF SDK | `I/O & Utility` |
| 14 | `Functions/atsif_getnumberframes.m` | `.m` | 22 | Andor SIF SDK | `I/O & Utility` |
| 15 | `Functions/atsif_getnumbersubimages.m` | `.m` | 22 | Andor SIF SDK | `I/O & Utility` |
| 16 | `Functions/atsif_getpixelcalibration.m` | `.m` | 33 | Andor SIF SDK | `I/O & Utility` |
| 17 | `Functions/atsif_getpropertytype.m` | `.m` | 57 | Andor SIF SDK | `I/O & Utility` |
| 18 | `Functions/atsif_getpropertyvalue.m` | `.m` | 51 | Andor SIF SDK | `I/O & Utility` |
| 19 | `Functions/atsif_getstructureversion.m` | `.m` | 23 | Andor SIF SDK | `I/O & Utility` |
| 20 | `Functions/atsif_getsubimageinfo.m` | `.m` | 30 | Andor SIF SDK | `I/O & Utility` |
| 21 | `Functions/atsif_isdatasourcepresent.m` | `.m` | 21 | Andor SIF SDK | `I/O & Utility` |
| 22 | `Functions/atsif_isloaded.m` | `.m` | 14 | Andor SIF SDK | `I/O & Utility` |
| 23 | `Functions/atsif_readfromfile.m` | `.m` | 15 | Andor SIF SDK | `I/O & Utility` |
| 24 | `Functions/atsif_setfileaccessmode.m` | `.m` | 14 | Andor SIF SDK | `I/O & Utility` |
| 25 | `Functions/AVG_Data.m` | `.m` | 25 | PMT / Pyrometry | `Pure Math/DSP` |
| 26 | `Functions/convertTDMS.m` | `.m` | 1623 | PMT / Pyrometry | `I/O & Utility` |
| 27 | `Functions/DisplayStatus.m` | `.m` | 26 | Shared UI | `GUI/Callback` |
| 28 | `Functions/progressbar.m` | `.m` | 359 | Shared UI | `GUI/Callback` |
| 29 | `Functions/TabManager.m` | `.m` | 184 | Shared UI | `GUI/Callback` |
| 30 | `Functions/testFileRead.m` | `.m` | 8 | PDV (Test Script) | `I/O & Utility` |
| 31 | `Functions/testPeakAlg.m` | `.m` | 47 | PDV (Prototype) | `Mixed (Tangled)` |
| 32 | `Functions/testStatus.m` | `.m` | 6 | Shared UI (Test Script) | `GUI/Callback` |
| 33 | `GUI/CMOS_Processor.fig` | `.fig` | - | CMOS Imaging | `GUI/Callback` |
| 34 | `GUI/CMOS_Processor.m` | `.m` | 327 | CMOS Imaging | `GUI/Callback` |
| 35 | `GUI/mainPDV.fig` | `.fig` | - | PDV | `GUI/Callback` |
| 36 | `GUI/mainPDV.m` | `.m` | 629 | PDV | `GUI/Callback` |
| 37 | `GUI/mainPMT.fig` | `.fig` | - | PMT / Pyrometry | `GUI/Callback` |
| 38 | `GUI/mainPMT.m` | `.m` | 847 | PMT / Pyrometry | `GUI/Callback` |
| 39 | `launcher.fig` | `.fig` | - | Launcher | `GUI/Callback` |
| 40 | `launcher.m` | `.m` | 140 | Launcher | `GUI/Callback` |
| 41 | `Main Classes/CMOSFiles.m` | `.m` | 45 | CMOS Imaging | `Mixed (Tangled)` |
| 42 | `Main Classes/mainCMOScontroller.m` | `.m` | 215 | CMOS Imaging | `Mixed (Tangled)` |
| 43 | `Main Classes/MainPDVData.m` | `.m` | 459 | PDV | `Mixed (Tangled)` |
| 44 | `Main Classes/MainPMTData.m` | `.m` | 568 | PMT / Pyrometry | `Mixed (Tangled)` |

---

## 3. Detailed Per-File Inventory

> **Global Scan Note**: A repository-wide scan found **zero `global` variable declarations** and only **one `persistent` block** (`Functions/progressbar.m:123`). Shared state is instead propagated predominantly through MATLAB GUIDE `handles` structs (`guidata`/`guihandles`), mutable `handle` subclass instances (`MainPDVData`, `MainPMTData`, `mainCMOScontroller`, `CMOSFiles`, `STFTData`, `PeakFitData`, `PMTData`, `PyroFrame`), `.mat` workspace serialization, and working-directory `cd(...)` mutations.

### 3.1 Root Files

#### `launcher.m` (140 lines)
- **Category**: `GUI/Callback`
- **Purpose**: Main GUIDE application launcher that configures the MATLAB search path (`./Enum`, `./Functions`, `./GUI`, `./Image`, `./Main Classes`, `./Help`, `./SaveData`) and opens `mainPDV`, `mainPMT`, or `CMOS_Processor`.
- **Key Functions / Inputs / Outputs**:
  - `launcher(varargin) -> varargout`: Standard GUIDE entry dispatcher (`gui_Singleton = 1`).
  - `launcher_OpeningFcn(hObject, eventdata, handles, varargin)`: Adds subdirectories via `addpath(genpath(...))` when `~isdeployed`, renders `Metroid.png` onto `handles.Logo`, and saves `handles`.
  - `launcher_OutputFcn(hObject, eventdata, handles) -> varargout`: Returns `handles.output`.
  - `PDVbutton_Callback(...)`: Launches `mainPDV()` and deletes `handles.figure1`.
  - `PMTbutton_Callback(...)`: Launches `mainPMT()` and deletes `handles.figure1`.
  - `iCMOSlauncher_Callback(...)`: Launches `CMOS_Processor()` and deletes `handles.figure1`.
  - `figure1_SizeChangedFcn(...)`: Commented-out button-icon resizer (`%{ ... %}` lines 110–131).
- **Shared State**: `guidata(hObject, handles)` (`handles.output`, `handles.Logo`, `handles.figure1`); mutates global MATLAB search path on launch.

#### `launcher.fig` (GUIDE Figure, 39,009 bytes)
- **Category**: `GUI/Callback`
- **Purpose**: Binary GUIDE figure layout paired with `launcher.m` defining `figure1`, `Logo` axes, `PDVbutton`, `PMTbutton`, and `iCMOSlauncher`.
- **Shared State**: Bound to `launcher.m` callbacks via `gui_mainfcn`.

#### `databaseAccess.m` (7 lines)
- **Category**: `I/O & Utility`
- **Purpose**: Standalone script testing ODBC/SQL Server connectivity against `LocalSQLExpress` (`XTX8003_Data.dbo.PDV_Data`).
- **Key Functions / Inputs / Outputs**: Top-level script (no function definition); executes `database`, `sqlread`, `tail`, `sqlfind`, `disp`, `close`.
- **Shared State**: Reads external SQL Server database `'LocalSQLExpress'`; writes `conn`, `tablename`, `data` to base MATLAB workspace.

---

### 3.2 `GUI/` (GUIDE Figures & Callback Wrappers)

#### `GUI/mainPDV.m` (629 lines)
- **Category**: `GUI/Callback`
- **Purpose**: GUIDE GUI code-behind for the PDV Velocity Processing window; manages file selection, parameter inputs, session save/load, and delegates all computation/plotting to `handles.PDV_Data` (`MainPDVData`).
- **Key Functions / Inputs / Outputs**:
  - `mainPDV(varargin) -> varargout`: GUIDE entrypoint (`gui_Singleton = 1`).
  - `mainPDV_OpeningFcn(...)`: Displays `Metroid.png`, initializes `handles.tabManager = TabManager(hObject)`, sets `handles.PDV_Data = []`, `handles.selectedIndex = 0`.
  - `LoadTab_Callback(...)`: Prompts `uigetfile('*Ch1.txt','multiselect','on')`, calls `FindChannelCount`, instantiates `MainPDVData(handles.figure1)`.
  - `FindChannelCount(fnames, fpath) -> N_ch`: Probes `Ch1.txt`..`Ch4.txt` via `fopen` to return channel count (2 or 4).
  - `RunSTFT_Callback(...)` / `RunSTFTAll_Callback(...)`: Invokes `handles.PDV_Data.Transform(idx)` for current or all loaded files and enables `Vel_Save`.
  - `RunPeakAlg_Callback(...)` / `RunPeakAlgAll_Callback(...)`: Invokes `handles.PDV_Data.PeakAlg(idx)` for current or all loaded files and enables `Vel_Save`.
  - `FileList_Callback(...)` / `UpdatePlotBtn_Callback(...)`: Calls `handles.PDV_Data.PlotData(...)`.
  - `AddPkButton_Callback(...)` / `DelPkButton_Callback(...)`: Calls `handles.PDV_Data.AddPeak()` / `DeletePeak()`.
  - `WindowCorrectionList_Callback(...)` / `TargetMaterialMenu_Callback(...)`: Calls `ChangeWCFText()` / `FillFigureParams()`.
  - `AvgFctn_Callback(...)` / `RunFluenceButton_Callback(...)`: Calls `AverageSelected()` / `FluenceDurationCalc()`.
  - `Vel_Save_Callback(...)` / `PMTXPort_Callback(...)` / `SQLTableImport_Callback(...)`: Calls `Vel2Text()`, `Send2PMT()`, `Send2SQL()`.
  - `mSave_Callback(...)` / `mLoad_Callback(...)`: Saves/loads entire callback workspace (`save(string(mFile))` / `load(mFile,'-mat')`), temporarily `cd`-ing into `handles.filePath`.
  - Remaining `*_Callback` / `*_CreateFcn` / `tabChangedCB` / `buttonSelectMain_Callback`: UI widget boilerplate.
- **Shared State**: Stores `handles.PDV_Data`, `handles.fileNames`, `handles.filePath`, `handles.selectedFiles`, `handles.selectedIndex`, `handles.ChCount`, `handles.tabManager` in `guidata`; mutates `pwd` temporarily during `mSave_Callback`.

#### `GUI/mainPDV.fig` (GUIDE Figure, 150,570 bytes)
- **Category**: `GUI/Callback`
- **Purpose**: GUIDE layout paired with `GUI/mainPDV.m` defining `WaveformAxis`, `LineoutAxis`, `ProgressBar`, `InfoText`, tabbed panels (`TabA`, `TabB`), and PDV/Hugoniot controls.
- **Shared State**: Bound to `GUI/mainPDV.m` callbacks.

#### `GUI/mainPMT.m` (847 lines)
- **Category**: `GUI/Callback`
- **Purpose**: GUIDE GUI code-behind for the 32-channel PMT Pyrometry window; manages `.tdms` loading, binning triggers, graybody temperature fitting, PDV overlay, session persistence, and export toggles via `handles.MainData` (`MainPMTData`).
- **Key Functions / Inputs / Outputs**:
  - `mainPMT(varargin) -> varargout`: GUIDE entrypoint; accepts optional `(PassedData, fileNames)` passed from `MainPDVData.Send2PMT()`.
  - `mainPMT_OpeningFcn(...)`: Renders `Metroid.png`, builds `TabManager`, instantiates `MainPMTData(handles.PMTFigure)` (or with PDV args).
  - `LoadTab_Callback(...)`: Calls `handles.MainData.LoadRoutine()`.
  - `FileList_CellSelectionCallback(...)`: Updates `selectedIndex`/`selectedFiles` and invokes `RadianceSemiLogPlot`, `TempPlot`, `EmissivityPlot`, `SpectrumPlot`.
  - `runBinning_Callback(...)` / `binAll_Callback(...)` / `FileList_CellEditCallback(...)` / `DelayAdjustButton_Callback(...)`: Invokes `handles.MainData.BinPMTData(...)` or `BinAll()`.
  - `runGray_Callback(...)` / `runTempAll_Callback(...)` / `TempAVG_Button_Callback(...)`: Invokes `calcTemp(idx)`, `calcTempAll()`, `TempAverage(...)`.
  - `PDVFileList_Callback(...)` / `PDVPlot_Box_Callback(...)`: Invokes `handles.MainData.PlotPDV()`.
  - `saveRad_Callback(...)` / `NewCalFile_Callback(...)`: Invokes `SaveAsTxt()` / `NewCalibration()`.
  - `peakButton_Callback`, `riseButton_Callback`, `PDVdelayButton_Callback`, `ManualDelay_Callback`: Mutually exclusive radio/toggle button state updates.
  - `RadSave_Callback`, `TempSave_Callback`, `EmissivitySave_Callback`, `SpectrumSave_Callback`, `VelocitySave_Callback`, `SaveListClick(hObject)`: Toggles menu `'Checked'` state (`'on'`/`'off'`).
  - `mSave_Callback(...)` / `mLoad_Callback(...)`: Saves/loads `.mat` session; `mSave_Callback` temporarily `cd`s to `handles.MainData.filePath`.
  - `axes5_ButtonDownFcn(...)`, `SpectrumAxis_ButtonDownFcn(...)`: Debug `disp` handlers (overridden at runtime by `MainPMTData.SpectrumPlot` setting `ButtonDownFcn = @obj.FindCoordinates`).
- **Shared State**: Stores `handles.MainData`, `handles.selectedIndex`, `handles.selectedFiles`, `handles.tabManager` in `guidata`.

#### `GUI/mainPMT.fig` (GUIDE Figure, 192,756 bytes)
- **Category**: `GUI/Callback`
- **Purpose**: GUIDE layout paired with `GUI/mainPMT.m` defining `PMTFigure`, `RadAxis`, `TempAxis`, `EmissivityAxis`, `SpectrumAxis`, `axes5`, `FileList` table, and binning/fitting controls.
- **Shared State**: Bound to `GUI/mainPMT.m` callbacks.

#### `GUI/CMOS_Processor.m` (327 lines)
- **Category**: `GUI/Callback`
- **Purpose**: GUIDE GUI code-behind for the iCMOS / Cooke `.sif` & `.b16` frame viewer and TIFF exporter; delegates all actions to `handles.CMOSController` (`mainCMOScontroller`).
- **Key Functions / Inputs / Outputs**:
  - `CMOS_Processor(varargin) -> varargout`: GUIDE entrypoint (`gui_Singleton = 1`).
  - `CMOS_Processor_OpeningFcn(...)`: Instantiates `handles.CMOSController = mainCMOScontroller(handles.CMOSFigure)`, displays `Metroid.png`, saves `handles`.
  - `SifLoad_Callback(...)` / `b16Load_Callback(...)`: Calls `LoadSif()` / `LoadB16()`.
  - `TifSave_Callback(...)` / `Save2TiffAll_Callback(...)`: Calls `Save2Tif()` / `Save2TifAll()`.
  - `FileTable_CellSelectionCallback(...)` / `FileTable_ButtonDownFcn(...)` / `SaveIntensityZero_Callback(...)` / `SaveIntensityMax_Callback(...)`: Calls `SelectImage(idx)` (or `SelectImage(0)` to redraw current index).
  - `FlyerLaunchEdit_Callback(...)` / `FileTable_CellEditCallback(...)`: Calls `SetDelay()` / `ChangeDelay(index)`.
- **Shared State**: Stores `handles.CMOSController` in `guidata`.

#### `GUI/CMOS_Processor.fig` (GUIDE Figure, 91,358 bytes)
- **Category**: `GUI/Callback`
- **Purpose**: GUIDE layout paired with `GUI/CMOS_Processor.m` defining `CMOSFigure`, `MainWindow`, `PreviousWindow`, `NextWindow`, `FileTable`, and contrast/scale-bar/annotation controls.
- **Shared State**: Bound to `GUI/CMOS_Processor.m` callbacks.

---

### 3.3 `Main Classes/` (Application Controllers & Mixed Data Managers)

#### `Main Classes/MainPDVData.m` (459 lines)
- **Category**: `Mixed (Tangled)`
- **Purpose**: Central PDV controller and data store (`handle` subclass). Reads multi-channel oscilloscope `.txt` waveforms, computes trigger alignment, invokes `STFTData` / `PeakFitData`, applies window refractive-index corrections, averages velocity traces, integrates Hugoniot fluence, renders plots, exports text files, and writes SQL Server tables.
- **Key Methods / Inputs / Outputs**:
  - `MainPDVData(mainFig) -> obj`: Pulls `guidata(mainFig)`, loads `SaveData/PDVTimingParams.txt`, `WindowCorrectionDB.txt`, `HugoniotDB.txt`, reads all oscilloscope files via `Readtxt`, populates UI dropdowns, and queries `LocalSQLExpress` (`dbo`).
  - `PlotData(idx)` / `PlotSingleChannel(idx)`: Plots raw/t0-shifted waveforms, velocity lineout, and peak markers; links axes and sets `xlim`.
  - `AddPeak()` / `DeletePeak()`: Interactive `ginput(1)` on `WaveformAxis` delegating to `PeakFitData.AddPeak` / `DeletePeak`.
  - `Transform(idx)` / `PeakAlg(idx)`: Instantiates `STFTData(...)` or `PeakFitData(...)`, calls `ApplyWindowCorrection(idx)`, and plots.
  - `Vel2Text()`: Prompts `questdlg` & `uiputfile`, writes tab-delimited velocity exports (`dlmwrite`).
  - `ChangeWCFText()` / `FillFigureParams()`: Updates UI text/Hugoniot edit boxes from `WindowCorrections` and `HugoniotDictionary`.
  - `AverageSelected()`: Resamples selected velocity curves (`resample`) and averages them, appending a synthetic struct to `DataStorage`.
  - `Send2PMT()`: Launches `mainPMT(PassedData, fileNames)` and deletes the PDV figure and `MainPDVData` instance.
  - `FluenceDurationCalc()`: Uses `ginput(1)` twice to select `[x0, xf]`, computes shock flux `0.5 * rho * Us * up^2` (with Pyrex piecewise Hugoniot branch) and `trapz(time, Flux)`.
  - `Send2SQL()`: Prompts `inputdlg`, constructs `table`, reads/appends/renames `XTX8003_Data.dbo.PDV_Data` via `TempPDV`.
  - Private/Static helpers: `PlotAvg(idx)`, `Readtxt(idx) -> [ScopeTime, ScopeVolt, Toffset]`, `ProgressBar()`, `FillParams()`, `ApplyWindowCorrection(idx)`, `MaxDataSize(idx_list)`, `AvgT0(idx_list)`, `WindowCorrectionDB(txt) -> WindowDB`, `getHugoniotDictionary(txt) -> Dictionary`.
- **Shared State**: Holds `mainFig` and `handles = guidata(mainFig)`, mutates UI widgets (`FileList`, `FluenceEdit`, `DurationEdit`, `PeakEdit`, `dboList`, etc.), mutates `pwd` via `cd(...)` in `Vel2Text`, mutates external SQL tables in `Send2SQL`.

#### `Main Classes/MainPMTData.m` (568 lines)
- **Category**: `Mixed (Tangled)`
- **Purpose**: Central PMT pyrometry controller (`handle` subclass). Loads `.tdms` calibration and shot files, computes trigger delay (`findpeaks` / threshold), converts voltages to spectral radiance, orchestrates `PMTData` binning and graybody fits, plots results + PDV velocity overlays, and exports `.txt` outputs.
- **Key Methods / Inputs / Outputs**:
  - `MainPMTData(mainFig, varargin) -> obj`: Pulls `guidata(mainFig)`, optionally binds PDV data from `MainPDVData.Send2PMT`, reads `EmissionFilterData_Interpolated.txt`.
  - `LoadRoutine()`: `uigetfile('*.tdms')`, populates `FileList` table, resets `UnitConv` and `DataStorage`.
  - `calcTemp(idx)` / `calcTempAll()`: Sets `Tolerance` from UI, calls `PMTData.GrayBodyFit()`, plots `TempPlot`, `EmissivityPlot`, `SpectrumPlot`.
  - `TempAverage(Files)`: Averages `BinData` across selected shots via `AVG_Data` and appends `'Averaged Data'` row to `FileList`.
  - `NewCalibration()` / `Calibrate()`: Clears and recomputes `UnitConv = LampVal ./ AvgCurrent` from a calibration `.tdms` file.
  - `BinPMTData(idx, ManualDelay)` / `BinAll()`: Calls `convertTDMS(0, ...)`, extracts 33-channel data (`extractfield`), determines delay (automated `FindPeakDelay`, manual table entry, or interactive `ginput(1)`), constructs `PMTData`, plots `RadianceSemiLogPlot`.
  - `RadiancePlot(idx)`, `RadianceSemiLogPlot(idx)`, `TempPlot(idx)`, `EmissivityPlot(idx)`, `SpectrumPlot(idx)`, `PlotPDV()`, `FindCoordinates(~, eventdata)`: Plotting and interactive click-to-fit spectrum inspection.
  - `SaveAsTxt()`, `SaveRad(...)`, `SaveTemp(...)`, `SaveEmissivity(...)`, `SaveSpecRad(...)`, `Vel2Text(sPath)` (note: `Vel2Text` in `MainPMTData.m:521-541` builds `full_save` without writing to disk).
  - `FindPeakDelay(Time, Volt) -> delay`: Channel 15 RMS + `findpeaks` or threshold crossing.
  - Static: `ReadFilterData(txt) -> [eFilt, cFilt]`.
- **Shared State**: Holds `mainFig` and `handles = guidata(mainFig)`, mutates UI tables/axes/buttons, binds `axes5.ButtonDownFcn`, temporarily changes `pwd` in `SaveAsTxt`.

#### `Main Classes/mainCMOScontroller.m` (215 lines)
- **Category**: `Mixed (Tangled)`
- **Purpose**: Controller (`handle` subclass) for `CMOS_Processor`. Instantiates `SifFile` or `CookeFiles`, normalizes grayscale frames, overlays parameter text and calibrated 500-micron scale bars, updates main/prev/next UI axes, and writes 8-bit TIFF files.
- **Key Methods / Inputs / Outputs**:
  - `mainCMOScontroller(FigHandle) -> obj`: Stores `FigHandle` and `handles = guidata(FigHandle)`.
  - `LoadSif()` / `LoadB16()`: Creates `SifFile(handles)` or `CookeFiles(handles)`, blocks on `waitfor(CMOSData.Initialized, 'Value')`, calls `LoadRoutine()`.
  - `SelectImage(idx)`, `SetDelay()`, `ChangeDelay(idx)`: Updates `SelectedIndex`, updates flyer/camera delays, redraws image.
  - `Save2Tif(varargin)` / `Save2TifAll()`: Prompts `uigetdir`, converts normalized frame to `uint8`, writes TIFF via MATLAB `Tiff` class (RGB fallback to MinIsBlack).
  - Private: `LoadRoutine()`, `ShowImage(idx)`, `LabelImage(Image, CDelay, FDelay, idx) -> NewImage`, `MakeImage(idx) -> Image`.
- **Shared State**: Holds `handles = guidata(FigHandle)`, reads/writes UI controls (`FileTable`, `SaveIntensityZero`, `SaveIntensityMax`, `ObjectiveList`, `ParamLabel`, `DelayLabel`, `ScaleBar`, `ExposureInput`, `GainInput`, etc.).

#### `Main Classes/CMOSFiles.m` (45 lines)
- **Category**: `Mixed (Tangled)`
- **Purpose**: Base class (`handle` subclass) for `SifFile` and `CookeFiles` storing image tensors (`ImageMatrix`), delays, objective calibrations, and metadata.
- **Key Methods / Inputs / Outputs**:
  - `CMOSFiles(handles) -> obj`: Stores `handles` and reads initial `FlyerLaunchEdit`.
  - `ExtractMatrix(idx) -> [imMatrix, FDelay, CDelay]`: Calls `ApplyDelay()` and slices `ImageMatrix(:,:,idx)`.
  - `ApplyDelay()`: Reads `FileTable` column 2 from `obj.handles`.
  - `UpdateFlyerLauch()`: Reads `FlyerLaunchEdit` string from `obj.handles`.
  - `FetchMetadata(idx) -> [Gain, ExposureTime]`.
- **Shared State**: Directly holds `obj.handles` and queries UI widgets inside data-access methods (`ExtractMatrix` calls `ApplyDelay`).

---

### 3.4 `Enum/` (Domain Models & DSP / Physics Classes)

#### `Enum/STFTData.m` (148 lines)
- **Category**: `Mixed (Tangled)`
- **Purpose**: PDV STFT velocity extraction class (`handle` subclass). Detrends multi-channel scope traces, computes Hamming-windowed spectrograms, averages magnitudes across channels, applies low-velocity cutoff, and extracts sub-bin parabolic peak velocity lineouts.
- **Key Methods / Inputs / Outputs**:
  - `STFTData(T, V, STFTParams, TParams, ProgHandles) -> obj`: Constructor; immediately calls `Transform()`.
  - `Transform() -> [VelTime, Velocity]`: Computes sampling frequency, Hamming window length `r`, overlap `r - test`, `10*r`-point FFT `spectrogram`, channel averaging, velocity conversion, `Vcut` masking, `max` + 5-point `polyfit(...,2)` peak refinement, and calls `ProgressBar()`.
  - `ProgressBar()`: Calls `DisplayStatus(ProgHandles{1}, ProgHandles{2}, Prog)` + `drawnow`.
  - Private: `Detrend() -> cAmp` (linear baseline subtraction from `t0:end` + channel scaling `[0.35, 0.37, 1, 0.34]`).
  - Static: `findT0(ScopeTime, ScopeVolt) -> t0` (first index where `abs(ScopeVolt(:,1)) >= 5 * rMS`).
- **Shared State**: Holds UI `ProgHandles` cell `{ProgressBar, InfoText}` and triggers GUI `DisplayStatus`/`drawnow` mid-DSP.

#### `Enum/PeakFitData.m` (408 lines)
- **Category**: `Mixed (Tangled)`
- **Purpose**: PDV fringe-counting / peak-fitting velocity extraction class (`handle` subclass). Smooths scope traces, finds extrema (`peakdet`), refines peak positions via quadratic fitting (`fFitPeaks`), calculates half-fringe velocities (`0.3875 ./ diff`), supports interactive peak add/delete, and contains an unused AMPD prototype (`PeakDet5`).
- **Key Methods / Inputs / Outputs**:
  - `PeakFitData(T, V, TParams, ProgHandles, Thresh) -> obj`: Constructor; executes `PeakDet4()`.
  - `AddPeak(Xnew, Ch)` / `DeletePeak(Xdel, Ch)`: Inserts/removes peak in `PeakVolt{Ch}` and recomputes `CalcVelocity()`.
  - Private: `PeakDet4() -> [VelTime, Velocity, PeakVolt]`, `PeakDet5() -> [T, V, pV]` (unused AMPD block algorithm that calls `figure(3); hold on; plot(...)`), `CalcVelocity()`.
  - Static: `fRMS(time, rVolts1) -> rMS`, `fSmoothData2(rTime, rVolts1, peakPositions, num) -> sVolts`, `fFitPeaks(xData, yData, high, low) -> [newHigh, newLow]`, `peakdet(v, delta, x) -> [maxtab, mintab]`, `findT0(ScopeTime, ScopeVolt) -> t0`.
- **Shared State**: Stores `ProgHandles` UI reference; `PeakDet5` directly spawns/mutates MATLAB `figure(3)`.

#### `Enum/PMTData.m` (225 lines)
- **Category**: `Pure Math/DSP`
- **Purpose**: Single-shot 32-channel PMT spectral radiance & graybody temperature class (`handle` subclass). Performs pre-trigger baseline subtraction, card-1 1-sample offset alignment, log-decade time binning, unit/filter calibration, channel exclusion, and Planck blackbody/graybody nonlinear least-squares fitting.
- **Key Methods / Inputs / Outputs**:
  - `PMTData(FileData, bool) -> obj`: Constructor; when `bool == 1`, runs `TDMSshort()`.
  - `GrayBodyFit()`: Populates `obj.binGray = obj.TempFit()`.
  - `GetWavelength() -> lambda`: Returns 32-element wavelength vector (444.69–789.88 nm).
  - `FetchBBFit(idx) -> [Ybb, T, eT, E, eE]`: Calls `TempFitAtTime(idx)` for single-time spectrum inspection.
  - `NewDelay(NewDelay)`: Updates `Delay` and re-runs `TDMSshort()`.
  - Private: `TDMSshort()`, `TempFit() -> grayData`, `TempFitAtTime(idx) -> grayData`.
- **Shared State**: None outside instance properties (`handle` mutation); clears `obj.FileData.Time` and `obj.FileData.Volt` after binning to save memory.

#### `Enum/PyroFrame.m` (79 lines)
- **Category**: `Mixed (Tangled)`
- **Purpose**: Two-color imaging pyrometry class (`handle` subclass) that loads red/blue camera `.fig`/figure frames, reads filter/QE curves (`NotchSPRedTubeQE.txt`, `NotchSPBlueTubeQE.txt`), and maps pixel intensity ratios to Planck graybody temperatures (1500–6000 K).
- **Key Methods / Inputs / Outputs**:
  - `PyroFrame(Im_R, Im_B) -> obj`: Calls `open`/`getimage`/`close` on figure files, shifts `RedFrame` by `[0, -100]`, fetches filters.
  - `GetTemperature() -> TempImage`: Integrates Planck spectrum over filter bands (`trapz`), builds ratio LUT over 1000 temperatures, assigns nearest temperature per pixel.
  - Private: `FetchFilter() -> [Rfilt, Bfilt, Lambda]`.
- **Shared State**: Opens/reads/closes MATLAB figure windows via `open`/`getimage`/`close`; relies on external filter `.txt` files in current path.

#### `Enum/SifFile.m` (71 lines)
- **Category**: `Mixed (Tangled)`
- **Purpose**: Subclass of `CMOSFiles` for loading Andor `.sif` camera frames and metadata via `atsif_*` MEX wrappers.
- **Key Methods / Inputs / Outputs**:
  - `SifFile(handles) -> obj`: Calls `super@CMOSFiles(handles)`, opens `uigetfile('*.sif')`, loads each frame via `SIF_image_processor`, sets `Cal10 = 1.70`, `Cal4 = 4.00`, `Initialized = 1`.
  - Static: `SIF_image_processor(fname, fpath) -> [raw_image, gain, delay, tstamp, exp]`.
- **Shared State**: Holds `handles` via `CMOSFiles`; `SIF_image_processor` sets `colormap(gray(255))` globally on current figure and calls native `atsif_*` stateful C library.

#### `Enum/CookeFiles.m` (135 lines)
- **Category**: `Mixed (Tangled)`
- **Purpose**: Subclass of `CMOSFiles` for loading PCO/Cooke `.b16` binary monochrome camera frames (contains a Windows-1252 smart quote in comment line 85).
- **Key Methods / Inputs / Outputs**:
  - `CookeFiles(handles) -> obj`: Calls `super@CMOSFiles(handles)`, opens `uigetfile('*.b16')`, populates `NaN` metadata cells, reads each frame with `readB16`, sets `Cal10 = 0.934`, `Cal4 = 0.525`, `Initialized = 1`.
  - Static: `readB16(dirPath, filename) -> image` (parses `"PCO-"` header, seeks `headLength`, reads `uint16` array, applies `flipud(image')`; note: does not call `fclose(fd)`).
- **Shared State**: Holds `handles` via `CMOSFiles`; interactive `uigetfile` inside constructor.

#### `Enum/Osc_Timing_Properties.m` (32 lines)
- **Category**: `I/O & Utility`
- **Purpose**: Parses `SaveData/PDVTimingParams.txt` into `TrigOffset` (float ns) and `ChList` (3-element channel array).
- **Key Methods / Inputs / Outputs**:
  - `Osc_Timing_Properties(fName) -> obj`: Calls `ReadTiming()`.
  - Private: `ReadTiming() -> [Offset, List]`.
- **Shared State**: Reads `fName` from MATLAB path; no UI state.

---

### 3.5 `Functions/` (Helpers, TDMS Parser, UI Tools, Test Scripts, and Andor SIF SDK)

#### `Functions/AVG_Data.m` (25 lines)
- **Category**: `Pure Math/DSP`
- **Purpose**: Averages 3D stacked `Short_Radiance_Matrix` (`[timeBin x (1+32) x N_shots]`) across shots, filtering out `NaN` excluded channels before integrating total radiance.
- **Key Functions / Inputs / Outputs**:
  - `AVG_Data(Short_Radiance_Matrix) -> [AVG_Spec_Rad, AVG_Rad]`: Trims leading rows if `size(data,1) > 150`, computes `mean(data_3d, 3)`, sums valid columns `* 1e-9`.
- **Shared State**: None.

#### `Functions/convertTDMS.m` (1,623 lines)
- **Category**: `I/O & Utility`
- **Purpose**: Third-party LabVIEW `.tdms` binary parser returning structured channel/group arrays and metadata (includes optional `uigetfile` prompt at line 285 if `<2` args supplied and optional `.mat` output at line 360 when `SaveConvertedFile == true`).
- **Key Functions / Inputs / Outputs**:
  - `convertTDMS(varargin) -> [ConvertedData, ConvertVer, ChanNames, GroupNames, ci]`
  - Local helpers: `getSegInfo(fid)`, `getChannelInfo(fid, SegInfo, NumOfSeg)`, `getData(fid, index, SegInfo)`, `postProcess(ob, index)`, `addChanCount(SegInfo, channelinfo)`, `getDataSize(LVType)`, `LV2MatlabDataType(LVType)`, `hasRawDataInSeg(segCnt, ob)`, `convertToText(bytes)`.
- **Shared State**: Writes `.mat` file to disk when `SaveConvertedFile` is truthy; otherwise stateless I/O.

#### `Functions/DisplayStatus.m` (26 lines)
- **Category**: `GUI/Callback`
- **Purpose**: Renders a normalized `[0,1]` blue progress bar rectangle onto a GUIDE axes handle and updates an associated status text control.
- **Key Functions / Inputs / Outputs**:
  - `DisplayStatus(Figure, TextBox, Status)`: Clears axes `Figure`, draws `rectangle`, updates `TextBox` string (`Done!` or `Progress XX.X%`), calls `drawnow`.
- **Shared State**: Mutates passed UI `Figure` axes and `TextBox` `uicontrol`.

#### `Functions/TabManager.m` (184 lines)
- **Category**: `GUI/Callback`
- **Purpose**: Third-party GUIDE helper class (`handle` subclass) converting overlapping `Tab*` `uipanel`s into `uitabgroup` / `uitab` containers at GUI startup.
- **Key Methods / Inputs / Outputs**:
  - `TabManager(guiFigure) -> self`: Collects `guihandles(guiFigure)`, replaces `Tab?` panels with `uitabgroup`, reparents `Tab?*` child controls in reverse order.
  - `get.TabGroups(self) -> value`: Dependent getter for `TabGroupsInternal`.
  - Static: `VerifyPanelParentage(panels, panelOwner)`.
  - Private: `GetAllTabPanelsFieldNames()`, `GetTabOwnerPanels()`, `GetTabPanelsForOwner(ownerHandle)`.
- **Shared State**: Reads and restructures figure widget hierarchy via `guihandles(self.GuiFigure)` and `delete(...)` on placeholder panels.

#### `Functions/progressbar.m` (359 lines)
- **Category**: `GUI/Callback`
- **Purpose**: Standalone third-party multi-bar graphical progress window (`Steve Hoelzer`). Not currently called by PDV/PMT/CMOS modules.
- **Key Functions / Inputs / Outputs**:
  - `progressbar(varargin)`: Initializes/updates/closes progress figure with ETA display.
  - Local helpers: `changecolor(h, e, progpatch)`, `sec2timestr(sec) -> timestr`.
- **Shared State**: Uses `persistent progfig progdata lastupdate` (line 123); spawns standalone `figure`.

#### `Functions/testFileRead.m` (8 lines)
- **Category**: `I/O & Utility`
- **Purpose**: Ad-hoc script testing `textscan` parsing of `PDVTimingParams.txt`.
- **Shared State**: Writes `fileID`, `A`, `B` to base workspace.

#### `Functions/testPeakAlg.m` (47 lines)
- **Category**: `Mixed (Tangled)`
- **Purpose**: Prototype/scratch script for AMPD (Automatic Multiscale-based Peak Detection) on a synthetic multi-sine signal (`clear all` on line 1), interspersed with diagnostic `figure(1..5)`, `plot`, and `imagesc` calls (prototype basis for `PeakFitData.PeakDet5`).
- **Shared State**: Clears base workspace (`clear all`), creates figures `1, 2, 4, 5`, writes variables to base workspace.

#### `Functions/testStatus.m` (6 lines)
- **Category**: `GUI/Callback`
- **Purpose**: Ad-hoc script exercising `DisplayStatus(figure(1), 1, a(i))` over 50 steps.
- **Shared State**: Creates `figure(1)` and writes `a`, `i` to base workspace.

#### Andor SIF MEX Wrappers (`Functions/atsif_*.m`, 16 files)

All 16 files are `I/O & Utility` wrappers delegating directly to the native Windows MEX binary `atsifiomex` (`ATSIFIO.dll` / `ATSIFIO64.dll`), sharing internal stateful C SDK file state:

| File | Lines | MATLAB Function Signature | MEX Command |
| --- | ---: | --- | --- |
| `Functions/atsif_closefile.m` | 14 | `ret = atsif_closefile()` | `'ATSIF_CloseFile'` |
| `Functions/atsif_getallframes.m` | 23 | `[ret,data] = atsif_getallframes(source, size)` | `'ATSIF_GetAllFrames'` |
| `Functions/atsif_getdatastartbyteposition.m` | 23 | `[ret,startPos] = atsif_getdatastartbyteposition(source)` | `'ATSIF_GetDataStartBytePosition'` |
| `Functions/atsif_getframe.m` | 24 | `[ret,data] = atsif_getframe(source, index, size)` | `'ATSIF_GetFrame'` |
| `Functions/atsif_getframesize.m` | 22 | `[ret,size] = atsif_getframesize(source)` | `'ATSIF_GetFrameSize'` |
| `Functions/atsif_getnumberframes.m` | 22 | `[ret,noframes] = atsif_getnumberframes(source)` | `'ATSIF_GetNumberFrames'` |
| `Functions/atsif_getnumbersubimages.m` | 22 | `[ret,nosubImgs] = atsif_getnumbersubimages(source)` | `'ATSIF_GetNumberSubImages'` |
| `Functions/atsif_getpixelcalibration.m` | 33 | `[ret,calVal] = atsif_getpixelcalibration(source, axis, pixel)` | `'ATSIF_GetPixelCalibration'` |
| `Functions/atsif_getpropertytype.m` | 57 | `[ret,type] = atsif_getpropertytype(source, propName)` | `'ATSIF_GetPropertyType'` |
| `Functions/atsif_getpropertyvalue.m` | 51 | `[ret,propVal] = atsif_getpropertyvalue(source, propName)` | `'ATSIF_GetPropertyValue'` |
| `Functions/atsif_getstructureversion.m` | 23 | `[ret,versH,versL] = atsif_getstructureversion(element)` | `'ATSIF_GetStructureVersion'` |
| `Functions/atsif_getsubimageinfo.m` | 30 | `[ret,left,bottom,right,top,hBin,vBin] = atsif_getsubimageinfo(source, index)` | `'ATSIF_GetSubImageInfo'` |
| `Functions/atsif_isdatasourcepresent.m` | 21 | `[ret,present] = atsif_isdatasourcepresent(source)` | `'ATSIF_IsDataSourcePresent'` |
| `Functions/atsif_isloaded.m` | 14 | `[ret,loaded] = atsif_isloaded()` | `'ATSIF_IsLoaded'` |
| `Functions/atsif_readfromfile.m` | 15 | `ret = atsif_readfromfile(filename)` | `'ATSIF_ReadFromFile'` |
| `Functions/atsif_setfileaccessmode.m` | 14 | `ret = atsif_setfileaccessmode(readmode)` | `'ATSIF_SetFileAccessMode'` |

---

## 4. Core PDV Algorithm Location Matrix

| PDV Stage | Implementation Status | Exact Location (`file:line`) | Implementation Details |
| --- | --- | --- | --- |
| **Windowing** | Implemented | `Enum/STFTData.m:32-35`, `56` | `SampleSpacing = ScopeTime(2) - ScopeTime(1)` (ns); `SampleFreq = (SampleSpacing*1e-9)^(-1)`; window samples `r = round(SampleFreq * TimeWindow * 1e-9)` using `hamming(r)`. |
| **STFT / Spectrogram Generation** | Implemented | `Enum/STFTData.m:36-72` | Fixed target step `SampleRate = 0.08` ns (`test = max(1, round(SampleRate/SampleSpacing))`); `noverlap = r - test`; `nfft = 10 * r`; calls `spectrogram(cAmp(:,i), hamming(r), r-test, 10*r, SampleFreq)` for all non-timing channels; sums and averages magnitudes `STFT_tot ./ (ChCount-1)`; converts frequency to velocity `velocity_axis = f * 0.775 / 1e9` (km/s for 1550 nm laser); shifts `VelTime = (t*1e9)' + STFTParams{3}`. |
| **Baseline Subtraction & $t_0$ / $f_0$ Estimation** | Partial (Homodyne only; **no $f_0$**) | `Enum/STFTData.m:108-145`<br>`Enum/PeakFitData.m:45-47`, `185-191`, `389-405`<br>`Main Classes/MainPDVData.m:376-383` | **No heterodyne carrier $f_0$ estimation/subtraction exists**—the system assumes homodyne/baseband 1550 nm PDV.<br>- **Baseline subtraction** (`STFTData.Detrend`): Finds `t0`, fits degree-1 linear trend `polyfit(ScopeTime(t0:end), ScopeVolt(t0:end,i), 1)`, subtracts `polyval(...)`, and divides by hardcoded channel correction factors `A = [0.35, 0.37, 1, 0.34]` (4-ch) or `[1, 1]` (2-ch).<br>- **$t_0$ onset estimation** (`STFTData.findT0`, `PeakFitData.findT0`): Computes pre-signal RMS over first 5% of waveform and finds first sample `>= 5 * rMS` (fallback `i = 1000`).<br>- **Pre-signal RMS** (`PeakFitData.fRMS`): RMS over first 2% of waveform.<br>- **Trigger alignment** (`MainPDVData.Readtxt`): Finds 90% rising edge on timing channel (`Ch 3` for 4-ch, `Ch 2` for 2-ch) and shifts time by `-time90 + TimingParams.TrigOffset` (`33.0 ns`). |
| **ROI Masking** | 1D Cutoff / Time Bounds only (**no 2D ROI**) | `Enum/STFTData.m:76-81`<br>`Main Classes/MainPDVData.m:104-105`, `119-122`, `259-273` | **No 2D time-frequency polygon/box ROI masking exists.**<br>- **Frequency/Velocity cutoff** (`STFTData.Transform`): If `Vcut > 0`, zeros out low-velocity spectrogram bins `STFT_tot(1:filter, :) = 0` where `velocity_axis < Vcut`.<br>- **Interactive time window** (`MainPDVData.FluenceDurationCalc`): User clicks start/end `[x0, xf]` via `ginput(1)` to zero/truncate `up` before integrating fluence.<br>- **Display ROI** (`MainPDVData.PlotData`/`PlotSingleChannel`): Applies `xlim([xi, xf])` from UI edit boxes. |
| **Peak / Velocity Extraction (STFT)** | Implemented | `Enum/STFTData.m:82-98` | Finds column-wise maximum `[mx, locs] = max(STFT_tot, [], 1)`; refines sub-bin peak via 5-point quadratic polynomial `polyfit(velocity_axis(locs(i)-2 : locs(i)+2), STFT_tot(...), 2)` with vertex `-p(2)/(2*p(1))` when `velocity_lineout(i) > 0.1` and `locs(i)+2 < length(velocity_axis)` (note: lacks lower-bound guard `locs(i)-2 >= 1` if `locs(i) <= 2` while `velocity_lineout(i) > 0.1`). |
| **Peak / Velocity Extraction (Fringe Counting)** | Implemented (+ unused AMPD) | `Enum/PeakFitData.m:28-39`, `43-101`, `102-160`, `161-182`, `192-228`, `232-321`, `324-388`<br>`Functions/testPeakAlg.m:1-47` | - `PeakDet4`: Smooths with `smooth(..., 5)`, runs initial `peakdet`, adaptive smoothing `fSmoothData2`, second `peakdet`, parabolic vertex fit `fFitPeaks` (guarded to `< 1 ns` shift), computes half-fringe velocity `0.3875 ./ diff(xyPeaks)` ($\lambda/4 = 387.5\text{ nm}$ per half-fringe at 1550 nm), merges across channels (`sortrows`), and smooths velocity with `smooth(velocity_final(3:end), 3)`.<br>- Interactive peak editing: `AddPeak`, `DeletePeak`, `CalcVelocity`.<br>- Unused/experimental AMPD: `PeakDet5` (`PeakFitData.m:102-160`) and prototype `Functions/testPeakAlg.m`. |
| **PDV Post-Processing** | Implemented | `Main Classes/MainPDVData.m:224-246`, `254-297`, `396-401` | - `ApplyWindowCorrection`: Divides `Velocity` by refractive-index correction factor (`WindowCorrectionDB.txt`).<br>- `AverageSelected`: Resamples selected velocity traces to max length (`resample`) and averages.<br>- `FluenceDurationCalc`: Computes Hugoniot shock velocity $U_s = A + b u_p^2 + c u_p$ (plus Pyrex piecewise threshold at $u_p < 0.568$), flux $\frac{1}{2}\rho U_s u_p^2$, `Fluence = trapz(time, Flux)`, `Duration`, and `Peak`. |

---

## 5. Non-Base MATLAB Toolbox & Native Dependency Audit

All 40 `.m` files were scanned for non-base MATLAB toolbox functions and native binaries. Note that base MATLAB functions such as `detrend`, `polyfit`, `polyval`, `trapz`, `uigetfile`, `uiputfile`, `uigetdir`, `ginput`, `questdlg`, `inputdlg`, `Tiff`, and `containers.Map` are built into core MATLAB (though `uigetfile`/`ginput`/`Tiff` have Python UI/I/O replacements). Also note that `MainPMTData.m:410` defines a local variable `rms = sqrt(...)`—**not** a Signal Processing Toolbox `rms()` call.

| Toolbox / Runtime | MATLAB Symbol | Exact `file:line` Reference(s) | Status | Usage Context | Recommended Python (`NumPy`/`SciPy`/Ecosystem) Equivalent |
| --- | --- | --- | --- | --- | --- |
| **Signal Processing** | `spectrogram` | `Enum/STFTData.m:56` | Active | Computes STFT of detrended PDV channels (`nfft = 10*r`) | `scipy.signal.spectrogram` or `scipy.signal.stft` (check scaling/one-sided PSD vs amplitude) |
| **Signal Processing** | `hamming` | `Enum/STFTData.m:56` | Active | Generates `r`-point Hamming window for STFT | `scipy.signal.windows.hamming(r, sym=True)` (MATLAB `hamming(r)` is symmetric by default) |
| **Signal Processing** | `resample` | `Main Classes/MainPDVData.m:231` | Active | Resamples velocity vectors to common length before averaging | `scipy.signal.resample` (or `np.interp` onto a uniform time grid for unevenly sampled fringe data) |
| **Signal Processing** | `findpeaks` | `Main Classes/MainPMTData.m:412` | Active | Detects Ch. 15 peak indices with `MinPeakHeight` & `MinPeakDistance` | `scipy.signal.find_peaks(..., height=..., distance=...)` (note: convert time distance to sample count) |
| **Curve Fitting** | `smooth` | `Enum/PeakFitData.m:56`, `85`, `176`, `202`, `223`, `226` | Active | Moving-average smoothing (5-pt, 3-pt, and adaptive window) | `scipy.ndimage.uniform_filter1d` or `np.convolve` (matching MATLAB odd-span edge tapering) |
| **Curve Fitting** | `fitoptions` | `Enum/PMTData.m:164`, `200` | Active | Configures bounded nonlinear least-squares (`Lower`, `Upper`, `Startpoint`) | Arguments (`bounds=`, `p0=`) passed to `scipy.optimize.curve_fit` |
| **Curve Fitting** | `fittype` | `Enum/PMTData.m:168`, `204` | Active | Defines Planck graybody emission model $E \cdot \frac{2 h c^2}{\lambda^5 (e^{hc/(\lambda k T)} - 1)}$ | Pure Python callable `def planck_graybody(wavelength, E, T): ...` using `np.exp` |
| **Curve Fitting** | `fit` | `Enum/PMTData.m:173`, `208` | Active | Fits `[E, T]` to 32-channel spectral radiance | `scipy.optimize.curve_fit(planck_graybody, w, rad, p0=..., bounds=...)` |
| **Curve Fitting** | `coeffvalues` | `Enum/PMTData.m:174`, `212` | Active | Extracts fitted `[E, T]` vector | First return value `popt` from `scipy.optimize.curve_fit` |
| **Curve Fitting** | `confint` | `Enum/PMTData.m:180`, `218` | Active | Computes 95% confidence intervals on `[E, T]` | `popt ± scipy.stats.t.ppf(0.975, dof) * np.sqrt(np.diag(pcov))` |
| **Image Processing** | `imshow` | `launcher.m:70`, `GUI/mainPDV.m:78`, `GUI/mainPMT.m:128`, `GUI/CMOS_Processor.m:60`, `Main Classes/mainCMOScontroller.m:105`, `112`, `123` | Active | Displays UI logos (`Metroid.png`) and CMOS camera frames | `matplotlib.pyplot.imshow` (or GUI toolkit canvas e.g. PyQt/PySide `QImage`/Matplotlib) |
| **Image Processing** | `mat2gray` | `Main Classes/mainCMOScontroller.m:111`, `122`, `211` | Active | Clips & rescales frame matrix `[Imin, Imax]` into `[0, 1]` | `np.clip((img - imin) / (imax - imin), 0.0, 1.0)` |
| **Image Processing** | `rgb2gray` | `Main Classes/mainCMOScontroller.m:162`, `179` | Active | Converts RGB annotated frame back to 2D grayscale | `skimage.color.rgb2gray` or ITU-R BT.601 luminance dot product `img @ [0.2989, 0.5870, 0.1140]` |
| **Image Processing** | `getimage` | `Enum/PyroFrame.m:24`, `28` | Active | Extracts 2D image array from opened `.fig`/figure handle | `tifffile.imread` / `imageio.v3.imread` (load raw image files directly without MATLAB `.fig`) |
| **Image Processing** | `imresize` | `launcher.m:127` | **Commented out** | Inside `%{ ... %}` block in `figure1_SizeChangedFcn` | `PIL.Image.resize` or `skimage.transform.resize` (if ported) |
| **Computer Vision** | `insertText` | `Main Classes/mainCMOScontroller.m:161`, `178`, `200` | Active | Burns exposure/gain, delay, and `500 microns` labels onto frames | `PIL.ImageDraw.Draw(img).text(...)` (`Pillow`) or `cv2.putText` |
| **Mapping** | `extractfield` | `Main Classes/MainPMTData.m:129`, `393` | Active | Flattens `rawFile.Data.MeasuredData(:).Data` struct array | `np.column_stack([ch[:] for ch in tdms_file.groups()[...].channels()])` via `npTDMS` |
| **Database** | `database` | `databaseAccess.m:1`, `Main Classes/MainPDVData.m:41`, `319` | Active | Opens ODBC connection to `'LocalSQLExpress'` | `pyodbc.connect(...)` or `sqlalchemy.create_engine('mssql+pyodbc://...')` |
| **Database** | `sqlfind` | `databaseAccess.m:5`, `Main Classes/MainPDVData.m:42` | Active | Lists tables in `dbo` schema | `sqlalchemy.inspect(engine).get_table_names(schema='dbo')` |
| **Database** | `sqlread` | `databaseAccess.m:3`, `Main Classes/MainPDVData.m:322` | Active | Reads `XTX8003_Data.dbo.PDV_Data` into a table | `pandas.read_sql_table('PDV_Data', engine, schema='dbo')` |
| **Database** | `sqlwrite` | `Main Classes/MainPDVData.m:327` | Active | Writes merged DataFrame/table to `dbo.TempPDV` | `df.to_sql('TempPDV', engine, schema='dbo', if_exists='replace', index=False)` |
| **Database** | `fetch` | `Main Classes/MainPDVData.m:324`, `329`, `331` | Active | Executes `USE`, `DROP TABLE`, and `EXEC sp_rename` SQL commands | `sqlalchemy.text(...)` via `conn.execute(...)` (prefer `INSERT`/`APPEND` over drop-and-rename) |
| **Native MEX/DLL (Andor)** | `atsifiomex` + `ATSIFIO.dll` / `ATSIFIO64.dll` | `Functions/atsif_*.m` (all 16 files) | Active | Reads Andor `.sif` camera frames & acquisition metadata | `sif_parser` (`pip install sif-parser`) in pure Python |
| **LabVIEW TDMS (3rd-party `.m`)** | `convertTDMS` | `Main Classes/MainPMTData.m:105`, `392` | Active | Parses `.tdms` 32-channel PMT oscilloscope files | `npTDMS` (`nptdms.TdmsFile.read(...)`) |

---

## 6. Architecture & Call-Graph

The call-graph below shows how GUIDE GUI callbacks invoke controller/data classes and downstream DSP/I/O utilities. Nodes highlighted in **red/amber** are classified as `Mixed (Tangled)` because they intertwine math/DSP or core data logic with UI state, plotting, dialogs, or progress rendering.

```mermaid
flowchart TD
    classDef gui fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    classDef tangled fill:#ffebee,stroke:#c62828,stroke-width:2px,color:#b71c1c
    classDef dsp fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    classDef io fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c

    L["launcher.m / launcher.fig (GUI/Callback)"]:::gui
    TAB["Functions/TabManager.m (GUI/Callback)"]:::gui
    DSTAT["Functions/DisplayStatus.m (GUI/Callback)"]:::gui
    PBAR["Functions/progressbar.m (GUI/Callback, standalone)"]:::gui
    TSTAT["Functions/testStatus.m (GUI/Callback, test)"]:::gui

    %% PDV Subsystem
    PDV_GUI["GUI/mainPDV.m / mainPDV.fig (GUI/Callback)"]:::gui
    PDV_CTRL["Main Classes/MainPDVData.m (Mixed - Tangled)"]:::tangled
    STFT["Enum/STFTData.m (Mixed - Tangled)"]:::tangled
    PEAK["Enum/PeakFitData.m (Mixed - Tangled)"]:::tangled
    OSC["Enum/Osc_Timing_Properties.m (I/O & Utility)"]:::io
    TPEAK["Functions/testPeakAlg.m (Mixed - Tangled, prototype)"]:::tangled
    TREAD["Functions/testFileRead.m (I/O & Utility, test)"]:::io

    %% PMT & Pyrometry Subsystem
    PMT_GUI["GUI/mainPMT.m / mainPMT.fig (GUI/Callback)"]:::gui
    PMT_CTRL["Main Classes/MainPMTData.m (Mixed - Tangled)"]:::tangled
    PMT_DATA["Enum/PMTData.m (Pure Math/DSP)"]:::dsp
    AVG["Functions/AVG_Data.m (Pure Math/DSP)"]:::dsp
    TDMS["Functions/convertTDMS.m (I/O & Utility)"]:::io
    PYRO["Enum/PyroFrame.m (Mixed - Tangled, standalone)"]:::tangled

    %% CMOS Subsystem
    CMOS_GUI["GUI/CMOS_Processor.m / CMOS_Processor.fig (GUI/Callback)"]:::gui
    CMOS_CTRL["Main Classes/mainCMOScontroller.m (Mixed - Tangled)"]:::tangled
    CMOS_BASE["Main Classes/CMOSFiles.m (Mixed - Tangled)"]:::tangled
    SIF["Enum/SifFile.m (Mixed - Tangled)"]:::tangled
    COOKE["Enum/CookeFiles.m (Mixed - Tangled)"]:::tangled
    ATSIF["Functions/atsif_*.m x16 (I/O & Utility)"]:::io
    DB["databaseAccess.m (I/O & Utility, standalone)"]:::io

    %% Launcher routing
    L -->|"PDVbutton_Callback"| PDV_GUI
    L -->|"PMTbutton_Callback"| PMT_GUI
    L -->|"iCMOSlauncher_Callback"| CMOS_GUI

    %% PDV wiring
    PDV_GUI -->|"OpeningFcn"| TAB
    PDV_GUI -->|"LoadTab / RunSTFT / RunPeakAlg / Avg / Fluence / SQL"| PDV_CTRL
    PDV_GUI -->|"Send2PMT"| PMT_GUI
    PDV_CTRL -->|"Init"| OSC
    PDV_CTRL -->|"Transform"| STFT
    PDV_CTRL -->|"PeakAlg / AddPeak / DeletePeak"| PEAK
    PDV_CTRL -->|"ProgressBar"| DSTAT
    STFT -->|"ProgressBar inside Transform"| DSTAT
    PDV_CTRL -->|"Export to PMT"| PMT_CTRL

    %% PMT wiring
    PMT_GUI -->|"OpeningFcn"| TAB
    PMT_GUI -->|"Load / Bin / calcTemp / TempAVG / PlotPDV / Save"| PMT_CTRL
    PMT_CTRL -->|"BinPMTData / Calibrate"| TDMS
    PMT_CTRL -->|"BinPMTData / GrayBodyFit / FetchBBFit"| PMT_DATA
    PMT_CTRL -->|"TempAverage"| AVG

    %% CMOS wiring
    CMOS_GUI -->|"OpeningFcn / LoadSif / LoadB16 / SelectImage / Save2Tif"| CMOS_CTRL
    CMOS_CTRL -->|"LoadSif"| SIF
    CMOS_CTRL -->|"LoadB16"| COOKE
    SIF -.->|"inherits"| CMOS_BASE
    COOKE -.->|"inherits"| CMOS_BASE
    SIF -->|"SIF_image_processor"| ATSIF

    %% Test utilities
    TSTAT -->|"calls"| DSTAT
```

---

## 7. Flagged `Mixed (Tangled)` Files Audit

Every file classified as `Mixed (Tangled)` (10 files total) is detailed below with exact method/line spans where numerical DSP, physics, or parsing logic is coupled to MATLAB GUI handles, interactive prompts, or plotting side effects.

| File | Entangled Methods / Line Spans | Coupling Mechanisms | Embedded DSP / Math Logic | Python Migration Decoupling Action |
| --- | --- | --- | --- | --- |
| `Main Classes/MainPDVData.m` | `MainPDVData` (`24-53`), `AddPeak` (`125-132`), `DeletePeak` (`133-140`), `Transform` (`141-147`), `PeakAlg` (`148-154`), `AverageSelected` (`224-246`), `FluenceDurationCalc` (`254-297`), `Readtxt` (`345-385`), `ApplyWindowCorrection` (`396-401`) | `guidata(mainFig)`, `obj.handles.*` reads/writes, `ginput(1)`, `axes`/`plot`/`scatter`, `questdlg`/`inputdlg`/`uiputfile`, `cd(...)`, `DisplayStatus`, ODBC SQL inside constructor | Trigger 90% edge timing shift, `resample` velocity averaging, window refractive-index scaling, Hugoniot $U_s(u_p)$ flux & `trapz` fluence integration | Split into pure Python modules: `pdv_io.py` (text reader & DB loader), `pdv_metrics.py` (averaging, window correction, Hugoniot fluence), and thin UI/CLI adapters. |
| `Enum/STFTData.m` | `STFTData` (`23-30`), `Transform` (`31-101`), `ProgressBar` (`102-105`) | `obj.ProgHandles` (`{ProgressBar, InfoText}`), `DisplayStatus(...)`, `drawnow` called inside DSP loop | Linear baseline `Detrend`, `findT0`, `hamming`-windowed `spectrogram`, channel averaging, `Vcut` masking, 5-pt quadratic peak fit | Remove `ProgHandles`/`DisplayStatus`/`drawnow`; accept an optional `progress_callback: Callable[[float], None] | None = None` in pure `stft_velocity(...)`. |
| `Enum/PeakFitData.m` | `PeakFitData` (`20-27`), `PeakDet5` (`102-160`) | Stores `ProgHandles`; `PeakDet5` calls `figure(3); hold on; plot(...)` mid-algorithm | `PeakDet4` (`smooth`, `peakdet`, `fSmoothData2`, `fFitPeaks`, `0.3875 ./ diff`), `CalcVelocity`, `fRMS`, `findT0`, AMPD `PeakDet5` | Drop `ProgHandles` and `figure(3)`/`plot`; implement pure NumPy/SciPy `peak_fit_velocity(...)` returning structured peak & velocity arrays. |
| `Main Classes/MainPMTData.m` | `BinPMTData` (`99-184`), `TempAverage` (`69-92`), `Calibrate` (`390-401`), `FindPeakDelay` (`402-423`), `PlotPDV` (`243-295`), `SaveAsTxt` (`322-375`) | `guidata(mainFig)`, `obj.handles.*` widget reads/writes, `uigetfile`/`uiputfile`, `ginput(1)`, `axes`/`semilogx`/`errorbar`, `cd(...)` | 33-ch `.tdms` reshaping, calibration `LampVal ./ AvgCurrent`, `findpeaks` Ch. 15 delay estimation, filter selection, PDV/PMT time alignment | Extract TDMS calibration/delay detection into pure `pmt_io.py` and `pmt_calibration.py`; pass parameters explicitly instead of reading UI widgets. |
| `Main Classes/mainCMOScontroller.m` | `LoadSif` (`17-22`), `LoadB16` (`23-28`), `Save2Tif` (`50-80`), `ShowImage` (`98-137`), `LabelImage` (`139-204`), `MakeImage` (`205-213`) | `guidata(FigHandle)`, `obj.handles.*`, `waitfor(Initialized)`, `uigetdir`, `axes`/`imshow`, `insertText` | Intensity window clipping `mat2gray`, `rgb2gray`, pixel-to-micron scale bar drawing (`500 * Cal`), TIFF encoding | Separate frame normalization/annotation (`Pillow` + `NumPy`) from GUI preview widgets and file-dialog selection. |
| `Main Classes/CMOSFiles.m` | `CMOSFiles` (`19-22`), `ExtractMatrix` (`23-30`), `ApplyDelay` (`31-35`), `UpdateFlyerLauch` (`36-38`) | Stores `obj.handles` and queries `FileTable` / `FlyerLaunchEdit` inside data-access method `ExtractMatrix` | Frame tensor indexing and camera/flyer delay retrieval | Replace `handles` coupling with a pure dataclass (`frames`, `camera_delays`, `flyer_delay`, `calibrations`). |
| `Enum/SifFile.m` | `SifFile` (`11-25`), `SIF_image_processor` (`29-67`) | Inherits `CMOSFiles(handles)`, calls `uigetfile('*.sif')`, calls global `colormap(gray(255))` inside static parser | Loads Andor `.sif` frames & acquisition metadata via `atsif_*` | Replace with pure `load_sif(path) -> FrameBatch` backed by `sif_parser` without `uigetfile` or global colormap calls. |
| `Enum/CookeFiles.m` | `CookeFiles` (`9-26`), `readB16` (`29-132`) | Inherits `CMOSFiles(handles)`, calls `uigetfile('*.b16')` inside constructor | Parses binary PCO `.b16` header & `uint16` image (`flipud(image')`) | Extract `read_b16(path) -> np.ndarray` as pure binary I/O (and properly close the file handle). |
| `Enum/PyroFrame.m` | `PyroFrame` (`22-31`), `GetTemperature` (`32-59`) | Calls `open(Im_R)` / `getimage(fR)` / `close(fR)` on MATLAB figure files inside constructor | Two-color Planck blackbody ratio LUT (`trapz` over filter QE curves) and pixelwise nearest-neighbor temperature mapping | Accept raw 2D `np.ndarray` image frames directly and vectorize the LUT lookup via `np.searchsorted`/`np.argmin`. |
| `Functions/testPeakAlg.m` | Top-level script (`1-47`) | `clear all`, `figure(1..5)`, `plot`, `imagesc` interleaved inside AMPD peak loop | Synthetic signal generation + AMPD scale-space matrix `m(k, i)` and zero-variance peak detection | Replace with a clean unit test or benchmark script against a pure Python AMPD implementation (if AMPD is retained). |
