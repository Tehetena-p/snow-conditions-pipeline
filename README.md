# Snow conditions pipeline

A small practice project for learning data platform work: it fetches hourly snow conditions for
Talma, Messila, Ruka and Levi from [Open-Meteo](https://open-meteo.com/) (model estimates, not
resort measurements), loads them into SQLite, checks them and prints a daily summary.

- **Extract:** HTTP call with retries
- **Load:** upsert, so reruns are safe
- **Quality checks:** one SQL file per check in `sql/checks/`
- **Alerting:** a failed run exits non-zero, which fails the GitHub Actions job
- **Schedule:** daily GitHub Actions run
- **Operations:** see [RUNBOOK.md](RUNBOOK.md)

## Run

Python 3.10 or newer, no extra packages.

    python -m pipeline.main
    python -m unittest -v

## Limits and next steps

The database is a local file, so scheduled runs on GitHub start empty each time.
Next: load into BigQuery, manage it with Terraform and add a freshness check.
