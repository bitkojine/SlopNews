"""SlopNews. Each item in the edit list names one recorded take."""

import numpy as np, soundfile as sf
from PIL import Image, ImageFont, ImageDraw
from functools import lru_cache
import sys, subprocess, math
from pathlib import Path

FPS = 24
FRAMES = 200 * FPS
order = [
    33,
    34,
    35,
    1,
    2,
    3,
    42,
    4,
    5,
    43,
    6,
    61,
    57,
    44,
    9,
    10,
    58,
    11,
    12,
    13,
    62,
    48,
    46,
    47,
    14,
    15,
    16,
    38,
    18,
    19,
    20,
    51,
    63,
    49,
    21,
    22,
    59,
    39,
    24,
    52,
    25,
    26,
    40,
    28,
    54,
    29,
    30,
    55,
    64,
    31,
    32,
    60,
]
# IDs preserve the original score cues. The JSON is in playback order.
import json

edition = json.loads(Path("episode.json").read_text())
takes = dict(zip(order, edition["takes"], strict=True))
script = {i: (str(t["chapter"]), t["prop"], t["text"]) for i, t in takes.items()}
heads = edition["heads"]
credit = edition["credits"]
overrides = {i: t["credit"] for i, t in takes.items() if "credit" in t}
secondary = {i: t["props"] for i, t in takes.items() if "props" in t}
cover_props = edition["cover"]


def lineparts(i):
    return takes[i].get("captions", script[i][2].split("~"))


def timeline():
    lengths = []
    audio = {}
    pauses = []
    for i in order:
        a, s = sf.read(f"bulletin/{i}.wav")
        assert s == 24000 and len(a) > 8000
        audio[i] = a
        lengths.append(len(a) / 1000)
        pauses.append(
            15 if i == 60 else 9 if i in (35, 6, 11, 16, 59, 26, 14, 31) else 4
        )
    speed = sum(lengths) / (FRAMES - sum(pauses))
    print("Voice tempo", speed, flush=True)
    if not 0.95 < speed < 1.22:
        raise ValueError("Rewrite to fit the 200 second slot.")
    grid = np.rint(np.cumsum(np.array(lengths) / speed + pauses)).astype(int)
    shots = []
    for k, i in enumerate(order):
        a = audio[i]
        start = grid[k - 1] if k else 0
        parts = lineparts(i)
        weights = [
            len(
                l.replace("GPT-6.3", "G P T six point three")
                .replace("EU", "E U")
                .replace("AI", "A I")
            )
            + 3 * l.count(",")
            for l in script[i][2].split("~")
        ]
        fractions = np.cumsum(weights)[:-1] / sum(weights)
        if i == 33 and len(parts) == 2:
            fractions = [0.5]
        assert len(fractions) == len(parts) - 1
        starts = [start]
        for x in fractions:
            c = x * len(a)
            ids = np.arange(
                max(1400, int(c - 7800)), min(len(a) - 1400, int(c + 7800)), 360
            )
            costs = [
                np.sqrt(np.mean(a[n - 1200 : n + 1200] ** 2)) + 0.000005 * abs(n - c)
                for n in ids
            ]
            starts.append(start + round(ids[np.argmin(costs)] / 1000 / speed))
        assert min(np.diff(starts + [grid[k]])) >= 10, (i, starts)
        shots.append((i, start, grid[k], starts, parts))
    return shots, speed, audio


ink = "#131529"
red = "#EB3829"
lime = "#DCFF36"
white = "#F5F4EE"


@lru_cache(None)
def font(size):
    f = ImageFont.truetype("font.ttf", int(size))
    f.set_variation_by_axes([800])
    return f


def text(d, x, y, txt, size, color, width=840):
    if not txt.strip():
        return
    f = font(min(size, int(width * 100 / font(100).getlength(txt))))
    l, t, r, b = f.getbbox(txt)
    d.text((round(x - (l + r) / 2), round(y - (t + b) / 2)), txt, font=f, fill=color)


@lru_cache(None)
def logo(w):
    pic = Image.new("RGBA", (1100, 270))
    d = ImageDraw.Draw(pic)
    d.rounded_rectangle((519, 14, 1034, 252), 36, fill=red)
    text(d, 274, 127, edition["brand"][0], 205, "white", 447)
    text(d, 775, 127, edition["brand"][1], 205, "white", 470)
    pic = pic.transform(
        pic.size,
        Image.Transform.AFFINE,
        (1, 0.15, -37, 0, 1, 0),
        Image.Resampling.BICUBIC,
    )
    return pic.resize((w, round(w * 270 / 1100)), Image.Resampling.LANCZOS)


def brand(im, w, y):
    g = logo(w)
    im.paste(g, (515 - w // 2, y - g.height // 2), g)


def base(i, line, chapter):
    im = Image.new("RGB", (1080, 1920), white)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 1080, 314), fill=ink)
    g = logo(404)
    im.paste(g, (72, 143), g)
    text(d, 718, 194, heads[chapter], 41, "white", 417)
    for j in range(6):
        x = 95 + 142 * j
        d.rectangle(
            (x, 272, x + 131, 283),
            fill=lime if j == chapter - 1 else "#626578" if j >= chapter else red,
        )
    src = overrides.get(i, credit[chapter])
    text(d, 510, 1555, src, 35, "#535567")
    rows = line.split("|")
    fs = min(
        86 if len(rows) > 2 else 106,
        int(81400 / max(font(100).getlength(l) for l in rows)),
    )
    for j, l in enumerate(rows):
        y = 1351 + (j - (len(rows) - 1) / 2) * (fs * 1.21)
        if j == len(rows) - 1:
            w = font(fs).getlength(l) / 2 + 23
            d.rounded_rectangle(
                (513 - w, y - fs * 0.56, 513 + w, y + fs * 0.56), 12, fill=ink
            )
            text(d, 513, y, l, fs, lime)
        else:
            text(d, 513, y, l, fs, ink)
    im.paste(shadow, (0, 1094))
    return im


