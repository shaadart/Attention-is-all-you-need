#!/usr/bin/env python3
"""E16 · the art kit. Draws every image id in docs/Klein_Plates_Image_Prompts.md procedurally (numpy + Pillow),
seeded so it repeats exactly, plus the icon sheet and a blue-noise tile. Writes:

  lib/art/art_<group>.js   AIAYN.art[id] = "data:image/webp;base64,..."   (data URLs: file:// images taint the canvas)
                           AIAYN.artRects[id] = [[x, y, w, h], ...]       (sprite sheets only)
                           AIAYN.artSource[id] = "procedural" | "originals/<group>/<file>"
  lib/art/icons.js         the 32 x 32, 16-colour icon sheet
  lib/art/manifest.json    one entry per procedural id (tool "_build/art.py"); the director's entries are kept as they are
  render/phase1/art_sheet.png, icon_sheet.png   for the director's phase-1 review

A generated original in lib/art/originals/<group>/<id>_<nn>.png overrides the procedural version for that id
(the variant marked "chosen" in the manifest, else 01; files ending _REJECT are skipped).

    python3 2/Simulations/_build/art.py
"""
import base64, io, json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parents[1]
ART = HERE / "lib" / "art"; ORIG = ART / "originals"; OUTR = HERE / "render" / "phase1"
DATE = "2026-11-22"
NAVY = (24, 34, 96)


# ------------------------------------------------------------------ numeric helpers
def rng(seed): return np.random.default_rng(seed)
def norm(a): a = a - a.min(); return a / (a.max() + 1e-12)
def sstep(e0, e1, x): t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
def grid(h, w): return np.mgrid[0:h, 0:w].astype(np.float64)
def freqs(h, w): return np.fft.fftfreq(h)[:, None], np.fft.rfftfreq(w)[None, :]


def fnoise(h, w, beta, seed, aniso=1.0):
    """Periodic 1/f^beta noise via FFT, 0..1. Seamless by construction. aniso > 1 stretches it along x."""
    fy, fx = freqs(h, w); f = np.sqrt((fx * aniso) ** 2 + fy ** 2); f[0, 0] = 1
    s = np.fft.rfft2(rng(seed).standard_normal((h, w))) / f ** beta; s[0, 0] = 0
    return norm(np.fft.irfft2(s, s=(h, w)))


def blur(a, sigma):
    """Periodic Gaussian blur (FFT), sigma in pixels; per channel for 3-D arrays."""
    if sigma <= 0: return a
    if a.ndim == 3: return np.stack([blur(a[..., c], sigma) for c in range(a.shape[2])], -1)
    h, w = a.shape; fy, fx = freqs(h, w)
    return np.fft.irfft2(np.fft.rfft2(a) * np.exp(-2 * np.pi ** 2 * sigma ** 2 * (fx ** 2 + fy ** 2)), s=(h, w))


def sample(a, y, x):
    """Bilinear sample of a periodic 2-D field at float coordinates."""
    h, w = a.shape; y = np.mod(y, h); x = np.mod(x, w)
    y0 = np.floor(y).astype(int); x0 = np.floor(x).astype(int); fy = y - y0; fx = x - x0
    y1 = (y0 + 1) % h; x1 = (x0 + 1) % w; y0 %= h; x0 %= w
    return (a[y0, x0] * (1 - fx) + a[y0, x1] * fx) * (1 - fy) + (a[y1, x0] * (1 - fx) + a[y1, x1] * fx) * fy


def to8(a): return np.clip(a * 255 + 0.5, 0, 255).astype(np.uint8)
def imL(a): return Image.fromarray(to8(a), "L")
def imRGB(a): return Image.fromarray(to8(a), "RGB")
def imRGBA(a): return Image.fromarray(to8(a), "RGBA")


def wraps(pts, S):
    """Offsets that make a stroke crossing a tile edge reappear on the far side."""
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    ox = [0] + ([S] if min(xs) < 4 else []) + ([-S] if max(xs) > S - 4 else [])
    oy = [0] + ([S] if min(ys) < 4 else []) + ([-S] if max(ys) > S - 4 else [])
    return [(a, b) for a in ox for b in oy]


def curve(x, y, ang, length, bend, n=8):
    """A short, slightly bent stroke: n points from (x, y) along ang, bowed sideways by bend * length."""
    c, s = math.cos(ang), math.sin(ang)
    return [(x + c * length * t - s * bend * length * 4 * t * (1 - t), y + s * length * t + c * bend * length * 4 * t * (1 - t)) for t in np.linspace(0, 1, n)]


def ink_rgba(alpha, rgb):
    """An ink sprite: flat colour, the density as alpha."""
    h, w = alpha.shape; out = np.zeros((h, w, 4)); out[..., :3] = np.array(rgb) / 255; out[..., 3] = np.clip(alpha, 0, 1); return out


# ------------------------------------------------------------------ Group A · plate/
def plate_paper_grain(S=1024, seed=101):
    a = 0.5 * fnoise(S, S, 1.0, seed) + 0.3 * fnoise(S, S, 0.5, seed + 1) + 0.2 * fnoise(S, S, 1.6, seed + 2)
    im = imL(0.5 + (norm(a) - 0.5) * 0.16); d = ImageDraw.Draw(im); r = rng(seed + 3)
    for _ in range(3200):                                                        # fibres
        pts = curve(r.uniform(0, S), r.uniform(0, S), r.uniform(0, math.pi), r.uniform(6, 34), r.uniform(-0.25, 0.25))
        v = int(128 + r.choice([-1, 1]) * r.uniform(8, 20))
        for ox, oy in wraps(pts, S): d.line([(x + ox, y + oy) for x, y in pts], fill=v, width=1)
    return imL(blur(np.asarray(im) / 255.0, 0.6))


def ballpoint_hatch(S=1024, seed=102):
    SS = 2; T = S * SS; im = Image.new("RGB", (T, T), (255, 255, 255)); d = ImageDraw.Draw(im, "RGBA"); r = rng(seed)
    dirs = [math.radians(a) for a in (22, 68, 112, 154)]
    for _ in range(950):                                                         # hatch bundles: parallel strokes
        a = dirs[r.integers(4)] + r.normal(0, 0.08); cx, cy = r.uniform(0, T), r.uniform(0, T)
        n = int(r.integers(5, 15)); gap = r.uniform(5, 9) * SS; L = r.uniform(18, 60) * SS; bend = r.uniform(-0.08, 0.08)
        for k in range(n):
            ox, oy = -math.sin(a) * gap * (k - n / 2), math.cos(a) * gap * (k - n / 2)
            jit = r.uniform(-0.25, 0.25) * L
            pts = curve(cx + ox + math.cos(a) * jit, cy + oy + math.sin(a) * jit, a, L * r.uniform(0.7, 1.1), bend + r.normal(0, 0.02))
            press = r.uniform(0.35, 1.0); col = NAVY + (int(70 + 170 * press),); w = max(1, int(round((0.8 + 1.6 * press) * SS)))
            if r.random() < 0.12: pts = pts[: r.integers(3, 7)]                   # the pen ran dry
            for ox2, oy2 in wraps(pts, T):
                q = [(x + ox2, y + oy2) for x, y in pts]; d.line(q, fill=col, width=w)
                if r.random() < 0.04: x, y = q[-1]; rr = r.uniform(1.5, 3) * SS; d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=NAVY + (230,))
    return im.resize((S, S), Image.LANCZOS)


