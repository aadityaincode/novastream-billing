# NovaStream Billing Service

Backend billing and subscription-lifecycle service for the NovaStream streaming
platform. Owns payment capture, plan renewals, subscription state, and renewal
notifications.

## Architecture

```
Client ──> POST /api/v1/subscriptions/renew
              │
              ├── PaymentService ────────> payment gateway (charge card)
              ├── SubscriptionService ───> subscriptions DB (activate plan)
              └── NotificationService ───> SMTP relay (confirmation email)
```

## Getting started

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

Then renew a subscription:

```bash
curl -X POST http://localhost:8000/api/v1/subscriptions/renew \
  -H "Content-Type: application/json" \
  -d '{"user_id": "USR-10442", "plan_code": "PREMIUM_MONTHLY", "payment_method_id": "PM-88123"}'
```

## Configuration

All settings are read from the environment (see `app/config.py`):

| Variable | Default | Description |
|---|---|---|
| `PAYMENT_GATEWAY_URL` | `https://gateway.strivepay.io/v2/charge` | Card processor endpoint |
| `DB_POOL_SIZE` | `10` | Connections in the `subscriptions-db` pool |
| `DB_ACQUIRE_TIMEOUT_MS` | `5000` | Max wait to acquire a pooled connection |
| `SMTP_RELAY_HOST` | `smtp-relay.internal.novastream.io` | Outbound mail relay |

## Project layout

```
app/
├── main.py                 # FastAPI app factory + request logging
├── config.py               # environment-backed settings
├── models.py               # request/response and domain models
├── exceptions.py           # service exception hierarchy
├── database.py             # subscriptions-db connection pool + query layer
├── logging_config.py       # shared log format
├── routers/
│   ├── subscriptions.py    # renewal + subscription lookup endpoints
│   └── health.py           # liveness probe
└── services/
    ├── payment_service.py       # gateway charge orchestration
    ├── subscription_service.py  # plan state transitions
    └── notification_service.py  # renewal confirmation emails
```

## Tests

```bash
pytest
```
