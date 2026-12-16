import json
from datetime import datetime, timezone, timedelta
from pathlib import Path
import tempfile
import unittest
import newsroom as n
from engine.feeds import parse

NOW = datetime(2026, 1, 20, 12, tzinfo=timezone.utc)


def lineup():
    events = [
        "Harbor bridge reopened for local cyclists",
        "Cedar laptop gains larger memory chips",
        "Mango expands its satellite network",
        "Pacific council approves household tax rebates",
        "Zephyr ships handheld gaming console",
        "Riverside library acquires rare books",
    ]
    return [
        dict(
            id=f"first-edition:{i}",
            topic=f.split()[0].lower(),
            headline=f,
            fact=f,
            published_at=(NOW - timedelta(hours=6)).isoformat(),
            event_at=(NOW - timedelta(hours=8)).isoformat(),
            script=str(i),
            updates=None,
            url=f"https://daily.test/{i}",
            links=[f"daily.test/{i}"],
        )
        for i, f in enumerate(events, 1)
    ]


class NewsTests(unittest.TestCase):
    def setUp(self):
        self.rows = lineup()
        self.old = self.rows[0]
        self.alt = dict(
            self.old,
            id="second:1",
            url="https://other.test/x",
            links=["other.test/x"],
            script="another",
            headline="City restores access",
            fact="Cyclists regain access to the Harbor bridge",
        )

    def test_syndication_and_changed_headlines(self):
        for row in [
            self.alt,
            dict(
                self.alt,
                topic="city",
                fact="Harbor bridge reopened for local cyclists today",
            ),
            dict(
                self.alt,
                topic="else",
                fact="Very different wording entirely",
                url="https://www.daily.test/1/?utm_medium=other#part",
            ),
        ]:
            with self.assertRaises(ValueError):
                n.screen([row], self.rows, NOW)

    def test_same_issue(self):
        with self.assertRaises(ValueError):
            n.screen([self.old, self.alt], [], NOW)

    def test_update(self):
        new = dict(
            self.alt,
            updates=self.old["id"],
            event_at=NOW.isoformat(),
            published_at=NOW.isoformat(),
            change="Access now includes cars",
            fact="Harbor bridge opens second lane to cars",
        )
        n.screen([new], self.rows, NOW)
        for invalid in [
            dict(new, change=""),
            dict(new, updates="unknown"),
            dict(new, url=self.old["url"]),
            dict(new, fact=self.old["fact"]),
            dict(new, event_at=self.old["event_at"]),
            dict(new, published_at=self.old["published_at"]),
        ]:
            with self.assertRaises(ValueError):
                n.screen([invalid], self.rows, NOW)

    def test_time_window(self):
        for hours in [-73, 1]:
            for field in ("event_at", "published_at"):
                with self.assertRaises(ValueError):
                    n.screen(
                        [
                            dict(
                                self.old,
                                **{field: (NOW + timedelta(hours=hours)).isoformat()},
                            )
                        ],
                        [],
                        NOW,
                    )

    def test_preview_reserves_and_render_rechecks(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            db = n.connect(d / "test.db")
            e = dict(
                heads=["intro"] + [r["headline"] for r in self.rows],
                takes=[
                    dict(chapter=i, text=r["fact"]) for i, r in enumerate(self.rows, 1)
                ],
            )
            (d / "episode.json").write_text(json.dumps(e))
            (d / "sources.md").write_text(
                "".join(f"## 00:00  Story\n[Source]({r['url']})\n" for r in self.rows)
            )

            def write(issue):
                (d / "stories.json").write_text(
                    json.dumps(dict(edition_id=issue, stories=self.rows))
                )

            write("edition-a")
            n.process(db, d, "check", NOW)
            self.assertEqual(len(n.records(db)), 0)
            n.process(db, d, "preview", NOW)
            db.close()
            db = n.connect(d / "test.db")
            write("edition-b")
            with self.assertRaises(ValueError):
                n.process(db, d, "preview", NOW)
            write("edition-a")
            n.process(db, d, "render", NOW)
            n.process(db, d, "preview", NOW)
            self.assertEqual([x["status"] for x in n.records(db)], ["render"] * 6)
            db.close()

    def test_rss_and_atom(self):
        for data in [
            b"<rss><channel><item><title>Lead</title><link>https://daily.test</link><pubDate>Tue, 20 Jan 2026 10:00:00 GMT</pubDate></item></channel></rss>",
            b'<feed xmlns="http://www.w3.org/2005/Atom"><entry><link href="https://daily.test"/><title>Lead</title><published>2026-01-20T10:00:00Z</published></entry></feed>',
        ]:
            self.assertEqual(len(list(parse(data, NOW, 24))), 1)
            self.assertFalse(list(parse(data, NOW, 1)))
        with self.assertRaises(ValueError):
            list(parse(b"<!DOCTYPE test>", NOW, 24))
