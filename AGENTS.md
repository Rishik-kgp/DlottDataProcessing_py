# Project Rules — DlottDataProcessing (MATLAB to Python Port)

## Pre-Porting & Architecture Reference

- Always read `docs/CODEBASE_INVENTORY.md` before porting any MATLAB routines (`.m` / `.fig`) to Python or drafting/updating `ARCHITECTURE.md`.
- Use `docs/CODEBASE_INVENTORY.md` as the authoritative reference for file classifications (`Pure Math/DSP`, `GUI/Callback`, `I/O & Utility`, `Mixed (Tangled)`), core PDV algorithm locations, shared GUI state, and MATLAB toolbox-to-Python equivalents when planning or implementing refactors.
