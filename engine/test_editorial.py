import unittest

from editorial import review


class EditorialTest(unittest.TestCase):
    def setUp(self):
        self.heads = ["Headlines", "Echo Show"]
        self.takes = [
            {"chapter": 0 if i < 3 else 1, "text": text, "prop": "display"}
            for i, text in enumerate(
                [
                    "Amazon starts shipping.",
                    "The screen shows schedules.",
                    "This is SlopNews.",
                    "Amazon has started shipping the Echo Show 16.",
                    "Alexa can read an email.~It can add a calendar entry.",
                    "The display shows the updated schedule.",
                    "That is SlopNews.",
                ]
            )
        ]

    def test_questions_on_both_edges_of_last_story(self):
        self.takes[3]["text"] = "Who's picking up the kids?"
        self.takes[-2]["captions"] = ["Still no volunteers|for the school run?"]
        with self.assertRaises(ValueError) as error:
            review(self.takes, self.heads)
        self.assertIn("Take 4 (Lead", str(error.exception))
        self.assertIn("Take 6 (Close", str(error.exception))
        self.assertTrue(review(self.takes, self.heads, archive=True))

    def test_question_in_headline_and_first_story_close(self):
        self.takes[0]["text"] = "Time to stop scrolling?"
        self.takes.insert(-1, {"chapter": 2, "text": "Next report.", "prop": "chip"})
        self.takes[5]["text"] = "Who knows?"
        with self.assertRaises(ValueError) as error:
            review(self.takes, self.heads + ["Chips"])
        self.assertIn("Headline", str(error.exception))
        self.assertIn("Take 6 (Close", str(error.exception))

    def test_all_cues_and_overrides(self):
        self.takes[4]["props"] = ["email", "calendar"]
        rows = review(self.takes, self.heads)
        self.assertEqual(len(rows), 8)
        self.assertEqual(
            [r[-1] for r in rows[4:]], ["email", "calendar", "display", "Logo"]
        )
        self.assertEqual(rows[5][-2], "It can add a calendar entry.")


if __name__ == "__main__":
    unittest.main()
