"""UNIT 4417 crayon-cartoon test: Grease Pencil v3, line boil on 2s, transparent render.
Run: blender -b --factory-startup --python build_gp.py -- <out_dir>
Background crayon + paper grain are added afterwards by post.py."""
import bpy, sys, os, math
import numpy as np

OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else os.path.dirname(os.path.abspath(__file__))
FPS, FRAMES, RES = 24, 72, 1080
BOIL = 0.022          # line-boil amplitude, world units (frame is 10 units wide)
INK_R = 0.021


def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1.0,)


PAL = dict(ink='#33262a', face='#c4bdba', face_sh='#a39b99', lid='#8d878b', ring='#5b5459',
           lens='#f1d36b', pupil='#2b2024', hi='#fbf6ea', red='#c9372b', red_dk='#86201b',
           body='#767b88', neck='#4a4650', socket='#55505a', cable='#e0782a', led_on='#ff3b2f',
           led_off='#5a2a28', ln_dk='#4b2a63', ln_pk='#e6a6da', ln_gd='#dcb65c', screw='#d8d2cf')

# ---------------------------------------------------------------- scene
sc = bpy.context.scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
sc.render.resolution_x = sc.render.resolution_y = RES
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, FRAMES
sc.render.film_transparent = True
sc.view_settings.view_transform = 'Standard'
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGBA'
sc.render.filepath = os.path.join(OUT, 'frames_gp', 'f_')

cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam'))
cam.data.type = 'ORTHO'
cam.data.ortho_scale = 10
cam.location = (0, -20, 0)
cam.rotation_euler = (math.pi / 2, 0, 0)
sc.collection.objects.link(cam)
sc.camera = cam

gp = bpy.data.grease_pencils.new('UNIT4417')
ob = bpy.data.objects.new('UNIT4417', gp)
sc.collection.objects.link(ob)

MAT = {}
for name, hx in PAL.items():
    m = bpy.data.materials.new(name)
    bpy.data.materials.create_gpencil_data(m)
    m.grease_pencil.color = m.grease_pencil.fill_color = lin(hx)
    gp.materials.append(m)
    MAT[name] = len(gp.materials) - 1


# ---------------------------------------------------------------- drawing helpers
class Sheet:
    """One hand-drawn drawing: every shape gets fresh low-frequency wobble (the boil)."""

    def __init__(self, seed):
        self.rng = np.random.default_rng(seed)
        self.strokes = []

    def wob(self, p, amp=BOIL):
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
        off = np.zeros_like(p)
        for ax in (0, 1):
            for f in (1.3, 3.1):
                off[:, ax] += amp / f * 1.3 * np.sin(d * f + self.rng.uniform(0, 6.3))
        return p + off + self.rng.normal(0, amp * 0.35, 2)

    def add(self, p, mat, r=INK_R, fill=False, taper=True):
        p = np.asarray(p, float)
        if np.ndim(r) == 0:
            t = np.linspace(0, 1, len(p))
            r = r * (0.45 + 0.55 * np.sin(np.pi * t) ** 0.5) if taper else np.full(len(p), r)
            r = r * (1 + 0.15 * np.sin(t * 9 + self.rng.uniform(0, 6)))   # hand pressure
        self.strokes.append((p, mat, np.asarray(r), fill))

    def shape(self, p, fill_mat, ink=True, sh_amp=BOIL):
        """Filled shape + an ink outline drawn separately, overshooting its start like a pen."""
        p = self.wob(np.asarray(p, float), sh_amp)
        self.add(p, fill_mat, 0.005, fill=True)
        if ink:
            n = max(3, len(p) // 12)
            self.add(self.wob(np.r_[p, p[1:n]], sh_amp * 0.6), 'ink')

    def line(self, p, mat='ink', r=INK_R, amp=BOIL):
        self.add(self.wob(np.asarray(p, float), amp), mat, r)


def ellipse(cx, cz, rx, rz, n=64, a0=0.0):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False) + a0
    return np.c_[cx + rx * np.cos(a), cz + rz * np.sin(a)]


