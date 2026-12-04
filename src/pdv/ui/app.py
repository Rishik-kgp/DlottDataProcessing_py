"""Application entry point for launching the PDV desktop GUI."""

from __future__ import annotations

import sys
from collections.abc import Sequence

from PySide6.QtWidgets import QApplication

from pdv.ui.main_window import PDVMainWindow


def main(argv: Sequence[str] | None = None) -> int:
    """Launch the PySide6 + PyQtGraph PDV processing window.

    Parameters
    ----------
    argv : Sequence[str] | None, optional
        Command-line arguments passed to ``QApplication``. Defaults to
        ``sys.argv``.

    Returns
    -------
    int
        Qt application exit status code.
    """
    args = list(argv) if argv is not None else sys.argv
    app = QApplication(args)
    app.setApplicationName("Dlott PDV Processor")
    window = PDVMainWindow(auto_load_demo=True)
    window.show()
    return int(app.exec())


if __name__ == "__main__":
    raise SystemExit(main())
