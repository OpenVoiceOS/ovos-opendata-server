# API reference
<!-- agent-hint
covers: each endpoint, upload field, filter, record field, limit and status code
source: app/main.py, app/routers/, app/schemas.py, app/security.py, app/models.py
generated: no
verify: python3 docs/check_examples.py
see: datasets.md, self-hosting.md
-->

This page lists the HTTP interface of the server.
The examples use `https://metrics.openvoiceos.pt`. For your own server, use its address.
A running server also gives an interactive reference at `/docs`.

## Endpoints

| Method | Path | Result |
| --- | --- | --- |
| POST | `/intents` | Store an intent match |
| POST | `/wake_word` | Store a hotword recording |
| POST | `/stt` | Store an STT recording |
| GET | `/intents` | List intent matches |
| GET | `/wake_words` | List hotword recordings |
| GET | `/utterances` | List STT recordings |
| GET | `/wake_words/{record_id}/audio` | Audio of one hotword record |
| GET | `/utterances/{record_id}/audio` | Audio of one STT record |
| GET | `/intents/export` | Intent matches as CSV or JSON |
| GET | `/wake_words/export` | Hotword records as CSV or JSON |
| GET | `/utterances/export` | STT records as CSV or JSON |
| GET | `/dashboard/stats` | Statistics in JSON |
| GET | `/dashboard` | Redirect to `/dashboard/stats` |
| GET | `/dashboard/` | Redirect to `/dashboard/stats` |
| GET | `/` | The dashboard page |
| GET | `/status` | `{"status":"success"}` |

## Uploads

Each upload is a form request. A successful upload returns `{"status":"success"}`.

| Header | Necessary | Value |
| --- | --- | --- |
| `User-Agent` | Yes | `ovos-metrics`, in any letter case |
| `X-API-Key` | When the server sets `API_KEY` | The value of `API_KEY` |

The server stores each language tag in lowercase, without spaces at the ends.

### POST /intents

| Field | Required | Meaning |
| --- | --- | --- |
| `utterance` | yes | The text of the utterance |
| `intent` | yes | The name of the matched intent |
| `lang` | yes | Language tag |
| `match_data` | no | Data of the match, stored as the text that arrives |
| `pipeline` | no | Intent pipeline entries with `\|` between them |
| `core_version` | no | Version of `ovos-core` on the device |
| `session_default` | no | `true` when the session is the default session, `false` when it is not. The server stores each other value as unknown |

```bash
curl -X POST https://metrics.openvoiceos.pt/intents \
  -H "User-Agent: ovos-metrics" \
  -F utterance="what time is it" \
  -F intent="query_time" \
  -F lang="en-us" \
  -F pipeline="adapt_high|padatious_high" \
  -F session_default="true"
```

### POST /wake_word

| Field | Required | Meaning |
| --- | --- | --- |
| `name` | yes | The hotword |
| `audio` | yes | WAV file |
| `model` | no | Model of the hotword engine |
| `lang` | no | Language tag |
| `plugin` | no | Hotword plugin |
| `plugin_config` | no | Configuration of the plugin |

```bash
curl -X POST https://metrics.openvoiceos.pt/wake_word \
  -H "User-Agent: ovos-metrics" \
  -F name="hey mycroft" \
  -F lang="en-us" \
  -F plugin="ovos-ww-plugin-precise-lite" \
  -F audio=@wakeword.wav
```

### POST /stt

| Field | Required | Meaning |
| --- | --- | --- |
| `transcript` | yes | The text that the STT engine gave |
| `lang` | yes | Language tag |
| `audio` | yes | WAV file |
| `model` | no | STT model |
| `plugin` | no | STT plugin |
| `plugin_config` | no | Configuration of the plugin |

```bash
curl -X POST https://metrics.openvoiceos.pt/stt \
  -H "User-Agent: ovos-metrics" \
  -F transcript="turn on the lights" \
  -F lang="en-us" \
  -F plugin="ovos-stt-plugin-server" \
  -F audio=@utterance.wav
```