def rrect(x0, z0, x1, z1, r=0.15, n=10):
    pts = []
    for cx, cz, a in ((x1 - r, z1 - r, 0), (x0 + r, z1 - r, 90), (x0 + r, z0 + r, 180), (x1 - r, z0 + r, 270)):
        for t in np.linspace(a, a + 90, n):
            pts.append((cx + r * math.cos(math.radians(t)), cz + r * math.sin(math.radians(t))))
    return np.array(pts)


def seg(a, b, n=12):
    return np.linspace(a, b, n)


def bez(p0, p1, p2, p3, n=40):
    t = np.linspace(0, 1, n)[:, None]
    p0, p1, p2, p3 = map(np.array, (p0, p1, p2, p3))
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3


def hatch(sh, x0, z0, x1, z1, step=0.13, slant=0.35, mat='ink', r=0.012):
    for x in np.arange(x0, x1, step):
        sh.line(seg((x, z0), (x + slant, z1), 8), mat, r * sh.rng.uniform(0.7, 1.2), BOIL * 0.6)


def key(f, keys):
    """Snappy cartoon timing: hold, then a fast ease-out into the next pose."""
    for (f0, v0), (f1, v1) in zip(keys, keys[1:]):
        if f0 <= f <= f1:
            t = (f - f0) / max(1, f1 - f0)
            t = 1 - (1 - t) ** 3
            return np.array(v0) + (np.array(v1) - np.array(v0)) * t
    return np.array(keys[-1][1])


DIGITS = {'4': [[(0, 1), (0, .4), (.6, .4)], [(.45, 1), (.45, 0)]],
          '1': [[(.1, .8), (.3, 1), (.3, 0)]],
          '7': [[(0, 1), (.6, 1), (.2, 0)]]}


# ---------------------------------------------------------------- the drawing for frame f
def draw_bg(sh, k):
    rv = np.random.default_rng(100 + k % 3)                 # 3 speed-line variants cycling
    pulse = 1 + 0.08 * math.sin(k * 1.1)
    for i in range(110):
        a = rv.uniform(0, 2 * np.pi)
        r0 = rv.uniform(3.2, 5.0) * pulse
        r1 = r0 + rv.uniform(0.5, 1.9)
        mat = rv.choice(['ln_dk', 'ln_dk', 'ln_dk', 'ln_pk', 'ln_gd'])
        p = seg((r0 * math.cos(a), r0 * math.sin(a)), (r1 * math.cos(a), r1 * math.sin(a)), 10)
        sh.add(p, mat, np.linspace(0.006, rv.uniform(0.018, 0.04), 10), taper=False)


