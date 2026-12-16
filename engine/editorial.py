"""Review narration and caption-to-model choices before an expensive render."""

import csv
from pathlib import Path


def plain(text):
    return " ".join(text.replace("|", " ").replace("~", " ").split())


def review(takes, headlines, archive=False):
    """The third take and sign-off are logo cards. All other takes show models."""
    last = len(takes) - 1
    rows, problems = [], []
    for index, take in enumerate(takes):
        chapter = take["chapter"]
        blocks = take.get("captions", take["text"].split("~"))
        props = take.get("props", [take["prop"]] * len(blocks))
        logo = index in (2, last)
        if logo:
            role = "Brand"
        elif not chapter:
            role = "Headline"
        elif takes[index - 1]["chapter"] != chapter:
            role = "Lead"
        elif index == last - 1 or takes[index + 1]["chapter"] != chapter:
            role = "Close"
        else:
            role = "Detail"
        # This catches question hooks, not humor or factual errors in general.
        if role != "Detail" and not archive:
            if any("?" in line or "？" in line for line in [take["text"], *blocks]):
                problems.append(f"Take {index + 1} ({role}, {headlines[chapter]})")
        for block, prop in zip(blocks, props, strict=True):
            rows.append(
                (
                    index + 1,
                    headlines[chapter],
                    role,
                    plain(take["text"]),
                    plain(block),
                    "Logo" if logo else prop,
                )
            )
    if problems:
        raise ValueError(
            "Use direct statements for headlines, leads, closes and branding. "
            "Rewrite these questions in speech and captions:\n" + "\n".join(problems)
        )
    return rows


if __name__ == "__main__":
    from models import archived
    from show import edition, heads, order, takes

    rows = review([takes[i] for i in order], heads, archived())
    with Path("Editorial.tsv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, delimiter="\t")
        writer.writerow(["Take", "Story", "Role", "Narration", "Caption", "Visual"])
        writer.writerows(rows)
    print("Review Editorial.tsv for clarity, accuracy and visual relevance.")
