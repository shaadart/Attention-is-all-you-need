"""UNIT 4417 & Her — 13-Second Romantic Jazzy Last Dance in Grease Pencil v3 (1920x1080 YouTube 16:9).
Copies the 90s hand-drawn ink, cross-hatch, and crayon/watercolor philosophy of the reference images
onto UNIT 4417 (minimal junction-box robot) and Her (abstract, faceless, transcendent haute-couture
robotic silhouette inspired by T2_CHR_Her — delicate, precious, seductive in pure form & light).

Run:
  blender -b --factory-startup --python build_dance_gp.py -- <out_dir> --render
"""
import bpy, sys, os, math
import numpy as np

OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else os.path.dirname(os.path.abspath(__file__))
FPS = 24
FRAMES = 312          # 13.0 seconds @ 24 fps
W_RES, H_RES = 1920, 1080
BOIL = 0.016          # hand-drawn line boil amplitude in canvas units
INK_R = 0.0185


def lin(h):
    c = [int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1.0,)


def lerp(a, b, t):
    t = np.clip(t, 0.0, 1.0)
    return a + (b - a) * t


def smooth(t, t0, t1):
    u = max(0.0, min(1.0, (t - t0) / max(1e-6, t1 - t0)))
    return u * u * (3.0 - 2.0 * u)


PAL = dict(
    ink='#2b1d24',          # warm deep espresso-plum cartoon ink
    ink_soft='#563947',     # softer fine hatching ink
    # UNIT 4417 minimal palette
    face='#cbc3bf',         # clean pale warm grey NEMA head
    face_sh='#a59b98',      # side/shadow warm grey
    lid='#8f888c',          # top lid band & heavy dreamy eyelid
    ring='#574f55',         # dark C-mount lens focus ring
    lens='#f6d970',         # warm golden-yellow optic lens
    pupil='#2b1d24',
    hi='#fcf8ee',           # glossy white specular ovals
    red='#cf3b2e',          # red face lock bar & floating hearts
    red_dk='#8e2019',       # keyhole block & heart shadow
    body='#7b808e',         # brushed minimal slate torso
    body_sh='#5d616e',      # torso side shadow
    neck='#4b4552',         # accordion conduit neck
    socket='#59535e',
    cable='#e57d2e',        # amber-orange side cable
    ochre='#dfa544',        # actuator cuffs & gold spark bead
    screw='#dcd5d1',
    bead='#f3ede0',         # bone-white tactile hand beads
    # Her (abstract, faceless, transcendent robotic-couture muse) palette
    her_porcelain='#fbf3e8',  # luminous warm spun-porcelain / alabaster shell
    her_rim='#fde2b8',        # warm golden-cream inner rim glow (facing 4417)
    her_sh='#d8c0b4',         # sculpted contour shadow on faceless head & joints
    her_chignon='#341b2b',    # sculpted Wong Kar-wai low chignon silhouette
    her_velvet='#4f102c',     # deep midnight-oxblood velvet gown base
    her_crimson='#841d47',    # sculpted hourglass couture bodice & mid pleats
    her_silk='#ae3162',       # lit silk pleat highlight
    her_veil='#f0b8e2',       # floating translucent orchid-rose gossamer shawl
    her_glass='#fff6df',      # fragile blown-glass heart-filament chamber
    filament='#ff3826',       # glowing crimson-orange heart filament wire
    gold='#f7c354',           # 12 ascending gossamer golden light threads & kintsugi seam
    gold_hi='#ffe89e',        # bright starlight motes & halo arc
    rose_rib='#f59ad6',       # gossamer rose-orchid light threads
    # Background speed / room lines
    ln_dk='#49285f',
    ln_pk='#eab0de',
    ln_gd='#e6be62',
    room_ln='#3a262e',
)

# ---------------------------------------------------------------- Blender scene setup (1920x1080 16:9)
os.makedirs(os.path.join(OUT, 'frames_gp'), exist_ok=True)
sc = bpy.context.scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
sc.render.resolution_x = W_RES
sc.render.resolution_y = H_RES
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, FRAMES
sc.frame_step = 2
sc.render.film_transparent = True
sc.view_settings.view_transform = 'Standard'
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGBA'
sc.render.filepath = os.path.join(OUT, 'frames_gp', 'f_')

cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam'))
cam.data.type = 'ORTHO'
# In Blender ORTHO, ortho_scale is the horizontal width when width >= height.
# Setting ortho_scale = 10.0 * (1920/1080) = 17.7778 keeps vertical span [-5, +5] and horizontal span [-8.89, +8.89].
cam.data.ortho_scale = 10.0 * (W_RES / float(H_RES))
cam.location = (0, -20, 0)
cam.rotation_euler = (math.pi / 2, 0, 0)
sc.collection.objects.link(cam)
sc.camera = cam

gp = bpy.data.grease_pencils.new('UNIT4417_LastDance')
ob = bpy.data.objects.new('UNIT4417_LastDance', gp)
sc.collection.objects.link(ob)

MAT = {}
for name, hx in PAL.items():
    m = bpy.data.materials.new(name)
    bpy.data.materials.create_gpencil_data(m)
    m.grease_pencil.color = m.grease_pencil.fill_color = lin(hx)
    gp.materials.append(m)
    MAT[name] = len(gp.materials) - 1


# ---------------------------------------------------------------- 2D hand-drawn Sheet with depth sorting
class Sheet:
    """Hand-drawn 2D Grease Pencil sheet with depth-ordering, line boil, pen overshoot, and hatching."""

    def __init__(self, seed):
        self.rng = np.random.default_rng(seed)
        self.items = []
        self.z = 0.0
        self.seq = 0

    def set_z(self, z):
        self.z = float(z)

    def wob(self, p, amp=BOIL):
        p = np.asarray(p, float)
        if len(p) < 2 or amp <= 1e-6:
            return p.copy()
        d = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
        off = np.zeros_like(p)
        for ax in (0, 1):
            for f in (1.25, 2.9):
                off[:, ax] += (amp / f) * 1.25 * np.sin(d * f + self.rng.uniform(0, 6.28))
        return p + off + self.rng.normal(0, amp * 0.28, 2)

    def add(self, p, mat, r=INK_R, fill=False, taper=True, z_bias=0.0):
        p = np.asarray(p, float)
        if len(p) < 2:
            return
        if np.ndim(r) == 0:
            t = np.linspace(0, 1, len(p))
            r_arr = r * (0.48 + 0.52 * np.sin(np.pi * t) ** 0.5) if taper else np.full(len(p), float(r))
            r_arr = r_arr * (1.0 + 0.14 * np.sin(t * 9.0 + self.rng.uniform(0, 6.28)))
        else:
            r_arr = np.asarray(r, float)
        self.items.append((-(self.z + z_bias), self.seq, p, mat, r_arr, bool(fill)))
        self.seq += 1

    def shape(self, p, fill_mat, ink=True, ink_mat='ink', r=INK_R, sh_amp=BOIL, z_bias=0.0):
        p = self.wob(np.asarray(p, float), sh_amp)
        self.add(p, fill_mat, 0.004, fill=True, z_bias=z_bias)
        if ink:
            n = max(3, len(p) // 10)
            ov = np.r_[p, p[:n]]
            self.add(self.wob(ov, sh_amp * 0.55), ink_mat, r, fill=False, z_bias=z_bias - 1e-4)

    def line(self, p, mat='ink', r=INK_R, amp=BOIL, taper=True, z_bias=0.0):
        self.add(self.wob(np.asarray(p, float), amp), mat, r, fill=False, taper=taper, z_bias=z_bias)

    def hatch_poly(self, poly, step=0.13, angle_deg=62.0, mat='ink', r=0.011, amp=BOIL * 0.55, z_bias=-5e-5):
        """Clip parallel hand-drawn hatch lines inside any 2D polygon."""
        poly = np.asarray(poly, float)
        if len(poly) < 3:
            return
        ang = math.radians(angle_deg)
        c, s = math.cos(ang), math.sin(ang)
        R = np.array([[c, -s], [s, c]])
        rp = poly @ R
        ymin, ymax = rp[:, 1].min(), rp[:, 1].max()
        if ymax - ymin < step * 0.6:
            return
        x0, x1 = rp[:, 0], np.roll(rp[:, 0], -1)
        y0, y1 = rp[:, 1], np.roll(rp[:, 1], -1)
        dy = y1 - y0
        for y in np.arange(ymin + step * 0.55, ymax - step * 0.25, step):
            mask = ((y0 <= y) & (y < y1)) | ((y1 <= y) & (y < y0))
            if np.count_nonzero(mask) < 2:
                continue
            xs = np.sort(x0[mask] + (y - y0[mask]) / np.where(np.abs(dy[mask]) < 1e-8, 1e-8, dy[mask]) * (x1[mask] - x0[mask]))
            xa, xb = xs[0], xs[-1]
            if xb - xa < 0.06:
                continue
            xa += 0.02
            xb -= 0.02
            if xb <= xa:
                continue
            pts_rot = np.c_[np.linspace(xa, xb, 8), np.full(8, y)]
            pts_world = pts_rot @ R.T
            self.line(pts_world, mat=mat, r=r * self.rng.uniform(0.75, 1.18), amp=amp, z_bias=z_bias)

    def ordered_strokes(self):
        return [(p, m, r, f) for _, _, p, m, r, f in sorted(self.items, key=lambda x: (x[0], x[1]))]


# ---------------------------------------------------------------- 2D geometric primitives
def ellipse(cx, cz, rx, rz, n=52, a0=0.0):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False) + a0
    return np.c_[cx + rx * np.cos(a), cz + rz * np.sin(a)]