The server examines only the header of the WAV file: `RIFF` at the start and `WAVE` at byte 8.
One megabyte of `MAX_AUDIO_SIZE_MB` is 1048576 bytes.

## Status codes

| Code | Meaning |
| --- | --- |
| 200 | Success |
| 307 | Redirect from `/dashboard` |
| 400 | The audio is not a WAV file |
| 401 | `X-API-Key` is missing or wrong |
| 404 | An upload with a wrong `User-Agent`, or no audio record with this identifier |
| 413 | The audio is larger than `MAX_AUDIO_SIZE_MB` |
| 422 | A required field is missing, or a parameter has a value that is not permitted |
| 429 | The client address is above `RATE_LIMIT` on this endpoint |

## Lists

`GET /intents`, `GET /wake_words` and `GET /utterances` return records from the newest to the oldest.
They take `page` and `limit` in addition to the filters.

### Filters

| Path | Filters |
| --- | --- |
| `/intents` | `lang`, `intent`, `date_from`, `date_to` |
| `/wake_words` | `name`, `model`, `plugin`, `lang` |
| `/utterances` | `lang`, `model`, `plugin` |
| `/intents/export` | `lang`, `intent`, `date_from`, `date_to` |
| `/wake_words/export` | `name`, `model`, `plugin`, `lang` |
| `/utterances/export` | `lang`, `model`, `plugin` |

The `lang` filter ignores letter case. The other text filters need the exact value.
`date_from` and `date_to` take an ISO 8601 date and time, and both limits are inclusive.
To include a full day, give its last microsecond in `date_to`, for example `2026-01-31T23:59:59.999999`.

### Limits

| Limit | Value |
| --- | --- |
| Default `limit` of a list | 50 |
| Largest `limit` of a list | 500 |
| Rows in one export | 100000 |

```bash
curl "https://metrics.openvoiceos.pt/intents?lang=en-us&page=1&limit=20"
curl "https://metrics.openvoiceos.pt/wake_words?name=hey+mycroft&limit=10"
curl "https://metrics.openvoiceos.pt/utterances?lang=pt-pt"
```

### Response

A list response holds `items`, `total`, `page`, `limit` and `pages`.

### Record fields

| Record | Fields |
| --- | --- |
| `IntentRecord` | `id`, `intent`, `language`, `utterance`, `pipeline`, `core_version`, `session_default`, `created_at` |
| `WakeWordRecord` | `id`, `wake_word`, `model`, `plugin`, `language`, `created_at` |
| `UtteranceRecord` | `id`, `model`, `plugin`, `language`, `created_at` |

`created_at` is the database time, without a time zone.
The STT list has no transcript. Use the export for the transcripts.
No endpoint returns `match_data` or `plugin_config`.

## Audio

Each audio endpoint returns the stored file as `audio/wav`.

```bash
curl -o sample.wav "https://metrics.openvoiceos.pt/wake_words/42/audio"
```

## Exports

Each export takes `format=csv`, the default, or `format=json`.
The response is a file attachment. [Datasets](datasets.md) lists the columns.
An export stops at the row limit, and the response does not say that it stopped.
The order of the rows in an export is not fixed.

```bash
curl -o intents.csv "https://metrics.openvoiceos.pt/intents/export?format=csv&lang=en-us"
curl -o wake_words.json "https://metrics.openvoiceos.pt/wake_words/export?format=json"
```

## Statistics

`GET /dashboard/stats` returns counts. The server keeps them for `DASHBOARD_CACHE_TTL` seconds.

### Stats fields

| Field | Content |
| --- | --- |
| `total_intents` | Number of intent records |
| `total_wake_words` | Number of hotword records |
| `total_utterances` | Number of STT records |
| `intent_distribution` | Intent records for each intent name |
| `language_distribution` | Intent records for each language |
| `wake_word_distribution` | Hotword records for each name |
| `session_distribution` | Intent records with `session_default` `true`, `false` or `unknown` |

---
[← Prev](self-hosting.md) · [Home](index.md) · [Next →](datasets.md)
