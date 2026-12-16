import numpy as np, moderngl as gl
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
from math import *

W = 800
ctx = gl.create_standalone_context(backend="egl")
fb = ctx.simple_framebuffer((W, W), components=3, samples=4)
fb.use()
dst = ctx.simple_framebuffer((W, W), components=3)
ctx.enable(gl.DEPTH_TEST)
p = ctx.program(
    vertex_shader="""#version 330
in vec3 pos,nor;
uniform mat4 M;
out vec3 N,P;
out vec2 uv;
uniform vec2 size;
void main(){
 P=(M*vec4(pos,1)).xyz;
 N=transpose(inverse(mat3(M)))*nor;
 uv=pos.xy/size*vec2(1,-1)+.5;
 gl_Position=vec4(P.xy/4.,-P.z*.15,1.-P.z*.053);
}""",
    fragment_shader="""#version 330
in vec3 N,P;
in vec2 uv;
out vec4 frag;
uniform vec3 col,ink;
uniform sampler2D decal;
uniform int useTex;
void main(){
 vec3 n=normalize(N),v=normalize(vec3(0,0,19)-P);
 vec3 c=col;
 if(useTex==1)c=mix(c,ink,texture(decal,uv).r);
 vec3 r=reflect(-v,n);
 float l=dot(n,normalize(vec3(-.55,.86,.75)));
 float rim=pow(1.-abs(dot(v,n)),3.);
 float light=.67+.36*l+.105*n.y;
 float s=smoothstep(.78,.99,dot(r,normalize(vec3(-.6,.9,.42))))*.24;
 s+=smoothstep(.88,.995,dot(r,normalize(vec3(1,.4,-.4))))*.39;
 frag=vec4(c*light+vec3(.055,.058,.068)*(1.-l)+s+rim*.16,1);
}""",
)


@lru_cache(None)
def mesh(w, h, d, b):
    a = np.array([w, h, d]) / 2
    b = min(b, min(a) * 0.999)
    faces = []
    for i in range(3):
        j, k = (i + 1) % 3, (i + 2) % 3

        def axis(m):
            u = np.linspace(a[m] - b, a[m], 5)
            return np.r_[-u[::-1], u]

        for side in (-1, 1):
            q = np.zeros((10, 10, 3))
            q[:, :, i] = side * a[i]
            q[:, :, j], q[:, :, k] = np.meshgrid(axis(j), axis(k))
            o = np.clip(q, b - a, a - b)
            n = q - o
            n /= np.linalg.norm(n, axis=2, keepdims=True)
            f = np.concatenate([o + n * b, n], 2).reshape(-1, 6)
            idx = np.arange(100).reshape(10, 10)[:-1, :-1].flatten()
            faces.append(f[idx[:, None] + [0, 1, 10, 1, 11, 10]].reshape(-1, 6))
    return ctx.simple_vertex_array(
        p, ctx.buffer(np.vstack(faces).astype("f4")), "pos", "nor"
    )


@lru_cache(None)
def font(s):
    f = ImageFont.truetype("font.ttf", s)
    f.set_variation_by_axes([800])
    return f


@lru_cache(None)
def label(t, w, h):
    a, b = round(w * 200), round(h * 200)
    im = Image.new("L", (a, b))
    dr = ImageDraw.Draw(im)
    f = font(int(b * (0.63 if len(t) < 4 else 0.48)))
    x, y, r, u = f.getbbox(t)
    if r - x > a * 0.78:
        f = font(int(f.size * a * 0.78 / (r - x)))
    x, y, r, u = f.getbbox(t)
    dr.text(((a - x - r) / 2, (b - y - u) / 2), t, 255, font=f)
    tex = ctx.texture((a, b), 1, im.tobytes())
    tex.build_mipmaps()
    return tex


def mat(x=0, y=0, z=0, rx=0, ry=0, rz=0, s=1):
    a, b, c, d, e, f = cos(rx), sin(rx), cos(ry), sin(ry), cos(rz), sin(rz)
    m = np.eye(4)
    m[:3, :3] = (
        np.array([[e, -f, 0], [f, e, 0], [0, 0, 1]])
        @ np.array([[c, 0, d], [0, 1, 0], [-d, 0, c]])
        @ np.array([[1, 0, 0], [0, a, -b], [0, b, a]])
        * s
    )
    m[:3, 3] = x, y, z
    return m


O = (1, 0.285, 0.065)
K = (0.115, 0.124, 0.15)
F = (1, 0.995, 0.966)
G = (0.68, 0.69, 0.7)


def box(m, w, h, d, b, color, t="", ink=K):
    p["M"].write(m.T.astype("f4").tobytes())
    p["col"].value = color
    p["ink"].value = ink
    p["size"].value = (w, h)
    p["useTex"].value = int(bool(t))
    if t:
        label(t, w, h).use()
    mesh(w, h, d, b).render()


def ease(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


def pop(x):
    return 1 - exp(-8 * x) * cos(10 * x)


bg = (245, 244, 238)


def start():
    fb.clear(*(i / 255 for i in bg))


def finish():
    ctx.copy_framebuffer(dst, fb)
    return Image.frombytes("RGB", (W, W), dst.read()).transpose(
        Image.Transpose.FLIP_TOP_BOTTOM
    )