def ink_bloom(C, seed):
    yy, xx = grid(C, C); c = C / 2; r = rng(seed); r0 = r.uniform(0.18, 0.33) * C
    d = np.hypot(yy - c, xx - c); n1 = fnoise(C, C, 1.5, seed); fine = fnoise(C, C, 0.4, seed + 1)
    field = r0 * (1 + 0.55 * (n1 - 0.5) * 2 * 0.5) - d
    base = blur((field > 0).astype(float), C * 0.016)
    mask = np.clip((base - 0.5 + (fine - 0.5) * 0.6) * 3.5 + 0.5, 0, 1)            # capillary feathering
    gy, gx = np.gradient(base); rim = norm(blur(np.hypot(gx, gy), 1.2))           # ink pools at the drying edge
    body = mask * (0.38 + 0.3 * fnoise(C, C, 2.0, seed + 2) + 0.2 * (d / (r0 + 1e-6)).clip(0, 1))
    return np.clip(body + 0.75 * rim * (mask > 0.05), 0, 1)


def ink_blooms_sheet(seed=103):
    C = 256; sheet = np.zeros((3 * C, 4 * C, 4)); rects = []
    for k in range(12):
        gy, gx = divmod(k, 4); sheet[gy * C:(gy + 1) * C, gx * C:(gx + 1) * C] = ink_rgba(ink_bloom(C, seed + 10 * k), NAVY)
    img = imRGBA(sheet); return img, cell_rects(img, 4, 3)


def specimen_paper(S=512, seed=104):
    a = np.zeros((S, S, 3)) + np.array([0.935, 0.905, 0.83])
    a += (fnoise(S, S, 0.7, seed)[..., None] - 0.5) * 0.045
    a += (fnoise(S, S, 2.2, seed + 1)[..., None] - 0.5) * np.array([0.02, 0.01, -0.035])   # uneven yellowing
    yy, xx = grid(S, S); r = rng(seed + 2)
    for _ in range(9):                                                             # foxing spots, wrapped
        cy, cx, rad = r.uniform(0, S), r.uniform(0, S), r.uniform(2, 9)
        dy = np.minimum(abs(yy - cy), S - abs(yy - cy)); dx = np.minimum(abs(xx - cx), S - abs(xx - cx))
        sp = np.exp(-(dy ** 2 + dx ** 2) / (2 * rad ** 2)) * r.uniform(0.15, 0.4) * (0.6 + 0.8 * fnoise(S, S, 1.2, seed + 50))
        a = a * (1 - sp[..., None]) + np.array([0.62, 0.45, 0.27]) * sp[..., None]
    return imRGB(blur(a, 0.5))


def specimen_tags_pins(seed=105):
    W, H = 1024, 768; SS = 2; im = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0)); r = rng(seed)
    paper = specimen_paper(256, seed + 1).resize((256 * SS, 256 * SS))
    for k in range(8):                                                             # eight blank tags in two rows
        gy, gx = divmod(k, 4); cx, cy = (gx + 0.5) * W / 4 * SS, (gy + 0.5) * H / 3 * SS
        tw, th = (r.uniform(120, 160) * SS, r.uniform(62, 80) * SS) if k % 3 else (r.uniform(70, 86) * SS, r.uniform(120, 140) * SS)
        mask = Image.new("L", im.size, 0); md = ImageDraw.Draw(mask)
        box = [cx - tw / 2, cy - th / 2, cx + tw / 2, cy + th / 2]; md.rounded_rectangle(box, radius=int(6 * SS), fill=255)
        hx, hy = (box[0] + 16 * SS, cy) if tw > th else (cx, box[1] + 16 * SS)
        md.ellipse([hx - 5 * SS, hy - 5 * SS, hx + 5 * SS, hy + 5 * SS], fill=0)                  # the punched hole
        tag = paper.crop((0, 0, int(tw) + 2, int(th) + 2)); layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
        layer.paste(tag, (int(box[0]), int(box[1]))); layer.putalpha(mask); im.alpha_composite(layer)
        d = ImageDraw.Draw(im, "RGBA"); d.ellipse([hx - 10 * SS, hy - 10 * SS, hx + 10 * SS, hy + 10 * SS], outline=(214, 200, 168, 255), width=4 * SS)
        d.ellipse([hx - 5 * SS, hy - 5 * SS, hx + 5 * SS, hy + 5 * SS], fill=(0, 0, 0, 0))
        if k % 2 == 0:                                                             # a loop of cotton thread
            ang = r.uniform(2.4, 3.9) if tw > th else r.uniform(-2.0, -1.1); L = r.uniform(70, 110) * SS
            pts = [(hx + math.cos(ang + 0.9 * math.sin(t * math.pi)) * L * math.sin(t * math.pi) + r.normal(0, 1.2 * SS),
                    hy + math.sin(ang + 0.9 * math.sin(t * math.pi)) * L * math.sin(t * math.pi) + r.normal(0, 1.2 * SS)) for t in np.linspace(0, 1, 40)]
            d.line(pts, fill=(120, 110, 96, 160), width=4 * SS); d.line(pts, fill=(238, 232, 218, 255), width=2 * SS)
    d = ImageDraw.Draw(im, "RGBA")
    for k in range(4):                                                             # four entomology pins
        cx, cy = (k + 0.5) * W / 4 * SS, H * 5 / 6 * SS; L = 230 * SS; a = math.radians(-12 + 8 * k)
        x0, y0, x1, y1 = cx - math.cos(a) * L / 2, cy - math.sin(a) * L / 2, cx + math.cos(a) * L / 2, cy + math.sin(a) * L / 2
        d.line([(x0, y0), (x1, y1)], fill=(90, 92, 98, 255), width=3 * SS); d.line([(x0, y0 - SS), (x1, y1 - SS)], fill=(210, 214, 222, 255), width=SS)
        d.ellipse([x0 - 9 * SS, y0 - 9 * SS, x0 + 9 * SS, y0 + 9 * SS], fill=(12, 12, 14, 255)); d.ellipse([x0 - 5 * SS, y0 - 6 * SS, x0 - 1 * SS, y0 - 2 * SS], fill=(150, 150, 160, 200))
    img = im.resize((W, H), Image.LANCZOS); return img, cell_rects(img, 4, 3)


# ------------------------------------------------------------------ Group B · glass/
def glass_cathedral_grey(S=1024, seed=201):
    yy, xx = grid(S, S); w1 = fnoise(S, S, 2.0, seed); w2 = fnoise(S, S, 2.0, seed + 1)
    ream = fnoise(S, S, 1.4, seed + 2, aniso=3.0); swirl = fnoise(S, S, 1.8, seed + 3)
    v = sample(ream, yy + (w1 - 0.5) * 140, xx + (w2 - 0.5) * 140)
    g = 0.8 + 0.22 * (v - 0.5) * 2 - 0.16 * sstep(0.55, 0.85, swirl) + 0.05 * (fnoise(S, S, 0.6, seed + 4) - 0.5)
    r = rng(seed + 5)
    for _ in range(320):                                                            # seeds: trapped bubbles
        cy, cx = r.uniform(0, S), r.uniform(0, S); ra = r.uniform(1.2, 5.5); el = r.uniform(1.2, 2.6)
        R = int(ra * el * 2 + 4); iy = (np.arange(-R, R + 1)[:, None] + int(cy)) % S; ix = (np.arange(-R, R + 1)[None, :] + int(cx)) % S
        dy = np.arange(-R, R + 1)[:, None] - (cy % 1); dx = np.arange(-R, R + 1)[None, :] - (cx % 1)
        q = np.sqrt((dx / el) ** 2 + dy ** 2) / ra
        g[iy, ix] = g[iy, ix] * (1 - 0.45 * np.exp(-q ** 2 * 3)) + 0.5 * np.exp(-((q - 1) / 0.18) ** 2)
    return imL(np.clip(g, 0, 1))


