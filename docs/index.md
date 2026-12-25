# ovos-opendata-server documentation
<!-- agent-hint
covers: reading order of the pages and a run from source with SQLite
source: app/main.py, app/config.py, app/database.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: ../README.md
-->

Collect the data that OpenVoiceOS devices send, and give it back as open datasets.

![The dashboard shows three total counts, three doughnut charts, filters and a table of intent matches.](img/dashboard-desktop.png)

## Quickstart without Docker

With no settings, the server stores its data in the SQLite file `ovos_opendata.db` in the working directory.

```bash
git clone https://github.com/OpenVoiceOS/ovos-opendata-server
cd ovos-opendata-server
uv venv
uv pip install --python .venv/bin/python -e .
.venv/bin/uvicorn app.main:app
```

The dashboard is at `http://localhost:8000/`.
For a Docker Compose setup with PostgreSQL, see the [README](../README.md#start-the-server).

## Pages

| Page | What you get there |
| --- | --- |
| [Getting started](getting-started.md) | A first run, test data and a first query |
| [Connect a device](connecting-devices.md) | The `mycroft.conf` keys and the fields that a device sends |
| [Self-hosting](self-hosting.md) | Settings, access control, reverse proxy, migrations and backups |
| [API reference](api-reference.md) | Each endpoint, field and status code |
| [Datasets](datasets.md) | Exports, columns and audio downloads |
| [Dashboard](dashboard.md) | The web page and its tabs |
| [Development](development.md) | Source layout, tests and CI |