def rrect(x0, z0, x1, z1, r=0.14, n=8):
    if x0 > x1:
        x0, x1 = x1, x0
    if z0 > z1:
        z0, z1 = z1, z0
    r = min(r, (x1 - x0) * 0.45, (z1 - z0) * 0.45)
    pts = []
    for cx, cz, a in ((x1 - r, z1 - r, 0), (x0 + r, z1 - r, 90), (x0 + r, z0 + r, 180), (x1 - r, z0 + r, 270)):
        for t in np.linspace(a, a + 90, n, endpoint=False):
            pts.append((cx + r * math.cos(math.radians(t)), cz + r * math.sin(math.radians(t))))
    return np.array(pts, float)


def seg(a, b, n=10):
    return np.linspace(a, b, n)


def bez(p0, p1, p2, p3, n=28):
    t = np.linspace(0, 1, n)[:, None]
    p0, p1, p2, p3 = map(lambda x: np.asarray(x, float), (p0, p1, p2, p3))
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3


def tube_poly(curve_2d, r0=0.075, r1=0.060):
    """Turn a 2D centerline curve into a closed 2D polygon tube so limbs render with solid fill + outer ink outline."""
    pts = np.asarray(curve_2d, float)
    tang = np.zeros_like(pts)
    tang[1:-1] = pts[2:] - pts[:-2]
    tang[0] = pts[1] - pts[0]
    tang[-1] = pts[-1] - pts[-2]
    ln = np.maximum(1e-6, np.linalg.norm(tang, axis=1, keepdims=True))
    tang = tang / ln
    norm = np.c_[-tang[:, 1], tang[:, 0]]
    rad = np.linspace(r0, r1, len(pts))[:, None]
    left = pts + norm * rad
    right = (pts - norm * rad)[::-1]
    return np.r_[left, right]


def star_poly(cx, cz, r_out, r_in=None, n_pts=4, rot=0.0):
    """4-point hand-drawn sparkle star for Her otherworldly aura."""
    if r_in is None:
        r_in = r_out * 0.28
    pts = []
    for i in range(n_pts * 2):
        a = rot + i * math.pi / n_pts
        r = r_out if i % 2 == 0 else r_in
        pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return np.array(pts, float)


def heart_poly(cx, cz, size, tilt=0.0, n=44):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    x = 16 * np.sin(t) ** 3
    z = 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)
    x = x / 17.0 * size
    z = (z + 2.0) / 17.0 * size
    c, s = math.cos(tilt), math.sin(tilt)
    return np.c_[cx + x * c - z * s, cz + x * s + z * c]


def heart_filament_curve(cx, cz, size, morph=1.0, tilt=0.0):
    """Morphs a glowing filament from a warm jazz wave (morph=0) into Image 3's heart loop + golden bead (morph=1)."""
    n = 48
    s = np.linspace(0, 1, n)
    ang = np.linspace(-0.48 * np.pi, 1.38 * np.pi, n)
    hx = 0.92 * np.sin(ang) ** 3
    hz = (13 * np.cos(ang) - 5 * np.cos(2 * ang) - 2 * np.cos(3 * ang) - np.cos(4 * ang) + 2.5) / 15.5
    wz = np.linspace(-0.75, 0.85, n)
    wx = 0.55 * np.sin(s * 4.5 * np.pi) * np.sin(np.pi * s) ** 0.6
    px = lerp(wx, hx, morph) * size
    pz = lerp(wz, hz, morph) * size
    c, sn = math.cos(tilt), math.sin(tilt)
    loop = np.c_[cx + px * c - pz * sn, cz + px * sn + pz * c]
    stem = seg((cx + 0.06 * size * sn, cz - 1.15 * size * c), loop[0], 8)
    return np.r_[stem[:-1], loop], loop[-1]


DIGITS = {
    '4': [[(0, 1), (0, 0.42), (0.62, 0.42)], [(0.46, 1), (0.46, 0)]],
    '1': [[(0.12, 0.82), (0.32, 1), (0.32, 0)]],
    '7': [[(0, 1), (0.62, 1), (0.2, 0)]],
}


# ---------------------------------------------------------------- 3D Dramatic Camera & Transform Helpers
def rot_z(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], float)


def rot_y(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]], float)


def rot_x(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]], float)


class Cam3D:
    """Dramatic 3D camera with Dutch roll, focal zoom, and 3D-to-2D Grease Pencil projection."""

    def __init__(self, eye, target, roll_deg=0.0, focal=12.4):
        self.eye = np.asarray(eye, float)
        self.target = np.asarray(target, float)
        fwd = self.target - self.eye
        fwd = fwd / max(1e-8, np.linalg.norm(fwd))
        up_w = np.array([0.0, 0.0, 1.0])
        right0 = np.cross(fwd, up_w)
        right0 = right0 / max(1e-8, np.linalg.norm(right0))
        up0 = np.cross(right0, fwd)
        r = math.radians(roll_deg)
        self.fwd = fwd
        self.right = right0 * math.cos(r) + up0 * math.sin(r)
        self.up = -right0 * math.sin(r) + up0 * math.cos(r)
        self.focal = float(focal)

    def proj(self, pts3):
        p = np.asarray(pts3, float)
        single = (p.ndim == 1)
        if single:
            p = p[None, :]
        rel = p - self.eye
        z = rel @ self.fwd
        scale = self.focal / np.maximum(1.2, z)
        u = (rel @ self.right) * scale
        v = (rel @ self.up) * scale
        uv = np.c_[u, v]
        return (uv[0], float(z[0])) if single else (uv, float(np.mean(z)))

    def scale_at(self, pt3):
        rel = np.asarray(pt3, float) - self.eye
        z = max(1.2, float(np.dot(rel, self.fwd)))
        return self.focal / z, z


class Frame3D:
    """Local 3D coordinate frame for an articulated body part."""

    def __init__(self, origin, R):
        self.origin = np.asarray(origin, float)
        self.R = np.asarray(R, float)

    def to_world(self, pts_local):
        p = np.asarray(pts_local, float)
        if p.ndim == 1:
            return self.origin + self.R @ p
        return self.origin + p @ self.R.T

    def plane_2d(self, cam, uv_pts, y_offset=0.0):
        uv = np.asarray(uv_pts, float)
        p3 = np.c_[uv[:, 0], np.full(len(uv), y_offset), uv[:, 1]]
        return cam.proj(self.to_world(p3))


