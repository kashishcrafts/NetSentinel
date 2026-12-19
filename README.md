# NetSentinel

A Security Operations Center (SOC) platform that combines a React frontend, a FastAPI backend, PostgreSQL, and a small anomaly detection pipeline. It gives a security analyst one place to watch alerts, run incidents, track indicators of compromise (IOCs), map activity to the MITRE ATT&CK framework, and keep an audit trail of what happened.

This is a personal project. I built it to learn what it actually takes to put a full stack together: auth, role based access, real time updates, a bit of machine learning, and enough tooling to run the thing outside of a laptop.

## What it does

The platform is split into a few working areas:

- Dashboard. A live overview of threats, alerts, and reports.
- Alerts and incidents. Create, assign, escalate, and resolve alerts. Track incidents from discovery to closure.
- Threat intelligence. Manage IOCs, keep a threat library, and map threats to MITRE ATT&CK tactics and techniques.
- Threat hunting. Search by IP, domain, or file hash against recorded network flows and IOCs.
- Detection API. A scikit-learn pipeline scores a network flow and returns an anomaly score, risk score, and a short human readable explanation.
- Audit log. Every state changing action is recorded with who did it, from where, and what changed.
- Role based access. Five roles, from superadmin down to read only viewer. All of this is enforced server side, not just hidden in the UI.
- Real time updates. WebSocket streams push open critical alerts and active incident counts to connected clients.

## Why the stack

I chose each piece because it is boring in the good sense.

- FastAPI gives you typed request models, automatic OpenAPI docs, and dependency injection without ceremony.
- React and TypeScript keep the frontend predictable as it grows. The UI is intentionally plain: Tailwind classes, a few shared components, no state library. A SOC tool should be fast to load, not clever.
- PostgreSQL is the obvious home for relational data with foreign keys. I used SQLAlchemy so the models read clearly, and I let it create the schema on startup rather than adding a migration tool before the schema stopped changing.
- The detection engine is small on purpose. Isolation Forest over a handful of flow features. It is a starting point for learning, not a finished detection product. A real SOC would feed this with labeled data and tune thresholds.

## Repo layout

```
backend/                 FastAPI application
  api/                  route modules (users, threats, alerts, reports, enterprise, advanced)
  core/                 config, database, security, rbac, audit helpers
  models/               SQLAlchemy models
  schemas/              Pydantic request/response models
  services/             business logic
  ml/                   feature extraction and anomaly detection
  network/              packet normalization and flow aggregation helpers
  scripts/              seed data
frontend/               React + TypeScript app (Vite)
.github/workflows/       CI for backend and frontend
```

## Getting started

Two paths, both documented in [QUICKSTART.md](QUICKSTART.md):

1. Docker Compose runs PostgreSQL, Redis, backend, and frontend together.
2. Local development runs the backend and frontend directly against a database of your choice.

You will need Python 3.11 or later, Node.js 20 or later, and either Docker or your own PostgreSQL instance.

The default admin account is only meant for a first login. Change the password before you point anything real at it:

```
email: admin@netsentinel.io
password: admin123456
```

## Environment variables

Copy `.env.example` to `.env` and adjust. The important ones:

| Variable | Purpose |
| --- | --- |
| `DATABASE_URL` | SQLAlchemy connection string for PostgreSQL |
| `SECRET_KEY` | Key used to sign JWTs. Set a long random value outside development |
| `ADMIN_EMAIL`, `ADMIN_PASSWORD` | Credentials for the bootstrap admin account |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access token lifetime |

## API

When the backend is running, interactive docs are at `http://localhost:8001/docs`. Some highlights:

- `POST /users/login` returns access and refresh tokens.
- `GET /users/me` returns the current user.
- `GET /api/v1/alerts` lists alerts with filters for status, priority, and severity.
- `POST /api/v1/incidents` opens a new incident.
- `GET /api/v1/iocs/search?query=...` searches indicators.
- `POST /api/v1/detection/analyze-flow` runs a flow through the detection pipeline.
- `WS /ws/live-threats` streams open critical alerts.

See [API_EXAMPLES.md](API_EXAMPLES.md) for working curl examples.

## What I would do differently

This project taught me what to prioritize next time.

- Schema creation on startup is convenient but wrong for a team. The first refactor I would make is real migrations with Alembic.
- The refresh token is stored as a single JTI column on the user row. That works for a single session per user but does not scale to many devices. A token table is the better shape.
- The network sensor normalizes packets and aggregates flows in memory. It is a clean model of the idea, but it is not a production capture tool. Scapy integration is the natural next step.
- The anomaly model is never trained on real data in this repo. It returns a default low score until a model is fitted, so treat the detection endpoint as an illustration.

## Testing

Backend tests live in `backend/tests`. They use pytest and run against a PostgreSQL database, mirroring the CI setup.

```bash
pytest backend/tests -v
```

The frontend is type checked and built with Vite. There is no frontend test suite yet, which is a gap I want to close.

## License

MIT. See the LICENSE file if one is present; if not, treat the code as MIT licensed.
