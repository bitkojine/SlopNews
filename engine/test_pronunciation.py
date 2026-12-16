import unittest

from kokoro_onnx.tokenizer import Tokenizer
from pronunciation import phonemize_live, readings


class LivePronunciation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tokenizer = Tokenizer()

    def phones(self, line, values):
        return phonemize_live(line, values, self.tokenizer)

    def test_examples_are_distinct(self):
        self.assertIn("lˈɪv", self.phones("They live for a long time.", ["verb"]))
        self.assertIn("lˈaɪv", self.phones("It's live in production.", ["active"]))

    def test_mixed_readings_and_boundaries(self):
        phones = self.phones("LIVE on air, they live well.", ["active", "verb"])
        self.assertLess(phones.index("lˈaɪv"), phones.index("lˈɪv"))
        self.assertEqual(self.phones("It's live.", ["active"]).split()[-1], "lˈaɪv.")
        take = {"text": "Deliver a live-stream.", "live_pronunciations": ["active"]}
        self.assertEqual(readings(take, 1), ["active"])
        self.assertEqual(readings({"text": "Deliver it."}, 1), [])

    def test_unmarked_malformed_and_stale_labels_fail(self):
        invalid = (
            {"text": "It's live."},
            {"text": "It's live.", "live_pronunciations": ["guess"]},
            {"text": "It's live.", "live_pronunciations": [[1]]},
            {"text": "Done.", "live_pronunciations": ["active"]},
            {"text": "They live where we're live.", "live_pronunciations": ["verb"]},
        )
        for take in invalid:
            with self.subTest(take=take), self.assertRaisesRegex(ValueError, "Take 5"):
                readings(take, 5)

    def test_other_sentences_keep_the_tokenizer_behavior(self):
        line = "This is Slop News."
        self.assertEqual(self.phones(line, []), self.tokenizer.phonemize(line, "en-us"))


if __name__ == "__main__":
    unittest.main()