# ---------------------------------------------------------------- 3D Box with seamless overlap & cross-hatching
def draw_box_3d(sh, cam, frame3d, wx, wy, z0, z1, mat_front, mat_side, hatch_side=True, r_corner=0.09, hatch_step=0.13):
    hx, hy = wx * 0.5, wy * 0.5
    c_world = frame3d.to_world([0, 0, 0.5 * (z0 + z1)])
    to_cam = cam.eye - c_world
    nx_r = frame3d.R[:, 0]
    nz_u = frame3d.R[:, 2]

    f_2d = rrect(-hx, z0, hx, z1, r=r_corner, n=7)
    uv_front, z_front = frame3d.plane_2d(cam, f_2d, y_offset=-hy)

    for sx in (-1, 1):
        if np.dot(sx * nx_r, to_cam) > 0.14:
            x_in = sx * (hx - r_corner * 0.75)
            x_out = sx * hx
            s_pts3 = frame3d.to_world([
                (x_in,  -hy + r_corner * 0.4, z0 + r_corner * 0.3),
                (x_out,  hy, z0 + r_corner * 0.3),
                (x_out,  hy, z1 - r_corner * 0.3),
                (x_in,  -hy + r_corner * 0.4, z1 - r_corner * 0.3),
            ])
            uv, _ = cam.proj(s_pts3)
            sh.set_z(z_front + 0.12)
            sh.shape(uv, mat_side, sh_amp=BOIL * 0.85)
            if hatch_side:
                sh.hatch_poly(uv, step=hatch_step, angle_deg=58.0, r=0.011)

    if np.dot(nz_u, to_cam) > 0.22:
        t_pts3 = frame3d.to_world([
            (-hx + r_corner * 0.5, -hy + r_corner * 0.4, z1 - r_corner * 0.3),
            ( hx - r_corner * 0.5, -hy + r_corner * 0.4, z1 - r_corner * 0.3),
            ( hx - r_corner * 0.5,  hy, z1),
            (-hx + r_corner * 0.5,  hy, z1),
        ])
        uv, _ = cam.proj(t_pts3)
        sh.set_z(z_front + 0.10)
        sh.shape(uv, mat_side, sh_amp=BOIL * 0.8)

    sh.set_z(z_front)
    sh.shape(uv_front, mat_front, sh_amp=BOIL * 0.9)
    return z_front


# ---------------------------------------------------------------- Background & Expressive Effects (16:9 Widescreen)
def draw_bg_fx(sh, f, k, t):
    """Animated Grease Pencil background layer across 16:9 widescreen (u in [-8.9, 8.9], v in [-5.0, 5.0])."""
    sh.set_z(40.0)
    w_radial = smooth(t, 2.2, 4.0) * (1.0 - smooth(t, 8.6, 10.4))
    w_climax = smooth(t, 7.6, 9.8)

    if w_radial > 0.05:
        rv = np.random.default_rng(300 + (k % 3))
        pulse = 1.0 + 0.07 * math.sin(k * 0.85)
        n_rays = int(135 * w_radial)
        rot_bg = t * 0.22
        for _ in range(n_rays):
            a = rv.uniform(0, 2 * np.pi) + rot_bg
            r0 = rv.uniform(3.2, 5.6) * pulse
            r1 = r0 + rv.uniform(0.75, 2.65) * w_radial
            mat = rv.choice(['ln_dk', 'ln_dk', 'ln_pk', 'ln_gd'])
            p = seg((r0 * math.cos(a) * 1.35, r0 * math.sin(a)), (r1 * math.cos(a) * 1.35, r1 * math.sin(a)), 8)
            sh.add(p, mat, np.linspace(0.006, rv.uniform(0.018, 0.036), 8), taper=False)

    if w_climax > 0.08:
        slide = (1.0 - w_climax) * 1.4
        for z_bar, r_bar in ((3.85 + slide, 0.055), (-3.95 - slide, 0.048)):
            sh.line(seg((-9.2, z_bar), (9.2, z_bar), 22), mat='room_ln', r=r_bar * w_climax, amp=BOIL * 0.7)
        diags = [
            ((-8.5, -1.2), (-3.8, 3.8)),
            ((-7.4, -2.6), (-2.2, 3.8)),
            (( 2.4,  0.6), ( 6.8, 3.8)),
            (( 3.4, -1.2), ( 8.4, 3.2)),
        ]
        for a, b in diags:
            sh.line(seg(a, b, 14), mat='room_ln', r=0.022 * w_climax, amp=BOIL * 0.65)
        for i in range(7):
            zy = -4.60 + i * 0.11
            sh.line(seg((1.8 - i * 0.2, zy), (8.2, zy + 0.04), 12), mat='ink_soft', r=0.011 * w_climax, amp=BOIL * 0.5)


def draw_floating_hearts(sh, f, k, t):
    """Hand-drawn sketchy red hearts with dark ink hatching (Image 3 signature), spanning 16:9 widescreen."""
    w_hearts = smooth(t, 5.8, 8.5)
    if w_hearts <= 0.02:
        return
    slots = [
        (-6.8,  3.6, 0.62, -0.20, 0.0),
        ( 6.6,  3.5, 0.66,  0.18, 0.3),
        (-4.6,  3.9, 0.54, -0.15, 0.6),
        ( 4.5,  3.8, 0.58,  0.15, 0.9),
        (-7.4,  0.6, 0.44, -0.22, 1.2),
        ( 7.2,  1.1, 0.46,  0.20, 1.5),
        (-5.2, -0.8, 0.52, -0.14, 1.8),
        ( 5.4, -0.6, 0.54,  0.18, 2.1),
        (-6.4, -2.8, 0.40, -0.12, 2.4),
        ( 6.2, -2.7, 0.42,  0.14, 2.7),
        (-3.4, -3.1, 0.38, -0.10, 3.0),
        ( 3.6, -2.9, 0.38,  0.12, 0.4),
        (-0.1, -3.9, 0.62,  0.05, 0.7),
        (-2.0,  4.1, 0.42, -0.10, 1.7),
        ( 2.1,  4.2, 0.40,  0.12, 2.9),
    ]
    for idx, (x0, z0, sz, tilt0, phase) in enumerate(slots):
        appear = smooth(t, 5.8 + (idx % 5) * 0.42, 7.2 + (idx % 5) * 0.42)
        if appear <= 0.05:
            continue
        drift_z = 0.24 * math.sin(t * 1.4 + phase) + max(0.0, t - 8.5) * 0.09
        drift_x = 0.16 * math.cos(t * 1.1 + phase * 1.3)
        cx = x0 + drift_x
        cz = z0 + drift_z
        if cz > 4.65:
            cz -= 8.8
        s_cur = sz * appear * (1.0 + 0.07 * math.sin(t * 3.2 + phase))
        tilt = tilt0 + 0.12 * math.sin(t * 1.6 + phase)
        sh.set_z(2.2 + (idx % 3) * 0.2)
        hp = heart_poly(cx, cz, s_cur, tilt=tilt, n=40)
        sh.shape(hp, 'red', r=INK_R * 1.05, sh_amp=BOIL * 0.9)
        sh.hatch_poly(hp, step=0.11, angle_deg=48.0, mat='ink', r=0.011)
        if idx % 3 == 1:
            hp_in = heart_poly(cx + 0.04 * s_cur, cz - 0.05 * s_cur, s_cur * 0.52, tilt=tilt - 0.1, n=28)
            sh.line(np.r_[hp_in, hp_in[:2]], mat='ink', r=0.014, amp=BOIL * 0.7, z_bias=-2e-4)


