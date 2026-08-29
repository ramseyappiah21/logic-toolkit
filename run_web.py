#!/usr/bin/env python3
"""Launch the Logic Toolkit website (FastAPI + Uvicorn)."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))


def main() -> None:
    import uvicorn

    print("Logic Toolkit Web → http://127.0.0.1:8000")
    print("Desktop app remains available via: python main.py")
    uvicorn.run(
        "logic_toolkit.web.app:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
        reload_dirs=[str(SRC), str(ROOT / "web")],
    )


if __name__ == "__main__":
    main()
