"""Validate edition-local geometry without loading OpenGL or executing episode code."""

import hashlib
import json
import math
import re
import sqlite3
from pathlib import Path

ARCHIVE = "c8a66625e716d85df27cdb54b1d5ccf3536aa1ad600306328b94480600322e33"


def archived():
    return (
        hashlib.sha256(
            Path("episode.json").read_bytes().replace(b"\r\n", b"\n")
        ).hexdigest()
        == ARCHIVE
    )


def require(ok, message):
    if not ok:
        raise ValueError(message)


def geometry(parts):
    """Hash normalized shape and relative placement, ignoring finishes and motion."""
    require(
        isinstance(parts, list) and 3 <= len(parts) <= 150, "Use 3–150 parts per model"
    )
    rows = []
    for part in parts:
        require(isinstance(part, list) and len(part) in (7, 8), f"Bad part {part}")
        color, x, y, z, w, h, d, *options = part
        opt = options[0] if options else {}
        require(re.fullmatch("[a-fA-F0-9]{6}", color), f"Bad hex color {color}")
        require(
            isinstance(opt, dict)
            and set(opt)
            <= {"angle", "round", "text", "dx", "dy", "dz", "turn", "phase", "oval"},
            f"Unknown part options {opt}",
        )
        numbers = part[1:7] + [v for k, v in opt.items() if k not in ("text", "oval")]
        require(
            all(
                type(v) in (float, int) and math.isfinite(v) and abs(v) <= 360
                for v in numbers
            ),
            "Invalid numeric part parameter",
        )
        require(
            min(w, h, d) >= 0.02
            and max(w, h, d) <= 8
            and max(abs(x), abs(y), abs(z)) <= 5,
            "Part outside size or position limits",
        )
        require(0 < opt.get("round", 0.15) <= 0.5, "round must be in (0, 0.5]")
        require(type(opt.get("oval", False)) is bool, "oval must be boolean")
        label = opt.get("text", "")
        require(
            isinstance(label, str)
            and len(label) <= 18
            and (not label or (min(w, h) >= 0.3 and label.strip())),
            "Bad decal",
        )
        require(not (label and opt.get("oval")), "Use a separate flat part for text")
        rows.append(
            (x, y, z, w, h, d, opt.get("angle", 0) % 180, opt.get("oval", False))
        )
    origin = [min(row[i] for row in rows) for i in range(3)]
    scale = max(max(row[3:6]) for row in rows)
    normalized = sorted(
        tuple(
            round((v - (origin[i] if i < 3 else 0)) / scale, 4)
            for i, v in enumerate(row[:6])
        )
        + (round(float(row[6]), 3), row[7])
        for row in rows
    )
    canonical = [[0 if x == 0 else x for x in row] for row in normalized]
    return hashlib.sha256(json.dumps(canonical).encode()).hexdigest()


def validate(edition, models):
    records = {}
    visible = set()
    for name, spec in models.items():
        require(
            re.fullmatch("[a-z][a-z0-9_]{0,47}", name), f"Invalid model name {name}"
        )
        story = spec["story"]
        require(type(story) is int and 1 <= story <= 6, f"Invalid story for {name}")
        key = geometry(spec["parts"])
        require(
            key not in records, f"Duplicate geometry for {name} and {records.get(key)}"
        )
        records[key] = (name, story)
    cover = edition["cover"]
    require(
        len(cover) == 3 and set(cover) <= models.keys(),
        "Cover needs three local models",
    )
    require(
        len({models[name]["story"] for name in cover}) == 3,
        "Feature three stories on the cover",
    )
    for index, take in enumerate(edition["takes"]):
        chapter = take["chapter"]
        for name in [take["prop"], *take.get("props", [])]:
            require(name in models, f"Take {index}: missing original model {name}")
            require(
                not chapter or models[name]["story"] == chapter,
                f"Take {index}: {name} belongs to another story",
            )
        if chapter and index != len(edition["takes"]) - 1:
            visible.update(take.get("props", [take["prop"]]))
    require(visible == set(models), "Every model must appear in its own report")
    require(
        {models[name]["story"] for name in visible} == set(range(1, 7)),
        "All six reports need original geometry",
    )
    return records


def history(db, edition, records, save=False):
    """Only completed renders claim geometry. Permit re-exports of the same story."""
    with sqlite3.connect(db) as con:
        con.execute(
            "CREATE TABLE IF NOT EXISTS shapes (digest TEXT PRIMARY KEY, owner TEXT)"
        )
        for key, (name, story) in records.items():
            owner = json.dumps([edition["date"], story, edition["heads"][story]])
            if save:
                con.execute("INSERT OR IGNORE INTO shapes VALUES (?,?)", (key, owner))
            prior = con.execute(
                "SELECT owner FROM shapes WHERE digest=?", (key,)
            ).fetchone()
            require(
                not prior or prior[0] == owner,
                f"{name} reuses geometry from {prior}. Build a new model.",
            )


def check(db, save=False):
    if archived():
        return
    require(
        Path("models.json").is_file(),
        "New reports require original geometry in models.json. See MODELS.md.",
    )
    edition = json.loads(Path("episode.json").read_text())
    models = json.loads(Path("models.json").read_text())
    records = validate(edition, models)
    history(db, edition, records, save)
    Path("geometry.json").write_text(json.dumps(records, indent=2))


if __name__ == "__main__":
    import sys

    check(sys.argv[1], save=True)
