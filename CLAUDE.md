# Foodles Stock API - Senior Engineering Guide

## Architectural Standard: Vertical Hexagonal Slices
Each Django app in `apps/` represents a Bounded Context.
- **Domain**: Pure Python entities/logic. No `models.Model`.
- **Application**: Use Cases. Orchestrates repositories and domain logic.
- **Infrastructure**:
    - `models/`: Django Models & Repository implementations.
    - `api/`: DRF Views and Serializers.
    - `tasks/`: Celery task definitions (Infrastructure for async events).

## Stack & Tooling
- **Docker + Docker Compose**: The entire stack (API, Worker, Redis, RabbitMQ, Postgres) runs in containers. Nothing is installed locally — every command runs inside containers.
- **Makefile**: Single entry point for all commands. Supports both `docker-compose` (v1) and `docker compose` (v2) transparently.
- **Poetry**: Dependency management (`pyproject.toml` + `poetry.lock`). Installed inside the Docker image.
- **Ruff**: Linting, static analysis, and formatting (replaces flake8, isort, black).
- **mypy**: Static type checking with strict mode.

## Commands (via Makefile)

| Command | What it does |
|---|---|
| `make up` | Build & start the full stack |
| `make down` | Stop & remove containers |
| `make test` | Run all tests (unit + integration + API) |
| `make test-unit` | Run unit tests only (domain layer, no DB) |
| `make test-integration` | Run integration + API tests only (with DB) |
| `make migrate` | Apply Django migrations |
| `make loaddata` | Load initial fixtures |
| `make lint` | Run ruff check + mypy |
| `make fmt` | Run ruff format (auto-fix) |
| `make shell` | Open a Django shell inside the container |

The interviewer starts the project with `make up` and runs the full suite with `make test`.

## Data Model

```
Product
  id, name, sku (unique)

Location
  id, name, type (storage | website)

StockItem                          # One row per physical unit
  id, product (FK), location (FK)

Movement                           # Append-only ledger
  id, stock_item (FK), from_location (FK nullable), to_location (FK nullable)
  moved_by (FK User), moved_at (auto)
  # from=null → intake, to=null → disposal

Cart
  id, user (FK), created_at, expires_at

CartItem
  id, cart (FK), stock_item (FK unique)  # unique = one item reserved once

Purchase
  id, cart (FK), user (FK), purchased_at

PurchaseItem
  id, purchase (FK), stock_item (FK)

Refund
  id, purchase (FK), stock_item (FK), status (pending | completed | failed)
  requested_at, processed_at
  # Status tracking ensures idempotency — a second request for the same
  # purchase+stock_item pair is rejected if one already exists.
```

## Domain Rules
- **Immutability**: `Movements` are append-only. Never delete a movement.
- **Atomic Moves**: Moving an item from Loc A to Loc B and creating a Movement log must happen in one DB transaction.
- **Identity**: `StockItem` is one row per physical unit (not a counter) to support granular cart locking.
- **Validation**: A `StockItem` cannot be moved to its current location.
- **Cart TTL**: Carts expire after a configurable duration. A Celery beat task periodically releases expired cart reservations (removes `CartItem` rows and moves `StockItem` back to its source location).

## Auth
- Use `rest_framework.authentication.TokenAuthentication`.
- Two roles: **Operator** (warehouse: intake, move, dispose stock) and **Client** (e-commerce: browse, cart, purchase, request refund).
- Enforce role-based access via DRF permissions.

## Concurrency

| Operation | Mechanism | Why |
|---|---|---|
| Stock movement (intake, move, dispose) | `SELECT FOR UPDATE` on `StockItem` row inside a DB transaction | Single-DB, row-level lock is sufficient and simpler |
| Cart reservation | Redlock via `core.lock.DistributedLock` keyed on `stock_item:{id}` | Reservation spans multiple workers/requests; distributed lock prevents double-reserve |

## Refunds (Async)
- `finance.application.ProcessRefundUseCase` triggers `finance.infrastructure.tasks.refund_task`.
- The `Refund` model tracks status (`pending` → `completed` | `failed`) for idempotency.
- A second refund request for the same `(purchase, stock_item)` pair is rejected if one already exists.

## Repository Pattern
- Application layer only interacts with abstract interfaces (ABCs).
- Django Models are hidden behind Repository implementations in `infrastructure/models/`.

## Testing Strategy
- **Unit tests** (domain layer): Pure Python, no DB. Test entities and domain logic.
- **Integration tests** (application layer): Use `pytest` + DB. Test use cases with real repositories.
- **API tests** (infrastructure layer): Use DRF `APIClient`. Test endpoints, auth, and serialization.
- Use `factory_boy` for model factories. Use `pytest.mark.django_db` for tests that need the database.

## Fixtures
- Loaded via `make loaddata` (or automatically on `make up` via entrypoint).
- Fixture file: `fixtures/initial_warehouse.json`

Contents to generate:

| Model | Data |
|---|---|
| **Location** | `Website` (type=website), `Storage A`, `Storage B`, `Storage C` (type=storage) |
| **Product** | `Meal Box Classic` (SKU=MBC-001), `Meal Box Veggie` (SKU=MBV-001), `Snack Pack` (SKU=SNP-001) |
| **StockItem** | 3× Classic in Storage A, 2× Veggie in Storage B, 2× Snack in Storage C |
| **User** | `operator` (Operator role, token=`op-token-dev`), `client` (Client role, token=`cl-token-dev`) |

## Scaling
- **Horizontal**: API and Workers are stateless.
- **Cache**: Use `core.cache.cache_response` decorator for warehouse location lists.
