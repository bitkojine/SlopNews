"""Fail on broken streams, misaligned audio, wrong aspect ratio or overlong edits."""

import json, subprocess, sys
from pathlib import Path

video = Path(sys.argv[1])
if "--delivery" in sys.argv:
    from engine.delivery import check_size

    check_size(video)
data = json.loads(
    subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-of", "json", video]
    )
)
v, a = [
    next(s for s in data["streams"] if s["codec_type"] == k) for k in ("video", "audio")
]
assert (v["width"], v["height"], v["codec_name"], v["pix_fmt"]) == (
    720 if "--mobile" in sys.argv else 1080,
    1280 if "--mobile" in sys.argv else 1920,
    "h264",
    "yuv420p",
)
assert v["avg_frame_rate"] == "24/1" and a["codec_name"] == "aac"
assert abs(float(a["duration"]) - float(v["duration"])) < 0.05
assert 0 < float(v["duration"]) <= float(sys.argv[2])
if "--exact" in sys.argv:
    assert float(v["duration"]) == float(sys.argv[2])
    assert abs(float(a["duration"]) - float(sys.argv[2])) <= 0.001
    assert int(v["nb_frames"]) == 24 * int(sys.argv[2])
    assert video.with_suffix(".srt").exists()
sub = video.with_suffix(".srt")
if sub.exists():

    def seconds(tc):
        h, m, s = tc.replace(",", ".").split(":")
        return 3600 * int(h) + 60 * int(m) + float(s)

    end = 0.0
    for block in sub.read_text().strip().split("\n\n"):
        start, stop = map(seconds, block.splitlines()[1].split(" --> "))
        assert end <= start < stop
        end = stop
    assert abs(end - float(v["duration"])) < 0.05
    if "--exact" in sys.argv:
        assert end == float(sys.argv[2])
if "--stage" in sys.argv:
    from stage_check import scan

    count = scan(video)
    if count != int(v["nb_frames"]):
        raise SystemExit(f"Decoded {count} frames, expected {v['nb_frames']}")
else:
    subprocess.run(
        ["ffmpeg", "-v", "error", "-xerror", "-i", video, "-f", "null", "-"], check=True
    )
print(video, v["duration"], "seconds, passed technical checks")
