COMPOSE := $(shell command -v docker-compose 2>/dev/null || echo "docker compose")
RUN_RM := $(COMPOSE) run --rm --remove-orphans

.PHONY: up down test test-unit test-integration lint fmt migrate loaddata shell collectstatic

up:
	$(COMPOSE) up --build -d

down:
	$(COMPOSE) down

test:
	$(RUN_RM) web pytest

test-unit:
	$(RUN_RM) web pytest -m unit

test-integration:
	$(RUN_RM) web pytest -m integration

lint:
	$(RUN_RM) web sh -c "ruff check . && mypy apps/"

fmt:
	$(RUN_RM) web sh -c "ruff format . && ruff check --fix ."

migrate:
	$(RUN_RM) web python manage.py migrate

loaddata:
	$(RUN_RM) web python manage.py loaddata fixtures/initial_warehouse.json

shell:
	$(RUN_RM) web python manage.py shell

collectstatic:
	$(RUN_RM) web python manage.py collectstatic --noinput