def glass_wet_droplets(S=1024, seed=202):
    a = np.zeros((S, S)); r = rng(seed); placed = []
    for _ in range(5000):                                                           # dart throwing, power-law sizes
        rad = float(np.clip(2.2 * r.random() ** (-1 / 1.5), 2, 38)); cy, cx = r.uniform(0, S), r.uniform(0, S)
        if any(min(abs(cy - y), S - abs(cy - y)) ** 2 + min(abs(cx - x), S - abs(cx - x)) ** 2 < (rad + q + 2) ** 2 for y, x, q in placed[-400:]): continue
        placed.append((cy, cx, rad))
    for cy, cx, rad in placed:
        trail = rad > 9 and r.random() < 0.35; tl = rad * r.uniform(3, 9) if trail else 0
        R = int(rad + 3); H = int(R + tl + 2); iy = (np.arange(-R, H)[:, None] + int(cy)) % S; ix = (np.arange(-R, R + 1)[None, :] + int(cx)) % S
        dy = np.arange(-R, H)[:, None] - (cy % 1); dx = np.arange(-R, R + 1)[None, :] - (cx % 1); q = np.hypot(dx, dy) / rad
        inside = q < 1; ang = np.arctan2(dy, dx)
        drop = inside * (0.06 + 0.5 * np.clip(np.cos(ang - 1.4), 0, 1) ** 3 * sstep(0.45, 0.95, q))   # backlit crescent
        drop += 0.95 * np.exp(-((q - 0.96) / 0.05) ** 2)                                      # bright rim
        drop -= 0.08 * np.exp(-((q - 0.82) / 0.05) ** 2) * inside                             # the dark inner ring
        drop += 0.9 * np.exp(-((dx + rad * 0.35) ** 2 + (dy + rad * 0.4) ** 2) / (2 * (rad * 0.12 + 0.5) ** 2))   # specular
        if trail:
            t = np.clip(dy / (tl + 1e-6), 0, 1); wd = rad * 0.55 * (1 - t)
            streak = (dy > 0) * (abs(dx) < wd) * (0.12 + 0.45 * np.exp(-((abs(dx) - wd + 1) / 1.0) ** 2)) * (1 - t)
            drop = np.maximum(drop, streak)
        a[iy, ix] = np.maximum(a[iy, ix], np.clip(drop, 0, 1))
    return imL(np.clip(blur(a, 0.5), 0, 1))


def breath_fog(W=1280, H=720, seed=203):
    yy, xx = grid(H, W); e = np.hypot((xx - W / 2) / (W * 0.5), (yy - H / 2) / (H * 0.5))
    n = 0.6 * fnoise(H, W, 1.2, seed) + 0.4 * fnoise(H, W, 0.7, seed + 1)
    m = sstep(0.25, 1.05, e + (n - 0.5) * 0.5)
    fog = m * (0.45 + 0.55 * n) * 0.88
    r = rng(seed + 2); sp = (r.random((H, W)) < 0.012) * r.uniform(0.2, 1, (H, W))
    fog = fog + blur(sp, 0.7) * 1.8 * (0.3 + m)
    return imL(np.clip(fog, 0, 1))


def ripple_caustics(S=512, seed=204):
    yy, xx = grid(S, S); d = np.hypot(yy - S / 2, xx - S / 2) + (fnoise(S, S, 1.6, seed) - 0.5) * 6
    v = np.sin(2 * np.pi * d / 22) * np.exp(-d / (S * 0.22))
    gy, gx = np.gradient(v); c = norm(np.hypot(gx, gy)) ** 1.6
    return imL(np.clip(c * 1.4 * sstep(S * 0.5, S * 0.05, d), 0, 1))


# ------------------------------------------------------------------ Group C · heat/
def heat_marbling_grey(S=1024, seed=301):
    yy, xx = grid(S, S); f1, f2, f3 = (fnoise(S, S, 1.7, seed + k) for k in range(3)); A = 170
    qy, qx = sample(f1, yy, xx), sample(f2, yy + 52, xx + 13)
    ry, rx = sample(f1, yy + A * qy + 17, xx + A * qx + 92), sample(f2, yy + A * qy + 83, xx + A * qx + 28)
    comb = np.sin(2 * np.pi * yy / 64) * 18                                                     # a comb dragged through it
    v = sample(f3, yy + A * ry, xx + A * rx + comb)
    v = norm(v); return imL(sstep(0.0, 1.0, v ** 0.9))


# first-order interference colours, black -> grey -> white -> yellow -> orange -> red -> violet (Michel-Levy, first order)
INTERF = np.array([[0, 0, 0], [0.33, 0.33, 0.35], [0.92, 0.92, 0.9], [0.98, 0.9, 0.48], [0.96, 0.62, 0.22], [0.82, 0.22, 0.24], [0.45, 0.2, 0.62]])


def interf(t):
    t = np.clip(t, 0, 1) * (len(INTERF) - 1); i = np.minimum(len(INTERF) - 2, np.floor(t).astype(int)); f = (t - i)[..., None]
    return INTERF[i] * (1 - f) + INTERF[i + 1] * f


def voronoi(H, W, seeds, wrap=False):
    """Nearest and second-nearest seed for every pixel, chunked by rows. seeds: (n, 2) as (y, x)."""
    near = np.zeros((H, W), int); d1 = np.zeros((H, W)); d2 = np.zeros((H, W)); xs = np.arange(W)
    for y0 in range(0, H, 48):
        ys = np.arange(y0, min(H, y0 + 48))[:, None, None]; dy = ys - seeds[None, None, :, 0]; dx = xs[None, :, None] - seeds[None, None, :, 1]
        if wrap: dy = np.minimum(abs(dy), H - abs(dy)); dx = np.minimum(abs(dx), W - abs(dx))
        dd = dy ** 2 + dx ** 2; o = np.argsort(dd, axis=2)[..., :2]
        near[y0:y0 + len(ys)] = o[..., 0]; d1[y0:y0 + len(ys)] = np.sqrt(np.take_along_axis(dd, o[..., :1], 2)[..., 0]); d2[y0:y0 + len(ys)] = np.sqrt(np.take_along_axis(dd, o[..., 1:], 2)[..., 0])
    return near, d1, d2


def crystal_thin_section(S=768, seed=302):
    r = rng(seed); gy, gx = 14, 14; seeds = np.array([((i + 0.5 + r.uniform(-0.4, 0.4)) * S / gy, (j + 0.5 + r.uniform(-0.4, 0.4)) * S / gx) for i in range(gy) for j in range(gx)])
    near, d1, d2 = voronoi(S, S, seeds); yy, xx = grid(S, S)
    ret = r.uniform(0.05, 1.0, len(seeds)); ret[r.random(len(seeds)) < 0.12] = 0.0; th = r.uniform(0, np.pi, len(seeds))
    twin = (r.random(len(seeds)) < 0.4)[near] * 0.08 * np.sign(np.sin(2 * np.pi * (xx * np.cos(th[near]) + yy * np.sin(th[near])) / r.uniform(5, 11)))
    rgb = interf(ret[near] + twin * (ret[near] > 0))
    edge = sstep(0.0, 2.5, d2 - d1)[..., None]
    return imRGB(blur(rgb * edge, 0.5))


def crystal_grain_detail_grey(S=512, seed=303):
    r = rng(seed); n = 40; seeds = r.uniform(0, S, (n, 2)); near, d1, d2 = voronoi(S, S, seeds, wrap=True); yy, xx = grid(S, S)
    th = r.uniform(0, np.pi, n); per = r.uniform(5, 13, n)
    stripes = 0.5 + 0.22 * np.sin(2 * np.pi * (xx * np.cos(th[near]) + yy * np.sin(th[near])) / per[near])
    zoning = 0.06 * np.sin(d1 / 6.0)
    a = stripes + zoning + 0.08 * (fnoise(S, S, 1.0, seed + 1) - 0.5) - 0.12 * np.exp(-(d2 - d1) / 1.5)
    im = imL(blur(np.clip(a, 0, 1), 0.8)); d = ImageDraw.Draw(im)
    for _ in range(26):                                                              # hairline fractures
        x, y, a0 = r.uniform(0, S), r.uniform(0, S), r.uniform(0, np.pi); pts = [(x, y)]
        for _ in range(int(r.integers(4, 10))): a0 += r.normal(0, 0.35); x += math.cos(a0) * 9; y += math.sin(a0) * 9; pts.append((x, y))
        for ox, oy in wraps(pts, S): d.line([(p + ox, q + oy) for p, q in pts], fill=int(r.uniform(40, 80)), width=1)
    for _ in range(140):                                                             # inclusions
        x, y, rr = r.uniform(0, S), r.uniform(0, S), r.uniform(0.6, 1.8); d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=int(r.uniform(30, 70)))
    return im


