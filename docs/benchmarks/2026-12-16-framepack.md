# Frame composition benchmark: 16 December 2026

**Decision:** Do not add Rust or ship either prototype yet. The optimized Python path matched or beat Rust within the observed timing spread, and both alternatives need a full-episode comparison before a production change.

## Baseline and scope

- Base commit: `a6326908fad86303c21ca3332ee0ec28132bd3eee505e3968231ac586cf47ab4`.
- Public fixture: the repository's `example` edition. The first instrumented build reached 4,800 composed frames. It recorded **45.33 s** in narration, **4.22 s** in mixing, **22.85 s** generating prop frames, and **62.83 s** composing and encoding. The attempt ended after frame export during a concurrent timing-hook edit, so **143.02 s through composition, ~724 MiB aggregate RSS** is a partial profile, not a full-build time.
- The controlled comparison encodes 432 1080×1920 frames at 24 frames per second, using six 72-frame windows across the public example, including the opening and end. All variants use the original Pillow resize, the same FFmpeg 7.1.6/libx264 encoder flags, and an equivalent wipe/ident fallback. Rust only replaces the RGB buffer copy and tile placement via a shared library. Packed Python reuses a bytearray and copies rows with memoryviews.
- Debian 13/x86-64, AMD EPYC 9V45, same worker and CPU affinity 6–8, Python 3.12/Pillow 13, Rust 1.85.1 `-C opt-level=3 -C codegen-units=1`. The fresh episode used CPUs 0–5 concurrently; shared machine load can still move timings. Results are five alternating-order trials with cached source assets; each trial starts fresh Python and encoder processes.
- Peak memory is the maximum of the summed resident sets of the benchmark process group sampled every 75 ms. This includes FFmpeg and may double-count shared pages or miss short peaks; it is not cgroup-measured memory.

## Results

| Implementation | Elapsed trials (s) | Median (s) | Range (s) | Peak RSS trials (MiB) | Median trial peak (MiB) |
|---|---|---:|---|---|---:|
| Stock Pillow | 9.818, 7.833, 8.059, 7.838, 8.000 | 8.000 | 7.833–9.818 | 702.7, 704.3, 742.0, 710.0, 707.0 | 707.0 |
| Packed-frame Python | 7.336, 7.704, 7.744, 8.848, 8.726 | 7.744 | 7.336–8.848 | 747.6, 717.4, 729.0, 723.9, 717.1 | 723.9 |
| Rust frame packing | 8.262, 7.837, 7.207, 8.016, 7.355 | 7.837 | 7.207–8.262 | 713.0, 713.8, 712.6, 728.5, 707.3 | 713.0 |

Correctness: all three encoded outputs were byte-identical (SHA-256 `eb071c80d66be0a71a65b67526f95b12c83633eaa493caa85e6059e154b6d95f`). The original and Rust raw 432-frame SHA-256 also matched before timed trials (`80198baf3f05e9ed64d5373a8a786a4c235a527db98c97a3751060d828c1e155`). This does not constitute a full-edition performance or quality validation of the variants.

## Reproduce

From the repository root, render the public archive with `bash build.sh example render`. Run the paired-trial driver against that run directory as its working directory. Benchmark sources and raw trial summaries are in [framepack-2026-12-16/](framepack-2026-12-16/). Compile `rustc --crate-type cdylib -C opt-level=3 -C codegen-units=1 framepack.rs -o libframepack.so`; then use `PYTHONPATH=$PWD python /path/to/measure.py trial-name taskset -c 6-8 python /path/to/framebench.py VARIANT encode /path/to/sample.mp4` (replace CPU list on other hosts). Rotate `python`, `packed-python`, and `rust` in trial order. Compare hashes of the outputs. The bundle contains the individual trial summaries.

Next: break up render timing into Pillow resize/packing vs encoder wait, then try the smallest verified Python packing improvement or an encoder/preview change on several complete episodes. Treat narration as a separate opportunity: it already calls native ONNX kernels, so benchmark bounded parallel synthesis before considering a language rewrite.
