# ovos-opendata-server

A FastAPI service that stores the intent matches, hotword recordings and STT recordings that OpenVoiceOS devices send when their users opt in.
It gives a dashboard, a read API and CSV or JSON exports.

## Map

| Path | Content |
| --- | --- |
| `app/main.py` | Application, table creation at start, `/status` |
| `app/config.py` | Settings (`DATABASE_URL`, `MAX_AUDIO_SIZE_MB`, `API_KEY`, `RATE_LIMIT`, `DASHBOARD_CACHE_TTL`) |
| `app/models.py` | ORM tables `intents`, `wake_words`, `stt` |
| `app/security.py` | API key, WAV check, rate limiter |
| `app/routers/` | Upload, list, audio, export and dashboard endpoints |
| `app/templates/`, `app/static/` | Dashboard page, style sheet, script and Chart.js |
| `migrations/` | Alembic revisions |
| `scripts/` | Container entrypoint and data upload scripts |
| `test/` | pytest suite |
| `docs/` | Pages. `docs/index.md` gives the order, `docs/check_examples.py` compares them with the source |

## Commands

Run from the root of the repository.

```bash
uv venv
uv pip install --python .venv/bin/python -e ".[dev]"
.venv/bin/pytest test -v                                                    # build-tests.yml
.venv/bin/python -m pytest test --cov=app --cov-report=term-missing         # coverage.yml, minimum 85 percent
uvx ruff check .                                                            # lint.yml
python3 docs/check_examples.py                                              # pages against the source
```

The tests use SQLite. `test/conftest.py` sets `DATABASE_URL` before it imports the application.

## Rules that tests and workflows enforce

- `import app.main` succeeds without `DATABASE_URL` (`test_config.py`).
- An upload with a `User-Agent` other than `ovos-metrics` gets 404 (`test_intake.py`, `test_security.py`).
- `alembic upgrade head` creates each model table, and `downgrade base` removes them (`test_migrations.py`).
- `alembic upgrade head` works on a database that has the tables of the first revision and no Alembic version (`test_migrations.py`).
- The dashboard loads no script from `cdn.jsdelivr` and has no `onclick` attribute (`test_dashboard_stats.py`).
- The dashboard page keeps its element ids, ARIA roles and the link to `privacy.md` (`test_dashboard_stats.py`).
- `psycopg2-binary` is the one dependency that the license check excludes (`license-check.yml`).

## Branches

Pull requests go to `dev`. The workflows run on `dev`, except `publish-docker.yml`, which runs on a `v*` tag or a manual run.