def microscope_field(S=768, seed=304):
    yy, xx = grid(S, S); d = np.hypot(yy - S / 2, xx - S / 2) / (S * 0.42); out = np.zeros((S, S, 3))
    for c, k in enumerate((1.012, 1.0, 0.986)):                                       # R wider than B: amber outside, blue inside
        q = d / k; out[..., c] = sstep(1.0, 0.94, q) - 0.45 * np.exp(-((q - 0.965) / 0.012) ** 2)
    r = rng(seed)
    for _ in range(9):                                                               # out-of-focus dust
        cy, cx = S / 2 + r.normal(0, S * 0.14, 2); rad = r.uniform(3, 14); a = r.uniform(0.12, 0.3)
        out *= (1 - a * np.exp(-((yy - cy) ** 2 + (xx - cx) ** 2) / (2 * rad ** 2)))[..., None]
    return imRGB(np.clip(out, 0, 1))


# ------------------------------------------------------------------ Group D · post/
def stamp_ink_grain(S=512, seed=401):
    n = 0.6 * fnoise(S, S, 1.1, seed) + 0.4 * fnoise(S, S, 0.35, seed + 1)
    ink = blur((n > np.median(n)).astype(float), 0.9)
    ink = sstep(0.35, 0.65, ink + (fnoise(S, S, 0.2, seed + 2) - 0.5) * 0.5)          # eroded, fuzzy edges
    r = rng(seed + 3); holes = blur((r.random((S, S)) < 0.004).astype(float), 0.8) * 6
    return imL(np.clip(1 - ink + holes * ink, 0, 1))                                   # black ink on white


def inked(mask, seed, solid=0.72):
    """Rubber-stamp treatment of a 0..1 mask: uneven pressure, speckle, pinholes, fuzzy edge."""
    h, w = mask.shape; edge = blur(mask, 1.0)
    p = 0.55 * fnoise(h, w, 2.2, seed) + 0.45 * fnoise(h, w, 0.5, seed + 1)
    a = edge * (solid + 0.75 * (p - 0.5)) + (edge > 0.5) * 0.12
    return sstep(0.32, 0.55, a) * (edge > 0.02)


OXFORD = [(0.0, -1.0), (0.12, -0.98), (0.22, -0.92), (0.29, -0.8), (0.31, -0.62), (0.29, -0.42), (0.22, -0.2), (0.18, 0.0), (0.17, 0.15),
          (-0.2, 0.15), (-0.23, 0.0), (-0.24, -0.2), (-0.28, -0.45), (-0.28, -0.68), (-0.24, -0.84), (-0.16, -0.95), (-0.08, -0.99)]
DANCE = [(0.0, -1.0), (0.09, -0.95), (0.17, -0.82), (0.21, -0.62), (0.18, -0.4), (0.1, -0.15), (0.05, 0.08), (0.04, 0.2),
         (-0.1, 0.2), (-0.12, 0.05), (-0.17, -0.2), (-0.22, -0.45), (-0.21, -0.68), (-0.15, -0.86), (-0.07, -0.97)]


def sole(dr, cx, cy, s, dance, mirror):
    """A shoe-sole print, toe up; left foot has its arch on the right. Oxford: broad sole, separate heel; dance shoe: narrow, small heel."""
    m = -1 if mirror else 1; P = lambda x, y: (cx + m * x * s, cy + y * s)
    dr.polygon([P(x, y) for x, y in (DANCE if dance else OXFORD)], fill=255)
    xa, xb = sorted((P(-0.09 if dance else -0.22, 0)[0], P(0.04 if dance else 0.17, 0)[0]))
    if dance: dr.ellipse([xa, cy + 0.4 * s, xb, cy + 0.53 * s], fill=255)
    else: dr.rounded_rectangle([xa, cy + 0.22 * s, xb, cy + 0.5 * s], radius=int(0.1 * s), fill=255)


def stamp_footprints_sheet(seed=402):
    W, H = 1024, 768; C = (W // 4, H // 2); mask = Image.new("L", (W, H), 0); d = ImageDraw.Draw(mask)
    for k in range(8):                                                               # top row: oxfords L R L R; bottom: dance shoes
        gy, gx = divmod(k, 4); sole(d, (gx + 0.5) * C[0], (gy + 0.5) * C[1] + 40, 200, dance=gy == 1, mirror=gx % 2 == 1)
    m = np.asarray(mask) / 255.0; yy, xx = grid(*m.shape)
    core = blur(m, 7) > 0.97                                                         # the rubber's tread: solid rim, ridged inside
    m = m * (1 - core * (np.sin(2 * np.pi * yy / 11) > 0.35))
    a = inked(m, seed); img = imRGBA(ink_rgba(a, (14, 14, 18))); return img, cell_rects(img, 4, 2)


def postmark(d, cx, cy, r, seed):
    rr = rng(seed)
    for R, wd in ((r, 6), (r * 0.84, 3)):                                            # the empty double ring
        pts = [(cx + math.cos(t) * (R + rr.normal(0, 0.6)), cy + math.sin(t) * (R + rr.normal(0, 0.6))) for t in np.linspace(0, 2 * np.pi, 181)]
        d.line(pts, fill=255, width=wd, joint="curve")
    for k in range(6):                                                               # six wavy cancellation lines
        y = cy - r * 0.62 + k * r * 0.25; ph = rr.uniform(0, 1)
        pts = [(x, y + math.sin(2 * np.pi * ((x - cx) / (r * 0.9) + ph)) * r * 0.08) for x in np.linspace(cx + r * 1.2, cx + r * 3.6, 120)]
        d.line(pts, fill=255, width=4, joint="curve")


def stamp_postmark_sheet(seed=403):
    W, H = 1024, 768; mask = Image.new("L", (W, H), 0); d = ImageDraw.Draw(mask)
    for k in range(4):
        gy, gx = divmod(k, 2); postmark(d, gx * W / 2 + 110, (gy + 0.5) * H / 2, 82, seed + k)
    a = inked(np.asarray(mask) / 255.0, seed + 9, solid=0.8); img = imRGBA(ink_rgba(a, (14, 14, 18))); return img, cell_rects(img, 2, 2)


def postage_frames(seed=404):
    W, H = 1280, 720; SS = 2; im = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im, "RGBA")
    inks = [(0, 47, 167), (110, 24, 30), (52, 92, 100)]; sw, sh = 330 * SS, 400 * SS
    for k, ink in enumerate(inks):
        x0 = (k * 400 + 55) * SS; y0 = (H * SS - sh) / 2
        d.rectangle([x0, y0, x0 + sw, y0 + sh], fill=(250, 248, 240, 255))
        b0, b1 = 18 * SS, 66 * SS                                                     # the guilloche band
        for j in range(9):                                                            # interlaced waves around the perimeter
            pts = []; per = 2 * (sw + sh - 4 * (b0 + b1) / 2); mid = (b0 + b1) / 2
            for t in np.linspace(0, 1, 1400):
                s = t * per; L1, L2 = sw - 2 * mid, sh - 2 * mid
                if s < L1: px, py, nx, ny = x0 + mid + s, y0 + mid, 0, 1
                elif s < L1 + L2: px, py, nx, ny = x0 + sw - mid, y0 + mid + s - L1, -1, 0
                elif s < 2 * L1 + L2: px, py, nx, ny = x0 + sw - mid - (s - L1 - L2), y0 + sh - mid, 0, -1
                else: px, py, nx, ny = x0 + mid, y0 + sh - mid - (s - 2 * L1 - L2), 1, 0
                off = (b1 - b0) * 0.45 * math.sin(2 * np.pi * t * 48 + j * 2 * np.pi / 9) * math.cos(2 * np.pi * t * 6 + j)
                pts.append((px + nx * off, py + ny * off))
            d.line(pts, fill=ink + (230,), width=SS)
        for cx, cy in ((x0 + b1, y0 + b1), (x0 + sw - b1, y0 + b1), (x0 + b1, y0 + sh - b1), (x0 + sw - b1, y0 + sh - b1)):   # epitrochoid corner rosettes
            R, r, dd = 15 * SS, 4 * SS, 12 * SS
            pts = [(cx + (R + r) * math.cos(t) - dd * math.cos((R + r) / r * t), cy + (R + r) * math.sin(t) - dd * math.sin((R + r) / r * t)) for t in np.linspace(0, 8 * np.pi, 900)]
            d.line(pts, fill=ink + (255,), width=SS)
        d.rectangle([x0 + b1 + 8 * SS, y0 + b1 + 8 * SS, x0 + sw - b1 - 8 * SS, y0 + sh - b1 - 8 * SS], fill=(255, 255, 255, 255), outline=ink + (255,), width=2 * SS)
        rp, step = 8 * SS, 22 * SS                                                     # perforations: bites cut from every edge
        for x in np.arange(x0, x0 + sw + 1, step):
            for y in (y0, y0 + sh): d.ellipse([x - rp, y - rp, x + rp, y + rp], fill=(0, 0, 0, 0))
        for y in np.arange(y0, y0 + sh + 1, step):
            for x in (x0, x0 + sw): d.ellipse([x - rp, y - rp, x + rp, y + rp], fill=(0, 0, 0, 0))
    img = im.resize((W, H), Image.LANCZOS); return img, cell_rects(img, 3, 1, cells=[(k * 400, 0, 400, H) for k in range(3)])


