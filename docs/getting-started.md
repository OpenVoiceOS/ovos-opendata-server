# Getting started
<!-- agent-hint
covers: first run with Docker Compose, a test record, a first query and the scripts that load test data
source: docker-compose.yml, .env.example, scripts/entrypoint.sh, scripts/populate_db.py, scripts/populate_ww.py, scripts/populate_utt.py
generated: no
verify: python3 docs/check_examples.py
see: self-hosting.md, api-reference.md
-->

This page takes you from a clone of the repository to a server that holds test data.

## Run the server

You need Docker and Docker Compose.

```bash
git clone https://github.com/OpenVoiceOS/ovos-opendata-server
cd ovos-opendata-server
cp .env.example .env
sed -i 's/@localhost:5432/@ovos-opendata-db:5432/' .env
```

Change the database password in `.env` before the first start.
Use the same value in `DATABASE_URL` and `POSTGRES_PASSWORD`.

```bash
docker compose up --build -d
```

Compose builds the API image and starts a PostgreSQL container.
The API container runs `alembic upgrade head`, then starts the server.
On the first start, the database can be slower than the API.
Then the migration fails, and Docker starts the API container again.

```bash
curl http://localhost:8007/status
```

```json
{"status":"success"}
```

## Send a record and read it back

```bash
curl -X POST http://localhost:8007/intents \
  -H "User-Agent: ovos-metrics" \
  -F utterance="what time is it" \
  -F intent="query_time" \
  -F lang="en-US"
```

The server stores the language tag in lowercase. Query it:

```bash
curl "http://localhost:8007/intents?lang=en-us&limit=5"
```

## Load test data

The `scripts/` directory holds three scripts that upload data.
Each script sends to port 8000 of `localhost`.
For a Compose setup, change `API_URL` at the top of the script to port 8007.
The scripts send no API key, so use them with `API_KEY` unset.

| Script | What it sends | Source of the data |
| --- | --- | --- |
| `populate_db.py` | 50 intent matches | Random choices from lists in the script |
| `populate_ww.py` | Wake word recordings | The Hugging Face dataset `Jarbas/ovos-community-dataset` |
| `populate_utt.py` | STT recordings | The Hugging Face dataset `Jarbas/VocativesEuropeanPortuguese` |

```bash
uv venv
uv pip install --python .venv/bin/python requests
.venv/bin/python scripts/populate_db.py
```

The two audio scripts need more packages.
`datasets` 4 and later decode audio with `torchcodec` and PyTorch, so the commands keep `datasets` below version 4.
These `datasets` versions fail on Python 3.14, so the commands select Python 3.13.

```bash
uv run --no-project --python 3.13 --with requests --with "datasets[audio]<4" scripts/populate_ww.py
uv run --no-project --python 3.13 --with requests --with "datasets[audio]<4" scripts/populate_utt.py
```

Each audio script stops at the first upload that the server refuses.
The default rate limit is 60 uploads each minute from one address to one endpoint.
For an import, set a higher `RATE_LIMIT` in `.env`, then run `docker compose up -d` again.

## Look at the data

Open `http://localhost:8007/` in a browser. [Dashboard](dashboard.md) tells you what the page shows.

## Stop the server

```bash
docker compose down
```

---
[Home](index.md) · [Next →](connecting-devices.md)
