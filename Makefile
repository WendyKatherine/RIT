.PHONY: setup up down run migrate test check fix lint format format-check mypy deploy-check secret

## Primera vez: dependencias, .env, Postgres y migraciones
setup:
	uv sync
	@test -f .env || cp .env.example .env
	$(MAKE) up
	uv run python manage.py migrate

## Postgres arriba y esperando el healthcheck (max 30 s)
up:
	docker compose up -d postgres
	@i=0; until docker compose exec -T postgres pg_isready -U rit -d rit_website >/dev/null 2>&1; do \
		i=$$((i+1)); \
		if [ $$i -ge 30 ]; then echo "Postgres no respondio en 30s"; exit 1; fi; \
		sleep 1; \
	done
	@echo "Postgres listo en localhost:5433"

## Detiene la base; los datos quedan en el volumen
down:
	docker compose stop postgres

## Servidor de desarrollo con autoreload
run: up
	uv run python manage.py runserver

## Migraciones (levanta la base primero)
migrate: up
	uv run python manage.py migrate

## Tests (levanta la base primero)
test: up
	uv run pytest

## Calidad: todo en uno (lo mismo que corre en CI)
check: lint format-check mypy test

## Audit de settings de produccion (usa el .env local)
deploy-check:
	DJANGO_SETTINGS_MODULE=config.settings.ci_check uv run python manage.py check --deploy --fail-level WARNING

## Genera una SECRET_KEY para pegar en .env
secret:
	uv run python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"

## Lint
lint:
	uv run ruff check .

## Formato
format:
	uv run ruff format .

format-check:
	uv run ruff format --check .

## Auto-fix de lint + formato
fix:
	uv run ruff check --fix .
	uv run ruff format .

## Tipos
mypy:
	uv run mypy .