def engrave(lum, seed, spacing=5.0):
    """Line engraving: parallel lines whose width follows the subject's darkness, bent along its contours; cross-hatch in shadow."""
    S = lum.shape[0]; yy, xx = grid(S, S); sm = blur(lum, 6)
    out = np.ones((S, S))
    for ang, gate in ((0.0, 1.01), (0.78, 0.38), (-0.78, 0.16)):
        u = (yy * math.cos(ang) - xx * math.sin(ang)) + 7 * (sm - 0.5) * (1 if ang == 0 else 0.4)
        ph = np.abs((u / spacing) % 1 - 0.5) * spacing; dark = np.clip((gate - lum) / gate, 0, 1)
        wdt = dark * spacing * 0.92; line = sstep(wdt / 2 + 0.6, wdt / 2 - 0.6, ph) * (dark > 0.02)
        out = np.minimum(out, 1 - line)
    return imL(out)


def stamp_vignette(which, S=512, seed=405):
    yy, xx = grid(S, S); c = S / 2; lum = 0.78 - 0.25 * (yy / S)                         # sky, lighter at the top
    im = imL(lum); d = ImageDraw.Draw(im)
    if which == 1:                                                                      # one small white flower, head bowed, long stem
        d.line([(c - 20, S * 0.95), (c - 10, S * 0.6), (c + 10, S * 0.36), (c + 50, S * 0.3)], fill=30, width=7)
        d.polygon([(c - 10, S * 0.7), (c - 70, S * 0.62), (c - 20, S * 0.66)], fill=60)
        fx, fy = c + 64, S * 0.34
        for k in range(6):
            a = k * math.pi / 3 + 0.4; px, py = fx + math.cos(a) * 34, fy + math.sin(a) * 26 + 10
            d.ellipse([px - 26, py - 18, px + 26, py + 18], fill=245, outline=40, width=3)
        d.ellipse([fx - 14, fy - 4, fx + 14, fy + 22], fill=110, outline=30, width=3)
        d.rectangle([0, S * 0.9, S, S], fill=90)
    elif which == 2:                                                                    # a rose window, twelve petal panes
        d.ellipse([c - 220, c - 220, c + 220, c + 220], fill=40)
        for k in range(12):
            a = k * math.pi / 6; px, py = c + math.cos(a) * 125, c + math.sin(a) * 125
            pts = [(c + math.cos(a + t * 0.24) * (55 + 150 * (1 - abs(t))) , c + math.sin(a + t * 0.24) * (55 + 150 * (1 - abs(t)))) for t in np.linspace(-1, 1, 30)]
            d.polygon([(c + math.cos(a) * 40, c + math.sin(a) * 40)] + pts, fill=235 - (k % 2) * 40)
        d.ellipse([c - 40, c - 40, c + 40, c + 40], fill=250, outline=30, width=8)
    else:                                                                               # a door ajar, small window, light through the gap
        d.rectangle([0, 0, S, S], fill=120); d.rectangle([c - 110, S * 0.12, c + 110, S * 0.92], fill=25)
        d.polygon([(c - 100, S * 0.13), (c + 60, S * 0.1), (c + 60, S * 0.95), (c - 100, S * 0.91)], fill=70)
        d.rectangle([c + 60, S * 0.12, c + 104, S * 0.92], fill=250)
        d.rectangle([c - 40, S * 0.3, c + 20, S * 0.4], fill=240, outline=20, width=4)
        d.polygon([(c + 60, S * 0.92), (c + 104, S * 0.92), (c + 230, S), (c + 70, S)], fill=225)
    return engrave(blur(np.asarray(im) / 255.0, 1.2), seed + which)


# ------------------------------------------------------------------ Group E-G · web/, metal/, film/
def captcha_noise(W=1050, H=450, seed=501):
    base = np.zeros((H, W, 3)) + np.array([0.86, 0.82, 0.95]); base += (fnoise(H, W, 2.0, seed)[..., None] - 0.5) * np.array([0.1, 0.08, 0.06])
    im = imRGB(np.clip(base, 0, 1)); d = ImageDraw.Draw(im, "RGBA"); r = rng(seed + 1)
    cols = [(120, 100, 160), (90, 90, 110), (160, 140, 200), (80, 110, 170), (190, 170, 210)]
    for _ in range(70):
        x, y, rr = r.uniform(-100, W), r.uniform(-100, H), r.uniform(30, 260); a0 = r.uniform(0, 360)
        d.arc([x, y, x + rr * 2, y + rr * r.uniform(0.4, 1.4)], a0, a0 + r.uniform(30, 200), fill=cols[r.integers(5)] + (int(r.uniform(60, 170)),), width=int(r.integers(1, 4)))
    for _ in range(40): d.line([(r.uniform(0, W), r.uniform(0, H)), (r.uniform(0, W), r.uniform(0, H))], fill=cols[r.integers(5)] + (int(r.uniform(40, 140)),), width=int(r.integers(1, 3)))
    for _ in range(900): x, y = r.uniform(0, W), r.uniform(0, H); d.point((x, y), fill=cols[r.integers(5)] + (200,))
    a = blur(np.asarray(im) / 255.0, 1.1); buf = io.BytesIO(); imRGB(a).save(buf, "JPEG", quality=38)   # compressed-looking, on purpose
    return Image.open(io.BytesIO(buf.getvalue())).convert("RGB")


