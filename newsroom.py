"""Discover tech leads and keep a private ledger of stories used for art."""

import argparse
import hashlib
import json
import os
import re
import sqlite3
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.parse import urlsplit, parse_qsl, urlencode
from engine.feeds import discover
from engine.models import ARCHIVE

ROOT = Path(__file__).resolve().parent
WINDOW = timedelta(hours=72)


def urlkey(url):
    u = urlsplit(url)
    if u.scheme not in ("http", "https") or not u.hostname:
        raise ValueError(f"Bad source URL {url}")
    query = sorted(
        (k, v)
        for k, v in parse_qsl(u.query)
        if not k.lower().startswith(("utm_", "fbclid", "gclid", "mc_"))
    )
    return (
        u.hostname.removeprefix("www.")
        + u.path.rstrip("/")
        + ("?" + urlencode(query) if query else "")
    )


def words(s):
    return set(re.findall(r"[a-z0-9]+", s.lower())) - set(
        "a of an for with and by the from on in as to at is new its it will says has".split()
    )


def similar(a, b):
    x, y = words(a), words(b)
    return bool(x and y) and (
        x == y or (len(x & y) >= 3 and len(x & y) / min(len(x), len(y)) >= 0.75)
    )


def related(text, record):
    """High-recall hints for editorial review, including historical source slugs."""
    terms = words(text)
    title = words(record["headline"])
    if similar(text, record["headline"]) or similar(text, record["fact"]):
        return True
    content = words(record["fact"]) | title
    slugs = words(" ".join(link.partition("/")[2] for link in record["links"]))
    common = {
        w
        for w in terms & content & slugs
        if len(w) > 3
        and not w.isdigit()
        and w
        not in {
            "this",
            "year",
            "last",
            "after",
            "more",
            "than",
            "from",
            "about",
            "with",
            "over",
            "before",
            "that",
        }
    }
    return len(common) >= 2 or (bool(common & title) and len(terms & content) >= 3)


