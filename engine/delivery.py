"""Make the default MP4 small enough for a 48 MB chat preview."""

from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

# Leave headroom even when the host counts decimal bytes.
LIMIT = 46_000_000


def check_size(path):
    size = path.stat().st_size
    if not 0 < size <= LIMIT:
        raise ValueError(f"{path}: {size:,} bytes outside delivery budget of {LIMIT:,}")
    print(f"{path}: {size:,} bytes within delivery budget", flush=True)


def deliver(master, target):
    if master.resolve() == target.resolve():
        raise ValueError("Choose a separate output path to preserve the master")
    with tempfile.TemporaryDirectory(dir=target.parent) as temp:
        candidate = Path(temp) / "delivery.mp4"
        if master.stat().st_size <= LIMIT:
            shutil.copyfile(master, candidate)
        else:
            # At 200 s, 1540 kb/s plus 192 kb/s AAC leaves room for
            # two seconds of encoder buffer, the MP4 container and indices.
            for rate, quality in [(1540, 21), (1190, 24)]:
                subprocess.run(
                    [
                        "ffmpeg",
                        "-v",
                        "error",
                        "-xerror",
                        "-y",
                        "-threads",
                        "2",
                        "-i",
                        master,
                        "-map",
                        "0:v:0",
                        "-map",
                        "0:a:0",
                        "-c:v",
                        "libx264",
                        "-threads",
                        "2",
                        "-preset",
                        "veryfast",
                        "-pix_fmt",
                        "yuv420p",
                        "-crf",
                        str(quality),
                        "-maxrate",
                        f"{rate}k",
                        "-bufsize",
                        f"{2*rate}k",
                        "-c:a",
                        "copy",
                        "-movflags",
                        "+faststart",
                        candidate,
                    ],
                    check=True,
                )
                if candidate.stat().st_size <= LIMIT:
                    break
        check_size(candidate)
        candidate.replace(target)
    print(f"Share {target} first. Keep {master} for editing.")


if __name__ == "__main__":
    deliver(Path(sys.argv[1]), Path(sys.argv[2]))
