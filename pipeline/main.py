"""Fetch hourly snow conditions at Finnish ski resorts, load them and check data quality."""
import argparse
import json
import logging
import sqlite3
import sys
import time
import urllib.request
from pathlib import Path

# name: (latitude, longitude), approximate
RESORTS = {
    "Talma": (60.40, 25.18),
    "Messila": (61.01, 25.55),
    "Ruka": (66.17, 29.15),
    "Levi": (67.80, 24.81),
}
FIELDS = ["temperature_2m", "snowfall", "snow_depth", "wind_gusts_10m"]
SQL_DIR = Path(__file__).resolve().parent.parent / "sql"
log = logging.getLogger("pipeline")


def build_url(latitude, longitude):
    return (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={latitude}&longitude={longitude}&hourly={','.join(FIELDS)}"
        "&past_days=2&forecast_days=3&timezone=UTC"
    )


def fetch(url, attempts=3, wait=5):
    """Download JSON, retrying on network errors."""
    for attempt in range(1, attempts + 1):
        try:
            with urllib.request.urlopen(url, timeout=30) as response:
                return json.load(response)
        except OSError as error:
            log.warning("Fetch attempt %d/%d failed: %s", attempt, attempts, error)
            if attempt == attempts:
                raise
            time.sleep(wait)


def extract():
    """Return {resort name: raw API response}."""
    return {name: fetch(build_url(*position)) for name, position in RESORTS.items()}


def transform(payload):
    """Turn the API's column lists into rows. Fails if the columns differ in length."""
    rows = []
    for resort, data in payload.items():
        hourly = data["hourly"]
        columns = [hourly["time"], *(hourly[field] for field in FIELDS)]
        rows.extend((resort, *values) for values in zip(*columns, strict=True))
    return rows


def load(connection, rows):
    """Upsert rows, so running the pipeline twice does not create duplicates."""
    connection.executescript((SQL_DIR / "schema.sql").read_text())
    with connection:
        connection.executemany(
            "INSERT INTO conditions (resort, observed_at, temperature_c, snowfall_cm, "
            "snow_depth_m, wind_gust_kmh) VALUES (?, ?, ?, ?, ?, ?) "
            "ON CONFLICT(resort, observed_at) DO UPDATE SET "
            "temperature_c = excluded.temperature_c, snowfall_cm = excluded.snowfall_cm, "
            "snow_depth_m = excluded.snow_depth_m, wind_gust_kmh = excluded.wind_gust_kmh",
            rows,
        )


def check(connection):
    """Run the quality checks. Each query returns the number of problems it found."""
    failures = {}
    for path in sorted((SQL_DIR / "checks").glob("*.sql")):
        count = connection.execute(path.read_text()).fetchone()[0]
        if count:
            failures[path.stem] = count
    return failures


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", default="data/snow.db")
    parser.add_argument("--file", help="read saved JSON instead of calling the API")
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    try:
        payload = json.loads(Path(args.file).read_text()) if args.file else extract()
        rows = transform(payload)
        Path(args.db).parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(args.db)
        try:
            load(connection, rows)
            failures = check(connection)
            report = connection.execute((SQL_DIR / "daily_summary.sql").read_text()).fetchall()
        finally:
            connection.close()
    except Exception:
        log.exception("ALERT pipeline failed, see RUNBOOK.md")
        return 1

    if failures:
        log.error("ALERT data quality checks failed: %s, see RUNBOOK.md", failures)
        return 2
    print("resort, day, min_c, max_c, new_snow_cm, depth_m, max_gust_kmh")
    for line in report:
        print(*line, sep=", ")
    log.info("Loaded %d rows, all checks passed", len(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
