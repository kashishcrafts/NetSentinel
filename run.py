#!/usr/bin/env python3
"""Start the NetSentinel API server."""

import os
import sys
import uvicorn
from pathlib import Path

# Make the backend package importable when running from the repo root.
backend_path = Path(__file__).resolve().parent / "backend"
sys.path.insert(0, str(backend_path))
os.chdir(backend_path)

if __name__ == "__main__":
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8001"))
    reload = os.getenv("RELOAD", "true").lower() == "true"
    log_level = os.getenv("LOG_LEVEL", "info")

    print(f"NetSentinel API starting on http://{host}:{port}")
    uvicorn.run("main:app", host=host, port=port, reload=reload, log_level=log_level)