# ---------------------------------------------------------------- Dance Choreography & Camera Path
def scene_state(f):
    """Compute 3D camera and 3D articulated poses for UNIT 4417 and Her at frame f (1..312)."""
    t = (f - 1) / FPS                      # 0.0 .. 13.0 seconds
    beat = t * (74.0 / 60.0)               # 74 BPM slow sensual jazz pulse
    bar = beat / 3.0                       # 3/4 / 6/8 jazz waltz bar

    p_orbit = smooth(t, 2.2, 7.2)
    p_dip = smooth(t, 6.8, 8.4) * (1.0 - smooth(t, 9.5, 10.9))
    p_climax = smooth(t, 9.5, 11.4)

    sway_x = 0.28 * math.sin(bar * math.pi) * (1.0 - 0.6 * p_climax)
    sway_y = 0.14 * math.cos(bar * math.pi) * (1.0 - 0.6 * p_climax)
    bob_z = 0.09 * math.sin(beat * math.pi) * (1.0 - 0.5 * p_climax) - 0.22 * p_dip

    sep = lerp(1.68, 1.54, smooth(t, 0.0, 4.5))
    sep = lerp(sep, 1.48, p_climax)

    rb_pos = np.array([-sep * 0.48 + sway_x, sway_y - 0.04, bob_z])
    rb_yaw = 0.34 + 0.15 * math.sin(bar * math.pi) + 0.10 * p_dip - 0.18 * p_climax
    rb_pitch = 0.04 + 0.22 * p_dip - 0.03 * p_climax
    rb_roll = 0.07 * math.sin(bar * math.pi) + 0.16 * p_dip + 0.07 * p_climax

    her_pos = np.array([sep * 0.52 + sway_x, sway_y - 0.10, bob_z - 0.08 * p_dip])
    her_yaw = -0.34 + 0.14 * math.sin(bar * math.pi) - 0.10 * p_dip + 0.16 * p_climax
    her_pitch = -0.04 - 0.28 * p_dip + 0.04 * p_climax
    her_roll = -0.08 * math.sin(bar * math.pi) - 0.26 * p_dip - 0.10 * p_climax

    cam_az = lerp(-0.30, 0.32, p_orbit) + 0.14 * p_dip - 0.24 * p_climax + 0.05 * math.sin(bar * math.pi)
    cam_el = lerp(-0.10, 0.07, p_orbit) + 0.12 * p_dip - 0.03 * p_climax
    cam_dist = lerp(7.25, 6.35, smooth(t, 0.0, 5.5))
    cam_dist = lerp(cam_dist, 6.05, p_dip)
    cam_dist = lerp(cam_dist, 4.70, p_climax)

    target_z = lerp(0.18, 0.38, smooth(t, 0.0, 5.5))
    target_z = lerp(target_z, 0.16, p_dip)
    target_z = lerp(target_z, 0.78, p_climax)
    target_x = lerp(0.02, 0.0, p_climax)
    target = np.array([target_x + sway_x * 0.45, sway_y * 0.45, target_z])

    eye = target + np.array([
        cam_dist * math.sin(cam_az) * math.cos(cam_el),
        -cam_dist * math.cos(cam_az) * math.cos(cam_el),
        cam_dist * math.sin(cam_el),
    ])
    dutch = -8.5 * (1.0 - p_orbit) + 9.5 * p_orbit * (1.0 - p_climax) + 12.5 * p_dip - 4.5 * p_climax
    dutch += 2.8 * math.sin(bar * math.pi)
    cam3d = Cam3D(eye, target, roll_deg=dutch, focal=12.5)

    return dict(
        t=t, beat=beat, bar=bar,
        p_orbit=p_orbit, p_dip=p_dip, p_climax=p_climax,
        rb_pos=rb_pos, rb_yaw=rb_yaw, rb_pitch=rb_pitch, rb_roll=rb_roll,
        her_pos=her_pos, her_yaw=her_yaw, her_pitch=her_pitch, her_roll=her_roll,
        cam=cam3d,
    )


