"""Inventory arrows and tie visual review to the exact preview and inputs."""

import argparse
import hashlib
import json
from pathlib import Path

INPUTS = ("episode.json", "models.json", "pointers.json")
RENDERER_FILES = ("props.py", "show.py", "studio.py", "storyboard.py", "models.py", "pointers.py")
RECEIPT = "Pointer-Preview.json"
APPROVAL = "pointer-review.json"
PHASES = (0, 15, 30, 45, 59)


def read(path):
    return json.loads(path.read_text())


def inventory(issue):
    models = read(issue / "models.json")
    path = issue / "pointers.json"
    if not path.is_file():
        raise ValueError("Add pointers.json listing every prop; use [] after confirming a prop has no pointers.")
    records = read(path)
    if not isinstance(records, dict) or set(records) != set(models):
        raise ValueError("pointers.json must list exactly the models.json IDs")
    for prop, targets in records.items():
        if not isinstance(targets, list) or any(
            not isinstance(target, str) or not target.strip() or len(target) > 160
            for target in targets
        ):
            raise ValueError(f"{prop}: list each arrow/pointer's intended direction and target")
        if len(set(targets)) != len(targets):
            raise ValueError(f"{prop}: describe each pointer separately")
    return records


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def preview_plates(issue, build):
    records = inventory(issue)
    if not any(records.values()):
        return
    from PIL import Image, ImageDraw

    files = []
    for prop, targets in records.items():
        if not targets:
            continue
        plate = Image.new("RGB", (800, 670), "#161c2f")
        drawer = ImageDraw.Draw(plate)
        drawer.text((16, 12), f"POINTER REVIEW: {prop}", fill="white", font_size=23)
        for index, frame in enumerate(PHASES):
            x, y = 16 + 256 * (index % 3), 54 + 278 * (index // 3)
            plate.paste(build(prop, frame / 60).resize((244, 244)), (x, y))
            drawer.text((x, y + 249), f"Rotation frame {frame}/60", fill="white", font_size=16)
        drawer.text((16, 624), "Check tip, direction, joins, contrast, occlusion and clipping.", fill="white", font_size=18)
        name = f"Pointer-{prop}.jpg"
        plate.save(issue / name, quality=94)
        files.append(name)
    receipt = {
        "inputs": {name: digest(issue / name) for name in INPUTS},
        "renderer": {name: digest(issue / name) for name in RENDERER_FILES},
        "plates": {name: digest(issue / name) for name in files},
        "pointers": {prop: targets for prop, targets in records.items() if targets},
    }
    (issue / RECEIPT).write_text(json.dumps(receipt, indent=2) + "\n")


def validate_review(issue, review):
    expected = read(issue / RECEIPT)
    if (
        not isinstance(review, dict)
        or review.get("preview") != expected
        or review.get("inspected") != expected["pointers"]
    ):
        raise ValueError("Pointer review is missing, incomplete, or stale. Preview and inspect all pointers again.")


def capture_review(issue, preview, inspected):
    receipt = read(preview / RECEIPT)
    if receipt["inputs"] != {name: digest(issue / name) for name in INPUTS} or receipt["plates"] != {
        name: digest(preview / name) for name in receipt["plates"]
    }:
        raise ValueError("Preview inputs or pointer sheets changed. Preview and inspect again.")
    review = {"preview": receipt, "inspected": inspected}
    validate_review(preview, review)
    (issue / APPROVAL).write_text(json.dumps(review, indent=2) + "\n")


def require_review(issue):
    if not any(inventory(issue).values()):
        return
    if not (issue / RECEIPT).is_file():
        raise ValueError("Pointer preview sheets were not generated; cannot render.")
    try:
        review = read(issue / APPROVAL)
    except FileNotFoundError as e:
        raise ValueError("Inspect every Pointer-*.jpg and its storyboard shots, then record the review before rendering.") from e
    validate_review(issue, review)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Record the pointers actually inspected in a SlopNews preview.")
    parser.add_argument("issue", type=Path)
    parser.add_argument("preview", type=Path)
    parser.add_argument("inspected", type=Path, help="JSON object of inspected prop IDs and their individual pointer descriptions")
    args = parser.parse_args()
    capture_review(args.issue, args.preview, read(args.inspected))
