"""Show every caption with its actual model in playback order."""

from PIL import Image
from show import base, cover, ident, lineparts, order, place, script, secondary


def frames():
    yield cover()
    for i in order:
        if i in (35, 60):
            yield ident(i, 15, 28)
            continue
        chapter, obj, _ = script[i]
        parts = lineparts(i)
        props = secondary.get(i, [obj] * len(parts))
        for caption, prop in zip(parts, props, strict=True):
            frame = base(i, caption, int(chapter))
            place(frame, prop, 11, 14, 24)
            yield frame


if __name__ == "__main__":
    for index, frame in enumerate(frames()):
        cell = index % 12
        if cell == 0:
            page = Image.new("RGB", (1440, 1920), "#131529")
        page.paste(frame.resize((360, 640)), (cell % 4 * 360, cell // 4 * 640))
        if cell == 11:
            page.save(f"Storyboard-{index // 12 + 1:02}.jpg", quality=92)
    if cell != 11:
        page.save(f"Storyboard-{index // 12 + 1:02}.jpg", quality=92)