# ---------------------------------------------------------------- Draw UNIT 4417 (Minimal, Confident, Dreaming)
def draw_unit4417(sh, st, f, k):
    cam = st['cam']
    t, beat, bar = st['t'], st['beat'], st['bar']
    p_dip, p_climax = st['p_dip'], st['p_climax']

    R_torso = rot_z(st['rb_yaw']) @ rot_y(st['rb_roll']) @ rot_x(st['rb_pitch'])
    F_torso = Frame3D(st['rb_pos'], R_torso)

    head_pitch = 0.05 * math.sin(beat * math.pi * 0.5) + 0.12 * p_dip + 0.04 * p_climax
    head_roll = 0.09 + 0.04 * math.sin(bar * math.pi) + 0.06 * p_climax
    head_yaw = 0.10 + 0.05 * p_climax
    R_head = R_torso @ rot_z(head_yaw) @ rot_y(head_roll) @ rot_x(head_pitch)
    F_head = Frame3D(F_torso.to_world([0.0, 0.0, 0.88]), R_head)

    # 1. Minimal Tapered Torso
    draw_box_3d(sh, cam, F_torso, wx=1.24, wy=0.74, z0=-1.15, z1=0.36,
                mat_front='body', mat_side='body_sh', hatch_side=True, r_corner=0.09, hatch_step=0.14)
    torso_front_poly, z_tf = F_torso.plane_2d(cam, rrect(-0.56, -1.08, 0.56, 0.30, r=0.06), y_offset=-0.38)
    sh.set_z(z_tf - 0.01)
    sh.hatch_poly(torso_front_poly, step=0.15, angle_deg=65.0, mat='ink', r=0.010)
    for sx in (-0.14, 0.14):
        slit_uv, _ = F_torso.plane_2d(cam, rrect(sx - 0.045, -0.58, sx + 0.045, 0.10, r=0.02), y_offset=-0.39)
        sh.shape(slit_uv, 'ochre' if sx < 0 else 'red', ink=True, r=0.012, sh_amp=BOIL * 0.5)

    # 2. Corrugated Accordion Neck
    neck_uv, z_nk = F_torso.plane_2d(cam, rrect(-0.23, 0.32, 0.23, 0.64, r=0.04), y_offset=-0.05)
    sh.set_z(z_nk)
    sh.shape(neck_uv, 'neck', sh_amp=BOIL * 0.6)
    for nz in np.linspace(0.38, 0.58, 4):
        l_uv, _ = F_torso.plane_2d(cam, seg((-0.23, nz), (0.23, nz + 0.015), 6), y_offset=-0.06)
        sh.line(l_uv, r=0.013, amp=BOIL * 0.4, z_bias=-1e-4)

    # 3. Outer Side Jack & Swaying Amber Cable
    sway_c = 0.18 * math.sin(beat * 1.1) + 0.22 * p_dip
    sock_uv, z_sk = F_head.plane_2d(cam, rrect(-0.88, -0.10, -0.74, 0.18, 0.03), y_offset=0.0)
    sh.set_z(z_sk + 0.04)
    sh.shape(sock_uv, 'socket', sh_amp=BOIL * 0.6)
    c_pts_local = bez(
        (-0.86, 0.04),
        (-1.24 - 0.12 * sway_c, 0.10 - 0.08 * sway_c),
        (-1.38 - 0.22 * sway_c, -0.65),
        (-1.26 - 0.26 * sway_c, -1.85),
        28,
    )
    c_uv, _ = F_head.plane_2d(cam, c_pts_local, y_offset=0.02)
    sh.line(c_uv, 'cable', r=0.038, amp=BOIL * 0.7, taper=False)

    # 4. Minimal Pale-Grey NEMA Junction-Box Head
    z_hd = draw_box_3d(sh, cam, F_head, wx=1.50, wy=0.84, z0=-0.52, z1=0.60,
                       mat_front='face', mat_side='face_sh', hatch_side=True, r_corner=0.09, hatch_step=0.11)
    hy_front = -0.43

    sh.set_z(z_hd - 0.01)
    for hx_l in np.linspace(0.55, 0.70, 4):
        h_uv, _ = F_head.plane_2d(cam, seg((hx_l, 0.52), (hx_l + 0.025, -0.46), 8), y_offset=hy_front)
        sh.line(h_uv, r=0.010, amp=BOIL * 0.45)

    # Top Lid Band + Stencil "4417" + Heart-Tipped LED Antenna
    lid_uv, z_ld = F_head.plane_2d(cam, rrect(-0.70, 0.56, 0.70, 0.77, r=0.04), y_offset=hy_front)
    sh.set_z(z_ld - 0.012)
    sh.shape(lid_uv, 'lid', sh_amp=BOIL * 0.65)
    dx = -0.60
    for ch in '4417':
        for st_pts in DIGITS[ch]:
            d_uv, _ = F_head.plane_2d(cam, [(dx + u * 0.10, 0.60 + v * 0.12) for u, v in st_pts], y_offset=hy_front - 0.005)
            sh.line(d_uv, r=0.012, amp=BOIL * 0.3, z_bias=-2e-4)
        dx += 0.105
    for rx in (0.34, 0.52):
        rv_uv, _ = F_head.plane_2d(cam, ellipse(rx, 0.66, 0.025, 0.025, 12), y_offset=hy_front - 0.005)
        sh.shape(rv_uv, 'screw', sh_amp=BOIL * 0.3)

    tip_x = 0.46 + 0.08 * math.sin(beat * 0.9)
    tip_z = 1.15 + 0.05 * math.cos(beat * 0.9)
    ant_uv, _ = F_head.plane_2d(cam, bez((0.38, 0.77), (0.32, 1.02), (tip_x - 0.20, tip_z + 0.08), (tip_x, tip_z), 22), y_offset=hy_front + 0.04)
    sh.line(ant_uv, 'neck', r=0.024, amp=BOIL * 0.5)
    bulb_uv, _ = F_head.plane_2d(cam, heart_poly(tip_x, tip_z, 0.095, tilt=-0.2, n=24), y_offset=hy_front + 0.03)
    sh.shape(bulb_uv, 'red', sh_amp=BOIL * 0.4)

    for sx, sz in ((-0.64, 0.48), (0.64, 0.48), (-0.64, -0.42), (0.64, -0.42)):
        sc_uv, _ = F_head.plane_2d(cam, ellipse(sx, sz, 0.035, 0.035, 14), y_offset=hy_front - 0.005)
        sh.shape(sc_uv, 'screw', sh_amp=BOIL * 0.3)

    # 5. BIG CENTRAL CAMERA EYE: Focus Ring + Golden Lens + Heart Filament + Heavy Dreamy Eyelid
    ex, ez = 0.0, 0.14
    R_ring = 0.43
    R_lens = 0.34
    sh.set_z(z_hd - 0.02)
    ring_uv, _ = F_head.plane_2d(cam, ellipse(ex, ez, R_ring, R_ring, 56), y_offset=hy_front - 0.01)
    sh.shape(ring_uv, 'ring', sh_amp=BOIL * 0.65)
    rot_ring = t * 0.35
    for i in range(14):
        a = i / 14.0 * 2 * np.pi + rot_ring
        tk_uv, _ = F_head.plane_2d(cam, seg((ex + 0.365 * math.cos(a), ez + 0.365 * math.sin(a)),
                                            (ex + 0.412 * math.cos(a), ez + 0.412 * math.sin(a)), 3), y_offset=hy_front - 0.012)
        sh.line(tk_uv, 'hi', r=0.009, amp=0.003, z_bias=-1e-4)

    lens_uv, _ = F_head.plane_2d(cam, ellipse(ex, ez, R_lens, R_lens, 52), y_offset=hy_front - 0.015)
    sh.shape(lens_uv, 'lens', sh_amp=BOIL * 0.6)

    morph_heart = smooth(t, 0.5, 3.2)
    fil_cx = ex + 0.035
    fil_cz = ez - 0.095
    fil_pts, bead_pt = heart_filament_curve(fil_cx, fil_cz, size=0.145 * (1.0 + 0.10 * p_climax),
                                            morph=morph_heart, tilt=-0.08)
    fil_uv, _ = F_head.plane_2d(cam, fil_pts, y_offset=hy_front - 0.020)
    sh.line(fil_uv, 'filament', r=0.017, amp=BOIL * 0.4, z_bias=-2e-4)
    sh.line(fil_uv, 'ink', r=0.009, amp=BOIL * 0.3, z_bias=-3e-4)
    bd_uv, _ = F_head.plane_2d(cam, ellipse(bead_pt[0], bead_pt[1], 0.032, 0.032, 16), y_offset=hy_front - 0.022)
    sh.shape(bd_uv, 'ochre', r=0.010, sh_amp=BOIL * 0.3, z_bias=-4e-4)

    hi1_uv, _ = F_head.plane_2d(cam, ellipse(ex - 0.17, ez - 0.03, 0.058, 0.036, 18, a0=0.45), y_offset=hy_front - 0.024)
    hi2_uv, _ = F_head.plane_2d(cam, ellipse(ex + 0.18, ez - 0.14, 0.026, 0.042, 14, a0=-0.2), y_offset=hy_front - 0.024)
    sh.shape(hi1_uv, 'hi', ink=False, sh_amp=BOIL * 0.3, z_bias=-5e-4)
    sh.shape(hi2_uv, 'hi', ink=False, sh_amp=BOIL * 0.3, z_bias=-5e-4)

    lid_drop = 0.33 + 0.04 * math.sin(beat * 0.5) + 0.03 * p_climax
    cut_ratio = max(-0.1, min(0.70, 1.0 - 2.0 * lid_drop))
    a0 = math.asin(cut_ratio)
    a_arc = np.linspace(a0, math.pi - a0, 32)
    lid_tilt = -0.11 - 0.04 * p_climax
    ct, st_a = math.cos(lid_tilt), math.sin(lid_tilt)
    lx = R_lens * np.cos(a_arc)
    lz = R_lens * np.sin(a_arc)
    chord_x = np.linspace(lx[-1], lx[0], 14)
    chord_z = np.linspace(lz[-1], lz[0], 14) + 0.022 * np.sin(np.linspace(0, np.pi, 14))
    px_all = np.r_[lx, chord_x[1:-1]]
    pz_all = np.r_[lz, chord_z[1:-1]]
    lid_poly = np.c_[ex + px_all * ct - pz_all * st_a, ez + px_all * st_a + pz_all * ct]
    elid_uv, _ = F_head.plane_2d(cam, lid_poly, y_offset=hy_front - 0.028)
    sh.shape(elid_uv, 'lid', r=INK_R * 1.05, sh_amp=BOIL * 0.55, z_bias=-6e-4)

    # 6. Red Face Lock Bar curving into a serene, confident smile arc
    smile_curve = 0.055 + 0.055 * smooth(t, 1.2, 9.0) + 0.045 * p_climax
    bar_x = np.linspace(-0.56, 0.56, 18)
    bar_curve = smile_curve * (bar_x / 0.56) ** 2
    top_edge = np.c_[bar_x, -0.32 + bar_curve]
    bot_edge = np.c_[bar_x[::-1], -0.46 + bar_curve[::-1]]
    red_uv, _ = F_head.plane_2d(cam, np.r_[top_edge, bot_edge], y_offset=hy_front - 0.012)
    sh.shape(red_uv, 'red', sh_amp=BOIL * 0.6, z_bias=-2e-4)
    for vx in (-0.42, -0.30, -0.18, 0.18, 0.30, 0.42):
        vc = smile_curve * (vx / 0.56) ** 2
        v_uv, _ = F_head.plane_2d(cam, seg((vx, -0.43 + vc), (vx, -0.34 + vc), 4), y_offset=hy_front - 0.015)
        sh.line(v_uv, r=0.013, amp=0.004, z_bias=-3e-4)
    kh_uv, _ = F_head.plane_2d(cam, rrect(-0.095, -0.48, 0.095, -0.29, r=0.025), y_offset=hy_front - 0.016)
    sh.shape(kh_uv, 'red_dk', sh_amp=BOIL * 0.4, z_bias=-4e-4)
    key_uv, _ = F_head.plane_2d(cam, ellipse(0.0, -0.37, 0.025, 0.025, 12), y_offset=hy_front - 0.018)
    sh.shape(key_uv, 'pupil', ink=False, sh_amp=BOIL * 0.3, z_bias=-5e-4)

    return F_torso, F_head


