"""
00_config.py
Runnable entry point for the project configuration.

All constants and helpers live in ``config.py`` (a digit-leading module name
cannot be imported, so downstream scripts do ``from config import ...``). This
file just prints the configuration summary and checks the raw files are present:

    python src/00_config.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from config import _summary  # noqa: E402

if __name__ == "__main__":
    print(_summary())
