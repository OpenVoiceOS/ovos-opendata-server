# Datasets
<!-- agent-hint
covers: exports, export columns, audio downloads and what to know before you train on the data
source: app/routers/export.py, app/routers/audio.py, app/models.py
generated: no
verify: python3 docs/check_examples.py
see: api-reference.md, ../privacy.md
-->

This page is for people who use the data that a server holds.

## Get an export

```bash
curl -o intents_en.csv "https://metrics.openvoiceos.pt/intents/export?format=csv&lang=en-us"
curl -o hey_mycroft.json "https://metrics.openvoiceos.pt/wake_words/export?format=json&name=hey+mycroft"
curl -o intents_january.csv "https://metrics.openvoiceos.pt/intents/export?date_from=2026-01-01T00:00:00&date_to=2026-01-31T23:59:59.999999"
```

One export holds 100000 rows at most.
For more intent rows, make several exports with different date ranges.
The hotword and STT exports have no date filter.
Divide them with `lang`, `model`, `plugin` or `name`.

## Columns

| Export | Columns |
| --- | --- |
| `/intents/export` | `id`, `intent`, `language`, `utterance`, `pipeline`, `core_version`, `session_default`, `timestamp` |
| `/wake_words/export` | `id`, `name`, `model`, `plugin`, `language`, `timestamp` |
| `/utterances/export` | `id`, `transcript`, `model`, `plugin`, `language`, `timestamp` |

- `language` is a language tag in lowercase.
- `pipeline` is the list of intent pipeline entries that the device sent, with `|` between them.
- `session_default` is `True`, `False` or empty in CSV, and `true`, `false` or `null` in JSON.
- `transcript` is the text that the STT engine of the device gave.

A column is empty when the client did not send the field.
[Connect a device](connecting-devices.md#what-a-device-sends) lists the fields of each client.

## Download the audio

An export holds no audio. Get each file with its `id`.
This loop needs `jq`:

```bash
mkdir -p wake_words
curl -s "https://metrics.openvoiceos.pt/wake_words/export?format=json&name=hey+mycroft" \
  | jq -r '.[].id' \
  | while read -r id; do
      curl -s -o "wake_words/${id}.wav" "https://metrics.openvoiceos.pt/wake_words/${id}/audio"
    done
```

For STT records, use `/utterances/export` and `/utterances/{record_id}/audio`.

## Before you train on the data

- The server does not check what a recording holds. It examines only the WAV header.
- The server does not check a transcript. It is the text that the client sent.
- The `language_distribution` statistic counts intent records only. It does not show the languages of the audio.
- An utterance or a recording can hold personal information.

[privacy.md](../privacy.md) tells what the project does with the data.

---
[← Prev](api-reference.md) · [Home](index.md) · [Next →](dashboard.md)
