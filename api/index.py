"""Vercel serverless entrypoint for the Udyam Setu FastAPI backend."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
BACKEND_DIR = ROOT_DIR / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.main import app  # noqa: E402
from app.services.demo_seed import ensure_database_initialized  # noqa: E402

ensure_database_initialized()
