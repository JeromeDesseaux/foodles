# Foodles Stock API

Backend API for stock management, carts, orders, and refunds.

## Quick Start

```bash
make up
```

API runs on `http://localhost:8000`.

Docs:
- `http://localhost:8000/api/docs/`
- `http://localhost:8000/api/schema/`

Unit & integration testing :

```bash
make test
```

Manual Functional testing :

```bash
./scripts/test_api.sh
```

**Would not do this in a realworld project! I would [use Behave instead](https://behave.readthedocs.io/en/stable/)**

## Main Commands

- `make up` start full stack (web, postgres, redis, rabbitmq, worker, beat)
- `make down` stop stack
- `make test` run all tests
- `make lint` run ruff + mypy
- `make fmt` format and auto-fix

## Architecture Snapshot

- For the purpose of this test, I intentionnally kept it simple. At scale, I'd rather use hexagonal architecture 
with proper dependency injection & interfaces for a clean decoupled codebase
- This repo contains a working logic for this API. Scaling architecture is shown below
- Main contexts: `warehouse`, `cart`, `order`, `finance`.

Data model reference:
- [ER Diagram](./er_diagram.png)

Scaling reference:
- [Scaling Architecture](./scaling_architecture.png)

## Where We’re Going

- Keep business rules enforced at DB level (constraints + triggers) and in use-cases.
- Keep services stateless so API/workers scale horizontally.
- Use Redlock instead of DB level lock (horizontal scaling)
- Push async workloads (refund processing, scheduled cleanup) to worker/beat.
- Introduce clearer observability and reliability layers around queue, retries, and idempotency.
- Introduce hexagonal architecture to decouple from Django (maintenability) & testability
