import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from pipeline.main import check, load, main, transform

SAMPLE = Path(__file__).with_name("sample.json")


class PipelineTest(unittest.TestCase):
    def setUp(self):
        self.rows = transform(json.loads(SAMPLE.read_text()))
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)

    def test_load_twice_gives_no_duplicates(self):
        load(self.db, self.rows)
        load(self.db, self.rows)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM conditions").fetchone()[0], 2)
        self.assertEqual(check(self.db), {})

    def test_bad_values_are_reported(self):
        load(self.db, [("Ruka", "2026-12-28T00:00", None, -1.0, 0.4, 20.0)])
        self.assertEqual(check(self.db), {"missing_values": 1, "out_of_range": 1})

    def test_empty_table_is_reported(self):
        load(self.db, [])
        self.assertEqual(check(self.db), {"empty_table": 1})

    def test_uneven_columns_fail(self):
        with self.assertRaises(ValueError):
            transform({"Ruka": {"hourly": {"time": ["a"], "temperature_2m": [], "snowfall": [],
                                    "snow_depth": [], "wind_gusts_10m": []}}})

    def test_exit_codes(self):
        with tempfile.TemporaryDirectory() as folder:
            db = str(Path(folder) / "w.db")
            self.assertEqual(main(["--db", db, "--file", str(SAMPLE)]), 0)
            self.assertEqual(main(["--db", db, "--file", "missing.json"]), 1)


if __name__ == "__main__":
    unittest.main()
