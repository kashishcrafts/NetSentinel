#!/usr/bin/env python3
"""Quick health check for the NetSentinel backend.

Imports the core modules and the FastAPI app, then prints a summary.
Exit code is non-zero if anything fails to import.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "backend"))

MODULES = [
    "core.config",
    "core.database",
    "core.security",
    "core.rbac",
    "core.auth_middleware",
    "core.exceptions",
    "models.user",
    "models.threat",
    "models.report",
    "models.extended",
    "schemas.user",
    "schemas.threat",
    "schemas.report",
    "schemas.extended",
    "services.user_service",
    "services.threat_service",
    "services.alert_service",
    "services.report_service",
    "services.audit_service",
    "services.incident_service",
    "services.ioc_service",
    "services.threat_intelligence_service",
    "services.settings_service",
    "ml.detection_engine",
    "network.sensor",
    "api.users",
    "api.threats",
    "api.alerts",
    "api.reports",
    "api.enterprise",
    "api.advanced",
]


def main() -> int:
    failures = 0
    for name in MODULES:
        try:
            __import__(name)
            print(f"ok    {name}")
        except Exception as exc:  # noqa: BLE001
            failures += 1
            print(f"FAIL  {name}: {exc}")

    try:
        from main import app
        print(f"ok    app ({len(app.routes)} routes registered)")
    except Exception as exc:  # noqa: BLE001
        failures += 1
        print(f"FAIL  app: {exc}")

    if failures:
        print(f"\n{failures} check(s) failed")
        return 1
    print("\nAll checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
