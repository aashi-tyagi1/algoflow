.PHONY: dev stop migrate seed test lint fmt clean

# ── Dev Environment ─────────────────────────────────────────────
dev:
	docker compose up --build

stop:
	docker compose down

logs:
	docker compose logs -f backend

# ── Database ────────────────────────────────────────────────────
migrate:
	cd backend && alembic upgrade head

migrate-create:
	cd backend && alembic revision --autogenerate -m "$(name)"

migrate-down:
	cd backend && alembic downgrade -1

seed:
	cd backend && python -m app.scripts.seed_db

# ── Backend ─────────────────────────────────────────────────────
backend-dev:
	cd backend && uvicorn app.main:app --reload --port 8000

backend-install:
	cd backend && pip install -r requirements.txt

test-backend:
	cd backend && pytest app/tests/ -v --tb=short

lint-backend:
	cd backend && ruff check app/ && mypy app/

fmt-backend:
	cd backend && ruff format app/

# ── Frontend ────────────────────────────────────────────────────
frontend-dev:
	cd frontend && npm run dev

frontend-install:
	cd frontend && npm install

test-frontend:
	cd frontend && npm run test

lint-frontend:
	cd frontend && npm run lint

# ── Utilities ───────────────────────────────────────────────────
clean:
	docker compose down -v --remove-orphans
	find . -type d -name __pycache__ | xargs rm -rf
	find . -type d -name .pytest_cache | xargs rm -rf

# ── Setup (first time) ──────────────────────────────────────────
setup:
	cp -n .env.example .env || true
	make backend-install
	make frontend-install
	docker compose up -d postgres redis
	sleep 3
	make migrate
	make seed
	@echo "\n✅ AlgoFlow setup complete. Run 'make dev' to start all services."
