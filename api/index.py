"""
Vercel serverless entrypoint for the Logic Toolkit API.

Static UI is served from /public (synced from /web at build time).
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from logic_toolkit.web.app import create_app  # noqa: E402

# Frontend is on Vercel CDN (/public); this function only handles /api/*
app = create_app(serve_frontend=False)
