from show import *
import re

shots, speed, a = timeline()
S = 24000
N = 200 * S
lead = np.zeros(N)
bed = np.zeros((N, 2))
rng = np.random.default_rng(39)


def add(start, x, pan=0):
    n = round(S * start)
    end = min(N, n + len(x))
    if end > n:
        bed[n:end] += x[: end - n, None] * np.array([1 - pan, 1 + pan])


def tone(t, m, d, g, tau, pan=0):
    z = np.arange(int(S * d)) / S
    ph = 2 * np.pi * 440 * 2 ** ((m - 69) / 12) * z
    add(
        t,
        g
        * (np.sin(ph) + 0.28 * np.sin(2 * ph) + 0.14 * np.sin(3 * ph))
        * np.exp(-z / tau)
        * (1 - np.exp(-z * 280))
        * np.minimum(1, (d - z) * 33),
        pan,
    )


def noise(d):
    x = rng.normal(size=round(S * d))
    return np.diff(x, prepend=0)


def stamp(n):
    ms = round(n * 1000 / FPS)
    return "00:%02d:%02d,%03d" % (ms // 60000, ms // 1000 % 60, ms % 1000)


subs = []
chapters = []
last = -1
dips = []
# Preserve pitch with FFmpeg's time stretch. Separate phrases avoid drift.
for i, s, e, ss, parts in shots:
    ch = int(script[i][0])
    buf = subprocess.check_output(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-i",
            f"bulletin/{i}.wav",
            "-af",
            f"atempo={speed}",
            "-f",
            "f32le",
            "-",
        ]
    )
    v = np.frombuffer(buf, np.float32)
    assert len(v) < (e - s) * 1000 - 900
    start = s * 1000 + 950
    lead[start : start + len(v)] = 0.117 * v / np.sqrt(np.mean(v**2))
    t = s / FPS
    if ch != last or i in (35, 60):
        if ch != last and ch:
            chapters.append((ch, s))
        z = np.arange(10200) / S
        h = np.exp(-(((z - 0.175) / 0.091) ** 2))
        add(
            max(0, t - 0.17),
            0.018
            * h
            * np.convolve(rng.normal(size=len(z)), np.ones(8) / 3, mode="same"),
            -0.32,
        )
        for j, m in enumerate([62, 69, 74, 77]):
            tone(t + j * 0.085, m, 0.61, 0.038, 0.128, (-1) ** j * 0.29)
    if i in (14, 31, 26):
        dips.append(e / FPS)
    last = ch
    for j, begin in enumerate(ss):
        end = (ss + [e])[j + 1]
        assert end > begin
        subs.append(
            f"{len(subs) + 1}\n{stamp(begin)} --> {stamp(end)}\n"
            + parts[j].replace("|", "\n")
            + "\n"
        )
    if i in (5, 15, 32, 33, 57, 38, 25, 40):
        tone(t, 48, 0.45, 0.08, 0.096)
    if i in (24, 25, 26):
        for j in range(3):
            tone(t + j * 0.33, 79 + j % 2 * 4, 0.14, 0.037, 0.023, (-1) ** j * 0.48)
Path("SlopNews.srt").write_text("\n".join(subs))
print("chapters", chapters, flush=True)
chords = [[38, 53, 57, 64], [34, 50, 53, 60], [41, 48, 57, 60], [36, 52, 55, 62]]
beat = 10 / FPS
for k in range(480):
    t = k * beat
    chord = chords[k // 8 % 4]
    mode = (k // 16) % 4
    if k % 8 == 0:
        for j, m in enumerate(chord[1:]):
            tone(t + j * 0.045, m, 3.8, 0.009, 1.63, (j - 1) * 0.34)
    if k % 4 in ([0, 2] if mode == 1 else [0, 1, 2, 3]):
        z = np.arange(6700) / S
        add(
            t,
            0.071
            * np.sin(2 * np.pi * (52 * z + 1.63 * (1 - np.exp(-z * 39))))
            * np.exp(-z * 17),
        )
    if k % 2:
        z = np.arange(4100) / S
        add(
            t,
            np.exp(-z * 31)
            * (0.013 * noise(0.171)[: len(z)] + 0.03 * np.sin(2 * np.pi * 181 * z)),
        )
    tone(t + 0.5 * beat, chord[0] + (12 if k % 4 == 3 else 0), 0.32, 0.037, 0.104)
    for j in range(2 if mode == 3 else 1):
        z = np.arange(1200) / S
        add(
            t + beat * (0.5 + 0.25 * j),
            0.009 * noise(0.05) * np.exp(-z * 84),
            (-1) ** k * 0.32,
        )
    if k % 4 == 0 or mode in [0, 2]:
        tone(
            t + beat * 0.25, chord[1 + k % 3] + 12, 0.34, 0.016, 0.095, (-1) ** k * 0.37
        )
for t in dips:
    n = round(t * S)
    bed[n - 9000 : n] *= np.linspace(1, 0.06, 9000)[:, None]
for j, m in enumerate([50, 57, 62, 69, 74]):
    tone(198.35 + j * 0.107, m, 0.99, 0.041, 0.3)
bed[-12500:] *= np.linspace(1, 0, 12500)[:, None]
sf.write(
    "slop-master.wav", 0.914 * np.tanh(1.43 * lead[:, None] + bed), S, subtype="PCM_24"
)
doc = Path("sources.md").read_text().replace("# Tech news", "# SlopNews")
assert len(chapters) == 6
assert len(re.findall(r"^## \d\d:\d\d  ", doc, re.M)) == 6
times = iter([stamp(n)[3:8] for ch, n in chapters])
doc = re.sub(r"^## \d\d:\d\d  ", lambda m: "## " + next(times) + "  ", doc, flags=re.M)
Path("SlopNews-Sources.md").write_text(doc + "\n\n" + Path("checks.md").read_text())
