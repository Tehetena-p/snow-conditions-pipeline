# Runbook

GitHub emails a failed scheduled run to whoever last changed the schedule,
if their notifications allow it. Open the run's log and find the `ALERT` line.

| Symptom | Likely cause | What to do |
|---|---|---|
| Exit 1, `Fetch attempt 3/3 failed` | API or network is down | Rerun the job later |
| Exit 1, `KeyError` or `ValueError` | API response changed | Compare the response with `tests/sample.json`, then fix `transform` |
| Exit 2, `missing_values` | Source has gaps | Query rows with NULLs; rerun later to fill them |
| Exit 2, `out_of_range` | Bad source data or unit change | Check the API's units before changing limits |
| Exit 2, `empty_table` | API returned no rows | Check the URL parameters |
