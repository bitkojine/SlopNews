# SlopNews

**Give your coding agent a news desk. Six tech stories, exactly 200 seconds.**

I wanted to know what was happening in tech without opening X. I ended up building a small TV studio that runs on Linux.

[Watch the original episode (MP4, 13 MB)](https://raw.githubusercontent.com/bitkojine/SlopNews/main/docs/episode.mp4) · [Read its sources](example/sources.md) · [See the caveats](example/checks.md)

## Production rules

[English](docs/news-rules.md) · [Lietuviškai](docs/naujienu-taisykles.md)

The Lithuanian edition is **Žinių košė**. It uses a Lithuanian voice adapter, not the default English narration.

## Editorial standard

Clarity comes first. Report the news in plain language. No jokes, puns, punchlines, comic asides or visual gags. Open with what changed and who is affected. Close with a useful fact or limitation. Every illustration must explain the reporting. The historical sample contains jokes. Use the [current editorial rules](EDITING.md) for new reports.

## Point your agent here

Paste this into Codex, Claude Code or another coding agent with web and shell access.

> Read https://raw.githubusercontent.com/bitkojine/SlopNews/main/docs/skill.md and make me today's SlopNews. Explain six verified tech stories clearly, without jokes. Render the 200-second video and return it privately with captions and sources.

Add something like “Focus on European startups. Skip crypto. Call it Compile This.” If you just want to test the machinery, ask it to render the bundled example instead.

## Fresh stories across episodes

Run `python newsroom.py history` and `python newsroom.py leads` to review past reporting and get recent leads from 15 feeds. SlopNews remembers stories once their models reach preview. A follow-up needs a verified change and later evidence. Keep your local history between runs. Read [how to choose six fresh stories](NEWSROOM.md) before making a new edition. Automated matching can miss paraphrases or flag unrelated events.

## How well does it actually work?

**This is an experimental production kit. There is one worked example.** The episode dated 16 December 2026 started with human-selected leads, agent research and a lot of editing. The video above is the corrected original export. Running the example tomorrow will still give you those same six stories.

| What you get | What you still have to do |
| --- | --- |
| Local voice synthesis, a generated soundtrack, animated 3D props, captions and a vertical MP4 | Bring a capable agent or write the edition yourself. Feed discovery runs locally on demand. |
| A prompt and an editable example | Your agent has to find, read and judge sources. There is no live X integration, shared feed, automatic correction service or scheduler. |
| Timing, stream and stage checks | Review the claims, pronunciation, pacing and every visual. A URL can pass the checks and still be wrong. |
| A two-part title and [a 3D model format](MODELS.md) | Design fresh geometry for each story in models.json. The renderer supplies the lighting and animation. You still have 52 fixed takes and an English voice. |

The one-prompt experience depends on your agent. I can't promise it will finish unattended. A fresh topic may take several rewrites. A chat window without command execution cannot render this. No hosted GPU, account or SlopNews API key is required. Your agent, web access and compute may still cost money. Nothing posts to social media.

## Run the example

Target environment is Linux x86-64, Python 3.12, EGL with OpenGL 3.3, and FFmpeg with libx264 and AAC. Mesa software rendering works. Native macOS and Windows are untested. On Ubuntu 24.04, install the prerequisites if needed.

```bash
sudo apt-get update
sudo apt-get install -y git python3.12-venv ffmpeg curl libegl1 libegl-mesa0 libgl1-mesa-dri libsndfile1
git clone https://github.com/bitkojine/SlopNews.git
cd SlopNews
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
bash build.sh example check
bash build.sh example preview
bash build.sh example render
```

Check runs input, geometry and stage tests. Only the archived example can use its old props. Every fresh report requires new 3D models. The local history checks for repeated layouts within this checkout. Review the visuals yourself for near copies. Preview downloads about 120 MB of checksummed assets and creates a cover and sample sheets. Render repeats preview, synthesizes the voice, fits the clock and encodes 4,800 frames. Allow several minutes or longer on CPU. Each run creates a new directory under output/. Keep an eye on disk use. No automatic cleanup runs.

**Share SlopNews.mp4 first.** The default delivery file must fit within 46,000,000 bytes for a 48 MB preview limit. It keeps 1080 × 1920 resolution and the full 200 seconds. Small masters pass through unchanged. Larger ones take another encode and may lose fine detail. The file-size check cannot guarantee playback on every host.

Keep SlopNews-Master.mp4 locally for editing. It can exceed the preview limit. Find SlopNews.srt, SlopNews-Cover.jpg and SlopNews-Sources.md alongside both videos in the printed render directory. **[Make a fresh edition](EDITING.md)** when the sample works.

## Help break it

Try a new topic on a clean machine. [Report where the agent got stuck](https://github.com/bitkojine/SlopNews/issues), including OS, Python version, command and redacted error. For corrections include the episode, timestamp, claim and supporting evidence. Please keep private prompts and credentials out of issues.

The static agent handoff lives in [docs](docs/). GitHub Pages can serve it from main, /docs. All rendering runs on the agent's machine.

## Rights

Original code and documentation are [MIT licensed](LICENSE). The downloader fetches [Kokoro and voices](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0) and [Manrope](https://github.com/google/fonts/tree/main/ofl/manrope) separately. Their upstream licenses apply. Check those terms before redistribution. Linked reporting belongs to its respective publishers. Please identify your own editions clearly.
