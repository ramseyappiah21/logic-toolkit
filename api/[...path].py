"""
Catch-all Vercel route so /api/truth-table, /api/health, etc. hit FastAPI.

Vercel maps /api/* → this file and passes the full URL path to the ASGI app.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from logic_toolkit.web.app import create_app  # noqa: E402

app = create_app(serve_frontend=False)
