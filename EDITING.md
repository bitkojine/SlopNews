# Make an edition

Use the [README](README.md) setup first. Work from the repository root in an activated environment. Keep the dated example intact.

```bash
mkdir -p work
issue=$(mktemp -d work/issue-XXXXXX)
cp example/{episode.json,checks.md,sources.md} "$issue/"
echo "$issue"
```

## Editorial standard

Clarity comes first. Report the news in plain language. No jokes, puns, punchlines, comic asides or visual gags. Open with what changed and who is affected. Close with a useful fact or limitation. Every illustration must explain the reporting.

1. Write one sentence stating the verified change for each story. Put it first. Follow with the evidence, who is affected and why it matters. Attribute estimates and distinguish plans from completed events.
2. Use short spoken sentences and familiar words. Explain acronyms. Give numbers their units and comparisons their baselines. Use numerals on screen for prices, dates and measurements, and check that they match the spoken values. Let pace come from concise writing. If the script runs short, add verified context or useful qualifications.
3. Write direct statements for the opening headlines, first and last take of each report, and both logo cards. Avoid rhetorical questions throughout. Use a neutral sign-off such as “That’s SlopNews.”
4. Review the narration alone, then the visuals without sound. Remove anything that distracts from the subject or creates a false impression. For example, a report on the Echo Show 16 could open with “Amazon has started shipping the Echo Show 16.” Show the display, then illustrate how an email becomes a calendar entry. A school bus suggests a transport story and should be removed.

The archive preserves older writing for reproducibility. Use its timing and file structure only.

## Check story history

Follow [NEWSROOM.md](NEWSROOM.md) before choosing events. Create stories.json with six fresh claims and supporting links. Complete the reporting and script, then run `python newsroom.py check "$issue"` before modeling. Existing editions need the story file for a fresh build. The archived example remains replayable.

## Plan visuals after reporting

The three copied files provide the timing and reporting structure. **Create models.json, from scratch.** Follow [the model guide](MODELS.md). Sketch the visual idea for each report before assigning its takes. Delete the old labels dictionary. Replace all prop references. The example is a replay of a historical edition and cannot supply models to a new one.

## Reporting

Replace both Markdown files. In sources.md write the edition date, disclose synthetic narration and illustrative graphics, then supply six headings like `## 00:00  Story title` in order. Keep the two spaces after the timestamp. The mixer rewrites chapter times. Include actual HTTPS links in each section. In checks.md map each claim to evidence and record when you checked it, uncertainty, contrary evidence and corrections. This file is appended to the viewer's source document. Keep private notes elsewhere.

A launch price can expire. An approval may cover only supervised use. Five sites quoting the same demo still give you one demo. Check the original, attribution, geography, date, sample size and comparison baseline. Use “Additional reporting” for stories sourced outside a supplied feed. Preserve that credit in any per-take overrides.

## Edit episode.json

The mixer still uses fixed cue positions. Keep all 52 takes in playback order. Replace all example content, including optional overrides. A safe way to start is to retain only chapter numbers and write fresh take objects.

- Set date, the two short brand words, three cover prop IDs, seven heads and seven credits. Index zero is the teaser chapter. Use a short source credit on each teaser. The first two takes summarize two verified changes. The third and last play over logo cards. Rewrite their spoken names too.
- Keep chapters 0 through 6 contiguous and in order. Start with the example distribution. Keep the sign-off in chapter 6. Use about 195–215 seconds of raw English speech. Aim for similar take lengths to the sample.
- Each take needs a chapter number, prop and text. Use | for a line break and ~ for a caption change. Use up to three short rows per caption. Example follows.

```json
{"chapter":1,"prop":"your_new_model","text":"The update adds|a setting to disable~generative AI tools."}
```

- Optional credit overrides the chapter source. Optional captions and props arrays supply one item per caption. Captions change only the display. They can silently contradict the voice. Remove them when rewriting. The first teaser also supports the archive's special two-caption split.
- Assign each report original local models. Make the three cover choices from three distinct reports. Use the same story’s models in its teaser.
- Review English pronunciation substitutions in engine/anchor.py, especially acronyms. The two-part wordmark is editable. Filenames and visual style stay SlopNews.

### Pronunciation of “live”

Keep the word spelled `live` in the script and captions. Any take containing it must include `live_pronunciations` with one entry per occurrence, in spoken order. Choose from context: `"verb"` for inhabiting or surviving, with the vowel in *give* (“live for a long time”); `"active"` for online, on air, or happening now, with the vowel in *five* (“it’s live in production”, “live stream”). For a take containing both:

```json
{"chapter":1,"prop":"camera","text":"They live nearby. The feed is live.","live_pronunciations":["verb","active"]}
```

The preflight rejects missing or mismatched entries. The voice renderer passes the selected phonemes to synthesis; captions are unchanged. Check the synthesized takes in context before delivery, and choose a different wording if the sense or delivery is unclear.

## Build and repair

```bash
bash build.sh "$issue" check
bash build.sh "$issue" preview
bash build.sh "$issue" render
```

Each command prints a new output directory. New editions need a pointer inventory. If any props contain arrows or pointers, [inspect the dedicated preview sheets and record the review](MODELS.md#review-every-3d-arrow-or-pointer) before running render. Read Editorial.tsv for every spoken take, caption and visual assignment. Preflight rejects question marks in speech or caption overrides on headlines, story leads, closes and branding for new editions. It cannot judge humor or relevance. Review every Storyboard-*.jpg page left to right, top to bottom. These pages show the cover, logo cards and a sample of every caption with the selected model. Compare them to the reporting and inspect bulletin/props.jpg before rendering. SlopNews-Preview.jpg alone skips shots. Edit the input directory, never the temporary copy. Check bulletin/times for synthesized lengths. Voice tempo must fall strictly between 0.95 and 1.22. Shorten rushed scripts or add useful context to short ones. For a caption timing failure, simplify the affected take. The internal ID shown in an assertion maps to a playback position via the order list in engine/show.py.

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


## Episode timing

Start a timing log when research begins. Put it in the working edition so check, preview, render and manual steps share a single log:

```bash
export SLOPNEWS_TIMING_LOG="$(realpath -m "$issue/Timing.jsonl")"
start=$(date -u +%FT%T.%NZ)
# Research, verify and shortlist the stories here.
python engine/timing.py record research "$start" "$(date -u +%FT%T.%NZ)"
# The build records substeps, elapsed time and exit status, even on failure.
bash build.sh "$issue" preview
python engine/timing.py report > "$issue/Timing.md"
```

Record research and verification, script editing, model design, visual inspections, fixes and failed attempts, final playback checks, packaging and uploads, and handoff. Use meaningful separate labels for separate stages; record a retry rather than overwriting the first attempt. Add a note if a time is reconstructed or a phase overlapped another. Do not invent times. Automate shell-based steps with `python engine/timing.py run phase -- command` where convenient.

The build records its own setup, checks, assets, preview, speech, mix, models, frame composition, encode, and verification. Each build has a distinct run ID. Without an explicit log path, the default is `Timing.jsonl` in that run's output directory; keep the episode-level log when there are multiple runs. Build totals and finishing totals contain their substeps. Use the root elapsed span to judge overall time, not the sum of overlapping entries. Share the report privately with the deliverables and retain the JSONL for comparison. Add handoff timing after the send is verified.
