# Python FastAPI Event Platform

A portfolio-ready event processing platform built with Python, FastAPI, PostgreSQL, Redis, RabbitMQ, Docker, and async consumers.

## Features

- Event publishing API
- Event store
- Event versioning
- Idempotency keys
- RabbitMQ topic exchange
- Retry queue
- Dead-letter queue
- Event replay endpoint
- Consumer processing history
- Redis deduplication
- PostgreSQL persistence
- Swagger/OpenAPI
- Docker Compose
- Unit tests
- GitHub Actions CI

## Quick Start

```bash
cp .env.example .env
docker compose up --build
```

Open:

- Swagger: http://localhost:8000/docs
- RabbitMQ UI: http://localhost:15672

RabbitMQ login:

```text
guest / guest
```

## Publish Event

```bash
curl -X POST http://localhost:8000/api/v1/events   -H "Content-Type: application/json"   -H "Idempotency-Key: event-1001"   -d '{
    "event_type":"order.created",
    "version":1,
    "aggregate_id":"order-100",
    "payload":{"amount":2500,"currency":"INR"}
  }'
```

## Replay Event

```bash
curl -X POST http://localhost:8000/api/v1/events/<EVENT_ID>/replay
```

## Notes

This repository demonstrates enterprise event-driven patterns. Add schema registry, outbox pattern, observability, and stronger delivery guarantees before production use.

## License

MIT
