# API examples

The backend serves OpenAPI docs at `http://localhost:8001/docs` when running. The examples below use curl against the default local setup.

The base URL is `http://localhost:8001`.

## Getting a token

Almost every endpoint requires a Bearer token.

```bash
curl -X POST http://localhost:8001/users/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@netsentinel.io",
    "password": "admin123456"
  }'
```

The response includes `access_token`, `refresh_token`, and the user object. Store the access token and send it as:

```
Authorization: Bearer <access_token>
```

## Current user

```bash
curl http://localhost:8001/users/me \
  -H "Authorization: Bearer <access_token>"
```

## Alerts

List alerts, optionally filtered by status, priority, or severity:

```bash
curl "http://localhost:8001/api/v1/alerts?status=open&limit=10" \
  -H "Authorization: Bearer <access_token>"
```

Create an alert:

```bash
curl -X POST http://localhost:8001/api/v1/alerts \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "alert_type": "network_anomaly",
    "title": "Suspicious outbound connection",
    "message": "Unusual data transfer to external host",
    "priority": "high",
    "severity": "high",
    "anomaly_score": 0.85,
    "risk_score": 75,
    "confidence": 0.9,
    "source_ip": "192.168.1.50",
    "destination_ip": "203.0.113.45",
    "protocol": "HTTPS"
  }'
```

Escalate, assign, or resolve an alert:

```bash
curl -X POST http://localhost:8001/api/v1/alerts/1/escalate \
  -H "Authorization: Bearer <access_token>"

curl -X POST http://localhost:8001/api/v1/alerts/1/assign/2 \
  -H "Authorization: Bearer <access_token>"

curl -X POST http://localhost:8001/api/v1/alerts/1/resolve \
  -H "Authorization: Bearer <access_token>"
```

## Incidents

```bash
curl -X POST http://localhost:8001/api/v1/incidents \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Suspicious outbound connection",
    "description": "Investigating exfiltration candidate",
    "severity": "high",
    "risk_score": 75
  }'
```

## IOCs

Create and search indicators:

```bash
curl -X POST http://localhost:8001/api/v1/iocs \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "ioc_type": "ip",
    "value": "203.0.113.45",
    "description": "Reported C2 address",
    "risk_score": 80,
    "source": "manual",
    "tags": ["c2"]
  }'

curl "http://localhost:8001/api/v1/iocs/search?query=203.0.113.45" \
  -H "Authorization: Bearer <access_token>"
```

## Threat intelligence

```bash
curl -X POST http://localhost:8001/api/v1/threat-intelligence \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "threat_name": "Example C2 Tool",
    "severity": "high",
    "risk_score": 80,
    "mitre_techniques": ["T1071"],
    "mitre_tactics": ["TA0011"]
  }'
```

## Detection pipeline

Score a network flow:

```bash
curl -X POST http://localhost:8001/api/v1/detection/analyze-flow \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "source_ip": "192.168.1.50",
    "destination_ip": "203.0.113.45",
    "destination_port": 443,
    "protocol": "TCP",
    "packet_count": 10000,
    "bytes_sent": 5000000,
    "bytes_received": 200000,
    "duration": 300
  }'
```

## Audit logs

```bash
curl "http://localhost:8001/api/v1/audit-logs?limit=20" \
  -H "Authorization: Bearer <access_token>"
```

## WebSocket

Open a live threat stream with a token:

```bash
# token as a query parameter
wscat -c "ws://localhost:8001/ws/live-threats?token=<access_token>"
```

## Error shape

Errors follow FastAPI's `detail` convention. A missing or expired token returns 401, a missing permission returns 403, and validation failures return 422 with a structured `errors` list.
