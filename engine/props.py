"""Render one episode's original articulated models using the shared studio."""

import numpy as np
import json
import os
from pathlib import Path
from sys import argv
from math import sin, cos, radians, pi
from PIL import Image
from models import archived
from pointers import preview_plates
from show import script, secondary, cover_props
from studio import start, finish, box, mat, F, K


def draw(parts, u):
    start()
    a = 2 * pi * u
    root = mat(
        y=0.10 * sin(a),
        rx=0.13 + 0.06 * cos(a),
        ry=0.34 * sin(a),
        rz=-0.04 + 0.04 * cos(a),
    )
    for color, x, y, z, w, h, d, *extra in parts:
        opt = extra[0] if extra else {}
        wave = sin(a + radians(opt.get("phase", 0)))
        transform = mat(
            x + wave * opt.get("dx", 0),
            y + wave * opt.get("dy", 0),
            z + wave * opt.get("dz", 0),
            rz=radians(opt.get("angle", 0) + wave * opt.get("turn", 0)),
        )
        rgb = tuple(v / 255 for v in bytes.fromhex(color))
        if opt.get("oval"):
            box(root @ transform @ np.diag([w, h, d, 1]), 1, 1, 1, 0.499, rgb)
            continue
        radius = min(w, h, d) * opt.get("round", 0.15)
        box(
            root @ transform,
            w,
            h,
            d,
            radius,
            rgb,
            opt.get("text", ""),
            K if sum(rgb) > 1.65 else F,
        )
    return finish()


if archived():
    from archive import build
else:
    models = json.loads(Path("models.json").read_text())

    def build(id, u):
        return draw(models[id]["parts"], u)


if __name__ == "__main__":
    ids = list(
        dict.fromkeys(
            [p for _, p, _ in script.values()]
            + cover_props
            + [p for group in secondary.values() for p in group]
        )
    )
    if len(argv) == 1:
        for id in ids:
            for j in (1, 10, 11, 13, 52):
                build(id, j / 60).save(
                    f"bulletin/{id}_{j}.jpg", quality=96, subsampling=0
                )
        out = Image.new("RGB", (960, ((len(ids) + 4) // 5) * 192), (245, 244, 238))
        for j, id in enumerate(ids):
            out.paste(
                build(id, 0.14).resize((192, 192)), (192 * (j % 5), 192 * (j // 5))
            )
        out.save("bulletin/props.jpg", quality=92)
        if not archived():
            preview_plates(Path("."), build)
    else:
        for id in ids:
            print(id, flush=True)
            for j in range(60):
                path = f"bulletin/{id}_{j}.jpg"
                if not os.path.exists(path):
                    build(id, j / 60).save(path, quality=96, subsampling=0)