def iris_blade_metal(S=512, seed=601):
    yy, xx = grid(S, S)                                                                 # periodic, so it tiles: the concentric machining is drawn by the iris in code
    v = 0.5 + 0.5 * np.sin(2 * np.pi * (yy + 6 * fnoise(S, S, 1.8, seed + 3)) / 3.2) * (0.6 + 0.4 * fnoise(S, S, 1.0, seed))
    sheen = 0.9 * fnoise(S, S, 2.6, seed + 1) + 0.3 * fnoise(S, S, 1.2, seed + 4)
    base = np.array([0.055, 0.07, 0.13]); hi = np.array([0.24, 0.31, 0.5])
    a = base + (hi - base) * (0.25 * sheen + 0.07 * v)[..., None]
    im = imRGB(np.clip(a, 0, 1)); dr = ImageDraw.Draw(im, "RGBA"); r = rng(seed + 2)
    for _ in range(120):
        x, y, a0, L = r.uniform(0, S), r.uniform(0, S), r.uniform(0, np.pi), r.uniform(10, 90)
        pts = curve(x, y, a0, L, r.uniform(-0.05, 0.05))
        for ox, oy in wraps(pts, S): dr.line([(p + ox, q + oy) for p, q in pts], fill=(150, 170, 210, int(r.uniform(25, 70))), width=1)
    return im


def bubble_chamber_film(W=1280, H=720, seed=701):
    yy, xx = grid(H, W); light = 0.1 + 0.1 * fnoise(H, W, 2.4, seed); r = rng(seed + 1)
    a = light + blur(r.normal(0, 0.035, (H, W)), 0.6)
    vig = 1 - 0.35 * sstep(0.5, 1.2, np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2))); a *= vig
    im = imL(np.clip(a, 0, 1)); d = ImageDraw.Draw(im)
    for gx in np.arange(80, W, 160):                                                   # reference marks
        for gy in np.arange(80, H, 160): d.line([(gx - 6, gy), (gx + 6, gy)], fill=78); d.line([(gx, gy - 6), (gx, gy + 6)], fill=78)
    for _ in range(9): x = r.uniform(0, W); d.line([(x, 0), (x + r.uniform(-30, 30), H)], fill=int(r.uniform(45, 70)), width=1)    # scratches
    for _ in range(160): x, y, rr = r.uniform(0, W), r.uniform(0, H), r.uniform(0.5, 2.2); d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=int(r.choice([8, 90])))
    return im


# ------------------------------------------------------------------ the dither tile, the icons
def blue_noise(n=64, sigma=1.5, seed=801):
    """Void-and-cluster threshold map (Ulichney), periodic. Values 0..1, every rank used once."""
    fy, fx = freqs(n, n); G = np.exp(-2 * np.pi ** 2 * sigma ** 2 * (fx ** 2 + fy ** 2)); N = n * n
    conv = lambda b: np.fft.irfft2(np.fft.rfft2(b.astype(float)) * G, s=(n, n))
    b = np.zeros(N, bool); b[rng(seed).choice(N, N // 10, replace=False)] = True
    for _ in range(3000):
        e = conv(b.reshape(n, n)).ravel(); c = int(np.argmax(np.where(b, e, -1e9))); b[c] = False
        e = conv(b.reshape(n, n)).ravel(); v = int(np.argmin(np.where(b, 1e9, e))); b[v] = True
        if v == c: break
    rank = np.zeros(N, int); ones = int(b.sum()); bb = b.copy()
    for k in range(ones - 1, -1, -1):
        e = conv(bb.reshape(n, n)).ravel(); c = int(np.argmax(np.where(bb, e, -1e9))); bb[c] = False; rank[c] = k
    bb = b.copy()
    for k in range(ones, N):
        e = conv(bb.reshape(n, n)).ravel(); v = int(np.argmin(np.where(bb, 1e9, e))); bb[v] = True; rank[v] = k
    assert sorted(rank) == list(range(N)), "blue noise: ranks must be a permutation"
    return imL(rank.reshape(n, n) / (N - 1))


# 16 colours: the period's standard set
PAL = {"k": (0, 0, 0), "m": (128, 0, 0), "g": (0, 128, 0), "o": (128, 128, 0), "n": (0, 0, 128), "p": (128, 0, 128), "t": (0, 128, 128), "s": (192, 192, 192),
       "d": (128, 128, 128), "r": (255, 0, 0), "l": (0, 255, 0), "y": (255, 255, 0), "b": (0, 0, 255), "f": (255, 0, 255), "a": (0, 255, 255), "w": (255, 255, 255)}
ICONS = ["tile", "star", "footprint", "rose", "iris", "crystal", "breath", "hand", "stem", "cursor", "check", "door"]


def icon(name):
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0)); d = ImageDraw.Draw(im); P = lambda c: PAL[c] + (255,)
    if name == "tile":                                                                  # a glass slab, cracked
        d.rectangle([4, 6, 27, 27], fill=P("t"), outline=P("k")); d.line([(5, 7), (26, 7)], fill=P("a")); d.line([(5, 7), (5, 26)], fill=P("a"))
        d.line([(6, 26), (26, 26)], fill=P("n")); d.line([(26, 8), (26, 26)], fill=P("n")); d.line([(14, 7), (16, 14), (13, 19), (17, 26)], fill=P("w"))
    elif name == "star":                                                                # an inked star and its constellation
        for a, b in (((7, 24), (15, 15)), ((15, 15), (25, 9)), ((15, 15), (23, 25))): d.line([a, b], fill=P("b"))
        for x, y in ((7, 24), (25, 9), (23, 25)): d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=P("w"), outline=P("n"))
        d.polygon([(15, 8), (17, 13), (22, 15), (17, 17), (15, 22), (13, 17), (8, 15), (13, 13)], fill=P("y"), outline=P("k"))
    elif name == "footprint":
        d.polygon([(16 + x * 14, 17 + y * 14) for x, y in OXFORD], fill=P("k")); d.rectangle([13, 21, 18, 24], fill=P("k"))
        [d.line([(13, y), (18, y)], fill=P("d")) for y in (6, 9, 12)]
    elif name == "rose":                                                                # twelve panes, black lead
        cols = "rybmfgatnpol"; d.ellipse([2, 2, 29, 29], fill=P("k"))
        for k in range(12): d.pieslice([3, 3, 28, 28], k * 30, k * 30 + 30, fill=P(cols[k]), outline=P("k"))
        d.ellipse([12, 12, 19, 19], fill=P("w"), outline=P("k"))
    elif name == "iris":                                                                # blades almost closed: one pool
        d.ellipse([2, 2, 29, 29], fill=P("d"), outline=P("k")); d.ellipse([5, 5, 26, 26], fill=P("n"))
        for k in range(6): a = k * math.pi / 3; d.line([(16 + math.cos(a) * 3, 16 + math.sin(a) * 3), (16 + math.cos(a + 1.2) * 11, 16 + math.sin(a + 1.2) * 11)], fill=P("b"))
        d.ellipse([13, 13, 18, 18], fill=P("w"))
    elif name == "crystal":
        d.polygon([(16, 2), (25, 9), (25, 22), (16, 29), (7, 22), (7, 9)], fill=P("y"), outline=P("k"))
        d.polygon([(16, 2), (16, 29), (7, 22), (7, 9)], fill=P("r"), outline=P("k")); d.polygon([(16, 15), (25, 22), (16, 29)], fill=P("f"), outline=P("k"))
        d.line([(9, 10), (14, 6)], fill=P("w"))
    elif name == "breath":
        for x, y, r in ((10, 16, 6), (17, 12, 7), (23, 17, 5), (15, 19, 6)): d.ellipse([x - r, y - r, x + r, y + r], fill=P("s"), outline=P("d"))
        for x, y, r in ((10, 16, 5), (17, 12, 6), (23, 17, 4), (15, 19, 5)): d.ellipse([x - r, y - r, x + r, y + r], fill=P("s"))
        d.line([(12, 10), (16, 8)], fill=P("w")); [d.point((x, 27), fill=P("a")) for x in (9, 14, 19, 24)]
    elif name == "hand":                                                                # a robot palm, open, palm up; beads at the joints
        d.rectangle([9, 15, 23, 27], fill=P("s"), outline=P("k"))
        for k, h in enumerate((9, 6, 7, 10)): x = 9 + k * 4; d.rectangle([x, h, x + 2, 15], fill=P("s"), outline=P("k")); d.point((x + 1, h + 2), fill=P("r"))
        d.rectangle([4, 15, 9, 18], fill=P("s"), outline=P("k")); d.line([(10, 26), (22, 26)], fill=P("d")); d.point((16, 21), fill=P("r"))
    elif name == "stem":
        d.line([(15, 29), (16, 20), (15, 11)], fill=P("g"), width=2); d.polygon([(16, 22), (24, 17), (18, 23)], fill=P("l"), outline=P("g"))
        d.polygon([(15, 25), (7, 21), (13, 26)], fill=P("l"), outline=P("g")); d.ellipse([11, 3, 20, 12], fill=P("w"), outline=P("k")); d.point((15, 6), fill=P("y"))
    elif name == "cursor":                                                              # the slot
        d.rectangle([3, 3, 28, 28], fill=P("k"), outline=P("d")); d.rectangle([13, 8, 18, 23], fill=P("w"))
    elif name == "check":                                                               # a test passed
        d.rectangle([4, 4, 27, 27], fill=P("w"), outline=P("k")); d.line([(5, 5), (26, 5)], fill=P("d")); d.line([(5, 5), (5, 26)], fill=P("d"))
        d.line([(8, 16), (13, 22), (24, 8)], fill=P("g"), width=3)
    elif name == "door":                                                                # ajar, light through the gap
        d.rectangle([7, 3, 25, 30], fill=P("d"), outline=P("k")); d.polygon([(8, 4), (20, 2), (20, 31), (8, 29)], fill=P("m"), outline=P("k"))
        d.rectangle([21, 4, 24, 29], fill=P("y")); d.rectangle([11, 9, 16, 14], fill=P("y"), outline=P("k")); d.point((18, 18), fill=P("y"))
    a = np.asarray(im).copy(); keys = np.array(list(PAL.values()))
    assert all(tuple(px[:3]) in PAL.values() for px in a.reshape(-1, 4) if px[3]), f"icon {name}: off-palette pixel"
    return im


