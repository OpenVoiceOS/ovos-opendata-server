# Development
<!-- agent-hint
covers: source layout, run from source, tests, migrations, the steps to add a field, and CI
source: app/, migrations/, test/conftest.py, pyproject.toml, .github/workflows/
generated: no
verify: python3 docs/check_examples.py
see: self-hosting.md, api-reference.md
-->

This page is for people who change the server.

## Layout

| Path | Content |
| --- | --- |
| `app/main.py` | The FastAPI application, table creation at start and `/status` |
| `app/config.py` | Settings from the environment |
| `app/database.py` | SQLAlchemy engine and sessions |
| `app/models.py` | The `Intent`, `WakeWord` and `Utterance` tables |
| `app/schemas.py` | Response schemas |
| `app/security.py` | API key check, WAV check and rate limiter |
| `app/routers/data_intake.py` | The upload endpoints |
| `app/routers/query.py` | The list endpoints |
| `app/routers/audio.py` | The audio endpoints |
| `app/routers/export.py` | The export endpoints |
| `app/routers/dashboard.py` | The statistics and the dashboard page |
| `app/templates/dashboard.html` | The page of the dashboard |
| `app/static/` | Style sheet, script and Chart.js |
| `migrations/` | Alembic environment and revisions |
| `scripts/` | The container entrypoint and the data upload scripts |
| `test/` | The pytest suite |

The package declares no entry points and no console scripts.

## Run from source

```bash
uv venv
uv pip install --python .venv/bin/python -e ".[dev]"
.venv/bin/uvicorn app.main:app --reload
```

## Tests

Run the tests from the root of the repository:

```bash
.venv/bin/pytest test -v
.venv/bin/python -m pytest test --cov=app --cov-report=term-missing
```

The first form is what `build-tests.yml` runs, and the second form is what `coverage.yml` runs.
The tests use an SQLite file, so they need no database server.
`test/conftest.py` sets `DATABASE_URL` and `MAX_AUDIO_SIZE_MB=1` before it imports the application.
It replaces the `get_db` dependency and empties the tables after each test.

| File | What it tests |
| --- | --- |
| `test_config.py` | Settings, and import without `DATABASE_URL` |
| `test_intake.py` | Upload endpoints |
| `test_security.py` | API key, WAV check and rate limit |
| `test_query.py` | List endpoints and filters |
| `test_export.py` | CSV and JSON exports |
| `test_audio.py` | Audio endpoints |
| `test_dashboard_stats.py` | Statistics, dashboard page, redirects and `/status` |
| `test_migrations.py` | Upgrade, downgrade and a database without an Alembic version |

## Migrations

The models and the latest migration must describe the same schema.
After a change of `app/models.py`, make a revision.
Use a separate, empty database, because `alembic upgrade head` fails on a database that the server created.

```bash
DATABASE_URL=sqlite:///./revision.db .venv/bin/alembic upgrade head
DATABASE_URL=sqlite:///./revision.db .venv/bin/alembic revision --autogenerate -m "describe the change"
rm revision.db
```

Read the generated file before you commit it.

## Add a field to a record

1. Add the column in `app/models.py`.
2. Add the field to the record in `app/schemas.py`.
3. Accept the form field in `app/routers/data_intake.py`.
4. Put the field in the record in `app/routers/query.py`.
5. Put the field in the CSV rows and the JSON objects in `app/routers/export.py`.
6. Make a migration.
7. Add a test, and update [API reference](api-reference.md) and [Datasets](datasets.md).

## CI

Each workflow runs for pull requests to `dev` and for pushes to `dev`, except `publish-docker.yml`.

| Workflow | What it does |
| --- | --- |
| `build-tests.yml` | Builds the package, installs it with the `dev` extra and runs `test/` |
| `coverage.yml` | Measures the coverage of `app` with a minimum of 85 percent |
| `lint.yml` | Runs the shared lint workflow of `OpenVoiceOS/gh-automations` |
| `license-check.yml` | Examines the licenses of the dependencies. `psycopg2-binary` is excluded, because the server only uses it as a library |
| `pip-audit.yml` | Looks for known vulnerabilities in the dependencies |
| `publish-docker.yml` | On a `v*` tag or a manual run, builds an amd64 and arm64 image and pushes it to `ghcr.io/openvoiceos/ovos-opendata-server` |

---
[← Prev](dashboard.md) · [Home](index.md)
