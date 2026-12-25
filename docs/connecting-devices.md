# Connect a device
<!-- agent-hint
covers: the open_data keys of mycroft.conf, the releases that send data and the fields that each client sends
source: app/routers/data_intake.py, app/security.py, app/models.py
generated: no
verify: python3 docs/check_examples.py
see: api-reference.md, self-hosting.md
-->

This page is for people who want an OpenVoiceOS device to send data to a server.
A device sends nothing until you add a server address to its `mycroft.conf`.

## What sends the data

| Data | `open_data` key | Sent by |
| --- | --- | --- |
| Intent matches | `intent_urls` | `ovos-core` |
| Hotword recordings | `ww_urls` | `ovos-dinkum-listener` |
| STT recordings | `stt_urls` | `ovos-dinkum-listener` |

The stable release of `ovos-dinkum-listener` does not upload recordings.
The stable release of `ovos-core` does not send the `pipeline` and `core_version` fields.
Install the prereleases for these functions, in the environment that runs OpenVoiceOS:

```bash
uv pip install --upgrade --prerelease=allow ovos-core ovos-dinkum-listener
```

Then restart OpenVoiceOS.

## Configuration

Add the keys that you want to `~/.config/mycroft/mycroft.conf`.
Each key takes one URL or a list of URLs.
The URL is the full address of the endpoint.

```json
{
  "open_data": {
    "intent_urls": ["https://metrics.openvoiceos.pt/intents"],
    "ww_urls": ["https://metrics.openvoiceos.pt/wake_word"],
    "stt_urls": ["https://metrics.openvoiceos.pt/stt"]
  }
}
```

To send text and no audio, set only `intent_urls`.
For your own server, replace `https://metrics.openvoiceos.pt` with its address.

| Key | Default | Effect |
| --- | --- | --- |
| `open_data.user_agent` | `ovos-metrics` | The `User-Agent` header of each upload. The server refuses each other value with status 404. The comparison ignores letter case |
| `open_data.api_key` | not set | `ovos-dinkum-listener` sends it as the `X-API-Key` header. `ovos-core` does not send it |

A server that sets `API_KEY` thus refuses the intent uploads of `ovos-core` with status 401.

## Turn on intent uploads from the command line

```bash
ovos-config telemetry --enable
```

This command adds one address to `intent_urls`. `ovos-config telemetry --disable` removes that address.
The stable release of `ovos-config` writes a different address from `https://metrics.openvoiceos.pt/intents`.
For this address, install the prerelease:

```bash
uv pip install --upgrade --prerelease=allow ovos-config
```

## What a device sends

| Endpoint | Fields | When |
| --- | --- | --- |
| `/intents` | `utterance`, `intent`, `lang`, `match_data`, `pipeline`, `core_version` | `ovos-core` dispatches an intent match |
| `/wake_word` | `audio`, `name`, `lang`, `plugin` | The listener detects a hotword of any type: a wake word, a stop word, a wake-up word or another configured hotword |
| `/stt` | `audio`, `transcript`, `lang`, `plugin` | The listener has a transcript of a recording |

- `match_data` is the data of the match in JSON. It can hold words from the utterance.
- `pipeline` is the intent pipeline of the session, with `|` between the entries.
- These two clients do not send `model`, `plugin_config` or `session_default`.

An utterance or a recording can hold personal information that a speaker says.
The database has no column for a device identifier or an IP address.

## Who can read it

The read, audio and export endpoints of the server have no authentication.
`API_KEY` does not protect them.
The server has no endpoint that deletes a record.
Only the operator of a server can delete records, in its database.

## Make sure that uploads arrive

Each client writes the status code of each upload to its log:

- `ovos-core` writes `Uploaded intent metrics to '<url>' - Response: <code>`.
- `ovos-dinkum-listener` writes `Uploaded open_data sample to '<url>' - Response: <code>`.

Code 200 shows that the server stored the record.
[API reference](api-reference.md#status-codes) gives the meaning of the other codes.
You can also query the server:

```bash
curl "https://metrics.openvoiceos.pt/intents?lang=en-us&limit=5"
```

## Turn the uploads off

Remove `intent_urls`, `ww_urls` and `stt_urls` from the `open_data` section, then restart OpenVoiceOS.

---
[← Prev](getting-started.md) · [Home](index.md) · [Next →](self-hosting.md)
