# ovos-opendata-server
<!-- agent-hint
covers: what the server does, how to start it with Docker Compose, where the pages are
source: app/main.py, app/config.py, docker-compose.yml, scripts/entrypoint.sh, .env.example
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

ovos-opendata-server is a web service that collects the data that [OpenVoiceOS](https://github.com/OpenVoiceOS) devices send when their users opt in.
It stores intent matches, hotword recordings and speech-to-text (STT) recordings.
It gives a dashboard, a read API and CSV or JSON exports, for people who build open datasets.

A device uploads only when its `mycroft.conf` holds the address of a server.
[privacy.md](privacy.md) is the privacy policy, and [Connect a device](docs/connecting-devices.md) lists each field that a device sends.

A public instance is at [https://metrics.openvoiceos.pt](https://metrics.openvoiceos.pt).

![The dashboard shows three total counts, three doughnut charts, filters and a table of intent matches.](docs/img/dashboard-desktop.png)

## Start the server

The package is not on PyPI. Run the server from a source checkout, with Docker Compose.

```bash
git clone https://github.com/OpenVoiceOS/ovos-opendata-server
cd ovos-opendata-server
cp .env.example .env
sed -i 's/@localhost:5432/@ovos-opendata-db:5432/' .env
```

The `sed` line is necessary.
`.env.example` names `localhost` as the database host, but in the Compose network the host is `ovos-opendata-db`.

Change the database password in `.env` before the first start.
Use the same value in `DATABASE_URL` and `POSTGRES_PASSWORD`.

```bash
docker compose up --build -d
```

Make sure that the server answers:

```bash
curl http://localhost:8007/status
```

```json
{"status":"success"}
```

Send one test record. The server accepts uploads only with the `User-Agent` value `ovos-metrics`.

```bash
curl -X POST http://localhost:8007/intents \
  -H "User-Agent: ovos-metrics" \
  -F utterance="what time is it" \
  -F intent="query_time" \
  -F lang="en-US"
```

```json
{"status":"success"}
```

The dashboard is at `http://localhost:8007/`.

All settings are environment variables. [Self-hosting](docs/self-hosting.md) lists them.

## Documentation

| Page | What you get there |
| --- | --- |
| [Documentation index](docs/index.md) | All pages in reading order |
| [Getting started](docs/getting-started.md) | A first run, test data and a first query |
| [Connect a device](docs/connecting-devices.md) | The `mycroft.conf` keys and the fields that a device sends |
| [Self-hosting](docs/self-hosting.md) | Settings, access control, reverse proxy, migrations and backups |
| [API reference](docs/api-reference.md) | Each endpoint, field and status code |
| [Datasets](docs/datasets.md) | Exports, columns and audio downloads |
| [Dashboard](docs/dashboard.md) | The web page and its tabs |
| [Development](docs/development.md) | Source layout, tests and CI |
| [OVOS technical manual: privacy and security](https://openvoiceos.github.io/beta-technical-manual/privacy-security/) | What an OpenVoiceOS install sends over the network, open data uploads included |

## License

Apache License 2.0. See [LICENSE](LICENSE).

## Credits

[TigreGotico](https://tigregotico.pt) developed this project for OpenVoiceOS under the [ILENIA](https://proyectoilenia.es) project.

<img src="img.png" width="128" alt="ILENIA logo"/>

> This project was funded by the Ministerio para la Transformación Digital y de
> la Función Pública and Plan de Recuperación, Transformación y Resiliencia -
> Funded by EU – NextGenerationEU within the framework of the project
> [ILENIA](https://proyectoilenia.es) with reference 2022/TL22/00215337
