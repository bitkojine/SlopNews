import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image
from pointers import (
    APPROVAL, PHASES, RENDERER_FILES, capture_review, inventory,
    preview_plates, require_review,
)


class PointerReview(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.issue = Path(temp.name)
        self.records = {"router": ["Left arrow points from source to router", "Right arrow points to destination"], "radio": []}
        self.write("models.json", dict.fromkeys(self.records, {}))
        self.write("pointers.json", self.records)
        self.write("episode.json", {})
        for name in RENDERER_FILES:
            (self.issue / name).write_text(name)
        self.samples = []

    def write(self, name, obj):
        (self.issue / name).write_text(json.dumps(obj))

    def render_fixture(self, prop, phase):
        self.samples.append((prop, phase))
        return Image.new("RGB", (244, 244), "gold")

    def test_every_model_must_be_accounted_for(self):
        (self.issue / "pointers.json").unlink()
        with self.assertRaisesRegex(ValueError, "Add pointers.json"):
            inventory(self.issue)
        self.write("pointers.json", {"router": ["arrow"]})
        with self.assertRaisesRegex(ValueError, "exactly"):
            inventory(self.issue)

    def test_each_pointer_is_required_and_review_is_bound_to_preview(self):
        with self.assertRaisesRegex(ValueError, "not generated"):
            require_review(self.issue)
        preview_plates(self.issue, self.render_fixture)
        self.assertEqual(self.samples, [("router", frame/60) for frame in PHASES])
        with self.assertRaisesRegex(ValueError, "Inspect every"):
            require_review(self.issue)
        with self.assertRaisesRegex(ValueError, "incomplete"):
            capture_review(self.issue, self.issue, {"router": self.records["router"][:1]})
        capture_review(self.issue, self.issue, {"router": self.records["router"]})
        require_review(self.issue)
        self.write("episode.json", {"changed": True})
        preview_plates(self.issue, self.render_fixture)
        with self.assertRaisesRegex(ValueError, "stale"):
            require_review(self.issue)

    def test_no_arrows_needs_no_signoff(self):
        self.write("pointers.json", dict.fromkeys(self.records, []))
        preview_plates(self.issue, self.render_fixture)
        self.assertEqual(self.samples, [])
        self.assertFalse((self.issue / APPROVAL).exists())
        require_review(self.issue)


if __name__ == "__main__":
    unittest.main()
