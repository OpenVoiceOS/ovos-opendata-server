# Dashboard
<!-- agent-hint
covers: the summary cards, the three tabs, filters, audio playback and the layout of the web page
source: app/templates/dashboard.html, app/static/js/dashboard.js, app/static/css/dashboard.css, app/routers/dashboard.py
generated: no
verify: python3 docs/check_examples.py
see: api-reference.md
-->

The dashboard is the web page at `/`. It shows the data of the server and needs no login.

![The dashboard shows three total counts, three doughnut charts, filters and a table of intent matches.](img/dashboard-desktop.png)

## Summary cards

Three cards show the total number of intent, hotword and STT records.
A status line shows the time of the last load, or the error.

The page loads the statistics again each 60 seconds.
The tables load when the page opens, and when you select **Apply** or a page number.
The server keeps the statistics for `DASHBOARD_CACHE_TTL` seconds.

## Intents tab

![The Intents tab holds charts of languages, intents and session types above the filters and the table.](img/dashboard-intents.png)

The tab holds three charts:

- **Languages**: intent records for each language.
- **Intents**: intent records for each intent name.
- **Local vs remote (HiveMind) clients**: records with `session_default` `true` as `local`, `false` as `remote`, and the rest as `unknown`.

`ovos-core` does not send `session_default`, so its records show as `unknown`.

The filters are language, intent, **From** and **To**. The two date filters send a date to `date_from` and `date_to`.
The server reads a date as the start of that day, so the result does not include the records of the **To** day.
To include them, select the next day.
The table shows 50 records on each page: ID, intent, language, utterance and creation time.
The **Export CSV** and **Export JSON** links use the filters that you applied.

## Wake Words tab

A bar chart shows the hotword records for each name.
The filters are name and plugin.
Each row has a **Play** button.
The export links of this tab give all hotword records. They do not use the filters.

## Utterances tab

The filters are language, model and plugin.
Each row has a **Play** button. The table does not show the transcript.
The export links of this tab give all STT records. They do not use the filters.

## Audio playback

**Play** opens a dialog with an audio player. The Escape key or the close button closes it.

## Theme and layout

The page follows the light or dark color scheme of the operating system.

![The dashboard in the dark color scheme.](img/dashboard-dark.png)

On a screen of 640 pixels or less, the cards and filters stack in one column.
The tables then hide the ID column.

![On a narrow screen, the three summary cards stack above the tabs and the charts.](img/dashboard-mobile.png)

The server gives the style sheet, the script and Chart.js from `/static`.

---
[← Prev](datasets.md) · [Home](index.md) · [Next →](development.md)
