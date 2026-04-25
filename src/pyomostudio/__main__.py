"""Entry point for PyomoStudio.

IMPORTANT: MPLBACKEND must be set before any matplotlib import.
"""
import os
import sys

# Must be before any pyomostudio import that may touch matplotlib
os.environ.setdefault("MPLBACKEND", "QtAgg")


def main() -> None:
    from pyomostudio.app import PyomoStudioApp
    from pyomostudio.main_window import MainWindow

    app = PyomoStudioApp(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
