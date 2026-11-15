"""Track I: classroom set and its props. cm unless noted."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import mats
import numpy as np
G = mats.get
random.seed(1204)
L = LAY['class']


def classroom():
    AID = 'T1_SET_Classroom'; col, root = asset(AID)
    W, D, H, t = L['W'] * 100, L['D'] * 100, L['H'] * 100, L['t'] * 100
    P, Dd = G('PlasterI'), G('DadoI')
    kw = dict(mat_lo=Dd, mat_hi=P, zsplit=110)
    b = B('Classroom_Floor', cm); b.plane(W, D, 6, 8, G('Lino')); b.done(col, root, wn=False)
    b = B('Classroom_Ceiling', cm); b.plane(W, D, 1, 1, P, T(0, 0, H, rx=180)); ceil = b.done(col, root, wn=False)
    b = B('Classroom_Wall_N', cm); wall(b, 'x', D / 2 - t / 2, -W / 2, W / 2, 0, H, t, **kw)
    b.soap(300, 3, 120, 0.4, 1, mat=G('Ply'), M=T(0, D / 2 - t - 1.5, 160))                      # blackboard frame
    b.box(288, 0.6, 108, G('CrayonDark'), T(0, D / 2 - t - 3.2, 160))
    b.box(288, 6, 1.5, G('Ply'), T(0, D / 2 - t - 4.5, 104))                                       # chalk tray
    b.lathe([(0, 0), (15, 0), (15, 2.5), (13.5, 3), (0, 3)], 16, G('WhitePlastic'), T(215, D / 2 - t, 245, rx=90))   # clock, stopped
    b.box(0.8, 0.4, 9, G('Black'), T(215, D / 2 - t - 3.3, 249, ry=40)); b.box(0.8, 0.4, 12, G('Black'), T(213, D / 2 - t - 3.3, 240, ry=-150))
    b.soap(8.5, 1.2, 8.5, 0.3, 1, mat=G('WhitePlastic'), M=T(-220, D / 2 - t - 0.6, 30))            # the socket
    for x in (-221.5, -218.5): b.box(0.6, 0.3, 1.6, G('Black'), T(x, D / 2 - t - 1.25, 30))
    wn = b.done(col, root)
    b = B('Classroom_Wall_S', cm); wall(b, 'x', -D / 2 + t / 2, -W / 2, W / 2, 0, H, t, **kw); ws = b.done(col, root)
    b = B('Classroom_Wall_W', cm)
    wall(b, 'y', -W / 2 + t / 2, -D / 2, D / 2, 0, H, t, [(L['door_y'][0] * 100, L['door_y'][1] * 100, 0, 205)], **kw)
    b.soap(1.5, 244, 124, 0.4, 1, mat=G('Ply'), M=T(-W / 2 + t + 0.75, -60, 150))                  # pinboard
    b.box(0.8, 236, 116, G('Cork'), T(-W / 2 + t + 1.6, -60, 150))
    ww = b.done(col, root)
    b = B('Classroom_Wall_E', cm)
    wz = [z * 100 for z in L['win_z']]
    wall(b, 'y', W / 2 - t / 2, -D / 2, D / 2, 0, H, t, [(a * 100, e * 100, wz[0], wz[1]) for a, e in L['win_y']], **kw)
    for a, e in L['win_y']:
        a *= 100; e *= 100; yc = (a + e) / 2; x = W / 2 - t / 2
        b.box(1.0, e - a, wz[1] - wz[0], G('Glass'), T(x + 2, yc, (wz[0] + wz[1]) / 2))
        for (d, h, y, z) in ((e - a, 4, yc, wz[0] + 2), (e - a, 4, yc, wz[1] - 2), (4, wz[1] - wz[0], a + 2, 160), (4, wz[1] - wz[0], e - 2, 160), (3, wz[1] - wz[0], yc, 160)):
            b.box(5, d, h, G('WhitePlastic'), T(x + 1, y, z))
        b.box(14, e - a + 6, 3, G('WhitePlastic'), T(x - 6, yc, wz[0] - 1.5))                       # sill
        for i in range(28):   # venetian blind, half closed
            b.box(2.6, e - a - 6, 0.25, G('Blind'), T(x - 4.5, yc, wz[0] + 3 + i * 4.9, ry=58))
        b.box(3.5, e - a - 4, 3, G('WhitePlastic'), T(x - 4.5, yc, wz[1] - 1.5))
    we = b.done(col, root)
    b = B('Classroom_NightSky', cm); b.plane(300, D, 1, 1, G('Night'), T(W / 2 + 40, 0, 150, ry=-90)); b.done(col, root, wn=False, nodim=1)
    b = B('Classroom_Tubes', cm)   # four fluorescent fittings
    for x in (-150, 150):
        for y in (-190, 190):
            b.box(16, 126, 5, G('WhitePlastic'), T(x, y, H - 2.5))
            for s in (-3.6, 3.6): b.lathe([(0, 0), (1.3, 0), (1.3, 120), (0, 120)], 6, G('Tube'), T(x + s, y - 60, H - 6.2, rx=-90))
    b.done(col, root, on=0.0)
    for o in (ceil, ws, ww): o.visible_camera = False       # dolls-house view for the bay only; place() restores it
    finish(AID, room=True, az=-40)


def screen():
    AID = 'T1_PRP_Screen'; col, root = asset(AID)
    b = B('Screen', cm)
    b.lathe([(0, 0), (1.2, 0), (1.2, 180), (0, 180)], 6, G('WhitePlastic'), T(-90, 0, -1.2, ry=90))
    b.plane(172, 126, 2, 2, G('Chalk'), T(0, -0.6, -68, rx=90))
    b.box(174, 1.6, 2.2, G('Black'), T(0, -0.6, -132.4))
    b.tube([(0, -0.9, -133.5), (0, -0.9, -134.9)], 0.5, 4, mat=G('Black'))
    b.done(col, root, wn=False)
    finish(AID, az=-22, el=6)


def crayon_atlas():
    """Nine wax-crayon drawings rasterised into one packed atlas (3 x 3 cells, 30 x 21 cm each)."""
    cw, ch = 384, 269; img = np.ones((ch * 3, cw * 3, 4), np.float32); img[..., :3] = (0.93, 0.91, 0.85)
    rng = np.random.default_rng(34)
    img[..., :3] *= (0.96 + 0.04 * rng.random((ch * 3, cw * 3, 1), dtype=np.float32))
    RED, BLU, DRK, GRN, YEL, WHT, ORG = (0.60, 0.20, 0.17), (0.30, 0.48, 0.62), (0.13, 0.15, 0.18), (0.36, 0.52, 0.33), (0.86, 0.68, 0.22), (0.99, 0.99, 0.97), (0.80, 0.45, 0.22)

    def stroke(cell, pts, colr, w=5):
        ox = (cell % 3) * cw; oy = (2 - cell // 3) * ch
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = int(max(abs(x1 - x0), abs(y1 - y0)) * cw) + 2
            for i in range(n):
                t = i / n; x = ox + (x0 + (x1 - x0) * t) * cw + rng.normal(0, 0.7); y = oy + (y0 + (y1 - y0) * t) * ch + rng.normal(0, 0.7)
                xa, xb, ya, yb = int(x - w), int(x + w + 1), int(y - w), int(y + w + 1)
                if xa < ox or ya < oy or xb > ox + cw or yb > oy + ch: continue
                yy, xx = np.mgrid[ya:yb, xa:xb]
                m = (((xx - x) ** 2 + (yy - y) ** 2) < (w * 0.5) ** 2) * (rng.random((yb - ya, xb - xa)) < 0.42) * 0.8
                img[ya:yb, xa:xb, :3] = img[ya:yb, xa:xb, :3] * (1 - m[..., None]) + np.array(colr, np.float32) * m[..., None]

    def circ(cell, cx, cy, r, colr, w=5, fill=False, ax=1.0):
        pts = [(cx + r * ax * cos(a / 20 * 2 * pi) * 0.7, cy + r * sin(a / 20 * 2 * pi)) for a in range(22)]
        stroke(cell, pts, colr, w)
        if fill:
            for k in range(1, 6): stroke(cell, [(cx + r * ax * k / 6 * cos(a / 14 * 2 * pi) * 0.7, cy + r * k / 6 * sin(a / 14 * 2 * pi)) for a in range(16)], colr, w + 2)

    def figure(cell, x, y, s, colr):
        circ(cell, x, y + 0.42 * s, 0.09 * s, colr)
        stroke(cell, [(x, y + 0.33 * s), (x, y + 0.1 * s)], colr); stroke(cell, [(x - 0.1 * s, y + 0.24 * s), (x + 0.1 * s, y + 0.24 * s)], colr)
        stroke(cell, [(x - 0.07 * s, y - 0.1 * s), (x, y + 0.1 * s), (x + 0.07 * s, y - 0.1 * s)], colr)

    # 0 house and sun
    stroke(0, [(0.25, 0.15), (0.25, 0.5), (0.6, 0.5), (0.6, 0.15), (0.25, 0.15)], RED); stroke(0, [(0.2, 0.5), (0.425, 0.78), (0.65, 0.5)], DRK)
    stroke(0, [(0.38, 0.15), (0.38, 0.33), (0.47, 0.33), (0.47, 0.15)], BLU); circ(0, 0.82, 0.78, 0.11, YEL, 6, True)
    stroke(0, [(0.05, 0.12), (0.95, 0.12)], GRN, 7)
    # 1 a family holding hands
    for i, (x, s, k) in enumerate(((0.2, 1.0, BLU), (0.42, 1.1, RED), (0.62, 0.7, GRN), (0.8, 0.6, ORG))): figure(1, x, 0.3, s, k)
    stroke(1, [(0.3, 0.54), (0.32, 0.56)], DRK); stroke(1, [(0.05, 0.14), (0.95, 0.14)], GRN, 7)
    # 2 a white flower
    stroke(2, [(0.5, 0.1), (0.52, 0.55)], GRN, 6); stroke(2, [(0.52, 0.3), (0.66, 0.4), (0.53, 0.36)], GRN)
    for a in range(7): circ(2, 0.52 + 0.1 * cos(a * 0.9), 0.68 + 0.13 * sin(a * 0.9), 0.07, WHT, 6, True)
    circ(2, 0.52, 0.68, 0.035, YEL, 5, True)
    for i in range(14): stroke(2, [(0.04, 0.95 - i * 0.065), (0.96, 0.99 - i * 0.065)], BLU, 4) if i % 2 == 0 and not (4 <= i <= 9) else None
    # 3 tree and bird
    stroke(3, [(0.35, 0.1), (0.36, 0.5)], DRK, 8); stroke(3, [(0.42, 0.1), (0.41, 0.5)], DRK, 8)
    for (x, y) in ((0.3, 0.62), (0.45, 0.66), (0.38, 0.78)): circ(3, x, y, 0.14, GRN, 7, True)
    stroke(3, [(0.7, 0.78), (0.76, 0.84), (0.82, 0.78), (0.88, 0.84), (0.94, 0.78)], DRK)
    # 4 the machine on its chair, with its star
    stroke(4, [(0.36, 0.56), (0.36, 0.82), (0.64, 0.82), (0.64, 0.56), (0.36, 0.56)], ORG, 6); stroke(4, [(0.43, 0.7), (0.57, 0.7)], DRK, 7)
    stroke(4, [(0.38, 0.2), (0.38, 0.52), (0.62, 0.52), (0.62, 0.2), (0.38, 0.2)], ORG, 6)
    stroke(4, [(0.44, 0.2), (0.44, 0.06), (0.3, 0.06)], BLU); stroke(4, [(0.56, 0.2), (0.56, 0.06), (0.42, 0.06)], BLU)
    stroke(4, [(0.62, 0.46), (0.78, 0.4), (0.88, 0.5)], BLU); circ(4, 0.9, 0.55, 0.06, DRK)
    stroke(4, [(0.3, 0.9), (0.33, 0.83), (0.26, 0.87), (0.34, 0.87), (0.27, 0.83), (0.3, 0.9)], YEL, 5)
    # 5 a traced hand
    hp = [(0.3, 0.08), (0.28, 0.4), (0.2, 0.56), (0.25, 0.6), (0.34, 0.47), (0.33, 0.82), (0.39, 0.83), (0.42, 0.52), (0.45, 0.9), (0.51, 0.9), (0.52, 0.52),
          (0.58, 0.85), (0.64, 0.84), (0.61, 0.5), (0.7, 0.72), (0.75, 0.7), (0.68, 0.38), (0.66, 0.08)]
    stroke(5, hp, BLU, 6)
    # 6 rainbow
    for k, colr in enumerate((RED, ORG, YEL, GRN, BLU)): stroke(6, [(0.5 + (0.4 - k * 0.05) * cos(pi * a / 16), 0.15 + (0.75 - k * 0.09) * sin(pi * a / 16)) for a in range(17)], colr, 7)
    # 7 a dog
    stroke(7, [(0.25, 0.3), (0.25, 0.55), (0.65, 0.55), (0.65, 0.3), (0.25, 0.3)], ORG, 6); circ(7, 0.75, 0.62, 0.11, ORG, 6)
    for x in (0.3, 0.38, 0.54, 0.62): stroke(7, [(x, 0.3), (x, 0.12)], ORG, 6)
    stroke(7, [(0.25, 0.52), (0.14, 0.68)], ORG, 6); circ(7, 0.78, 0.65, 0.012, DRK, 5)
    # 8 its own drawing: a smiley with red eyes
    circ(8, 0.5, 0.5, 0.36, DRK, 7, ax=1.0); circ(8, 0.4, 0.6, 0.035, RED, 7, True); circ(8, 0.6, 0.6, 0.035, RED, 7, True)
    stroke(8, [(0.5 + 0.2 * cos(pi + pi * a / 12) * 0.7, 0.44 + 0.14 * sin(pi + pi * a / 12)) for a in range(13)], DRK, 7)
    im = bpy.data.images.new('T1_TEX_Drawings', cw * 3, ch * 3, alpha=False)
    im.pixels.foreach_set(img.ravel()); im.pack()
    m, nt, p = mats.new('T1_MAT_Drawings'); m['key'] = 'Drawings'
    tex = nt.n('ShaderNodeTexImage'); tex.image = im
    nt.set(p.inputs['Base Color'], tex.outputs['Color']); nt.set(p.inputs['Roughness'], 0.85)
    return m


def drawings():
    AID = 'T1_PRP_Drawings'; col, root = asset(AID); m = crayon_atlas()
    names = ('House', 'Family', 'Flower', 'Tree', 'Machine', 'Hand', 'Rainbow', 'Dog', 'Smiley')
    for i, n in enumerate(names):
        b = B('Drawing_%d_%s' % (i + 1, n), cm); b.plane(30, 21, 1, 1, m, T(0, 0, 0, rx=90))
        o = b.done(col, root, wn=False); o.matrix_basis = T((i % 3 - 1) * 0.34, 0, (1 - i // 3) * 0.25 + 0.4, ry=random.uniform(-3, 3))
        if i: o['nodim'] = 1
        for nm in ('UV', 'UV_Wear'):
            uv = o.data.uv_layers.new(name=nm); cx, cy = i % 3, 2 - i // 3
            for li, (u, v) in zip(range(4), ((0, 0), (1, 0), (1, 1), (0, 1))): uv.uv[li].vector = ((cx + 0.01 + u * 0.98) / 3, (cy + 0.01 + v * 0.98) / 3)
    finish(AID, uv=None, az=-12, el=4)


def lunchbox():
    AID = 'T1_PRP_Lunchbox'; col, root = asset(AID)
    b = B('Lunchbox', cm)

    def dent(v):
        d = (V((v.x, v.z)) - V((5.5, 1.0))).length
        return V((v.x, v.y + (1.1 * max(0, 1 - d / 4.5) ** 2 if v.y < 0 else 0), v.z))
    b.soap(20, 12, 6.6, 1.3, 1, xs=(2.5, 5.5, 8), zs=(1,), mat=G('Tin'), M=T(0, 0, 3.3), warp=dent)
    b.tube([(-4.5, 0, 6.5), (-4.5, 0, 7.6), (4.5, 0, 7.6), (4.5, 0, 6.5)], 0.38, 4, 0.9, 1, mat=G('RedPlastic'))
    b.box(2.2, 0.4, 2.2, G('Steel'), T(0, -6.1, 4.6))
    b.done(col, root)
    finish(AID, az=-30, el=22)


def redpen():
    AID = 'T1_PRP_RedPen'; col, root = asset(AID)
    b = B('RedPen', cm)
    b.lathe([(0, -6.5), (0.42, -6.5), (0.46, 1.5)], 6, G('WhitePlastic'))
    b.lathe([(0.5, 1.5), (0.5, 6.1), (0.3, 6.5), (0, 6.5)], 6, G('RedPlastic'))
    b.done(col, root)
    finish(AID, az=-30, el=25)


for fn in sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ('classroom', 'screen', 'drawings', 'lunchbox', 'redpen'):
    globals()[fn]()
save()
