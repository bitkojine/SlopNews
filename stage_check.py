"""Decode every frame and look for the SlopNews tile-padding failure."""

import subprocess
import sys
import numpy as np


def scan(video):
    # Point sampling at normalized y=335 and y=1105 on a 1920-high canvas.
    # The right half of the tile stays visible through the chapter wipe.
    # Gray conversion maps limited-range black to zero. The intentional
    # dark-blue logo cards are brighter than the black padding.
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-xerror",
        "-threads",
        "2",
        "-i",
        str(video),
        "-map",
        "0:v:0",
        "-vf",
        "scale=108:192:flags=neighbor,format=gray,crop=20:80:64:32",
        "-fps_mode",
        "passthrough",
        "-f",
        "rawvideo",
        "pipe:1",
        "-map",
        "0:a:0",
        "-f",
        "null",
        "-",
    ]
    pixels = subprocess.check_output(cmd)
    frames = np.frombuffer(pixels, np.uint8).reshape(-1, 80, 20)
    bands = frames[:, [1, 78], :]
    # Require both horizontal strips on the same frame. Ignore narrow objects.
    hits = np.flatnonzero(((bands < 12).mean(axis=2) >= 0.9).all(axis=1))
    print(f"{video}: {len(frames)} frames decoded, {len(hits)} paired black bars")
    if len(hits):
        raise SystemExit(f"Black stage padding at zero-based frames {hits.tolist()}")
    return len(frames)


if __name__ == "__main__":
    scan(sys.argv[1])