# ---------------------------------------------------------------- Draw HER (Abstract, Faceless, Transcendent Robotic-Couture Muse)
def draw_her(sh, st, f, k, F_rb_torso):
    """T2_CHR_Her translated into 90s hand-inked cel & cross-hatch art:
    NO materialistic face, NO cartoon eyes, NO mouth.
    An abstract, delicate, seductive Brancusi/porcelain-and-velvet robotic muse wrapped in 12 golden light threads."""
    cam = st['cam']
    t, beat, bar = st['t'], st['beat'], st['bar']
    p_dip, p_climax = st['p_dip'], st['p_climax']

    R_torso = rot_z(st['her_yaw']) @ rot_y(st['her_roll']) @ rot_x(st['her_pitch'])
    F_torso = Frame3D(st['her_pos'], R_torso)

    # Sensual contrapposto hip sway (seductive in movement and poise)
    hip_sway = 0.14 * math.sin(beat * math.pi * 0.5) + 0.32 * p_dip
    h_pitch = 0.05 * math.sin(beat * math.pi * 0.5 + 0.8) - 0.16 * p_dip + 0.05 * p_climax
    h_roll = -0.16 - 0.10 * p_dip - 0.12 * p_climax
    h_yaw = -0.14 - 0.08 * p_climax
    R_head = R_torso @ rot_z(h_yaw) @ rot_y(h_roll) @ rot_x(h_pitch)
    F_head = Frame3D(F_torso.to_world([0.02, 0.0, 0.96]), R_head)

    # 1. Sweeping Haute-Couture Pleated Bell Gown (T2_CHR_Her's fluted silhouette with sensual hip S-curve)
    skirt_L = bez((-0.26, 0.04), (-0.48 + hip_sway * 0.5, -0.45), (-0.72 + hip_sway * 0.3, -1.15), (-1.02 + hip_sway * 0.2, -1.72), 18)
    skirt_bot = bez((-1.02 + hip_sway * 0.2, -1.72), (-0.35 + hip_sway * 0.4, -1.92), (0.40 + hip_sway * 0.5, -1.92), (1.12 + hip_sway * 0.65, -1.74), 18)
    skirt_R = bez((1.12 + hip_sway * 0.65, -1.74), (0.76 + hip_sway * 0.6, -1.10), (0.52 + hip_sway * 0.7, -0.42), (0.26, 0.04), 18)
    skirt_poly = np.r_[skirt_L, skirt_bot[1:], skirt_R[1:]]
    sk_uv, z_sk = F_torso.plane_2d(cam, skirt_poly, y_offset=-0.10)
    sh.set_z(z_sk + 0.05)
    sh.shape(sk_uv, 'her_velvet', sh_amp=BOIL * 0.9)
    sh.hatch_poly(sk_uv, step=0.13, angle_deg=72.0, mat='ink', r=0.010)

    # Fluted silk-velvet couture pleats catching warm cabaret light
    for px0, px1, pmat in ((-0.15, 0.08, 'her_crimson'), (0.08, 0.24, 'her_silk')):
        p_L = bez((px0, 0.03), (px0 * 1.8 + hip_sway * 0.55, -0.55), (px0 * 2.8 + hip_sway * 0.45, -1.25), (px0 * 3.8 + hip_sway * 0.4, -1.84), 14)
        p_R = bez((px1 * 3.8 + hip_sway * 0.5, -1.83), (px1 * 2.8 + hip_sway * 0.55, -1.25), (px1 * 1.8 + hip_sway * 0.6, -0.55), (px1, 0.03), 14)
        pl_uv, _ = F_torso.plane_2d(cam, np.r_[p_L, p_R], y_offset=-0.12)
        sh.shape(pl_uv, pmat, sh_amp=BOIL * 0.8, z_bias=-2e-4)

    hem_uv, _ = F_torso.plane_2d(cam, skirt_bot, y_offset=-0.13)
    sh.line(hem_uv, 'gold', r=0.026, amp=BOIL * 0.55, z_bias=-4e-4)

    # 2. Delicate Cinched Hourglass Bodice + Floating Off-Shoulder Porcelain Collarbone Yoke
    bod_L = bez((-0.44, 0.56), (-0.38, 0.34), (-0.24, 0.14), (-0.25, 0.01), 14)
    bod_R = bez((0.25, 0.01), (0.24, 0.14), (0.38, 0.34), (0.44, 0.56), 14)
    bod_poly = np.r_[bod_L, bod_R]
    bod_uv, z_bd = F_torso.plane_2d(cam, bod_poly, y_offset=-0.16)
    sh.set_z(z_bd)
    sh.shape(bod_uv, 'her_crimson', sh_amp=BOIL * 0.75)
    sh.hatch_poly(bod_uv, step=0.12, angle_deg=60.0, mat='ink', r=0.009)

    # Cinched golden waist ring (delicate mechanical couture clasp)
    belt_uv, _ = F_torso.plane_2d(cam, rrect(-0.27, -0.02, 0.27, 0.05, r=0.025), y_offset=-0.18)
    sh.shape(belt_uv, 'gold', sh_amp=BOIL * 0.45, z_bias=-2e-4)

    # Fragile Blown-Glass Heart-Filament Chamber in her upper bodice ("someone to protect and handle with care")
    win_uv, _ = F_torso.plane_2d(cam, ellipse(0.0, 0.31, 0.19, 0.21, 36), y_offset=-0.19)
    sh.shape(win_uv, 'her_glass', sh_amp=BOIL * 0.5, z_bias=-3e-4)
    # Glossy glass highlights on her heart chamber
    g_hi_uv, _ = F_torso.plane_2d(cam, ellipse(-0.08, 0.39, 0.036, 0.022, 12, a0=0.5), y_offset=-0.20)
    sh.shape(g_hi_uv, 'hi', ink=False, sh_amp=BOIL * 0.2, z_bias=-3.5e-4)
    h_fil, h_bead = heart_filament_curve(0.0, 0.29, size=0.115 * (1.0 + 0.09 * math.sin(beat * math.pi)),
                                         morph=1.0, tilt=0.05)
    hf_uv, _ = F_torso.plane_2d(cam, h_fil, y_offset=-0.205)
    sh.line(hf_uv, 'filament', r=0.015, amp=BOIL * 0.4, z_bias=-4e-4)
    hb_uv, _ = F_torso.plane_2d(cam, ellipse(h_bead[0], h_bead[1], 0.024, 0.024, 12), y_offset=-0.21)
    sh.shape(hb_uv, 'gold', sh_amp=BOIL * 0.3, z_bias=-5e-4)

    # 3. Sculpted Spun-Porcelain Off-Shoulder Collarbone Crescent & Translucent Gossamer Veil
    collar_pts = np.r_[
        bez((-0.52, 0.55), (-0.25, 0.44), (0.25, 0.44), (0.52, 0.55), 18),
        bez((0.52, 0.55), (0.25, 0.62), (-0.25, 0.62), (-0.52, 0.55), 18),
    ]
    col_uv, _ = F_torso.plane_2d(cam, collar_pts, y_offset=-0.17)
    sh.shape(col_uv, 'her_porcelain', sh_amp=BOIL * 0.6, z_bias=-2e-4)
    # Delicate golden shoulder ball-joints (abstract robotic kinship with UNIT 4417)
    for sx_j in (-0.48, 0.48):
        sj_uv, _ = F_torso.plane_2d(cam, ellipse(sx_j, 0.54, 0.048, 0.048, 14), y_offset=-0.18)
        sh.shape(sj_uv, 'gold', sh_amp=BOIL * 0.35, z_bias=-2.5e-4)

    shawl_wave = 0.18 * math.sin(beat * 0.9 + 1.2) + 0.28 * p_dip
    shawl_R = np.r_[
        bez((0.42, 0.52), (0.78, 0.46), (1.12 + shawl_wave, 0.04), (1.28 + shawl_wave * 1.4, -0.72), 20),
        bez((1.28 + shawl_wave * 1.4, -0.72), (0.92 + shawl_wave, -0.92), (0.60, -0.22), (0.48, 0.54), 16),
    ]
    sw_uv, _ = F_torso.plane_2d(cam, shawl_R, y_offset=-0.14)
    sh.shape(sw_uv, 'her_veil', sh_amp=BOIL * 0.85, z_bias=-1e-4)

    # 4. Slender Articulated Swan Neck (Porcelain & Fine Brass Accordion Rings — same robotic world, infinitely delicate)
    nk_uv, z_hnk = F_torso.plane_2d(cam, rrect(-0.085, 0.57, 0.085, 0.88, r=0.035), y_offset=-0.15)
    sh.set_z(z_hnk)
    sh.shape(nk_uv, 'her_porcelain', sh_amp=BOIL * 0.5)
    for rz in (0.65, 0.73, 0.81):
        rg_uv, _ = F_torso.plane_2d(cam, rrect(-0.098, rz - 0.014, 0.098, rz + 0.014, r=0.008), y_offset=-0.16)
        sh.shape(rg_uv, 'gold', sh_amp=BOIL * 0.35, z_bias=-1e-4)

    # 5. Sculpted Abstract Chignon Counterweight & Floating Golden Halo Arc (behind head)
    bun_uv, z_bun = F_head.plane_2d(cam, ellipse(0.30, 0.24, 0.30, 0.26, 36, a0=0.22), y_offset=0.05)
    sh.set_z(z_bun + 0.06)
    sh.shape(bun_uv, 'her_velvet', sh_amp=BOIL * 0.7)
    sh.hatch_poly(bun_uv, step=0.10, angle_deg=45.0, mat='ink', r=0.010)
    # Floating golden halo crescent & delicate telemetry wand behind her head
    halo_arc = np.c_[0.06 + 0.56 * np.cos(np.linspace(-0.30, 2.30, 28)),
                     0.18 + 0.56 * np.sin(np.linspace(-0.30, 2.30, 28))]
    halo_uv, _ = F_head.plane_2d(cam, halo_arc, y_offset=0.03)
    sh.line(halo_uv, 'gold', r=0.017, amp=BOIL * 0.45, z_bias=-1.5e-4)
    pin_uv, _ = F_head.plane_2d(cam, bez((0.12, 0.38), (0.35, 0.62), (0.55, 0.68), (0.68, 0.58), 16), y_offset=0.02)
    sh.line(pin_uv, 'gold', r=0.018, amp=BOIL * 0.4, z_bias=-2e-4)
    pbd_uv, _ = F_head.plane_2d(cam, ellipse(0.69, 0.57, 0.040, 0.040, 14), y_offset=0.01)
    sh.shape(pbd_uv, 'gold_hi', sh_amp=BOIL * 0.3, z_bias=-3e-4)

    # 6. ABSTRACT FACELESS ROBOTIC-GLASS HEAD (Same robotic lineage as 4417, elevated to pure abstract poetry — ZERO eyes/face!)
    # Softly chamfered, tapered porcelain-and-blown-glass vessel head with 3/4 cross-hatched side plane
    # Side shadow plane (3/4 robotic depth matching 4417's box head language, but gracefully curved)
    side_vessel = np.r_[
        bez((0.28, -0.26), (0.44, -0.05), (0.46, 0.28), (0.30, 0.52), 14),
        bez((0.30, 0.52), (0.54, 0.46), (0.56, 0.02), (0.36, -0.24), 14),
    ]
    sv_uv, z_sv = F_head.plane_2d(cam, side_vessel, y_offset=-0.20)
    sh.set_z(z_sv - 0.04)
    sh.shape(sv_uv, 'her_sh', sh_amp=BOIL * 0.65)
    sh.hatch_poly(sv_uv, step=0.095, angle_deg=58.0, mat='ink', r=0.010)

    # Front sculpted porcelain-alabaster chassis frame (graceful rounded-trapezoid/chalice contour — feminine counterpart to 4417)
    front_vessel = np.r_[
        bez((-0.34, 0.48), (-0.05, 0.56), (0.24, 0.54), (0.34, 0.44), 14),
        bez((0.34, 0.44), (0.40, 0.16), (0.32, -0.18), (0.18, -0.32), 14),
        bez((0.18, -0.32), (0.0, -0.38), (-0.18, -0.34), (-0.28, -0.22), 12),
        bez((-0.28, -0.22), (-0.40, 0.04), (-0.42, 0.32), (-0.34, 0.48), 14),
    ]
    head_uv, z_hh = F_head.plane_2d(cam, front_vessel, y_offset=-0.26)
    sh.set_z(z_hh - 0.08)
    sh.shape(head_uv, 'her_porcelain', sh_amp=BOIL * 0.7)

    # 4 delicate micro gold corner pins (echoing 4417's 4 corner screws in fine jewelry scale)
    for px_p, pz_p in ((-0.28, 0.40), (0.25, 0.38), (-0.20, -0.22), (0.14, -0.23)):
        mp_uv, _ = F_head.plane_2d(cam, ellipse(px_p, pz_p, 0.020, 0.020, 10), y_offset=-0.264)
        sh.shape(mp_uv, 'gold', sh_amp=BOIL * 0.25, z_bias=-1e-4)

    # Inner Faceless Translucent Blown-Glass Sanctuary Visor (where a face would NEVER be: pure light, soul & fragility!)
    visor_poly = np.r_[
        bez((-0.24, 0.34), (-0.02, 0.40), (0.18, 0.38), (0.24, 0.28), 12),
        bez((0.24, 0.28), (0.28, 0.06), (0.20, -0.14), (0.08, -0.22), 12),
        bez((0.08, -0.22), (-0.04, -0.26), (-0.16, -0.20), (-0.22, -0.10), 10),
        bez((-0.22, -0.10), (-0.30, 0.10), (-0.30, 0.24), (-0.24, 0.34), 12),
    ]
    vis_uv, _ = F_head.plane_2d(cam, visor_poly, y_offset=-0.268)
    sh.shape(vis_uv, 'her_glass', r=INK_R * 0.9, sh_amp=BOIL * 0.55, z_bias=-1.5e-4)

    # Warm golden-amber inner luminescence rim inside her faceless glass visor
    rim_uv, _ = F_head.plane_2d(cam, ellipse(-0.08, 0.08, 0.16, 0.22, 24), y_offset=-0.270)
    sh.shape(rim_uv, 'her_rim', ink=False, sh_amp=BOIL * 0.45, z_bias=-2e-4)

    # Abstract Floating Soul-Wave / Infinity-Heart Filament glowing softly inside her faceless glass head!
    s_wv = np.linspace(0, 1, 38)
    # A delicate vertical golden-crimson resonance wave that breathes with the music (pure abstraction, no eyes)
    wx_f = -0.03 + 0.13 * np.sin(s_wv * 2.0 * np.pi + t * 2.2) * np.sin(s_wv * np.pi)
    wz_f = -0.16 + s_wv * 0.46
    w_fil_uv, _ = F_head.plane_2d(cam, np.c_[wx_f, wz_f], y_offset=-0.273)
    sh.line(w_fil_uv, 'filament', r=0.014, amp=BOIL * 0.35, z_bias=-2.5e-4)
    sh.line(w_fil_uv, 'gold', r=0.008, amp=BOIL * 0.25, z_bias=-3e-4)
    # Single floating golden spark bead inside her faceless glass sanctuary
    orb_uv, _ = F_head.plane_2d(cam, ellipse(-0.03, 0.12 + 0.03 * math.sin(beat * math.pi), 0.026, 0.026, 12), y_offset=-0.275)
    sh.shape(orb_uv, 'gold', r=0.009, sh_amp=BOIL * 0.25, z_bias=-3.5e-4)

    # Two glossy blown-glass white specular ovals (matching the reference glass dome & 4417's optic lens!)
    phi1_uv, _ = F_head.plane_2d(cam, ellipse(-0.16, 0.22, 0.048, 0.082, 16, a0=0.32), y_offset=-0.278)
    phi2_uv, _ = F_head.plane_2d(cam, ellipse(0.14, 0.16, 0.024, 0.055, 14, a0=-0.18), y_offset=-0.278)
    sh.shape(phi1_uv, 'hi', ink=False, sh_amp=BOIL * 0.25, z_bias=-4e-4)
    sh.shape(phi2_uv, 'hi', ink=False, sh_amp=BOIL * 0.25, z_bias=-4e-4)

    # 7. Delicate Articulated Porcelain-and-Gold Arms & Protective Embrace ("handle with care")
    # Center embrace: UNIT 4417's right arm cradles Her slender waist; Her delicate left arm rests on his chest
    rb_sh_R = F_rb_torso.to_world([0.58, -0.20, 0.10])
    her_waist = F_torso.to_world([0.16, -0.22, -0.02])
    rb_el_R = 0.5 * (rb_sh_R + her_waist) + np.array([0.02, -0.22, -0.26])
    arm_rb_uv, z_ar = cam.proj(bez(rb_sh_R, rb_el_R, rb_el_R, her_waist, 20))
    sh.set_z(z_ar - 0.06)
    sh.shape(tube_poly(arm_rb_uv, 0.062, 0.050), 'face', sh_amp=BOIL * 0.6)
    hw_uv, _ = cam.proj(her_waist)
    sc_hw, _ = cam.scale_at(her_waist)
    sh.shape(ellipse(hw_uv[0], hw_uv[1], 0.058 * sc_hw, 0.046 * sc_hw, 16), 'ochre', sh_amp=BOIL * 0.4, z_bias=-2e-4)

    her_sh_L = F_torso.to_world([-0.44, -0.20, 0.46])
    rb_chest_top = F_rb_torso.to_world([0.42, -0.24, 0.18])
    her_el_L = 0.5 * (her_sh_L + rb_chest_top) + np.array([0.0, -0.20, -0.18])
    arm_her_uv, z_ah = cam.proj(bez(her_sh_L, her_el_L, her_el_L, rb_chest_top, 20))
    sh.set_z(z_ah - 0.07)
    sh.shape(tube_poly(arm_her_uv, 0.046, 0.034), 'her_porcelain', sh_amp=BOIL * 0.55)
    # Delicate golden elbow ball-joint & slender porcelain hand
    el_L_uv, _ = cam.proj(her_el_L)
    sh.shape(ellipse(el_L_uv[0], el_L_uv[1], 0.036 * sc_hw, 0.036 * sc_hw, 12), 'gold', sh_amp=BOIL * 0.3, z_bias=-1.5e-4)
    hc_hand_uv, _ = cam.proj(rb_chest_top)
    sh.shape(ellipse(hc_hand_uv[0], hc_hand_uv[1], 0.048 * sc_hw, 0.036 * sc_hw, 14), 'her_porcelain', sh_amp=BOIL * 0.35, z_bias=-2e-4)

    # Outer Waltz Promenade Clasp: UNIT 4417's precision hand gently protects & holds Her slender extended hand!
    rb_sh_L = F_rb_torso.to_world([-0.62, -0.15, 0.14])
    clasp_out = F_rb_torso.to_world([-1.28, -0.24, 0.42 + 0.08 * math.sin(beat * math.pi)])
    rb_el_L = 0.5 * (rb_sh_L + clasp_out) + np.array([-0.14, -0.10, -0.32])
    arm_out_uv, z_ao = cam.proj(bez(rb_sh_L, rb_el_L, rb_el_L, clasp_out, 20))
    sh.set_z(z_ao - 0.04)
    sh.shape(tube_poly(arm_out_uv, 0.060, 0.048), 'face', sh_amp=BOIL * 0.6)

    co_uv, _ = cam.proj(clasp_out)
    sh.shape(ellipse(co_uv[0], co_uv[1], 0.062 * sc_hw, 0.050 * sc_hw, 16), 'ochre', sh_amp=BOIL * 0.4, z_bias=-2e-4)
    # Her delicate porcelain fingertips resting inside his bone-white tactile beads
    sh.shape(ellipse(co_uv[0] + 0.035 * sc_hw, co_uv[1] + 0.03 * sc_hw, 0.044 * sc_hw, 0.030 * sc_hw, 14, a0=0.4),
             'her_porcelain', sh_amp=BOIL * 0.35, z_bias=-2.5e-4)
    for ba in (-0.45, 0.0, 0.45):
        bx = co_uv[0] - 0.04 * sc_hw + 0.03 * sc_hw * math.cos(ba)
        bz = co_uv[1] + 0.04 * sc_hw + 0.03 * sc_hw * math.sin(ba)
        sh.shape(ellipse(bx, bz, 0.022 * sc_hw, 0.022 * sc_hw, 10), 'bead', sh_amp=BOIL * 0.3, z_bias=-3e-4)

    # 8. T2_CHR_Her's Signature 12 Ascending Golden-Amber Gossamer Light Threads + Floating Starlight Motes!
    for r_idx in range(12):
        a_base = r_idx * (2.0 * np.pi / 12.0) + t * 0.85
        s_lin = np.linspace(0, 1, 26)
        ang_r = a_base + s_lin * 2.65
        # Helical envelope hugging Her gown hem and rising around both dancers
        env_her = (1.05 * (1.0 - s_lin) ** 1.2 + 0.38 + 0.14 * np.sin(s_lin * np.pi))
        zr = -1.62 + s_lin * 2.35 + 0.08 * np.sin(s_lin * 4.0 + t * 2.2)
        # Blend center from Her gown base up toward the couple's embrace
        cx_r = lerp(st['her_pos'][0], 0.5 * (st['rb_pos'][0] + st['her_pos'][0]), s_lin * 0.65)
        cy_r = lerp(st['her_pos'][1], 0.5 * (st['rb_pos'][1] + st['her_pos'][1]), s_lin * 0.65)
        pts3 = np.c_[
            cx_r + env_her * np.cos(ang_r),
            cy_r + env_her * np.sin(ang_r) * 0.65,
            zr,
        ]
        rib_uv, z_rib = cam.proj(pts3)
        sh.set_z(z_rib)
        rmat = 'gold' if r_idx % 3 != 0 else 'rose_rib'
        sh.line(rib_uv, rmat, r=0.015 if r_idx % 2 == 0 else 0.012, amp=BOIL * 0.65, taper=True)

    # Delicate 4-point golden starlight bokeh motes orbiting Her silhouette
    rng_sp = np.random.default_rng(4417)
    for sp_i in range(14):
        a_sp = rng_sp.uniform(0, 2 * np.pi) + t * 0.45 * (1 if sp_i % 2 == 0 else -1)
        r_sp = rng_sp.uniform(0.65, 1.45)
        z_sp = rng_sp.uniform(-1.2, 1.45) + 0.12 * math.sin(t * 2.0 + sp_i)
        p3_sp = st['her_pos'] + np.array([r_sp * math.cos(a_sp), r_sp * math.sin(a_sp) * 0.6, z_sp])
        uv_sp, z_d = cam.proj(p3_sp)
        sc_sp, _ = cam.scale_at(p3_sp)
        pulse_sp = 0.55 + 0.45 * math.sin(t * 3.8 + sp_i * 1.7)
        if pulse_sp > 0.35:
            sh.set_z(z_d - 0.05)
            st_p = star_poly(uv_sp[0], uv_sp[1], 0.042 * sc_sp * pulse_sp, rot=0.15 * math.sin(t + sp_i))
            sh.shape(st_p, 'gold_hi', ink=True, r=0.009, sh_amp=BOIL * 0.25)


