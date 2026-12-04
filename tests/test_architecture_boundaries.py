"""AST checks enforcing unidirectional layer boundaries across src/pdv/."""

from __future__ import annotations

import ast
from pathlib import Path

SRC_ROOT = Path(__file__).resolve().parents[1] / "src" / "pdv"

_FORBIDDEN_DSP = {
    "PySide6",
    "PyQt6",
    "PyQt5",
    "pyqtgraph",
    "matplotlib",
    "tkinter",
    "h5py",
    "yaml",
    "pdv.ui",
    "pdv.io",
    "pdv.pipeline",
}
_FORBIDDEN_NON_UI = {
    "PySide6",
    "PyQt6",
    "PyQt5",
    "pyqtgraph",
    "matplotlib",
    "tkinter",
    "pdv.ui",
}


def _imported_roots(py_file: Path) -> set[str]:
    tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
    modules: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                modules.add(alias.name)
                modules.add(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom) and node.module is not None:
            modules.add(node.module)
            parts = node.module.split(".")
            modules.add(parts[0])
            if len(parts) >= 2:
                modules.add(f"{parts[0]}.{parts[1]}")
    return modules


def test_dsp_layer_has_zero_ui_or_io_imports() -> None:
    """Verify ``src/pdv/dsp/`` contains no UI, I/O, or upper-layer imports."""
    dsp_files = sorted((SRC_ROOT / "dsp").rglob("*.py"))
    assert dsp_files, "Expected Python modules in src/pdv/dsp/"
    for py_file in dsp_files:
        imports = _imported_roots(py_file)
        violations = sorted(imports & _FORBIDDEN_DSP)
        assert not violations, f"{py_file.name} has forbidden imports: {violations}"


def test_io_and_pipeline_layers_have_zero_ui_imports() -> None:
    """Verify ``src/pdv/io/`` and ``src/pdv/pipeline/`` do not import UI libs."""
    for layer in ("io", "pipeline"):
        for py_file in sorted((SRC_ROOT / layer).rglob("*.py")):
            imports = _imported_roots(py_file)
            violations = sorted(imports & _FORBIDDEN_NON_UI)
            assert not violations, (
                f"{py_file.name} has forbidden UI imports: {violations}"
            )


def test_all_src_modules_use_future_annotations() -> None:
    """Verify all modules under ``src/pdv/`` enable future annotations."""
    for py_file in sorted(SRC_ROOT.rglob("*.py")):
        if py_file.name == "__init__.py" and py_file.parent == SRC_ROOT:
            continue
        text = py_file.read_text(encoding="utf-8")
        assert "from __future__ import annotations" in text, (
            f"{py_file} missing 'from __future__ import annotations'"
        )
