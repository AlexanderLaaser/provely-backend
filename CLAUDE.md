# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Setup
docker-compose up -d          # Start PostgreSQL (port 5433) + Keycloak (port 8080)
uv sync                       # Install all dependencies (including dev)
alembic upgrade head          # Apply migrations

# Run
uv run uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

# Lint
ruff check .                  # Check
ruff check --fix .            # Auto-fix

# Test
pytest                        # Run all tests
pytest tests/profiles/        # Run specific module tests
pytest -k "test_name"         # Run single test

# Migrations
alembic revision --autogenerate -m "description"   # Generate migration from model changes
alembic upgrade head          # Apply
alembic downgrade -1          # Rollback one
```

## Architecture

FastAPI REST API for professional profile/experience management. Auth is OIDC-based (Keycloak) with RS256 JWT validation and 1-hour JWKS caching.

**Request flow:**

1. Bearer token extracted → `get_current_user()` validates JWT against OIDC JWKS
2. `get_or_create_profile()` upserts profile from JWT claims (auto-provision on first login)
3. Route dependencies (`valid_profile`, `valid_owned_experience`) enforce existence/ownership
4. Services execute async DB operations via SQLAlchemy

**Module layout** (`src/`):

- `main.py` — App factory, middleware stack (security headers → CORS → slowapi), router registration at `/api/v1/*`
- `config.py` — `Settings` via pydantic-settings (reads `.env`): `DATABASE_URL`, `OIDC_*`, `CORS_ORIGINS`, `ENVIRONMENT`
- `database.py` — Async SQLAlchemy engine + `get_session()` FastAPI dependency
- `auth/` — JWKS fetching/caching, JWT validation, `UserClaims` schema, `get_current_user` dependency
- `profiles/` — `Profile` model (keyed by OIDC `sub`), CRUD service, `GET/PUT /me` endpoints
- `experiences/` — `Experience` + `Skill` models (one-to-many with cascade delete), full CRUD; skills are replaced wholesale on update
- `health/` — `GET /health` only

**Data model:**

- `profiles.sub` is the OIDC subject (unique) — all ownership is tied to this
- `experiences.user_id → profiles.id` (cascade delete)
- `skills.experience_id → experiences.id` (cascade delete)
- Skills have no independent lifecycle — always created/deleted with their parent experience

## Code Conventions

From `.cursor/rules/FastAPI.mdc` (applied to all files):

- **RORO pattern**: functions receive objects, return objects
- **Error handling**: guard clauses at function start, happy path last — no nested ifs
- Use `async def` for all I/O-bound routes and services
- Prefer FastAPI `lifespan` context managers over `@app.on_event`
- Type hints on all function signatures; Pydantic models for all request/response shapes
- File/directory names: lowercase with underscores

## Key Env Vars

| Var             | Example                                                              |
| --------------- | -------------------------------------------------------------------- |
| `DATABASE_URL`  | `postgresql+asyncpg://provely:provely@localhost:5433/provely`        |
| `OIDC_JWKS_URI` | `http://localhost:8080/realms/provely/protocol/openid-connect/certs` |
| `OIDC_ISSUER`   | `http://localhost:8080/realms/provely`                               |
| `OIDC_AUDIENCE` | `provely-frontend`                                                   |
| `CORS_ORIGINS`  | `["http://localhost:3000"]`                                          |

## Adding a New Module

1. Create `src/{module}/` with `models.py`, `schemas.py`, `service.py`, `router.py`, `dependencies.py`, `exceptions.py`, `__init__.py`
2. Register router in `src/main.py`
3. Import models in `alembic/env.py` for autogenerate support
4. Run `alembic revision --autogenerate -m "add {module} table"`