# ---------------------------------------------------------------- Bake Grease Pencil v3 frames on 2s
def write(layer, frame, sheet):
    strokes = sheet.ordered_strokes()
    if not strokes:
        return
    d = layer.frames.new(frame).drawing
    d.add_strokes([len(p) for p, *_ in strokes])
    pos = np.concatenate([np.c_[p[:, 0], np.zeros(len(p)), p[:, 1]] for p, *_ in strokes])
    rad = np.concatenate([r for _, _, r, _ in strokes])
    d.attributes['position'].data.foreach_set('vector', pos.astype(np.float32).ravel())
    ra = d.attributes.get('radius') or d.attributes.new('radius', 'FLOAT', 'POINT')
    ra.data.foreach_set('value', rad.astype(np.float32))
    fills = [f for *_, f in strokes]
    for name, typ, vals in (
        ('material_index', 'INT', [MAT[m] for _, m, _, _ in strokes]),
        ('cyclic', 'BOOLEAN', fills),
        ('fill_id', 'INT', [i + 1 if f else 0 for i, f in enumerate(fills)]),
        ('hide_stroke', 'BOOLEAN', fills),
    ):
        at = d.attributes.get(name) or d.attributes.new(name, typ, 'CURVE')
        at.data.foreach_set('value', vals)
    d.tag_positions_changed()


L_bg = gp.layers.new('BackgroundFX')
L_ch = gp.layers.new('CoupleDance')
L_ht = gp.layers.new('FloatingHearts')
for L in (L_bg, L_ch, L_ht):
    L.use_lights = False

for k, f in enumerate(range(1, FRAMES + 1, 2)):
    st = scene_state(f)
    s_bg = Sheet(100 + k)
    draw_bg_fx(s_bg, f, k, st['t'])
    write(L_bg, f, s_bg)

    s_ch = Sheet(1000 + k)
    F_rb_t, _ = draw_unit4417(s_ch, st, f, k)
    draw_her(s_ch, st, f, k, F_rb_t)
    write(L_ch, f, s_ch)

    s_ht = Sheet(2000 + k)
    draw_floating_hearts(s_ht, f, k, st['t'])
    write(L_ht, f, s_ht)

blend_dir = OUT if '--' in sys.argv else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Models')
blend_path = os.path.join(blend_dir, 'UNIT4417_last_dance.blend')
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
print('saved', blend_path)
if '--render' in sys.argv:
    bpy.ops.render.render(animation=True)
