# Make an edition

Use the [README](README.md) setup first. Work from the repository root in an activated environment. Keep the dated example intact.

```bash
mkdir -p work
issue=$(mktemp -d work/issue-XXXXXX)
cp example/{episode.json,checks.md,sources.md} "$issue/"
echo "$issue"
```

## Art comes first

The three copied files provide the timing and reporting structure. **Create a fourth file, models.json, from scratch.** Follow [the model guide](MODELS.md). Sketch the visual idea for each report before assigning its takes. Delete the old labels dictionary. Replace all prop references. The example is a replay of a historical edition and cannot supply models to a new one.

## Reporting

Replace both Markdown files. In sources.md write the edition date, disclose synthetic narration and illustrative graphics, then supply six headings like `## 00:00  Story title` in order. Keep the two spaces after the timestamp. The mixer rewrites chapter times. Include actual HTTPS links in each section. In checks.md map each claim to evidence and record when you checked it, uncertainty, contrary evidence and corrections. This file is appended to the viewer's source document. Keep private notes elsewhere.

A launch price can expire. An approval may cover only supervised use. Five sites quoting the same demo still give you one demo. Check the original, attribution, geography, date, sample size and comparison baseline. Use “Additional reporting” for stories sourced outside a supplied feed. Preserve that credit in any per-take overrides.

## Edit episode.json

The mixer still uses fixed cue positions. Keep all 52 takes in playback order. Replace all example content, including optional overrides. A safe way to start is to retain only chapter numbers and write fresh take objects.

- Set date, the two short brand words, three cover prop IDs, seven heads and seven credits. Index zero is the teaser chapter. Use a short source credit on each teaser. The first two takes tease the stories. The third and last play over logo cards. Rewrite their spoken names too.
- Keep chapters 0 through 6 contiguous and in order. Start with the example distribution. Keep the sign-off in chapter 6. Use about 195–215 seconds of raw English speech. Aim for similar take lengths to the sample.
- Each take needs a chapter number, prop and text. Use | for a line break and ~ for a caption change. Use up to three short rows per caption. Example follows.

```json
{"chapter":1,"prop":"your_new_model","text":"Who can use it?~Start with|the fine print."}
```

- Optional credit overrides the chapter source. Optional captions and props arrays supply one item per caption. Captions change only the display. They can silently contradict the voice. Remove them when rewriting. The first teaser also supports the archive's special two-caption split.
- Assign each report original local models. Make the three cover choices from three distinct reports. Use the same story’s models in its teaser.
- Review English pronunciation substitutions in engine/anchor.py, especially acronyms. The two-part wordmark is editable. Filenames and visual style stay SlopNews.

## Build and repair

```bash
bash build.sh "$issue" check
bash build.sh "$issue" preview
bash build.sh "$issue" render
```

Each command prints a new output directory. Review SlopNews-Preview.jpg and bulletin/props.jpg before rendering. Edit the input directory, never the temporary copy. Check bulletin/times for synthesized lengths. Voice tempo must fall strictly between 0.95 and 1.22. Shorten rushed scripts or add useful context to short ones. For a caption timing failure, simplify the affected take. The internal ID shown in an assertion maps to a playback position via the order list in engine/show.py.

The final build checks both MP4s and their matching SRTs. The default file must pass `python verify.py path/to/SlopNews.mp4 200 --exact --stage --delivery`. Keep the larger SlopNews-Master.mp4 for editing. Return the preview-safe SlopNews.mp4 first.

For an earlier oversized export, keep the old file intact and use a separate delivery directory. Set `old` to the earlier render directory, then run these commands from the repository root.

```bash
dest=$(mktemp -d)
cp "$old/SlopNews.srt" "$dest/"
python engine/delivery.py "$old/SlopNews.mp4" "$dest/SlopNews.mp4"
python verify.py "$dest/SlopNews.mp4" 200 --exact --stage --delivery
```
 Keep Python assertions enabled. Check the full video for clipped or tiny text, speech, visual accuracy and attribution. The contact sheet samples only one frame per five seconds.

## The black bar regression

The first caption frame shrinks an 800 px tile to 756 px. An out-of-bounds crop used to add 22 black pixels at both edges. paste_on_stage now intersects the tile with the real viewport. test_stage.py exercises the spring entry and boundary sizes. stage_check.py samples both edges on **every decoded frame**. It targets this specific problem. If the stage moves or the palette changes, update the sample region and test against a known failure.
