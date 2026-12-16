Read the shared production rules first: [English](docs/news-rules.md) · [Lietuviškai](docs/naujienu-taisykles.md). Update both rulebooks together. The Lithuanian edition is **Žinių košė**; never open with “Čia Lietuvos žinios”.

Clarity comes first. Report the news in plain language. No jokes, puns, punchlines, comic asides or visual gags. Open with what changed and who is affected. Close with a useful fact or limitation. Every illustration must explain the reporting. Read the editorial rules in [EDITING.md](EDITING.md) before drafting.

For a video request follow [docs/skill.md](docs/skill.md). For development preserve the sample inputs, run the example checks and preview, and verify any changed video or audio path with a full render. Preserve the 200-second clock and stage regression tests. Never commit private editions, credentials, downloaded models or generated working directories.

Before selecting stories read [NEWSROOM.md](NEWSROOM.md). Review the user’s history, including modeled previews. Never recycle a story. Follow-ups require verified new facts. Check the lineup before modeling.

For each new report design original models using [MODELS.md](MODELS.md). Keep the geometry checks enabled. Only replay the old models for the unchanged archive.

Treat the [narration release gate](docs/news-rules.md#narration-release-gate) as stop-ship. Verify intended-use rights and acceptance before any voice swap, then actually listen to the final encode. Do not send an unchecked voice as finished or shareable.

Deliver SlopNews.mp4 first after the --delivery size check. Preserve SlopNews-Master.mp4 for editing. Keep the 46,000,000 byte cap even when the master is much larger.

Before rendering a fresh edition, declare every arrow and pointer, visually inspect its preview and storyboard shots, and record the review as described in MODELS.md. For each spoken “live,” set its contextual pronunciation in the take; see EDITING.md. Do not change caption spelling.

## Performance: benchmark before choosing Rust

Profile the actual SlopNews workflow first. Prototype a release-build Rust version for a measured hot path when there is plausible room to improve it. Keep Rust only when it delivers a repeatable, meaningful speedup on representative workloads without an unjustified increase in peak memory. If the gain is noise, disappears in the affected pipeline run, or comes at an unacceptable memory cost, keep the simpler implementation in whatever language fits. Apply the same speed and memory checks to non-Rust performance changes. Do not rewrite code just to change languages.

- Compare the current implementation and candidate on the same machine, inputs, settings, thread count, and output quality. Measure the changed stage and the affected end-to-end command, not just an isolated microbenchmark. Include startup cost and distinguish cold and warm runs where relevant. Keep external downloads out of timing unless they are the stage being tested.
- Run multiple trials (aim for at least five per implementation) and log the individual wall-clock times, median and spread, and peak memory. For commands with multiple processes, measure peak memory for the whole run with an isolated cgroup or document the limits of the measurement rather than presenting one process's peak as the pipeline's total.
- Put a reproducible record in `docs/benchmarks/` with the command, public or synthetic fixture, commits, environment, timings, peak memory, and ship-or-keep decision. Run the existing correctness checks and preserve the output contract, including duration and visual/audio checks for render changes. Never report a speedup you didn't measure.

Every episode must have a private timing log from research through handoff. Follow [Episode timing](EDITING.md#episode-timing). Log retries and blockers, keep the automatic render events, and deliver the timing report with the episode. Do not publish private episode logs.
