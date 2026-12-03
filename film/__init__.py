"""The film package.

Importing any ``film`` module makes the pinned library importable: ``vendor/library`` inside the repository, or the
directory named by ``FILM_LIBRARY_DIR``. ``shim`` holds the resvg-backed ``cairosvg`` module (see its docstring).
"""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIB = Path(os.environ.get("FILM_LIBRARY_DIR", ROOT / "vendor" / "library"))
for _sub in ("src", "shim"):
    _p = str(LIB / _sub)
    if (LIB / _sub).is_dir() and _p not in sys.path:
        sys.path.insert(0, _p)
