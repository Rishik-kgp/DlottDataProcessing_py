# MATLAB Online UI & Command Window Issues — `mainPDV`

> **Inspection Date**: `2026-12-04`
> **Environment**: `MATLAB Online R2026b` (`https://matlab.mathworks.com/`), Dark Theme (`color-scheme: dark`), working directory `/MATLAB Drive/Repositories/DlottDataProcessing_py`
> **Viewports Inspected**:
> - Default user browser viewport: `~1368 × 777 px`
> - Expanded diagnostic viewport: `2400 × 1500 px` (used to isolate internal figure clipping from browser viewport overflow)
> **Dialog Dimensions (`mainPDV`)**: Fixed `1370 × 859 px` (`div#dialog_BE82DDA6`, `left: 0px; top: 0px; overflow: hidden`) with inner client container `1368 × 826 px` (`div#dijit_layout_LayoutContainer_11`, `overflow: hidden`, no scrollbars)
> **Scope**: Strictly read-only visual & Command Window inspection. Zero existing project or MATLAB files were modified.

---

## 1. Executive Summary & Issue Index

| ID | Severity | Category | Component / Source | Summary |
| --- | --- | --- | --- | --- |
| `UI-01` | Critical | Sizing / Clipping | [GUI/mainPDV.fig](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/GUI/mainPDV.fig) (`div#dialog_BE82DDA6`) | Fixed `1370×859 px` dialog overflows `1368×777 px` viewport and clips oversized GUIDE layout internally on top and right even at `2400×1500 px` |
| `UI-02` | Critical | Clipped / Off-Screen Controls | `mainPDV` figure & `uitabgroup` | 7 major control groups (including title, file listbox, Graphing panel, Window Correction, SQL/Average buttons, Progress panel, and all tab headers `Peak Alg.` / `STFT` / `Calculations`) are 100% off-screen and unreachable |
| `UI-03` | High | Clipped Labels & Axes | `Peak Alg.` tab, `WaveformAxis`, `LineoutAxis` | `"Scope Offset (ns)"` top sliced off; upper plot y-axis clipped above `0.5` (`0.5` halved); both plots clipped on right past `~0.68`; lower plot x-axis tick labels clipped below default viewport |
| `UI-04` | High | Dark-Theme Contrast | White-background `uicontrol` inputs & dropdowns | Hardcoded white backgrounds (`rgb(255, 255, 255)`) paired with inherited dark-theme light-gray text (`rgb(217, 217, 217)`) yield ~1.4:1 contrast (barely readable) |
| `UI-05` | Medium | Overlapping Chrome | MATLAB Online floating taskbar vs `mainPDV` | Floating window-switcher taskbar overlaps bottom-right plot corner or top-right Close (`×`) button because `mainPDV` fills/exceeds viewport |
| `UI-06` | Medium | Alignment & Sizing | `Peak Alg.` left control column | Centered labels/buttons misaligned with flush-left `"36.0"` / `"5"` inputs of mismatched widths; `"Ch. 1"` combobox top-aligned beside taller `"Add"` / `"Delete"` buttons |
| `UI-07` | Low | Typography & Styling | `"Add"`, `"Delete"`, `"Calculate Single/All"`, off-screen buttons | Tiny `10.67px` (`8pt`) button text with trailing newlines (`"Add\n"`, `"Delete\n"`); jarring high-saturation hardcoded blue (`#0000ff`) / gold (`#edb021`) button colors |
| `CW-01` | Medium | Command Window Warning | [GUI/mainPDV.m:286](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/GUI/mainPDV.m#L286) (`LoadTab_Callback`) | `Warning: Invalid file filter *Ch1.txt` (logged twice) |
| `CW-02` | Medium | Command Window Warning | [Enum/PeakFitData.m:58](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Enum/PeakFitData.m#L58) (`PeakFitData/PeakDet4`) | `Warning: Integer operands are required for colon operator when used as index.` (repeated in `RunPeakAlg_Callback` and `RunPeakAlgAll_Callback`) |
| `CW-03` | Low | Command Window Warning | [Main Classes/MainPDVData.m:76](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Main%20Classes/MainPDVData.m#L76) (`MainPDVData/PlotData`) | `Warning: Ignoring extra legend entries.` (repeated in `RunPeakAlg_Callback` and `RunPeakAlgAll_Callback`) |
| `CW-04` | High | Command Window Error (Non-`mainPDV` / Dependency Scan) | `Main Classes/MainPMTData.m` (line 276) | Syntax error (`Using ~ to ignore a value is not permitted in this context.`) triggered by `matlab.codetools.requiredFilesAndProducts('mainPDV.m')` |
| `CW-05` | High | Command Window Error (Launcher) | [launcher.m:104](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/launcher.m#L104) (`PMTbutton_Callback`) | `Unrecognized function or variable 'mainPMT'.` |
| `CW-06` | High | Command Window Error (Launcher) | [launcher.m:139](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/launcher.m#L139) (`iCMOSlauncher_Callback`) | `Unrecognized function or variable 'CMOS_Processor'.` |

---

## 2. Captured Screenshots Reference

| # | Capture Description | Screenshot Path |
| --- | --- | --- |
| 1 | Initial full-view of MATLAB Online showing `mainPDV` in default `~1368 × 777 px` viewport | [steps/10/media_0.png](file:///C:/Users/rishi/.gemini/antigravity/brain/06b12395-074c-4a35-adcf-c8bfa1bf7869/.system_generated/steps/10/media_0.png) |
| 2 | Wide-viewport (`2400 × 1500 px`) view showing entire `1370 × 859 px` `mainPDV` dialog alongside IDE & Command Window | [steps/139/media_0.png](file:///C:/Users/rishi/.gemini/antigravity/brain/06b12395-074c-4a35-adcf-c8bfa1bf7869/.system_generated/steps/139/media_0.png) |
| 3 | MATLAB Online workspace, Editor ([mainPDV.m](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/GUI/mainPDV.m)), and Command Window (latest prompt) | [steps/31/media_0.png](file:///C:/Users/rishi/.gemini/antigravity/brain/06b12395-074c-4a35-adcf-c8bfa1bf7869/.system_generated/steps/31/media_0.png) |
| 4 | Command Window scrolled to top (`addpath`, `launcher`, `Invalid file filter *Ch1.txt`, `PeakDet4` warning) | [steps/63/media_0.png](file:///C:/Users/rishi/.gemini/antigravity/brain/06b12395-074c-4a35-adcf-c8bfa1bf7869/.system_generated/steps/63/media_0.png) |
| 5 | Command Window showing `PeakFitData/PeakDet4` warning stack trace | [steps/54/media_0.png](file:///C:/Users/rishi/.gemini/antigravity/brain/06b12395-074c-4a35-adcf-c8bfa1bf7869/.system_generated/steps/54/media_0.png) |
| 6 | Command Window showing `legend` warning stack trace | [steps/41/media_0.png](file:///C:/Users/rishi/.gemini/antigravity/brain/06b12395-074c-4a35-adcf-c8bfa1bf7869/.system_generated/steps/41/media_0.png) |
| 7 | Command Window showing `launcher` callback error (`CMOS_Processor`) | [steps/122/media_0.png](file:///C:/Users/rishi/.gemini/antigravity/brain/06b12395-074c-4a35-adcf-c8bfa1bf7869/.system_generated/steps/122/media_0.png) |
| 8 | Final restored `mainPDV` viewport capture | [steps/204/media_0.png](file:///C:/Users/rishi/.gemini/antigravity/brain/06b12395-074c-4a35-adcf-c8bfa1bf7869/.system_generated/steps/204/media_0.png) |

Accompanying session recordings generated during inspection:
- [recording.mp4](file:///C:/Users/rishi/.gemini/antigravity/brain/06b12395-074c-4a35-adcf-c8bfa1bf7869/recording.mp4)
- [recording_2.mp4](file:///C:/Users/rishi/.gemini/antigravity/brain/06b12395-074c-4a35-adcf-c8bfa1bf7869/recording_2.mp4)
- [recording_3.mp4](file:///C:/Users/rishi/.gemini/antigravity/brain/06b12395-074c-4a35-adcf-c8bfa1bf7869/recording_3.mp4)
- [recording_4.mp4](file:///C:/Users/rishi/.gemini/antigravity/brain/06b12395-074c-4a35-adcf-c8bfa1bf7869/recording_4.mp4)

---

## 3. Detailed Visual & Layout Issues (`UI-01` – `UI-07`)

### `UI-01` — Critical Figure Sizing, Overflow & Internal Container Clipping
- **DOM / CSS Observation**:
  - The `mainPDV` dialog (`div#dialog_BE82DDA6`) is fixed at `width: 1370px; height: 859px; left: 0px; top: 0px; overflow: hidden;`.
  - Its inner figure client container (`div#dijit_layout_LayoutContainer_11`) is fixed at `1368 × 826 px` (`overflow: hidden`, no scrollbars).
- **Default Viewport Overflow (`~1368 × 777 px`)**:
  - In [steps/10/media_0.png](file:///C:/Users/rishi/.gemini/antigravity/brain/06b12395-074c-4a35-adcf-c8bfa1bf7869/.system_generated/steps/10/media_0.png), the dialog overflows the browser viewport by **82 px vertically** (`bottom: -82px`) and **2 px horizontally** (`right: -2px`).
- **Internal Clipping Confirmed in Wide Viewport (`2400 × 1500 px`)**:
  - Even when the browser viewport is expanded to `2400 × 1500 px` ([steps/139/media_0.png](file:///C:/Users/rishi/.gemini/antigravity/brain/06b12395-074c-4a35-adcf-c8bfa1bf7869/.system_generated/steps/139/media_0.png)), `mainPDV` stays locked at `1370 × 859 px` and its internal content remains severely clipped on the **top** and **right**.
  - Because MATLAB anchors GUIDE figure coordinates from the bottom-left `(0, 0)` and the `.fig` layout exceeds `1368 × 826 px`, the entire upper portion of the UI is pushed above the top edge of `div#dijit_layout_LayoutContainer_11` and the right-hand controls/axes extend beyond the right edge.

### `UI-02` — 7 Major Control Groups 100% Off-Screen & Unreachable
All of the following controls exist in the DOM inside `mainPDV`, but are completely invisible and unreachable outside the clipped top/right bounds of the figure container:
1. **Title label**: `"PDV Processing Tool"` (`32px`) — completely off-screen.
2. **Progress panel & bar**: `"Progress Indication"` panel and its embedded canvas/progress axes — completely off-screen.
3. **File / shot listbox**: Multiselect `listbox` (`351.4 × 278.3 px`, currently showing placeholder `"Listbox"`) — completely off-screen.
4. **`"Graphing"` panel and all child controls** — completely off-screen:
   - `"X_min"` label + edit box (`value="0"`, `84.8 × 45.1 px`)
   - `"X_max"` label + edit box (`value="1000"`, `84.8 × 45.1 px`)
   - `"Apply"` button
   - `"Time 0 at rise"` radio button (`224 × 31.8 px`)
5. **Window Correction controls** — completely off-screen:
   - `"Window Correction"` label
   - Combobox (`value="None"`, `211.4 × 28.5 px`)
   - `"Value"` label + static text `"1.00"` (`21.33px`)
6. **Data Action & SQL controls** — completely off-screen:
   - `"Average Selected"` button (`141.4 × 70.6 px`)
   - `"Send SELECTED data to SQL table"` button (`259 × 70.6 px`)
   - `"SQL Table List"` combobox (`256.2 × 22.5 px`)
7. **Tab header bar (`uitabgroup` tablist: `"Peak Alg."`, `"STFT"`, `"Calculations"`, height `22px`)**:
   - Completely cut off above the top border of the client area; users cannot see or click to switch to `"STFT"` or `"Calculations"`.

### `UI-03` — Partially Clipped / Sliced-Off Visible Labels & Plot Axes
- **`"Scope Offset (ns)"` label** (top of left column in `Peak Alg.` tab): The top ~20% of the characters (`S`, `c`, `O`, `f`, `f`, `(`, `)`) is horizontally sliced off right at the toolbar divider line ([steps/10/media_0.png](file:///C:/Users/rishi/.gemini/antigravity/brain/06b12395-074c-4a35-adcf-c8bfa1bf7869/.system_generated/steps/10/media_0.png), [steps/139/media_0.png](file:///C:/Users/rishi/.gemini/antigravity/brain/06b12395-074c-4a35-adcf-c8bfa1bf7869/.system_generated/steps/139/media_0.png)).
- **Upper plot axes (`WaveformAxis`, right side top)**:
  - **Top edge clipped**: Only y-ticks `0` through `0.5` are visible; the `0.5` tick label is sliced in half vertically, and `0.6`–`1.0` plus any axes title are completely cut off.
  - **Right edge clipped**: X-axis ends abruptly past `0.6` (`~0.68`); ticks `0.7`–`1.0` and the right portion of the plot are cut off past the right border of `mainPDV`.
- **Lower plot axes (`LineoutAxis`, right side bottom)**:
  - **Right edge clipped**: X-axis ends abruptly past `0.6` (`~0.68`); ticks `0.7`–`1.0` are cut off.
  - **Bottom edge clipped in default viewport (`steps/10/media_0.png`)**: The bottom `0` y-tick is half-clipped and all x-axis tick labels (`0`, `0.1`, …, `0.6`) and the bottom axis border are cut off below the browser viewport because the `859px` dialog overflows the `777px` viewport by `82px`.
  - **Minimal bottom margin in wide viewport (`steps/139/media_0.png`)**: Even when the full `859px` dialog is visible, tick labels `0`–`0.6` barely fit inside the dialog with virtually no room for an x-axis label.

### `UI-04` — Severe Dark-Theme Contrast / Readability Bug
- MATLAB Online R2026b runs in **Dark Theme** (`color-scheme: dark`, default inherited text color `rgb(217, 217, 217)` / `#d9d9d9`).
- Controls with hardcoded white backgrounds (`background-color: rgb(255, 255, 255)` / `#ffffff`, e.g., from `.fig` properties or `CreateFcn` setting `'BackgroundColor','white'`) inherit light-gray text (`rgb(217, 217, 217)`), resulting in an almost unreadable **~1.4:1 contrast ratio**:
  - **Visible controls affected**:
    - `"36.0"` display box under `"Scope Offset (ns)"` (`color: rgb(217, 217, 217)` on white)
    - `"5"` edit textbox under `"Threshold Value (x RMS)"` (`color: rgb(217, 217, 217)` on white)
    - `"Ch. 1"` combobox under `"Add/Remove Points"` (`color: rgb(217, 217, 217)` on `background-color: rgb(255, 255, 255)`)
  - **Off-screen controls also affected (verified via computed CSS)**:
    - File `listbox` (`background-color: rgb(255, 255, 255)`, `color: rgb(217, 217, 217)`)
    - `"None"` Window Correction combobox (`background-color: rgb(255, 255, 255)`, `color: rgb(217, 217, 217)`)
    - `"SQL Table List"` combobox (`background-color: rgb(255, 255, 255)`, `color: rgb(217, 217, 217)`)
    - `"0"` (`X_min`) and `"1000"` (`X_max`) edit inputs (`color: rgb(217, 217, 217)` inside white-background edit boxes)

### `UI-05` — Overlapping Controls & IDE Chrome Assessment
- **MATLAB Online floating taskbar overlap**: Because `mainPDV` occupies the full width and height of the default viewport, MATLAB Online's floating window-switcher taskbar overlaps the bottom-right corner of the lower plot ([steps/10/media_0.png](file:///C:/Users/rishi/.gemini/antigravity/brain/06b12395-074c-4a35-adcf-c8bfa1bf7869/.system_generated/steps/10/media_0.png)) or the top-right `mainPDV` Close (`×`) button ([steps/204/media_0.png](file:///C:/Users/rishi/.gemini/antigravity/brain/06b12395-074c-4a35-adcf-c8bfa1bf7869/.system_generated/steps/204/media_0.png)).
- **Internal `uicontrol` overlap check**: Within the visible `Peak Alg.` control region itself, no MATLAB `uicontrol` widgets directly overlap each other; the severe layout defects are container clipping/overflow (`UI-01`–`UI-03`) and control misalignment (`UI-06`).

### `UI-06` — Alignment & Sizing Inconsistencies (`Peak Alg.` Left Column)
- **Horizontal misalignment**: `"Scope Offset (ns)"`, `"Threshold Value (x RMS)"`, `"Add/Remove Points"`, `"Calculate Single"`, and `"Calculate All"` are centered horizontally in the left panel, whereas the `"36.0"` box (~160 px wide) and `"5"` box (`108.6 × 47.8 px`) are flush-left aligned and have mismatched widths.
- **Vertical misalignment in `"Add/Remove Points"` row**: The `"Ch. 1"` combobox (`130.2 × 28.5 px`) is top-aligned beside the much taller `"Add"` and `"Delete"` buttons (`96.6 × 49.8 px`), creating uneven vertical alignment across the row.

### `UI-07` — Typography & Hardcoded Primary Button Styling
- **Tiny button text & trailing newlines**:
  - `"Add"` and `"Delete"` render at `font-size: 10.67px` (`8pt`) inside large `96.6 × 49.8 px` dark buttons (compared to `21.33px` / `16pt` on surrounding labels and Calculate buttons), and their DOM text contains a trailing newline (`"Add\n"`, `"Delete\n"`).
  - Off-screen `"Average Selected"` (`141.4 × 70.6 px`) and `"Send SELECTED data to SQL table"` (`259 × 70.6 px`) buttons also render at `font-size: 10.67px`.
- **Hardcoded primary button colors**:
  - `"Calculate Single"` (`211.4 × 90 px`): pure blue background `rgb(0, 0, 255)` (`#0000ff`) with gold text `rgb(237, 176, 33)` (`#edb021`).
  - `"Calculate All"` (`211.4 × 90 px`): gold background `rgb(237, 176, 33)` (`#edb021`) with pure blue text `rgb(0, 0, 255)` (`#0000ff`).

---

## 4. Command Window Warnings & Errors (`CW-01` – `CW-06`)

The Command Window was inspected across the entire session history from top (`>> addpath(genpath(pwd));`) to bottom (`>> mainPDV`).
> **Note**: The three most recent `>> mainPDV` launches at the bottom of the Command Window ([steps/139/media_0.png](file:///C:/Users/rishi/.gemini/antigravity/brain/06b12395-074c-4a35-adcf-c8bfa1bf7869/.system_generated/steps/139/media_0.png)) produced **no** new errors or warnings on startup.

### `CW-01` — Warning: Invalid file filter (`*Ch1.txt`)
- **Screenshot**: [steps/63/media_0.png](file:///C:/Users/rishi/.gemini/antigravity/brain/06b12395-074c-4a35-adcf-c8bfa1bf7869/.system_generated/steps/63/media_0.png)
- **Occurrences**: Logged twice after `>> launcher` runs.
- **Verbatim output**:
```text
Warning: Invalid file filter *Ch1.txt
```
- **Local source**: [GUI/mainPDV.m:286](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/GUI/mainPDV.m#L286) (`[fnames,fpath] = uigetfile('*Ch1.txt','multiselect','on','Select PDV files');`).

### `CW-02` — Warning: Non-Integer Colon Index in `PeakFitData/PeakDet4`
- **Screenshots**: [steps/63/media_0.png](file:///C:/Users/rishi/.gemini/antigravity/brain/06b12395-074c-4a35-adcf-c8bfa1bf7869/.system_generated/steps/63/media_0.png), [steps/54/media_0.png](file:///C:/Users/rishi/.gemini/antigravity/brain/06b12395-074c-4a35-adcf-c8bfa1bf7869/.system_generated/steps/54/media_0.png)
- **Occurrences**: Repeated many times during `Calculate Single` and `Calculate All`.
- **Verbatim output (Call path A — via `RunPeakAlg_Callback`)**:
```text
Warning: Integer operands are required for colon operator when used as index. 
> In PeakFitData/PeakDet4 (line 58)
In PeakFitData (line 26)
In MainPDVData/PeakAlg (line 151)
In mainPDV>RunPeakAlg_Callback (line 243)
In gui_mainfcn (line 95)
In mainPDV (line 61)
In matlab.graphics.internal.figfile.FigFile/read>@(hObject,eventdata)mainPDV('RunPeakAlg_Callback',hObject,eventdata,guidata(hObject))
In matlab.ui.internal.controller.uicontrol/UIControlController/triggerActionEvent (line 92)
In matlab.ui.internal.controller.uicontrol/UIControlPushButtonController/handleEvent (line 29)
In matlab.ui.internal.controller.uicontrol.UIControlController>@(varargin)obj.handleEvent(varargin{:}) (line 87)
In viewmodel.internal.factory.ManagerFactoryProducer>@(src,event)callback(src,viewmodel.internal.factory.ManagerFactoryProducer.convertStructToEventData(event)) (line 76)
```
- **Call path B — via `RunPeakAlgAll_Callback`**: Same warning and stack with one additional frame between `RunPeakAlg_Callback` and `gui_mainfcn`:
```text
In mainPDV>RunPeakAlgAll_Callback (line 408)
```
  (callback `@(hObject,eventdata)mainPDV('RunPeakAlgAll_Callback',hObject,eventdata,guidata(hObject))`).
- **Local user-code locations**:
  - [Enum/PeakFitData.m:58](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Enum/PeakFitData.m#L58) (`x0-0.001*length(obj.ScopeTime):end`) and [Enum/PeakFitData.m:26](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Enum/PeakFitData.m#L26)
  - [Main Classes/MainPDVData.m:151](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Main%20Classes/MainPDVData.m#L151)
  - [GUI/mainPDV.m:243](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/GUI/mainPDV.m#L243), [GUI/mainPDV.m:408](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/GUI/mainPDV.m#L408), [GUI/mainPDV.m:61](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/GUI/mainPDV.m#L61)

### `CW-03` — Warning: Ignoring Extra Legend Entries in `MainPDVData/PlotData`
- **Screenshots**: [steps/41/media_0.png](file:///C:/Users/rishi/.gemini/antigravity/brain/06b12395-074c-4a35-adcf-c8bfa1bf7869/.system_generated/steps/41/media_0.png), [steps/139/media_0.png](file:///C:/Users/rishi/.gemini/antigravity/brain/06b12395-074c-4a35-adcf-c8bfa1bf7869/.system_generated/steps/139/media_0.png)
- **Occurrences**: Repeated multiple times during `Calculate Single` and `Calculate All`.
- **Verbatim output (Call path A — via `RunPeakAlg_Callback`)**:
```text
Warning: Ignoring extra legend entries. 
> In legend>process_inputs (line 517)
In legend>make_legend (line 233)
In legend (line 184)
In MainPDVData/PlotData (line 76)
In MainPDVData/PeakAlg (line 153)
In mainPDV>RunPeakAlg_Callback (line 243)
In gui_mainfcn (line 95)
In mainPDV (line 61)
In matlab.graphics.internal.figfile.FigFile/read>@(hObject,eventdata)mainPDV('RunPeakAlg_Callback',hObject,eventdata,guidata(hObject))
In matlab.ui.internal.controller.uicontrol/UIControlController/triggerActionEvent (line 92)
In matlab.ui.internal.controller.uicontrol/UIControlPushButtonController/handleEvent (line 29)
In matlab.ui.internal.controller.uicontrol.UIControlController>@(varargin)obj.handleEvent(varargin{:}) (line 87)
In viewmodel.internal.factory.ManagerFactoryProducer>@(src,event)callback(src,viewmodel.internal.factory.ManagerFactoryProducer.convertStructToEventData(event)) (line 76)
```
- **Call path B — via `RunPeakAlgAll_Callback`**: Same warning and stack with `In mainPDV>RunPeakAlgAll_Callback (line 408)`.
- **Local user-code locations**:
  - [Main Classes/MainPDVData.m:66-78](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Main%20Classes/MainPDVData.m#L66-L78) (`legend('Ch. 1','Ch. 2','Ch. 4')` on line 76 is called inside the per-channel `for` loop before all 3 series exist)
  - [Main Classes/MainPDVData.m:153](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/Main%20Classes/MainPDVData.m#L153)
  - [GUI/mainPDV.m:243](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/GUI/mainPDV.m#L243), [GUI/mainPDV.m:408](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/GUI/mainPDV.m#L408), [GUI/mainPDV.m:61](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/GUI/mainPDV.m#L61)

### `CW-04` — Error: Syntax Error in `MainPMTData.m` (via `requiredFilesAndProducts`)
- **Note**: PMT-class syntax error surfaced during dependency analysis of `mainPDV.m` (triggered by the `Send2PMT` → `mainPMT` → `MainPMTData` edge), not during `mainPDV` UI runtime.
- **Verbatim output**:
```text
Error using matlab.codetools.requiredFilesAndProducts (line 65)
MATLAB code '/MATLAB Drive/Repositories/DlottDataProcessing_py/Main Classes/MainPMTData.m' contains the following syntax error(s):
 Line 276 column 32 : Using ~ to ignore a value is not permitted in this context.
```

### `CW-05` — Error: Unrecognized Function `mainPMT` (via `launcher`)
- **Verbatim output**:
```text
Unrecognized function or variable 'mainPMT'.

Error in launcher>PMTbutton_Callback (line 104)
mainPMT();
^^^^^^^^^
Error in gui_mainfcn (line 95)
        feval(varargin{:});
        ^^^^^^^^^^^^^^^^^^
Error in launcher (line 42)
    gui_mainfcn(gui_State, varargin{:});
    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
Error in matlab.graphics.internal.figfile.FigFile/read>@(hObject,eventdata)launcher('PMTbutton_Callback',hObject,eventdata,guidata(hObject))

Error using matlab.ui.internal.controller.uicontrol.UIControlController/triggerActionEvent (line 92)
Error while evaluating UIControl Callback.
```
- **Local user-code locations**: [launcher.m:104](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/launcher.m#L104), [launcher.m:42](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/launcher.m#L42).

### `CW-06` — Error: Unrecognized Function `CMOS_Processor` (via `launcher`)
- **Screenshot**: [steps/122/media_0.png](file:///C:/Users/rishi/.gemini/antigravity/brain/06b12395-074c-4a35-adcf-c8bfa1bf7869/.system_generated/steps/122/media_0.png)
- **Verbatim output**:
```text
Unrecognized function or variable 'CMOS_Processor'.

Error in launcher>iCMOSlauncher_Callback (line 139)
CMOS_Processor();
^^^^^^^^^^^^^^^^
Error in gui_mainfcn (line 95)
        feval(varargin{:});
        ^^^^^^^^^^^^^^^^^^
Error in launcher (line 42)
    gui_mainfcn(gui_State, varargin{:});
    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
Error in matlab.graphics.internal.figfile.FigFile/read>@(hObject,eventdata)launcher('iCMOSlauncher_Callback',hObject,eventdata,guidata(hObject))

Error using matlab.ui.internal.controller.uicontrol.UIControlController/triggerActionEvent (line 92)
Error while evaluating UIControl Callback.
```
- **Local user-code locations**: [launcher.m:139](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/launcher.m#L139), [launcher.m:42](file:///c:/Users/rishi/Downloads/antigravity/PDV/DlottDataProcessing_py/launcher.m#L42).
