# Architecture

NetSentinel is a standard three tier web app with a small machine learning sidecar. This page describes the parts and how data moves between them.

## The big picture

```
+---------------------------+
| React + TypeScript frontend |
| (Vite, Tailwind, Recharts) |
+-------------+-------------+
              | HTTP / WebSocket
+-------------v-------------+
| FastAPI backend            |
| api/ -> services/ -> models |
+-------------+-------------+
              | SQLAlchemy
+-------------v-------------+
| PostgreSQL                 |
+---------------------------+
```

The backend is a normal FastAPI application. Middleware adds security headers and reads the JWT when present. Route handlers are thin: they validate input through Pydantic schemas, call a service, and log the action to the audit trail.

## Backend layers

- `api/`. Route modules. `users`, `threats`, `alerts`, and `reports` are the original top level routers. `enterprise` and `advanced` add the `/api/v1` surface: incidents, IOCs, threat intelligence, MITRE, detection, audit logs, and the WebSocket streams. Keeping both was a pragmatic choice; a cleanup would fold the original four into the `/api/v1` prefix.
- `core/`. Configuration, the engine and session factory, JWT and bcrypt helpers, the RBAC permission matrix, and two middleware classes.
- `services/`. Business logic. Each service owns its queries and mutations and commits its own transaction.
- `models/` and `schemas/`. SQLAlchemy models and Pydantic schemas. The models mirror the JSON columns the data needs, for example alert metadata.
- `ml/` and `network/`. Feature extraction, the anomaly detection pipeline, and packet/flow helpers. These are self contained and do not depend on the web layer.

## Authentication and authorization

Login issues two JWTs: a short lived access token and a longer lived refresh token. The refresh token is bound to the user row through a JTI, and logout revokes it.

Every protected route depends on `get_current_user`, which decodes the access token, loads the user, and rejects missing or expired tokens. Endpoints then check a permission through `require_permission` or a role through `require_role`. Superadmin bypasses the permission matrix; everyone else is checked against the role to permission table in `core/rbac.py`.

A middleware also populates `request.state` with the user id when a valid token is present, which is how the audit logging helpers know who acted.

## The audit trail

Almost every write path calls `AuditService.log_from_user`. The audit row stores the actor, the action name, the entity type and id, old and new values when useful, plus the client IP and user agent from the request. There is an API to page through these logs with filters.

## The detection pipeline

The endpoint at `POST /api/v1/detection/analyze-flow` runs a flow through three steps:

1. Feature extraction. A flow becomes a small vector: packet count, bytes in each direction, duration, request rate, protocol, port anomaly, and byte ratio.
2. Anomaly scoring. An Isolation Forest model, wrapped in a scaler pipeline, produces a score.
3. Risk and explanation. A weighted score combines the anomaly score with reputation and port signals into a 0 to 100 risk score, plus a short text explanation.

The model is not pretrained in this repo. Until you fit one, the engine returns a low default score. See the detection section in the README for the honest caveats.

## Real time updates

Two WebSocket endpoints keep dashboards live:

- `/ws/live-threats` emits the open critical alerts every few seconds.
- `/ws/live-incidents` emits the active incident count.

Both require a Bearer token, sent as a header or query parameter. They poll the database on an interval; that is simple and fine for a demo, but a production SOC would push events instead of polling.

## Deployment layout

Docker Compose defines four services: `postgres`, `redis`, `backend`, and `frontend`. Nginx serves the built frontend and proxies `/api/` and `/ws/` to the backend.

Redis is installed and healthy in the compose file, but no application code reads from it yet. It is scaffolding for future caching and rate limiting, not a current dependency. The same is true of the Kafka variables in `.env.example`.

## Known structural debt

- Two API surfaces with overlapping concepts, as noted above.
- Schema is created with `Base.metadata.create_all` on startup instead of migrations. Fine for a personal project, wrong for a team.
- The refresh token model supports one active session per user.
- Network flow capture is in memory only. There is no packet capture loop running by default.
