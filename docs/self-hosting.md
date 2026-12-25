# Self-hosting
<!-- agent-hint
covers: settings, Compose setup, access control, rate limit, reverse proxy, migrations, backups and upgrades
source: app/config.py, app/security.py, app/database.py, migrations/env.py, docker-compose.yml, Dockerfile, scripts/entrypoint.sh
generated: no
verify: python3 docs/check_examples.py
see: getting-started.md, api-reference.md
-->

This page is for the operator of a server.

## Settings

The server reads these environment variables. It also reads a `.env` file in the working directory.

| Variable | Default | Effect |
| --- | --- | --- |
| `DATABASE_URL` | `sqlite:///./ovos_opendata.db` | Database address. Use PostgreSQL for a server that devices upload to |
| `MAX_AUDIO_SIZE_MB` | `10` | Largest audio file that an upload can hold |
| `API_KEY` | not set | When set, each upload must hold the same value in the `X-API-Key` header |
| `RATE_LIMIT` | `60/minute` | Upload limit for each client address on each upload endpoint, in the limit syntax of [slowapi](https://github.com/laurentS/slowapi) |
| `DASHBOARD_CACHE_TTL` | `60` | Seconds that the server keeps the dashboard statistics in memory |

## Docker Compose

[docker-compose.yml](../docker-compose.yml) builds the API image and runs a PostgreSQL container.
It publishes the API on port 8007 of the host. The database data is in `~/.local/share/ovos-opendata`.

```bash
cp .env.example .env
```

Both containers read `.env`. Set these values:

```ini
DATABASE_URL=postgresql://ovos:CHANGE_ME@ovos-opendata-db:5432/ovos_metrics
POSTGRES_USER=ovos
POSTGRES_PASSWORD=CHANGE_ME
POSTGRES_DB=ovos_metrics
```

The database host is the Compose service name `ovos-opendata-db`, not `localhost`.

```bash
docker compose up --build -d
```

## Access control

| Check | Applies to | Result of a failure |
| --- | --- | --- |
| `User-Agent` is `ovos-metrics` | Uploads | Status 404 |
| `X-API-Key` matches `API_KEY`, when `API_KEY` is set | Uploads | Status 401 |
| The client address is below `RATE_LIMIT` on this endpoint | Uploads | Status 429 |
| The audio starts with a RIFF/WAVE header | Audio uploads | Status 400 |
| The audio is not larger than `MAX_AUDIO_SIZE_MB` | Audio uploads | Status 413 |

The `User-Agent` check is not access control, because the value is public.
Use `API_KEY` for a private server.
`ovos-dinkum-listener` sends the key, and `ovos-core` does not.
Thus a server with `API_KEY` gets no intent matches from `ovos-core`.

The dashboard, the read API, the audio and the exports have no authentication.
To limit who can read the data, add access rules in a reverse proxy.

The server keeps the rate limit counts and the statistics cache in the memory of each process.

## Reverse proxy and TLS

The application does not set up TLS. Put a reverse proxy in front of it.

This is a Caddy configuration:

```text
metrics.example.com {
    reverse_proxy localhost:8007
}
```

This is an nginx configuration:

```nginx
server {
    listen 443 ssl;
    server_name metrics.example.com;

    ssl_certificate     /etc/letsencrypt/live/metrics.example.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/metrics.example.com/privkey.pem;

    client_max_body_size 20m;

    location / {
        proxy_pass http://127.0.0.1:8007;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Keep `client_max_body_size` above `MAX_AUDIO_SIZE_MB`. Otherwise nginx refuses large uploads.

The application uses the `X-Forwarded-For` header only when the connection comes from an address that uvicorn trusts.
By default, uvicorn trusts only loopback addresses.
With Docker Compose, the server sees a proxy on the host at the gateway address of the Compose network.
Then all devices share one rate limit on each endpoint.
To prevent this, set `FORWARDED_ALLOW_IPS` in `.env` to that gateway address, then run `docker compose up -d`.
This command prints the address:

```bash
docker inspect -f '{{range .NetworkSettings.Networks}}{{.Gateway}}{{end}}' ovos-opendata-api
```

## Database migrations

The Docker image runs `alembic upgrade head` each time that the container starts.
A database that has the `intents` table but no Alembic version gets the version of the first migration before the upgrade.

The application also creates missing tables when it starts. It does not add missing columns.
Without Docker, [run the server from source](development.md#run-from-source), and run this command before the first start:

```bash
.venv/bin/alembic upgrade head
```

A database that the installed version of the application created has all columns and no Alembic version.
On such a database, `alembic upgrade head` fails, because the migrations add columns that exist.
Record the version without a schema change:

```bash
.venv/bin/alembic stamp head
```

Do not run this command on a database that an earlier version created.
It records the version and does not add the missing columns.

## Backups

The database holds all records, the audio included.

```bash
docker exec ovos-opendata-db pg_dump -U ovos ovos_metrics | gzip > backup.sql.gz
```

To restore into an empty database:

```bash
gunzip -c backup.sql.gz | docker exec -i ovos-opendata-db psql -U ovos ovos_metrics
```

The server does not delete old records. Monitor the disk space.

## Upgrade

Make a backup, then run:

```bash
git pull
docker compose up --build -d
```

---
[← Prev](connecting-devices.md) · [Home](index.md) · [Next →](api-reference.md)
