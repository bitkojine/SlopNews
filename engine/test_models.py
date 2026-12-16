"""Regression cases for editorial ownership and original geometry."""

from pathlib import Path
import tempfile
import unittest

from models import geometry, history, validate, check


class OriginalArtTest(unittest.TestCase):
    def setUp(self):
        self.edition = {
            "date": "TEST",
            "heads": list("0123456"),
            "cover": ["p1", "p2", "p3"],
            "takes": [{"chapter": i, "prop": f"p{i}"} for i in [1, 2, 3, 4, 5, 6, 6]],
        }
        self.models = {
            f"p{i}": {
                "story": i,
                "parts": [
                    ["0033aa", 0, 0, 0, 1, i, 1],
                    ["ffffff", 0, 1, 1, 1, 1, 1],
                    ["000000", 1, 1, 0, 1, 1, 1],
                ],
            }
            for i in range(1, 7)
        }

    def test_missing_and_cross_story(self):
        for key in ["p2", "phone"]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.edition["takes"][0]["prop"] = key
                validate(self.edition, self.models)

    def test_secondary_props_cannot_borrow(self):
        self.edition["takes"][0]["props"] = ["p2"]
        with self.assertRaisesRegex(ValueError, "another story"):
            validate(self.edition, self.models)

    def test_repaint_relabel_motion_move_and_scale(self):
        parts = self.models["p1"]["parts"]
        copy = [
            [
                "FF1122",
                2 * x + 1,
                2 * y - 1,
                2 * z,
                2 * w,
                2 * h,
                2 * d,
                {"text": "NEW", "dy": 0.2},
            ]
            for _, x, y, z, w, h, d in reversed(parts)
        ]
        self.models["p2"]["parts"] = copy
        with self.assertRaisesRegex(ValueError, "Duplicate geometry"):
            validate(self.edition, self.models)

    def test_rebuild_and_reuse(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "history.db"
            records = validate(self.edition, self.models)
            history(db, self.edition, records, True)
            history(db, self.edition, records, True)
            with self.assertRaisesRegex(ValueError, "reuses geometry"):
                history(db, dict(self.edition, date="TOMORROW"), records)

    def test_invalid_name_or_part(self):
        self.models["../file"] = self.models.pop("p1")
        with self.assertRaisesRegex(ValueError, "Invalid model name"):
            validate(self.edition, self.models)
        with self.assertRaises(ValueError):
            geometry([["cc8888", 0, 0, 0, 1, 1, 1, {"bad": 1}]] * 4)

    def test_missing_models_block_new_scripts(self):
        from unittest.mock import patch

        with patch("models.archived", return_value=False), patch.object(
            Path, "is_file", return_value=False
        ):
            with self.assertRaisesRegex(ValueError, "models.json"):
                check(":memory:")


if __name__ == "__main__":
    unittest.main()
