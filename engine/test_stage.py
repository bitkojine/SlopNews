"""Regression tests for the one-frame black bars at SlopNews caption changes."""

import unittest
from unittest.mock import patch

from PIL import Image, ImageChops
import show


class StageTest(unittest.TestCase):
    def test_optional_blank_credit(self):
        # Teasers can inherit the empty chapter-zero credit.
        with patch.object(show, "font") as font:
            show.text(None, 0, 0, "", 35, "white")
            font.assert_not_called()

    def setUp(self):
        self.background = Image.new("RGB", (1080, 1920), "cornflowerblue")

    def test_caption_entry(self):
        # The first spring frame is 756 px tall, leaving 22 px on each side.
        tile = Image.new("RGB", (800, 800), "tomato")
        frame = self.background.copy()
        with patch.object(show, "art", return_value=tile):
            show.place(frame, "paper", 11, age=0, duration=24)
        expected = self.background.copy()
        expected.paste("tomato", (136, 340, 892, 1096))
        self.assertIsNone(ImageChops.difference(frame, expected).getbbox())

    def test_center_and_clip_without_padding(self):
        for width, height in [
            (756, 756),
            (920, 799),
            (800, 800),
            (791, 801),
            (928, 928),
            (973, 973),
        ]:
            with self.subTest(width=width, height=height):
                tile = Image.new("RGB", (width, height), "tomato")
                tile.paste("yellow", (0, height // 2, width, height // 2 + 1))
                frame = self.background.copy()
                show.paste_on_stage(frame, tile)
                # Independent reference: paste the whole tile, then restore
                # everything above and below the 800-pixel viewport.
                expected = self.background.copy()
                expected.paste(tile, (514 - width // 2, 718 - height // 2))
                for rect in [(0, 0, 1080, 318), (0, 1118, 1080, 1920)]:
                    expected.paste(self.background.crop(rect), rect)
                self.assertIsNone(ImageChops.difference(frame, expected).getbbox())


if __name__ == "__main__":
    unittest.main()