# ------------------------------------------------------------------ sheets, originals, encoding
def cell_rects(img, nx, ny, cells=None):
    """Bounding box of the alpha inside each grid cell: the sprite rectangles of a sheet."""
    a = np.asarray(img)[..., 3]; H, W = a.shape; out = []
    cells = cells or [(gx * W // nx, gy * H // ny, W // nx, H // ny) for gy in range(ny) for gx in range(nx)]
    for x, y, w, h in cells:
        m = a[y:y + h, x:x + w] > 6
        if not m.any(): continue
        ys, xs = np.where(m); out.append([int(x + xs.min()), int(y + ys.min()), int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1)])
    return out


def seamless(img, S=1024):
    """Resize to S and hide the tile seams: blend with a half-offset copy whose seams sit where this one is solid."""
    a = np.asarray(img.convert("RGB").resize((S, S), Image.LANCZOS)) / 255.0; b = np.roll(a, (S // 2, S // 2), (0, 1))
    t = np.sin(np.linspace(0, np.pi, S)); m = (np.outer(t, t) ** 0.6)[..., None]
    out = a * m + b * (1 - m); return imL(out.mean(-1)) if np.ptp(a - a.mean(-1, keepdims=True)) < 0.06 else imRGB(out)


def components(img, bg):
    """Slice a generated sheet on a flat background into sprites (connected components on a 1/4 mask); alpha keyed from the background."""
    a = np.asarray(img.convert("RGB")) / 255.0; lum = a.mean(-1); alpha = np.clip((1 - lum if bg == "white" else lum) * 1.6, 0, 1)
    rgb = np.clip((a - (1 if bg == "white" else 0) * (1 - alpha[..., None])) / np.maximum(alpha[..., None], 1e-3), 0, 1) if bg == "white" else a
    small = alpha[::4, ::4] > 0.08; lab = np.zeros(small.shape, int); n = 0
    for y, x in zip(*np.where(small)):
        if lab[y, x]: continue
        n += 1; st = [(y, x)]; lab[y, x] = n
        while st:
            cy, cx = st.pop()
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                yy, xx = cy + dy, cx + dx
                if 0 <= yy < small.shape[0] and 0 <= xx < small.shape[1] and small[yy, xx] and not lab[yy, xx]: lab[yy, xx] = n; st.append((yy, xx))
    rects = []
    for k in range(1, n + 1):
        ys, xs = np.where(lab == k)
        if len(ys) < 12: continue
        rects.append([int(xs.min() * 4), int(ys.min() * 4), int((xs.max() - xs.min() + 1) * 4), int((ys.max() - ys.min() + 1) * 4)])
    return imRGBA(np.dstack([rgb, alpha])), rects


def data_url(img, lossless=False):
    buf = io.BytesIO()
    if lossless: img.save(buf, "WEBP", lossless=True, method=6)
    else: img.save(buf, "WEBP", quality=86, method=6, alpha_quality=90)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()


def png_url(img):
    buf = io.BytesIO(); img.save(buf, "PNG", optimize=True); return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


# id: (group, recipe, kind, background, recipe text for the manifest)
TILE, SHEET, IMG = "tile", "sheet", "image"
IDS = {
    "plate_paper_grain": ("plate", plate_paper_grain, TILE, "none", "periodic multi-octave FFT noise plus 3,200 faint fibre curves; mid-grey, low contrast"),
    "ballpoint_hatch": ("plate", ballpoint_hatch, TILE, "white", "950 hatch bundles of short bent strokes in four directions; pressure sets width and alpha; dry skips and end blobs; wrapped"),
    "ink_blooms_sheet": ("plate", ink_blooms_sheet, SHEET, "none", "12 blooms: fbm-displaced disc, blurred and thresholded, pooled rim from the edge gradient, capillary feathering from fine noise"),
    "specimen_paper": ("plate", specimen_paper, TILE, "none", "warm off-white, fibre noise, uneven yellowing, nine blurred foxing spots, wrapped"),
    "specimen_tags_pins": ("plate", specimen_tags_pins, SHEET, "none", "eight blank tags on specimen paper with reinforced holes, thread loops as noisy splines, four black-headed pins"),
    "glass_cathedral_grey": ("glass", glass_cathedral_grey, TILE, "none", "domain-warped anisotropic periodic fbm for reams and streaks; 320 seeds as ellipses with a bright rim and a dark core"),
    "glass_wet_droplets": ("glass", glass_wet_droplets, TILE, "black", "dart-thrown droplets with power-law sizes, each a backlit refracting sphere (crescent, rim, specular); tapered trails"),
    "breath_fog": ("glass", breath_fog, IMG, "black", "fbm masked denser toward the edges, clearer centre; micro-droplet speckle"),
    "ripple_caustics": ("glass", ripple_caustics, IMG, "black", "reference image only (drawn live by A.ripple): decaying concentric sine rings, sharpened by the absolute gradient"),
    "heat_marbling_grey": ("heat", heat_marbling_grey, TILE, "none", "iterated domain warping of periodic fbm, combed by a sine"),
    "crystal_thin_section": ("heat", crystal_thin_section, IMG, "black", "mood only: jittered Voronoi grains, retardation mapped to the first-order interference ramp, twinning, black extinction"),
    "crystal_grain_detail_grey": ("heat", crystal_grain_detail_grey, TILE, "none", "periodic Voronoi; stripes along a random orientation per grain, growth zoning, hairline fractures, inclusions"),
    "microscope_field": ("heat", microscope_field, IMG, "black", "radial white disc with a soft edge and thin dark ring; RGB at slightly different radii for the fringe; dust"),
    "stamp_ink_grain": ("post", stamp_ink_grain, TILE, "white", "thresholded fbm at the median, eroded fuzzy edges, pinholes; black ink on white"),
    "stamp_footprints_sheet": ("post", stamp_footprints_sheet, SHEET, "none", "vector oxford soles with a separate heel and dance-shoe soles with a small heel, left and right, inked by pressure noise"),
    "stamp_postmark_sheet": ("post", stamp_postmark_sheet, SHEET, "none", "empty double ring with jitter plus six sine cancellation lines, inked"),
    "postage_frames": ("post", postage_frames, SHEET, "none", "three stamps: perforation bites on every edge, interlaced-wave guilloche band, epitrochoid corner rosettes, white centre"),
    "stamp_vignette_t1": ("post", lambda: stamp_vignette(1), IMG, "white", "line engraving of a luminance image: one small white flower on a long stem, head bowed"),
    "stamp_vignette_t2": ("post", lambda: stamp_vignette(2), IMG, "white", "line engraving of a luminance image: a rose window of twelve petal panes"),
    "stamp_vignette_t3": ("post", lambda: stamp_vignette(3), IMG, "white", "line engraving of a luminance image: a door ajar, a small square window, light through the gap"),
    "captcha_noise": ("web", captcha_noise, IMG, "none", "pastel lilac base, random arcs, lines and dots, light blur, JPEG round-trip"),
    "iris_blade_metal": ("metal", iris_blade_metal, TILE, "none", "blue-black base, fine concentric machining sine, scratches, soft sheen"),
    "bubble_chamber_film": ("film", bubble_chamber_film, IMG, "none", "dark field, low-frequency uneven light, grain, scratches, dust, a grid of faint plus-shaped reference marks"),
}
SHEET_BG = {"ink_blooms_sheet": "white", "specimen_tags_pins": "white", "stamp_footprints_sheet": "white", "stamp_postmark_sheet": "white", "postage_frames": "black"}


def original_for(aid, group, manifest):
    files = sorted(p for p in (ORIG / group).glob(f"{aid}_[0-9][0-9].png") if not p.stem.endswith("_REJECT")) if (ORIG / group).is_dir() else []
    if not files: return None
    chosen = [a for a in manifest.get("assets", []) if a.get("id") == aid and a.get("chosen") and not a.get("rejected")]
    if chosen: f = ART / chosen[0]["file"]; return f if f.exists() else files[0]
    return files[0]


def main():
    ART.mkdir(parents=True, exist_ok=True); OUTR.mkdir(parents=True, exist_ok=True)
    mpath = ART / "manifest.json"; manifest = json.loads(mpath.read_text()) if mpath.exists() else {"assets": []}
    groups, imgs, mine, report = {}, {}, [], []
    for aid, (group, fn, kind, bg, recipe) in IDS.items():
        orig = original_for(aid, group, manifest); rects = None
        if orig:
            raw = Image.open(orig)
            if kind == TILE: img = seamless(raw)
            elif kind == SHEET: img, rects = components(raw, SHEET_BG[aid])
            else: img = raw.convert("RGB"); img.thumbnail((1280, 1280))
            src = str(orig.relative_to(ART))
        else:
            out = fn(); img, rects = (out if isinstance(out, tuple) else (out, None)); src = "procedural"
        imgs[aid] = img; report.append((aid, src, img.size))
        g = groups.setdefault(group, []); g.append(f'AIAYN.art["{aid}"] = "{data_url(img)}";')
        if rects: g.append(f'AIAYN.artRects["{aid}"] = {json.dumps(rects)};')
        g.append(f'AIAYN.artSource["{aid}"] = "{src}";')
        mine.append({"id": aid, "variant": 0, "file": f"art_{group}.js", "tool": "_build/art.py", "model": "procedural (numpy + Pillow)", "prompt": recipe,
                     "seed": None, "date": DATE, "width": img.size[0], "height": img.size[1], "background": bg, "tileable_requested": kind == TILE,
                     "rejected": False, "chosen": False, "notes": ("overridden by " + src) if src != "procedural" else "finished procedural art; a generated original overrides it"})
        print(f"  {aid:<28} {src:<44} {img.size[0]}x{img.size[1]}")
    head = "/* generated by _build/art.py. Do not edit. */\nwindow.AIAYN = window.AIAYN || {}; AIAYN.art = AIAYN.art || {}; AIAYN.artRects = AIAYN.artRects || {}; AIAYN.artSource = AIAYN.artSource || {};\n"
    bn = blue_noise(); groups.setdefault("util", []).append(f'AIAYN.art["blue_noise"] = "{png_url(bn)}";')
    for group, lines in groups.items():
        p = ART / f"art_{group}.js"; p.write_text(head + "\n".join(lines) + "\n"); kb = p.stat().st_size / 1024
        assert kb < 4096, f"{p.name} is {kb:.0f} KB; the limit is 4 MB"; print(f"wrote lib/art/{p.name} ({kb:.0f} KB)")
    sheet = Image.new("RGBA", (32 * len(ICONS), 32))
    for k, n in enumerate(ICONS): sheet.paste(icon(n), (32 * k, 0))
    (ART / "icons.js").write_text(head + f'AIAYN.art["icons"] = "{png_url(sheet)}";\nAIAYN.artIcons = {json.dumps(ICONS)};\n'); print("wrote lib/art/icons.js")
    manifest["assets"] = [a for a in manifest.get("assets", []) if a.get("tool") != "_build/art.py"] + mine        # the director's entries stay as they are
    mpath.write_text(json.dumps(manifest, indent=2) + "\n")
    review(imgs, sheet, report)


def review(imgs, icons, report):
    """The phase-1 art sheet and icon sheet, for the director."""
    T, pad = 300, 28; cols = 6; rows = math.ceil(len(imgs) / cols)
    out = Image.new("RGB", (cols * T, rows * (T + pad)), (40, 44, 60)); d = ImageDraw.Draw(out)
    try: font = ImageFont.load_default(size=15)
    except TypeError: font = ImageFont.load_default()
    for k, (aid, img) in enumerate(imgs.items()):
        x, y = (k % cols) * T, (k // cols) * (T + pad)
        bgc = (22, 48, 200) if img.mode == "RGBA" else (40, 44, 60)
        cell = Image.new("RGB", (T - 12, T - 12), bgc); th = img.copy(); th.thumbnail((T - 12, T - 12))
        if th.mode == "RGBA" and aid in ("ink_blooms_sheet", "stamp_footprints_sheet", "stamp_postmark_sheet"):   # ink on paper, to judge it
            cell = Image.new("RGB", (T - 12, T - 12), (245, 241, 230))
        cell.paste(th, ((T - 12 - th.width) // 2, (T - 12 - th.height) // 2), th if th.mode == "RGBA" else None)
        out.paste(cell, (x + 6, y + 6)); src = next(s for a, s, _ in report if a == aid)
        d.text((x + 8, y + T - 4), aid + ("  [original 01]" if src != "procedural" else ""), fill=(242, 240, 255), font=font)
    out.save(OUTR / "art_sheet.png")
    big = icons.resize((icons.width * 4, 128), Image.NEAREST); ic = Image.new("RGB", (big.width + 40, 200), (22, 48, 200)); ic.paste(big, (20, 20), big)
    d = ImageDraw.Draw(ic)
    for k, n in enumerate(ICONS): d.text((20 + 128 * k + 4, 160), n, fill=(242, 240, 255), font=font)
    ic.save(OUTR / "icon_sheet.png"); print(f"wrote render/phase1/art_sheet.png, icon_sheet.png")


if __name__ == "__main__":
    sys.exit(main())
