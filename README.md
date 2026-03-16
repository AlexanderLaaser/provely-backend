# Provely Backend

REST API for professional profile and experience management. Built with FastAPI, async SQLAlchemy, and OIDC-based authentication via Keycloak.

## Stack

| Layer           | Technology                  |
| --------------- | --------------------------- |
| Framework       | FastAPI (Python 3.12)       |
| Database        | PostgreSQL + asyncpg        |
| ORM             | SQLAlchemy 2.0 (async)      |
| Migrations      | Alembic                     |
| Auth            | Keycloak (OIDC / RS256 JWT) |
| Package manager | uv                          |

## Local Development

**Prerequisites:** Docker, Python 3.12, [uv](https://docs.astral.sh/uv/)

```bash
# 1. Start PostgreSQL (port 5433) and Keycloak (port 8080)
docker-compose up -d

# 2. Install dependencies
uv sync

# 3. Copy and configure environment
cp .env.example .env

# 4. Apply database migrations
alembic upgrade head

# 5. Start the server
uv run uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

API docs available at `http://localhost:8000/docs` (non-production only).

## Environment Variables

| Variable          | Example                                                              | Description                                            |
| ----------------- | -------------------------------------------------------------------- | ------------------------------------------------------ |
| `DATABASE_URL`    | `postgresql+asyncpg://provely:provely@localhost:5433/provely`        | Async PostgreSQL connection string                     |
| `OIDC_JWKS_URI`   | `http://localhost:8080/realms/provely/protocol/openid-connect/certs` | Keycloak JWKS endpoint                                 |
| `OIDC_ISSUER`     | `http://localhost:8080/realms/provely`                               | Expected JWT issuer                                    |
| `OIDC_AUDIENCE`   | `provely-frontend`                                                   | Expected JWT audience                                  |
| `ENVIRONMENT`     | `development`                                                        | Set to `production` to disable API docs                |
| `CORS_ORIGINS`    | `["http://localhost:3000"]`                                          | Allowed CORS origins (JSON array)                      |
| `DB_SSL`          | `false`                                                              | Enable SSL for Azure PostgreSQL (`true` in production) |
| `DB_POOL_SIZE`    | `5`                                                                  | SQLAlchemy connection pool size per pod                |
| `DB_MAX_OVERFLOW` | `10`                                                                 | Max connections above pool size                        |
| `DB_POOL_TIMEOUT` | `30`                                                                 | Seconds to wait for a connection                       |
| `DB_POOL_RECYCLE` | `1800`                                                               | Recycle connections after N seconds                    |

## API

All routes are prefixed with `/api/v1`. Authentication requires a valid Bearer JWT in the `Authorization` header.

### Health

| Method | Path            | Auth | Description                          |
| ------ | --------------- | ---- | ------------------------------------ |
| `GET`  | `/health/live`  | No   | Liveness — process is running        |
| `GET`  | `/health/ready` | No   | Readiness — DB connection is healthy |

### Profiles

| Method | Path           | Auth | Description                                                          |
| ------ | -------------- | ---- | -------------------------------------------------------------------- |
| `GET`  | `/profiles/me` | Yes  | Get own profile                                                      |
| `PUT`  | `/profiles/me` | Yes  | Update own profile (`username`, `firstname`, `lastname`, `headline`) |

### Experiences

| Method   | Path                | Auth | Description                                       |
| -------- | ------------------- | ---- | ------------------------------------------------- |
| `GET`    | `/experiences`      | Yes  | List all experiences for current user             |
| `POST`   | `/experiences`      | Yes  | Create experience with skills (20/min rate limit) |
| `PUT`    | `/experiences/{id}` | Yes  | Update experience (skills replaced wholesale)     |
| `DELETE` | `/experiences/{id}` | Yes  | Delete experience and its skills                  |

## Database Migrations

```bash
# Generate migration from model changes
alembic revision --autogenerate -m "description"

# Apply
alembic upgrade head

# Rollback one step
alembic downgrade -1
```

## Testing

```bash
pytest                        # all tests
pytest tests/profiles/        # specific module
pytest -k "test_name"         # single test
```

## Linting

```bash
ruff check .                  # check
ruff check --fix .            # auto-fix
```

## Docker

```bash
docker build -t provely-backend .
docker run -p 8000:8000 --env-file .env provely-backend
```

## Project Structure

```
src/
├── main.py            # App factory, middleware, router registration
├── config.py          # Settings via pydantic-settings
├── database.py        # Async SQLAlchemy engine and session
├── limiter.py         # slowapi rate limiter instance
├── auth/              # JWT validation, JWKS caching, user claims
├── profiles/          # Profile model, CRUD, GET/PUT /me
├── experiences/       # Experience + Skill models, full CRUD
└── health/            # Liveness and readiness endpoints
```

## Adding a New Module

1. Create `src/{module}/` with `models.py`, `schemas.py`, `service.py`, `router.py`, `dependencies.py`, `exceptions.py`, `__init__.py`
2. Register the router in `src/main.py`
3. Import the model in `alembic/env.py`
4. Generate a migration: `alembic revision --autogenerate -m "add {module} table"`
