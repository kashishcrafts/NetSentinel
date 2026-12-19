# Deployment

This page covers running NetSentinel outside of a laptop. The Docker Compose setup is the reference path, and the Nginx config in the repo is what the frontend container runs behind.

## The containerized stack

`docker compose` builds four services:

| Service | Image base | Runs |
| --- | --- | --- |
| postgres | postgres:15-alpine | database |
| redis | redis:7-alpine | cache scaffold, not yet used by app code |
| backend | python:3.11-slim + uvicorn | API on port 8001 |
| frontend | node:20 build stage, then nginx | static app on port 80 |

The frontend image builds with Vite and copies the static output into Nginx, which proxies `/api/` and `/ws/` to the backend service.

## Production checklist

1. Environment. Do not copy `.env.example` blindly. Generate a real `SECRET_KEY`, set a strong admin password, and use a dedicated database user with a strong password.
2. TLS. Put the stack behind a reverse proxy that terminates TLS. The Nginx config in the repo assumes plain HTTP and is meant as a starting point.
3. Database. Back up PostgreSQL. The compose file names a volume `postgres_data`; back that up too. Run `pg_dump` on a schedule.
4. Credentials. Change the default admin password immediately after first login. The seed script exists for demos, not for production.
5. Health checks. `GET /health` returns `{"status":"healthy","database":"connected"}` after touching the database. Wire it into your orchestrator or monitoring.
6. Limit exposure. The API listens on all interfaces by default. In production, run it on localhost behind the proxy, or restrict the published port.

## Deploying with Docker Compose

```bash
docker compose -f docker-compose.yml up -d --build
docker compose exec backend python init_db.py
```

The same compose file is used for local development. For a server, prefer a separate compose override that pins images and sets production secrets via the environment.

## Running the backend standalone

If you are not using the frontend container, run the API directly:

```bash
pip install -r requirements.txt
export DATABASE_URL="postgresql://user:pass@host:5432/netsentinel_db"
export SECRET_KEY="$(openssl rand -hex 32)"
python init_db.py
uvicorn backend.main:app --host 127.0.0.1 --port 8001
```

Note the app is designed to run with `backend` on the Python path, which `run.py` handles for you. `uvicorn backend.main:app` also works from the repository root.

## What I would change before trusting it in production

- Move from `create_all` to Alembic migrations. The schema will change, and you want ordered, reviewable changes.
- Add real observability. The app logs to stdout, which is container friendly, but there is no structured logging or metrics exporter wired up yet.
- Wire Redis in or remove it. Right now it adds a container without adding behavior.
- Put the frontend behind a CDN or use the Nginx config with a real domain and TLS certificates.
