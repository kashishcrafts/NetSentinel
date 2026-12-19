# NetSentinel backend

FastAPI application serving the NetSentinel API. See the root README for the full project and [QUICKSTART.md](../QUICKSTART.md) for setup.

## Layout

```
api/         route modules
core/        config, database, security, rbac, middleware
models/      SQLAlchemy models
schemas/     Pydantic schemas
services/    business logic
ml/          feature extraction and anomaly detection
network/     packet and flow helpers
scripts/     seed data
tests/       pytest suite
```

## Running

From the repository root:

```bash
pip install -r requirements.txt
python init_db.py
python run.py
```

`run.py` adds the backend directory to the Python path and starts uvicorn on port 8001. The same app can be started with `uvicorn backend.main:app` from the repo root.

## Environment

Copy `.env.example` to `.env` and set `DATABASE_URL`, `SECRET_KEY`, and the admin credentials. All configuration is read through `core/config.py`, which loads `.env` if present.

## API surface

- `users`, `threats`, `alerts`, `reports`: the original routers, mounted at the top level (`/users`, `/threats`, `/alerts`, `/reports`).
- `enterprise`, `advanced`: the `/api/v1` surface for incidents, IOCs, threat intelligence, MITRE, detection, audit logs, settings, and WebSocket streams.

Interactive docs: `http://localhost:8001/docs`.

## Tests

```bash
pytest backend/tests -v
```

The tests expect a PostgreSQL database and create their own tables, mirroring the CI setup.
