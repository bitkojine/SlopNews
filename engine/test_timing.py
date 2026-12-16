import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

from timing import append, run, timestamp


class TimingTest(unittest.TestCase):
    def test_records_success_and_failure(self):
        with TemporaryDirectory() as temp:
            path = Path(temp, "times.jsonl")
            self.assertEqual(run(path, "preview", [sys.executable, "-c", "pass"]), 0)
            self.assertEqual(run(path, "render", [sys.executable, "-c", "raise SystemExit(4)"]), 4)
            rows = [json.loads(line) for line in path.read_text().splitlines()]
            self.assertEqual([r["exit_code"] for r in rows], [0, 4])
            self.assertTrue(all(r["seconds"] > 0 for r in rows))

    def test_manual_boundaries(self):
        with TemporaryDirectory() as temp:
            path = Path(temp, "times.jsonl")
            start = timestamp("2026-12-16T18:00:00+00:00")
            append(path, "research", start, start + 13, 0, note="Observed")
            row = json.loads(path.read_text())
            self.assertEqual(row["seconds"], 13)
            self.assertEqual(row["kind"], "manual")
            with self.assertRaises(ValueError):
                append(path, "invalid", start, start - 1, 0)


if __name__ == "__main__":
    unittest.main()
