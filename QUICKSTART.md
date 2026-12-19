# Quick start

Two ways to run NetSentinel. Docker Compose is the fastest path and spins up everything including PostgreSQL. Local development gives you faster reloads and a setup closer to a normal IDE workflow.

## Prerequisites

- Docker and Docker Compose, for the all in one path
- Python 3.11 or later, and Node.js 20 or later, for local development
- 4 GB of free RAM is comfortable for the Docker path

## Option 1: Docker Compose

```bash
git clone https://github.com/kashishcrafts/NetSentinel.git
cd NetSentinel
cp .env.example .env
docker compose up -d
```

Give the services a minute to start and run health checks. Then:

```bash
# Initialize tables and create the default admin
docker compose exec backend python init_db.py

# Optional: load demo users, threats, alerts, and incidents
docker compose exec backend python scripts/seed_data.py
```

Where things live:

| Service | Address |
| --- | --- |
| Frontend | http://localhost |
| Backend API | http://localhost:8001 |
| API docs | http://localhost:8001/docs |
| PostgreSQL | localhost:5432 |

Default login: `admin@netsentinel.io` / `admin123456`.

Stop everything with `docker compose down`. Add `-v` to also drop the database volume.

## Option 2: Local development

### Backend

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Point `DATABASE_URL` in `.env` at your PostgreSQL instance, then:

```bash
python init_db.py
python run.py
```

The API serves on `http://localhost:8001`, docs at `http://localhost:8001/docs`.

### Frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

The Vite dev server runs on `http://localhost:4173` and proxies API calls to the backend on port 8001.

## Verify it works

```bash
curl http://localhost:8001/health
# {"status":"healthy","database":"connected"}

curl -X POST http://localhost:8001/users/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@netsentinel.io","password":"admin123456"}'
```

## Common problems

- PostgreSQL refuses connections. Check the `DATABASE_URL` in `.env` and that the server is actually running. In Docker, `docker compose ps` should show postgres healthy.
- The frontend shows network errors. The backend must be on port 8001. If you moved it, update the `baseURL` in `frontend/src/services/api.ts`.
- `pip install` fails on an old pinned package. You are probably on a very new Python. Use 3.11 or 3.12, or bump the affected pin.
