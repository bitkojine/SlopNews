import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from delivery import deliver, check_size, LIMIT


@patch("builtins.print", lambda *args, **kwargs: None)
class DeliveryTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.master = Path(folder.name) / "master.mp4"
        self.output = Path(folder.name) / "share.mp4"

    def test_limit_is_enforced_without_assertions(self):
        for size in (0, LIMIT + 1):
            with self.master.open("wb") as stream:
                stream.truncate(size)
            with self.assertRaises(ValueError):
                check_size(self.master)

    def test_small_input_is_bit_identical(self):
        self.master.write_bytes(b"small")
        with patch("delivery.subprocess.run") as run:
            deliver(self.master, self.output)
            run.assert_not_called()
        self.assertEqual(self.master.read_bytes(), self.output.read_bytes())
        with self.assertRaises(ValueError):
            deliver(self.master, self.master)

    def test_retry_and_fail_closed(self):
        with self.master.open("wb") as stream:
            stream.truncate(LIMIT + 1)

        def too_large(args, check):
            with args[-1].open("wb") as stream:
                stream.truncate(LIMIT + 1)

        with patch("delivery.subprocess.run", side_effect=too_large) as run:
            with self.assertRaises(ValueError):
                deliver(self.master, self.output)
            self.assertEqual(run.call_count, 2)
        self.assertFalse(self.output.exists())
        self.assertEqual(self.master.stat().st_size, LIMIT + 1)


if __name__ == "__main__":
    unittest.main()