def digest(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def stamp(value):
    dt = datetime.fromisoformat(value)
    if not dt.tzinfo:
        raise ValueError("Use ISO timestamps with a timezone")
    return dt


def source_links(path):
    sections = re.split(
        r"^## \d\d:\d\d  ", (path / "sources.md").read_text(), flags=re.M
    )[1:]
    if len(sections) != 6:
        raise ValueError("Expected six source sections")
    return [
        set(urlkey(s.rstrip(".,;")) for s in re.findall(r"https://[^\s)<>]+", section))
        for section in sections
    ]


def dbfile():
    if os.getenv("SLOPNEWS_STATE"):
        directory = Path(os.environ["SLOPNEWS_STATE"]).expanduser().resolve()
    elif (ROOT / ".slopnews/stories.sqlite").exists():
        directory = ROOT / ".slopnews"
    else:
        directory = (
            Path(os.getenv("XDG_STATE_HOME") or Path.home() / ".local/state")
            / "slopnews"
        )
        try:
            directory.mkdir(parents=True, mode=0o700, exist_ok=True)
        except OSError as exc:
            if exc.errno not in (13, 30, 1):
                raise
            directory = ROOT / ".slopnews"
            print(
                "User state unavailable. Keep this checkout or set SLOPNEWS_STATE.",
                file=sys.stderr,
            )
    directory.mkdir(parents=True, mode=0o700, exist_ok=True)
    return directory / "stories.sqlite"


def connect(path):
    db = sqlite3.connect(path, timeout=30)
    db.execute(
        "CREATE TABLE IF NOT EXISTS news(id TEXT PRIMARY KEY, entry TEXT NOT NULL)"
    )
    return db


def records(db):
    return [
        json.loads(row[0])
        for row in db.execute("SELECT entry FROM news ORDER BY rowid")
    ]


def save(db, row):
    db.execute("INSERT INTO news VALUES (?,?)", (row["id"], json.dumps(row)))


def legacy(db, path):
    e = json.loads((path / "episode.json").read_text())
    try:
        date = datetime.strptime(e["date"].strip(), "%d %b %Y").replace(
            tzinfo=timezone.utc
        )
    except ValueError:
        date = datetime.fromisoformat(e["date"]).replace(tzinfo=timezone.utc)
    for i, links in enumerate(source_links(path), 1):
        narration = (
            " ".join(t["text"] for t in e["takes"] if t["chapter"] == i)
            .replace("|", " ")
            .replace("~", " ")
        )
        head = e["heads"][i]
        key = "import-" + digest([sorted(links), head])[:16]
        if db.execute("SELECT 1 FROM news WHERE id=?", (key,)).fetchone():
            continue
        save(
            db,
            dict(
                id=key,
                topic="-".join(sorted(words(head))),
                headline=head,
                fact=narration[:450],
                links=sorted(links),
                event_at=date.isoformat(),
                published_at=date.isoformat(),
                script=digest(sorted(words(narration))),
                status="legacy",
            ),
        )


def candidates(path):
    edition = json.loads((path / "episode.json").read_text())
    data = json.loads((path / "stories.json").read_text())
    issue = data["edition_id"]
    if not re.fullmatch("[a-z0-9_-]{6,80}", issue) or issue.startswith("import-"):
        raise ValueError("Use a unique edition_id slug")
    if len(data["stories"]) != 6:
        raise ValueError("Supply exactly six stories")
    rows = []
    for i, (story, links) in enumerate(zip(data["stories"], source_links(path)), 1):
        if (
            not re.fullmatch("[a-z0-9-]+", story["topic"])
            or len(words(story["fact"])) < 4
        ):
            raise ValueError(
                f"Story {i}: give a stable topic and specific factual change"
            )
        if not story["url"].startswith("https://") or urlkey(story["url"]) not in links:
            raise ValueError(
                f"Story {i}: cite the new evidence in the corresponding sources.md section"
            )
        script = " ".join(t["text"] for t in edition["takes"] if t["chapter"] == i)
        if (
            story.get("updates")
            and story.get("change")
            and not (words(story["change"]) & words(script))
        ):
            raise ValueError(f"Story {i}: include the development in the narration")
        if not (words(story["fact"]) & words(script)):
            raise ValueError(f"Story {i}: fact does not match the narration")
        if not script.strip():
            raise ValueError(f"Missing script for chapter {i}")
        row = {
            key: story[key]
            for key in ("topic", "fact", "event_at", "published_at", "url")
        }
        row.update(
            id=f"{issue}:{i}",
            headline=edition["heads"][i],
            links=sorted(links),
            script=digest(sorted(words(script))),
            updates=story.get("updates"),
            change=story.get("change"),
        )
        rows.append(row)
    return rows


def screen(rows, prior, now):
    for index, row in enumerate(rows):
        label = row["id"]
        for field in ("event_at", "published_at"):
            age = now - stamp(row[field])
            if not timedelta() <= age <= WINDOW:
                raise ValueError(
                    f"{label}: stale or future {field}. Choose a fresh development."
                )
        parent = None
        if row["updates"]:
            parent = next((x for x in prior if x["id"] == row["updates"]), None)
            if not parent or parent["topic"] != row["topic"]:
                raise ValueError(
                    f"{label}: link the last recorded story and retain its topic"
                )
            if not (words(row["fact"]) - words(parent["fact"])):
                raise ValueError(f"{label}: report the new fact")
            if not isinstance(row["change"], str) or len(words(row["change"])) < 4:
                raise ValueError(f"{label}: explain what changed")
            for field in ("event_at", "published_at"):
                if stamp(row[field]) <= stamp(parent[field]):
                    raise ValueError(
                        f"{label}: follow-up needs later evidence and a later development"
                    )
        for other in prior + rows[:index]:
            key = other["id"]
            if (
                row["script"] == other["script"]
                or words(row["fact"]) == words(other["fact"])
                or urlkey(row["url"]) in other["links"]
            ):
                raise ValueError(f"{label}: repeats reporting or evidence from {key}")
            if related(row["fact"], other) and not parent:
                print(
                    f"Review possible overlap: {label} and {key} ({other['headline']})",
                    file=sys.stderr,
                )
            match = (
                similar(row["topic"], other["topic"])
                or row["topic"] == other["topic"]
                or similar(row["headline"], other["headline"])
                or similar(row["fact"], other["fact"])
                or bool(set(row["links"]) & set(other["links"]))
            )
            if match:
                if (
                    not parent
                    or other["topic"] != parent["topic"]
                    or other in rows[:index]
                ):
                    raise ValueError(
                        f"{label}: overlaps {key}. Replace it or document a verified update."
                    )
                if stamp(other["event_at"]) > stamp(parent["event_at"]):
                    raise ValueError(f"{label}: cite most recent development {key}")


def process(db, path, mode, now):
    if (
        hashlib.sha256(
            (path / "episode.json").read_bytes().replace(b"\r\n", b"\n")
        ).hexdigest()
        == ARCHIVE
    ):
        return
    rows = candidates(path)
    # Serialize both comparison and reservation, including parallel agents.
    with db:
        db.execute("BEGIN IMMEDIATE")
        existing = records(db)
        by_id = {x["id"]: x for x in existing}
        for row in rows:
            previous = by_id.get(row["id"])
            if previous and any(
                previous[k] != v
                for k, v in row.items()
                if k != "script" or previous["status"] == "render"
            ):
                raise ValueError(
                    f"{row['id']} already assigned. Use a new edition_id for a different lineup."
                )
        if all(r["id"] in by_id and by_id[r["id"]]["status"] == "render" for r in rows):
            print(
                "Rebuild of an existing edition. Do not present as fresh.",
                file=sys.stderr,
            )
            return
        screen(
            rows, [x for x in existing if x["id"] not in {r["id"] for r in rows}], now
        )
        if mode != "check":
            for row in rows:
                db.execute("DELETE FROM news WHERE id=?", (row["id"],))
                save(db, dict(row, status=mode))


def leads(db, now, hours):
    prior = records(db)
    known = {link for row in prior for link in row["links"]}
    groups = []
    for name, items, error in discover(now, hours):
        print(name, error or len(items), file=sys.stderr)
        for item in items:
            try:
                key = urlkey(item["url"])
            except ValueError:
                continue
            if key in known:
                continue
            item["feed"] = name
            for group in groups:
                if key == urlkey(group[0]["url"]) or similar(
                    item["title"], group[0]["title"]
                ):
                    group.append(item)
                    break
            else:
                groups.append([item])
    groups.sort(key=lambda g: max(i["feed_time"] for i in g), reverse=True)
    print(
        json.dumps(
            [
                {
                    "coverage": g,
                    "review_against": [
                        r["id"] for r in prior if any(related(i["title"], r) for i in g)
                    ],
                }
                for g in groups
            ],
            indent=2,
            ensure_ascii=False,
        )
    )
    if not groups:
        raise ValueError("No fresh leads. Check feeds and use independent research.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "action",
        choices=["history", "leads", "import-legacy", "check", "preview", "render"],
    )
    parser.add_argument("path", nargs="?", type=Path)
    parser.add_argument(
        "--hours", type=int, choices=range(1, 73), default=24, metavar="1..72"
    )
    args = parser.parse_args()
    if args.action not in ("history", "leads") and not args.path:
        parser.error("Supply an edition directory")
    location = dbfile()
    print("Local history:", location, file=sys.stderr)
    db = connect(location)
    with db:
        db.execute("BEGIN IMMEDIATE")
        legacy(db, ROOT / "example")
        for folder in (ROOT / "output").glob("run-*"):
            if (folder / "stories.json").exists():
                continue
            if (folder / "SlopNews.mp4").exists() or (
                folder / "bulletin/props.jpg"
            ).exists():
                try:
                    legacy(db, folder)
                except (KeyError, ValueError, OSError) as exc:
                    print(f"Could not import {folder}: {exc}", file=sys.stderr)
        if args.action == "import-legacy":
            legacy(db, args.path)
    now = datetime.now(timezone.utc)
    if args.action == "leads":
        leads(db, now, args.hours)
    elif args.action == "history":
        print(json.dumps(records(db), indent=2, ensure_ascii=False))
    elif args.action != "import-legacy":
        process(db, args.path, args.action, now)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError) as exc:
        sys.exit(f"Newsroom: {exc}")
