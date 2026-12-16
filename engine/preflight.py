"""Check the material before synthesis or rendering."""

from show import order, script, secondary, lineparts, heads, credit, Path
import re

assert len(set(order)) == len(order), "Give repeated takes distinct IDs"
assert len(heads) == 7 and len(credit) == 7
assert list(dict.fromkeys(script[i][0] for i in order)) == list("0123456")
assert (
    len(re.findall(r"^## [0-9]{2}:[0-9]{2}  ", Path("sources.md").read_text(), re.M))
    == 6
)
for i in order:
    chapter, prop, words = script[i]
    displayed = lineparts(i)
    assert len(displayed) == (2 if i == 33 and len(displayed) == 2 else 1 + words.count("~")), i
    if i in secondary:
        assert len(secondary[i]) == len(displayed), i
    for block in displayed:
        assert block.count("|") < 3 and all(block.split("|")), (i, block)
print(len(order), "takes checked. Review the rendered captions against the audio.")

from show import edition, cover_props

allowed = set("paper stack scan report phone digits cab ticket map wheel flag alert mac calendar wave clock paddle ball bot fast code".split())
chapters = [int(script[i][0]) for i in order]
assert chapters == sorted(chapters) and chapters.count(0) == 3
assert len(cover_props) == 3 and set(cover_props) <= allowed
assert len(edition["brand"]) == 2 and all(edition["brand"])
assert all(label.strip() for label in edition["labels"].values())
assert Path("checks.md").read_text().strip()
for chapter in re.split(r"^## [0-9]{2}:[0-9]{2}  ", Path("sources.md").read_text(),flags=re.M)[1:]:
    assert "https://" in chapter, "Missing source URL in " + chapter.splitlines()[0]
for i in order:
    assert script[i][1] in allowed and set(secondary.get(i, [])) <= allowed
    assert script[i][2].strip(), i