def draw_robot(sh, f, k):
    # head motion: nervous tremble + a jolt at f30 (squash then stretch)
    jolt = math.exp(-max(0, f - 30) / 5) * (f >= 30)
    hx = sh.rng.normal(0, 0.03)
    hz = sh.rng.normal(0, 0.03) + 0.22 * jolt
    sy = 1 + 0.06 * jolt * math.cos((f - 30) * 1.2)
    H = lambda x, z: (hx + x * (2 - sy), hz + z * sy)
    HP = lambda p: np.array([H(x, z) for x, z in p])

    # body + neck (move less than head)
    bz = hz * 0.3
    sh.shape([(-3.4, -5.4), (-2.0, -2.75 + bz), (2.0, -2.75 + bz), (3.4, -5.4)], 'body')
    hatch(sh, -3.1, -5.3, 3.0, -3.2 + bz, step=0.17, slant=0.5, r=0.01)
    sh.shape(rrect(-0.75, -3.0 + bz, 0.75, -1.4, 0.05), 'neck')
    for z in np.arange(-2.85, -1.6, 0.22):                  # accordion conduit ridges
        sh.line(seg((-0.75, z + bz * 0.5), (0.75, z + bz * 0.5 + 0.05), 6), r=0.014)

    # side jacks + cables
    sw = 0.25 * math.sin(f * 0.35)
    for s in (-1, 1):
        sh.line(bez(H(s * 3.0, 0.15), H(s * 4.0, 0.3 + sw), (s * (4.4 + sw), -1.5), (s * 4.3, -5.4), 50),
                'cable', 0.075, BOIL * 0.8)
        sh.shape(HP(rrect(min(s * 2.7, s * 3.1), -0.25, max(s * 2.7, s * 3.1), 0.55, 0.06)), 'socket')

    # head box, shadow, hatching
    sh.shape(HP(rrect(-2.7, -1.75, 2.7, 2.05, 0.2)), 'face')
    sh.shape(HP([(-2.6, -1.68), (2.62, -1.68), (2.62, -1.4), (-2.6, -1.42)]), 'face_sh', ink=False)
    for x in np.arange(2.05, 2.6, 0.11):
        sh.line(HP(seg((x, 1.85), (x + 0.08, -1.6), 10)), r=0.011, amp=BOIL * 0.5)

    # lid band, stencil "4417", conduit with blinking LED
    sh.shape(HP(rrect(-2.5, 1.95, 2.5, 2.6, 0.08)), 'lid')
    x = -2.25
    for ch in '4417':
        for st in DIGITS[ch]:
            sh.line(HP([(x + u * 0.32, 2.08 + v * 0.38) for u, v in st]), r=0.017, amp=BOIL * 0.4)
        x += 0.32
    for rx in (1.2, 1.9):
        sh.shape(HP(ellipse(rx, 2.27, 0.08, 0.08, 16)), 'screw')
    tip = (1.9 + 0.5 * math.sin(f * 0.3), 3.75 + 0.1 * math.cos(f * 0.45))
    sh.line(HP(bez((1.55, 2.6), (1.5, 3.3), (tip[0] - 0.8, tip[1] + 0.3), tip, 30)), 'neck', 0.05)
    sh.shape(HP(ellipse(*tip, 0.17, 0.17, 20)), 'led_on' if (k // 3) % 2 == 0 else 'led_off')

    # corner screws
    for sx, sz in ((-2.35, 1.7), (2.35, 1.7), (-2.4, -1.5), (2.4, -1.5)):
        sh.shape(HP(ellipse(sx, sz, 0.11, 0.11, 18)), 'screw')
        a = sh.rng.uniform(0, 3.14)
        sh.line(HP(seg((sx - 0.08 * math.cos(a), sz - 0.08 * math.sin(a)),
                       (sx + 0.08 * math.cos(a), sz + 0.08 * math.sin(a)), 4)), r=0.012, amp=0.004)

    # camera eye: housing, focus ring ticks (hunting), yellow lens, hex aperture
    ex, ez = 0, 0.52
    sh.shape(HP(ellipse(ex, ez, 1.3, 1.3, 72)), 'ring')
    focus = 0.6 * math.sin(f * 0.2) + 0.25 * jolt
    for i in range(18):
        a = i / 18 * 2 * np.pi + focus
        sh.line(HP(seg((ex + 1.1 * math.cos(a), ez + 1.1 * math.sin(a)),
                       (ex + 1.24 * math.cos(a), ez + 1.24 * math.sin(a)), 3)), 'hi', 0.012, 0.004)
    sh.shape(HP(ellipse(ex, ez, 0.96, 0.94, 64)), 'lens')
    look = key(f, [(1, (0, 0)), (10, (0, 0)), (13, (-0.42, 0.12)), (26, (-0.42, 0.12)), (29, (0.44, -0.06)),
                   (44, (0.44, -0.06)), (47, (0.02, 0.02)), (72, (0.02, 0.02))])
    pr = 0.3 + 0.06 * math.sin(f * 0.5) - 0.1 * jolt          # pupil shrinks on the jolt
    sh.shape(HP(ellipse(ex + look[0], ez + look[1], pr, pr, 6, a0=focus)), 'pupil', sh_amp=BOIL * 0.5)
    sh.shape(HP(ellipse(ex - 0.42, ez + 0.45, 0.2, 0.13, 20, a0=0.5)), 'hi', ink=False)
    sh.shape(HP(ellipse(ex + 0.5, ez - 0.5, 0.06, 0.06, 10)), 'hi', ink=False)

    # shutter blink f55-63: lids close from top and bottom
    c = max(0.0, 1 - abs(f - 59) / 4)
    if c > 0:
        R = 0.96
        for s in (1, -1):
            cut = R * (1 - c)
            a0 = math.asin(cut / R)
            a = np.linspace(a0, math.pi - a0, 30) if s > 0 else np.linspace(math.pi + a0, 2 * math.pi - a0, 30)
            sh.shape(HP(np.c_[ex + R * np.cos(a), ez + R * np.sin(a)]), 'ring')

    # red face lock: band, latch with keyhole, chattering vent slits
    sh.shape(HP(rrect(-2.1, -1.52, 2.1, -1.0, 0.08)), 'red')
    ch = 0.045 * (1 if k % 2 else -1)
    for s in (-1, 1):
        for i in range(4):
            vx = s * (0.75 + i * 0.32)
            sh.line(HP(seg((vx, -1.42 + ch), (vx, -1.12 + ch), 5)), r=0.02, amp=0.006)
    sh.shape(HP(rrect(-0.34, -1.62, 0.34, -0.9, 0.07)), 'red_dk')
    sh.shape(HP(ellipse(0, -1.17, 0.085, 0.085, 14)), 'pupil', ink=False)
    sh.shape(HP([(-0.05, -1.2), (0.05, -1.2), (0.09, -1.48), (-0.09, -1.48)]), 'pupil', ink=False)


# ---------------------------------------------------------------- bake drawings on 2s
def write(layer, frame, sheet):
    d = layer.frames.new(frame).drawing
    d.add_strokes([len(p) for p, *_ in sheet.strokes])
    pos = np.concatenate([np.c_[p[:, 0], np.zeros(len(p)), p[:, 1]] for p, *_ in sheet.strokes])
    rad = np.concatenate([r for _, _, r, _ in sheet.strokes])
    d.attributes['position'].data.foreach_set('vector', pos.astype(np.float32).ravel())
    ra = d.attributes.get('radius') or d.attributes.new('radius', 'FLOAT', 'POINT')
    ra.data.foreach_set('value', rad.astype(np.float32))
    fills = [f for *_, f in sheet.strokes]
    # Blender 5.x: fill/outline visibility is per stroke (fill_id != 0 fills, hide_stroke hides), not per material.
    # Each fill gets its own id; a shared id would merge shapes into one fill with holes.
    for name, typ, vals in (('material_index', 'INT', [MAT[m] for _, m, _, _ in sheet.strokes]),
                            ('cyclic', 'BOOLEAN', fills),
                            ('fill_id', 'INT', [i + 1 if f else 0 for i, f in enumerate(fills)]),
                            ('hide_stroke', 'BOOLEAN', fills)):
        at = d.attributes.get(name) or d.attributes.new(name, typ, 'CURVE')
        at.data.foreach_set('value', vals)
    d.tag_positions_changed()


L_bg = gp.layers.new('SpeedLines')
L_rb = gp.layers.new('Robot')
for L in (L_bg, L_rb):
    L.use_lights = False          # flat cel colour, no scene lighting
for k, f in enumerate(range(1, FRAMES + 1, 2)):
    s = Sheet(k); draw_bg(s, k); write(L_bg, f, s)
    s = Sheet(1000 + k); draw_robot(s, f, k); write(L_rb, f, s)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(
    OUT if '--' in sys.argv else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Models'),
    'UNIT4417_crayon_test.blend'))
if '--render' in sys.argv:
    bpy.ops.render.render(animation=True)