Y, X = np.mgrid[-55:55, -540:540]
shadow = Image.fromarray(
    np.round(
        np.array([245, 244, 238])
        - np.exp(-((X / 225) ** 2 + (Y / 23) ** 2))[:, :, None] * 38
    ).astype("uint8")
)


@lru_cache(140)
def art(obj, j):
    return Image.open(f"bulletin/{obj}_{j}.jpg").convert("RGB")


def place(frame, obj, j, age, duration):
    tile = art(obj, (int(j * 1.25)) % 60)
    w = round(
        928 + 46 * age / duration - 172 * math.exp(-age * 0.31) * math.cos(0.45 * age)
    )
    tile = tile.resize((w, w), Image.Resampling.BILINEAR)
    paste_on_stage(frame, tile)


def paste_on_stage(frame, tile):
    """Center at (514, 718) and clip to the stage without padding small tiles."""
    # Pillow fills out-of-range RGB crops with black. Intersect in frame
    # coordinates first so the uncovered area keeps its original background.
    left = 514 - tile.width // 2
    top = 718 - tile.height // 2
    start = max(top, 318)
    stop = min(top + tile.height, 1118)
    if start < stop:
        visible = tile.crop((0, start - top, tile.width, stop - top))
        frame.paste(visible, (left, start))


def ident(i, j, duration):
    im = Image.new("RGB", (1080, 1920), ink)
    d = ImageDraw.Draw(im)
    for k in range(-3, 6):
        x = (k * 260 + j * 10) % 2000 - 420
        d.polygon(
            [(x, 0), (x + 112, 0), (x - 530, 1920), (x - 642, 1920)], fill="#20243B"
        )
    text(d, 515, 660, edition["date"], 53, lime)
    brand(im, int(945 - 420 * math.exp(-j * 0.32) * math.cos(0.47 * j)), 899)
    text(
        d,
        516,
        1126,
        "SIX STORIES   /   200 SECONDS" if i == 35 else "THAT’S A WRAP",
        48,
        "white",
    )
    return im


def cover():
    im = Image.new("RGB", (1080, 1920), ink)
    d = ImageDraw.Draw(im)
    text(d, 510, 347, edition["date"], 48, lime)
    brand(im, 950, 556)
    d.polygon([(0, 865), (1080, 717), (1080, 1328), (0, 1476)], fill=lime)
    for obj, j, w, x, y in [
        (cover_props[0], 52, 670, 303, 1012),
        (cover_props[1], 11, 690, 769, 984),
        (cover_props[2], 1, 713, 497, 1234),
    ]:
        tile = art(obj, j).resize((w, w))
        m = np.max(
            abs(np.asarray(tile).astype(int) - np.array([245, 244, 238])), axis=2
        )
        im.paste(
            tile,
            (x - w // 2, y - w // 2),
            Image.fromarray(np.uint8(np.clip((m - 4) * 16, 0, 255))),
        )
    text(d, 513, 1536, "6 stories in 200 seconds", 65, "white")
    im.save("SlopNews-Cover.jpg", quality=97, subsampling=0)
    return im


def preview():
    out = Image.new("RGB", (1080, 1440))
    for k, i in enumerate([None, 33, 35, 1, 5, 57, 13, 16, 20, 25, 30, 32]):
        if i is None:
            im = cover()
        elif i == 35:
            im = ident(i, 15, 28)
        else:
            ch, obj, _ = script[i]
            im = base(i, lineparts(i)[-1], int(ch))
            place(im, secondary.get(i, [obj])[-1], 11, 14, 24)
        out.paste(im.resize((270, 480)), (k % 4 * 270, k // 4 * 480))
    out.save("SlopNews-Preview.jpg", quality=94)


def render():
    shots, speed, a = timeline()
    p = subprocess.Popen(
        "ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 24 -i - -c:v libx264 -threads 3 -preset superfast -crf 16 -pix_fmt yuv420p slop-silent.mp4".split(),
        stdin=subprocess.PIPE,
    )
    last = -1
    for i, s, e, ss, parts in shots:
        ch, obj, _ = script[i]
        ch = int(ch)
        for k, l in enumerate(parts):
            length = (ss + [e])[k + 1] - ss[k]
            im = base(i, l, ch)
            prop = secondary.get(i, [obj] * len(parts))[k]
            for j in range(length):
                if i in (35, 60):
                    frame = ident(i, j, length)
                else:
                    frame = im.copy()
                    place(frame, prop, j + 7 * i + 11 * k, j, length)
                    if ch != last and ch > 0 and j < 6:
                        d = ImageDraw.Draw(frame)
                        x = round(700 * (1 - j / 6) ** 2)
                        d.polygon(
                            [(0, 0), (x, 0), (x - 480, 1920), (0, 1920)], fill=red
                        )
                        d.polygon(
                            [(0, 0), (x - 100, 0), (x - 580, 1920), (0, 1920)],
                            fill=lime,
                        )
                p.stdin.write(frame.tobytes())
            last = ch
        print(i, e, flush=True)
    p.stdin.close()
    assert p.wait() == 0


if __name__ == "__main__":
    if "render" in sys.argv:
        render()
    else:
        preview()
