from studio import *
from show import edition, script, secondary, cover_props
labels = edition["labels"]
from sys import argv
import os

T = (0.01, 0.57, 0.56)
B = (0.13, 0.34, 0.92)
C = (1, 0.72, 0.24)
D = (0.27, 0.31, 0.39)
L = (0.84, 0.87, 0.9)
R = (0.99, 0.23, 0.12)


def build(id, u):
    start()
    a = 2 * pi * u
    q = sin(a)
    r = cos(a)
    M = mat(y=0.11 * q, rx=0.19 + 0.06 * r, ry=0.34 * q, rz=-0.07 + 0.06 * r)

    def b(x, y, z, w, h, d, c, t="", ink=F, rot=0, bevel=0.22, m=None):
        box(
            (M if m is None else m) @ mat(x, y, z, rz=rot),
            w,
            h,
            d,
            min(bevel, min(w, h, d) * 0.49),
            c,
            t,
            ink,
        )

    def orb(x, y, z, h, c, m=None):
        b(x, y, z, h, h, h, c, bevel=h / 2, m=m)

    def card(t, c=K, w=4.8, h=2.65):
        b(0, 0, 0, w, h, 0.91, c, t, K if c in [F, C] else F, bevel=0.43)

    def disk(x, y, z, s, c, m=None):
        b(
            x,
            y,
            z,
            s,
            s,
            s,
            c,
            bevel=s * 0.499,
            m=(M if m is None else m)
            @ mat(x, y, z)
            @ np.diag([1, 1, 0.26, 1])
            @ mat(-x, -y, -z),
        )

    if id == "paper":
        for i in range(5):
            v = (1 + cos(a)) * 0.5
            m = M @ mat(
                (i - 2) * (0.72 + 0.42 * v),
                sin(i * 4 + 0.9) * v * 0.78,
                0,
                rz=0.22 * sin(14 * i) * v,
            )
            b(0, 0, 0, 0.7, 4.35, 0.19, F, m=m)
            for j in range(7):
                b(
                    0,
                    1.56 - 0.5 * j,
                    0.11,
                    0.68 if i not in (0, 4) else 0.44,
                    0.29 if j == 0 else 0.13,
                    0.046,
                    O if not j else D,
                    m=m,
                )
    elif id in ("stack", "scan", "report"):
        if id == "stack":
            for j in range(3):
                b(
                    -0.25 * (3 - j),
                    0.1 * (3 - j),
                    -0.4 * (3 - j),
                    3.49,
                    4.45,
                    0.32,
                    [D, T, L][j],
                    rot=0.14 * (3 - j),
                )
        b(0, 0, 0, 3.54, 4.51, 0.34, F)
        b(
            0,
            1.48,
            0.2,
            2.95,
            0.79,
            0.095,
            T if id == "report" else K,
            {"stack": labels["stack"], "scan": labels["scan"], "report": labels["report"]}[id],
        )
        for j in range(3):
            b(
                -0.23 if j == 2 else 0,
                0.72 - 0.33 * j,
                0.21,
                2.35 if j == 2 else 2.81,
                0.135,
                0.08,
                G,
            )
        for j in range(5):
            h = 0.33 + 0.22 * j + 0.13 * sin(a + j)
            box(
                M @ mat(-1.06 + j * 0.53, -1.69 + h / 2, 0.23) @ np.diag([1, h, 1, 1]),
                0.37,
                1,
                0.16,
                0.079,
                O if j == 4 else D,
            )
        if id == "scan":
            b(0, 1.78 * q, 0.4, 4.36, 0.16, 0.17, O)
        if id == "report":
            b(1.05, -1.23, 0.62, 2.55, 1.14, 0.42, K, labels["day"], rot=0.17)
    elif id in ("phone", "digits"):
        if id == "digits":
            card(labels["digits"], O, 5.25, 2.36)
        else:
            b(0, 0, 0, 2.93, 5.35, 0.58, K, bevel=0.29)
            b(0, 0, 0.27, 2.65, 5.03, 0.22, D)
            b(0, 2.15, 0.4, 0.91, 0.2, 0.11, K)
            for j in range(4):
                orb((j - 1.5) * 0.51, 0.71, 0.46, 0.31, F if j < 2 + 2 * q else G)
            for j in range(9):
                orb((j % 3 - 1) * 0.63, -0.12 - j // 3 * 0.59, 0.37, 0.45, K)
            b(0.94, -1.48, 0.79, 2.65, 1.24, 0.42, O, labels["phone"], rot=0.14)
    elif id == "cab":
        M = mat(y=0.15 * q, rx=0.25, ry=-0.5 + 0.34 * q, rz=0.025 * r, s=0.95)
        b(0, -0.52, 0, 5.9, 1.51, 2.72, C, bevel=0.58)
        b(-0.08, 0.27, 0, 4.32, 1.81, 2.42, K, bevel=0.84)
        b(-0.08, 1.08, 0, 2.94, 0.26, 1.86, C)
        b(0, -0.35, 1.32, 5.1, 0.12, 0.08, F)
        for i in [-1, 1]:
            b(i * 2.911, -0.37, 0, 0.1, 0.16, 2, F)
            for j in [-1, 1]:
                disk(i * 1.72, -1.03, 1.31 * j, 1.35, K)
                if j > 0:
                    disk(i * 1.72, -1.03, 1.51, 0.87, D)
                    disk(i * 1.72, -1.03, 1.65, 0.43, C)
        b(-0.08, 0.72, 1.19, 0.13, 0.91, 0.095, D)
    elif id == "ticket":
        b(0, 0, 0, 5.45, 3.07, 0.75, K, bevel=0.36)
        b(-0.64, 0, 0.39, 3.66, 2.62, 0.11, K, labels["ticket"], C)
        for j in range(6):
            b(1.32, -1.05 + j * 0.42, 0.4, 0.08, 0.23, 0.06, F)
        for j in range(6):
            b(1.63 + j * 0.123, 0, 0.4, 0.06 if j % 2 else 0.1, 1.94, 0.055, C)
    elif id == "map":
        M = M @ mat(rx=0.44, rz=0.21)
        b(0, 0, 0, 5.04, 4.1, 0.43, T)
        for i in [-1, 0, 1]:
            b(i * 1.5, 0, 0.23, 0.17, 3.99, 0.07, F)
        for j in [-1, 1]:
            b(0, j, 0.23, 4.94, 0.16, 0.07, F)
        b(0.75, 1, 0.29, 1.68, 0.22, 0.11, K)
        b(0, 0, 0.29, 0.22, 2.12, 0.11, K)
        orb(1.5, 1, 0.44, 0.53, O)
        orb(0, -1, 0.44, 0.53, O)
        b(0, -1.66, 0.77, 3.06, 1.06, 0.36, K, labels["map"])
    elif id == "wheel":
        M = M @ mat(rz=0.43 * q)
        for j in range(40):
            z = j * pi / 20
            b(2.14 * cos(z), 2.14 * sin(z), 0, 0.45, 0.53, 0.45, K, rot=z)
        for j in [0, pi, -pi / 2]:
            b(1.19 * cos(j), 1.19 * sin(j), 0, 1.88, 0.55, 0.31, D, rot=j)
        disk(0, 0, 0.11, 1.62, K)
        disk(0, 0, 0.34, 0.78, D)
        b(0, 2.14, 0.025, 0.51, 0.51, 0.46, O)
    elif id == "flag":
        b(0, 0, 0, 5.56, 3.67, 0.67, B, bevel=0.32)
        for j in range(12):
            z = j * pi / 6
            orb(1.39 * cos(z), 1.39 * sin(z), 0.38, 0.235, C)
        b(0, 0, 0.36, 1.87, 1.49, 0.08, B, labels["flag"])
    elif id == "alert":
        card(labels["alert"], O, 4.1, 3.25)
    elif id in ("mac", "calendar"):
        b(0, 0.1, 0, 5.56, 3.8, 0.46, K)
        b(0, 0.1, 0.22, 5.22, 3.46, 0.17, F)
        b(0, -1.93, 0.89, 5.98, 0.25, 2.41, G)
        if id == "mac":
            b(0, 0.09, 0.38, 4.78, 1.76, 0.18, B, labels["mac"])
            b(1.18 + 0.75 * q, -0.98 + 0.56 * r, 0.66, 0.54, 0.91, 0.25, K, rot=0.69)
            b(0.95 + 0.75 * q, -0.73 + 0.56 * r, 0.69, 0.8, 0.36, 0.25, K, rot=-0.24)
        else:
            b(0, 1.22, 0.37, 4.69, 0.75, 0.11, B, labels["month"])
            for j in range(15):
                b(
                    (j % 5 - 2) * 0.82,
                    0.48 - j // 5 * 0.68,
                    0.42,
                    0.67,
                    0.5,
                    0.18,
                    O if j == 8 else L,
                )
            b(1.03, -1.14, 0.76, 3.05, 1.05, 0.41, K, labels["event"], rot=0.11)
    elif id == "wave":
        b(0, 0, 0, 5.56, 2.97, 0.94, B, bevel=0.46)
        for j in range(11):
            box(
                M
                @ mat((j - 5) * 0.42, 0, 0.55)
                @ np.diag([1, 0.35 + 1.57 * (0.5 + 0.5 * sin(a * 2 + j * 1.54)), 1, 1]),
                0.24,
                1,
                0.23,
                0.114,
                F,
            )
    elif id == "clock":
        disk(0, 0, 0, 4.4, K)
        disk(0, 0, 0.4, 3.94, F)
        for j in range(12):
            z = pi * j / 6
            b(1.67 * cos(z), 1.67 * sin(z), 0.83, 0.23, 0.084, 0.085, D, rot=z)
        b(0.67 * sin(a), 0.67 * cos(a), 0.98, 0.16, 1.47, 0.15, O, rot=-a)
        orb(0, 0, 1, 0.32, K)
        b(0, -1.52, 1.21, 4.35, 1.25, 0.45, B, labels["clock"])
    elif id == "paddle":
        M = M @ mat(rz=-0.55 + 0.2 * q)
        b(0, -1.48, 0, 0.84, 2.87, 0.52, K)
        b(0, -1.87, 0.242, 0.55, 1.68, 0.12, C)
        disk(0, 0.98, 0, 3.55, D)
        disk(0, 0.98, 0.18, 3.48, R)
        orb(1.66, 1.54 + 0.7 * abs(q), 0.83, 0.8, F)
    elif id == "ball":
        M = M @ mat(rx=0.33, rz=0.05)
        b(0, -0.9, 0, 5.66, 0.29, 3.52, B)
        b(0, -0.71, 0, 5.62, 0.07, 0.07, F)
        for j in [-1, 1]:
            b(j * 2.37, -1.52, 0, 0.2, 1.18, 0.21, K)
        b(0, -0.28, 0, 0.12, 0.96, 3.62, K)
        b(0, 0.21, 0, 0.14, 0.12, 3.65, F)
        orb(2.28 * q, -0.29 + 2.32 * r * r, 0.35, 0.71, O)
    elif id == "bot":
        b(0, 0, 0, 4.63, 3.06, 1.72, F, bevel=0.74)
        b(0, 0, 0.83, 3.94, 1.99, 0.57, K, bevel=0.28)
        for j in [-1, 1]:
            b(j * 2.29, 0, 0, 0.59, 1.3, 1.03, T)
            b(0.79 * j + 0.28 * q, 0.06, 1.14, 0.42, 0.85, 0.25, T)
        b(0, 1.77, 0, 0.16, 0.86, 0.17, K)
        orb(0, 2.23, 0, 0.48, O)
    elif id == "fast":
        b(-0.44, 0.85, 0, 4.85, 1.99, 0.79, T, labels["speed"])
        b(0.24, -0.99, 0.46, 5.46, 1.72, 0.69, K, labels["tokens"])
    elif id == "code":
        card("</>", K, 4.6, 3.6)
    else:
        raise ValueError(f"Unknown prop {id}")
    return finish()


if __name__ == "__main__":
    ids = list(dict.fromkeys(
        [p for _, p, _ in script.values()] + cover_props
        + [p for group in secondary.values() for p in group]
    ))
    if len(argv) == 1:
        for id in ids:
            for j in (1, 10, 11, 13, 52):
                build(id, j / 60).save(
                    f"bulletin/{id}{j}.jpg", quality=96, subsampling=0
                )
        out = Image.new("RGB", (960, ((len(ids) + 4) // 5) * 192))
        for j, id in enumerate(ids):
            out.paste(
                build(id, 0.14).resize((192, 192)), (192 * (j % 5), 192 * (j // 5))
            )
        out.save("bulletin/props.jpg", quality=92)
    else:
        for id in ids:
            print(id, flush=True)
            for j in range(60):
                path = f"bulletin/{id}{j}.jpg"
                if not os.path.exists(path):
                    build(id, j / 60).save(path, quality=96, subsampling=0)
