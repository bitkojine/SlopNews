import os
from pathlib import Path
import sys
import hashlib
import ctypes
import math
import subprocess

from PIL import Image, ImageDraw

import show

variant, mode, destination = sys.argv[1:]
rust = variant == "rust"
packed = variant == "packed-python"
if packed:
    out = bytearray(1080 * 1920 * 3)
    out_view = memoryview(out)
size = 1080 * 1920 * 3
if rust:
    lib = ctypes.CDLL(str(Path(__file__).with_name("libframepack.so")))
    compose = lib.compose
    compose.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_char_p, ctypes.c_size_t, ctypes.c_size_t]
    compose.restype = ctypes.c_int
    out = bytearray(size)
    out_addr = ctypes.addressof((ctypes.c_ubyte * size).from_buffer(out))

ranges = ((0, 72), (540, 612), (1320, 1392), (2240, 2312), (3264, 3336), (4728, 4800))
shots, _, _ = show.timeline()
last = -1
total = 0
digest = hashlib.sha256()
if mode == "encode":
    encoder = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
        "1080x1920", "-r", "24", "-i", "-", "-c:v", "libx264", "-threads", "3",
        "-preset", "superfast", "-crf", "16", "-pix_fmt", "yuv420p", destination],
        stdin=subprocess.PIPE
    )
else:
    sink = open(os.devnull, "wb")

for i, s, e, ss, parts in shots:
    ch, obj, _ = show.script[i]
    ch = int(ch)
    for k, line in enumerate(parts):
        start = ss[k]
        length = (ss + [e])[k + 1] - start
        chosen = [f for f in range(length) if any(lo <= start + f < hi for lo, hi in ranges)]
        if not chosen:
            last = ch
            continue
        backdrop = show.base(i, line, ch)
        base_bytes = backdrop.tobytes() if (rust or packed) else None
        prop = show.secondary.get(i, [obj] * len(parts))[k]
        for j in chosen:
            phase = j + 7 * i + 11 * k
            wipe = ch != last and ch > 0 and j < 6
            if (rust or packed) and i not in (35, 60) and not wipe:
                side = round(928 + 46 * j / length - 172 * math.exp(-j * .31) * math.cos(.45 * j))
                tile = show.art(prop, int(phase * 1.25) % 60).resize((side, side), Image.Resampling.BILINEAR)
                if rust:
                    if compose(out_addr, base_bytes, tile.tobytes(), side, side):
                        raise ValueError(f"Unexpected art size {side}")
                else:
                    out_view[:] = base_bytes
                    tile_view = memoryview(tile.tobytes())
                    x = (514 - side // 2) * 3
                    y = 718 - side // 2
                    stride = side * 3
                    for row in range(max(y, 318), min(y + side, 1118)):
                        d, src = row * 3240 + x, (row - y) * stride
                        out_view[d:d + stride] = tile_view[src:src + stride]
                raw = out
            else:
                if i in (35, 60):
                    frame = show.ident(i, j, length)
                else:
                    frame = backdrop.copy()
                    show.place(frame, prop, phase, j, length)
                    if wipe:
                        d = ImageDraw.Draw(frame)
                        x = round(700 * (1 - j / 6) ** 2)
                        d.polygon([(0, 0), (x, 0), (x - 480, 1920), (0, 1920)], fill=show.red)
                        d.polygon([(0, 0), (x - 100, 0), (x - 580, 1920), (0, 1920)], fill=show.lime)
                raw = frame.tobytes()
            if mode == "encode":
                encoder.stdin.write(raw)
            elif mode == "hash":
                digest.update(raw)
            else:
                sink.write(raw)
            total += 1
        last = ch
assert total == 432, total
if mode == "encode":
    encoder.stdin.close()
    assert encoder.wait() == 0
elif mode == "hash":
    print(digest.hexdigest())
print(f"Frames: {total}")
