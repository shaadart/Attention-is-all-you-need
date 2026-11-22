"""T0 shared handcrafted props. All inputs in cm; pivots preserved for stage continuity."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import mats
G = mats.get
random.seed(4417)


def c(*a): return tuple(x * cm for x in a)


def door():
    """Architectural paneled door with wired-glass window, warm brass lever handle & frame molding."""
    AID = 'T0_PRP_Door'; col, root = asset(AID)
    arm = armature('Door_Rig', col, [('hinge', c(4.6, 0, 0), c(4.6, 0, 30), None, (0, -1, 0))], root)
    limit(arm, 'hinge', y=(-110, 110))
    b = B('Door_Frame', cm); E = G('EnamelDoor')
    for x in (2.25, 87.75): b.box(4.5, 5.2, 205, E, T(x, 0, 102.5))
    b.box(81, 5.2, 4.5, E, T(45, 0, 202.75))
    # Subtle outer architrave trim rails on both faces
    for sy in (-1, 1):
        for x in (2.25, 87.75): b.soap(5.0, 0.8, 205, 0.18, 1, mat=E, M=T(x, sy * 2.6, 102.5))
        b.soap(90.0, 0.8, 5.0, 0.18, 1, mat=E, M=T(45, sy * 2.6, 202.5))
    for z in (22, 102, 182): b.lathe([(0, 0), (0.72, 0), (0.72, 9), (0, 9)], 8, G('Brass'), T(4.6, -2.5, z - 4.5))
    b.done(col, root)

    b = B('Door_Leaf', cm); x0, x1, wx0, wx1, wz0, wz1 = 4.75, 85.25, 58, 76, 122, 177
    for (a, e, z0, z1) in ((x0, wx0, 0.6, 200.3), (wx1, x1, 0.6, 200.3), (wx0, wx1, 0.6, wz0), (wx0, wx1, wz1, 200.3)):
        b.soap(e - a, 4.0, z1 - z0, 0.12, 1, mat=E, M=T((a + e) / 2, 0, (z0 + z1) / 2))
    # Architectural raised molding frames on lower and upper-left leaf panels (real joinery look)
    for sy in (-1, 1):
        # Lower panel trim
        for (w, h, x, z) in ((64, 2.2, 45, 32), (64, 2.2, 45, 92), (2.2, 62, 14, 62), (2.2, 62, 76, 62)):
            b.soap(w, 0.7, h, 0.15, 1, mat=E, M=T(x, sy * 2.15, z))
        # Upper left panel trim
        for (w, h, x, z) in ((36, 2.0, 31, 122), (36, 2.0, 31, 177), (2.0, 57, 14, 149.5), (2.0, 57, 48, 149.5)):
            b.soap(w, 0.7, h, 0.15, 1, mat=E, M=T(x, sy * 2.15, z))
    b.paint_fn(lambda p, n: (max(0.0, 1 - p.z / 34) ** 1.6 if abs(n.y) > 0.5 else 0, 0, 0, 1))
    b.box(wx1 - wx0, 0.6, wz1 - wz0, G('WireGlass'), T((wx0 + wx1) / 2, 0, (wz0 + wz1) / 2))
    for sy in (-1, 1):
        for (w, h, x, z) in ((20.6, 1.5, 67, wz0), (20.6, 1.5, 67, wz1), (1.5, 56, wx0, 149.5), (1.5, 56, wx1, 149.5)):
            b.soap(w, 0.7, h, 0.12, 1, mat=E, M=T(x, sy * 2.2, z))
        b.box(78, 0.15, 18, G('Brass'), T(45, sy * 2.06, 10))
    bone_parent(b.done(col), arm, 'hinge')

    b = B('Door_Handle', cm)
    for sy in (-1, 1):
        b.soap(4.2, 0.55, 17.5, 0.25, 1, mat=G('Brass'), M=T(79.5, sy * 2.28, 101))
        b.cyl(1.4, 0.8, 10, 0.12, G('Brass'), T(79.5, sy * 2.4, 104, rx=sy * -90))
        b.tube([(79.5, sy * 2.5, 104), (79.5, sy * 6.3, 104), (67.5, sy * 6.3, 104)], 0.92, 8, 1.6, 3, mat=G('Brass'))
    bone_parent(b.done(col, nodim=1), arm, 'hinge')

    b = B('Door_Plate', cm); b.soap(17, 0.3, 6.5, 0.15, 1, mat=G('WhitePlastic'), M=T(31, -2.35, 160))
    bone_parent(b.done(col, nodim=1, variant='plate'), arm, 'hinge')
    t = text('Door_Plate4417', '4417', 0.036, col, G('Black'), font='mono', nodim=1, variant='plate', res=2)
    t.matrix_world = Mx(); bone_parent(t, arm, 'hinge'); t.matrix_basis = T(31 * cm, -2.53 * cm, 160 * cm, rx=90)
    pose(arm, {'hinge': (0, 0, 0)}, 1); pose(arm, {'hinge': (0, -20, 0)}, 20); pose(arm, {'hinge': (0, -95, 0)}, 60)
    finish(AID, az=-28)


def chair():
    AID = 'T0_PRP_Chair'; col, root = asset(AID)
    b = B('Chair_Frame', cm)
    for sx in (-1, 1):
        x = sx * 17.4
        b.tube([(x, -17.5, 0.9), (x, -17.5, 36.2), (x, 14.5, 36.2), (x, 18.3, 67)], 1.1, 8, 3.5, 2, mat=G('Enamel'))
        b.tube([(x, 12.5, 35.6), (x, 18.4, 0.9)], 1.1, 8, caps=(0, 1), mat=G('Enamel'))
        for y in (-17.5, 18.4): b.lathe([(0, 0), (1.35, 0), (1.35, 1.9), (0, 1.9)], 8, G('Rubber'), T(x, y, 0))
    for y in (-13, 11.5): b.tube([(-17.4, y, 35.6), (17.4, y, 35.6)], 0.9, 8, caps=(0, 0), mat=G('Enamel'))
    b.done(col, root)
    b = B('Chair_Seat', cm)
    b.soap(38, 35.5, 1.2, (3.5, 3.5, 0.45), 1, xs=(-9, 0, 9), ys=(-8, 0, 8), mat=G('Ply'), M=T(0, -1.75, 37.4),
           warp=lambda v: V((v.x, v.y, v.z - 0.9 * (1 - (v.x / 19) ** 2) * (1 - (v.y / 17.75) ** 2))))
    b.done(col, root, grain=1.0)
    b = B('Chair_Back', cm)
    f = b.soap(38, 1.2, 15, (3.5, 0.45, 3.5), 1, xs=(-3.75, 3.75), zs=(0.5, 3.5), mat=G('Ply'))
    rect = lambda p: abs(p.x) < 3.75 and 0.5 < p.z < 3.5
    b.hole(b.pick(f, lambda p, n: n.y < -0.9 and rect(p)), b.pick(f, lambda p, n: n.y > 0.9 and rect(p)), 1.2)
    b.xform(T(0, 17.6, 60.3, rx=-7))
    b.done(col, root, grain=1.0)
    finish(AID, az=-35, el=14)


def desk():
    AID = 'T0_PRP_Desk'; col, root = asset(AID)
    arm = armature('Desk_Rig', col, [('lid', c(0, 22.5, 62.4), c(0, -22.5, 62.4), None, (0, 0, 1))], root)
    limit(arm, 'lid', x=(0, 70))
    b = B('Desk_Body', cm); P = G('PlyDesk')
    b.box(56, 41, 1.0, P, T(0, 0, 51.9))
    for (w, d, x, y) in ((56, 1.2, 0, -19.9), (56, 1.2, 0, 19.9), (1.2, 38.6, -27.4, 0), (1.2, 38.6, 27.4, 0)):
        b.soap(w, d, 10, 0.12, 1, mat=P, M=T(x, y, 57.4))
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.tube([(sx * 26, sy * 18.5, 51.4), (sx * 28.6, sy * 21.0, 0.9)], 1.1, 8, caps=(0, 1), mat=G('Enamel'))
            b.lathe([(0, 0), (1.35, 0), (1.35, 1.9), (0, 1.9)], 8, G('Rubber'), T(sx * 28.6, sy * 21.0, 0))
        b.tube([(sx * 28.0, -20.4, 12), (sx * 28.0, 20.4, 12)], 0.9, 8, caps=(0, 0), mat=G('Enamel'))
    b.tube([(-28.0, 18, 12), (28.0, 18, 12)], 0.9, 8, caps=(0, 0), mat=G('Enamel'))
    b.done(col, root, grain=1.0)
    b = B('Desk_Lid', cm)
    f = b.soap(60, 45, 1.6, (1.4, 1.4, 0.35), 1, xs=(-22, -12, 0, 12, 22), ys=(-14, -5, 4, 15.5, 17.5), mat=P, M=T(0, 0, 63.2))
    b.recess(b.pick(f, lambda p, n: n.z > 0.9 and abs(p.x) < 12 and 15.5 < p.y < 17.5), 0.55)
    b.paint_fn(lambda p, n: (random.random() ** 2.5 if n.z > 0.5 else 0, 0, 0, 1))
    bone_parent(b.done(col, grain=1.0), arm, 'lid')
    pose(arm, {'lid': (0, 0, 0)}, 1); pose(arm, {'lid': (38, 0, 0)}, 20); pose(arm, {'lid': (70, 0, 0)}, 60)
    finish(AID, az=-32, el=18)


def avcart():
    AID = 'T0_PRP_AVCart'; col, root = asset(AID)
    b = B('AVCart_Frame', cm); S = G('Pressed')
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.box(2.5, 2.5, 99 if sx < 0 else 101, S, T(sx * 28.75, sy * 21.25, 58.5 if sx < 0 else 59.5))
    b.tube([(28.75, -21.25, 108.9), (28.75, 21.25, 108.9)], 1.1, 8, mat=G('Brass'))
    for z in (49, 105):
        b.soap(60, 45, 1.4, 0.3, 1, mat=S, M=T(0, 0, z))
        for (w, d, x, y) in ((55, 0.5, 0, -22.2), (55, 0.5, 0, 22.2), (0.5, 40, -29.7, 0), (0.5, 40, 29.7, 0)):
            b.box(w, d, 2.2, S, T(x, y, z + 1.6))
    b.done(col, root)
    for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        b = B('AVCart_Castor%d' % (i + 1), cm)
        b.lathe([(0, -1.2), (3.2, -1.2), (4.0, -0.7), (4.0, 0.7), (3.2, 1.2), (0, 1.2)], 10, G('Rubber'), T(0, 0.8, 4, ry=90))
        for s in (-1, 1): b.box(0.3, 4, 6.5, G('Steel'), T(s * 1.5, 0.4, 6.2))
        b.box(3.4, 3.4, 0.6, G('Steel'), T(0, 0, 9.2))
        o = b.done(col, root); o.matrix_basis = T(sx * 25 * cm, sy * 17.6 * cm, 0, rz=(63 if i == 2 else (0, 8, 0, -5)[i]))
    finish(AID, az=-35, el=14)


def projector():
    AID = 'T0_PRP_SlideProjector'; col, root = asset(AID)
    arm = armature('Projector_Rig', col, [('drum', c(0, 3, 9.8), c(0, 3, 16), None, (0, -1, 0))], root)
    limit(arm, 'drum', y=(-360, 360))
    b = B('Projector_Body', cm); W = G('WarmGrey')
    b.soap(30, 22, 9, (1.6, 1.6, 1.0), 2, xs=(-9, 9), zs=(-2.2, 2.2), mat=W, M=T(0, 3, 5.3))
    for s in (-1, 1):
        for i in range(7): b.box(0.3, 1.0, 5.2, G('Black'), T(s * 15.02, -3 + i * 2.0, 5.3))
    b.lathe([(0, 0), (4.2, 0), (4.2, 1.5), (3.4, 1.8), (3.4, 5.2), (3.7, 5.4), (3.7, 6.0), (3.0, 6.0), (2.8, 5.0), (0, 5.0)], 18, G('Steel'), T(0, -8, 5.6, rx=90))
    b.lathe([(3.55, 2.4), (3.55, 3.4), (3.42, 3.4), (3.42, 2.4)], 18, G('Brass'), T(0, -8, 5.6, rx=90))
    b.lathe([(0, 0), (2.8, 0), (0, 0.6)], 16, G('Lens'), T(0, -12.9, 5.6, rx=90))
    for sx in (-1, 1):
        for y in (-5.5, 11.5): b.lathe([(0, 0), (1.3, 0), (1.3, 0.8), (0, 0.8)], 8, G('Rubber'), T(sx * 12, y, 0))
    for i, k in enumerate(('LedAmber', 'Black', 'Black')): b.lathe([(0, 0), (0.6, 0), (0.6, 0.35), (0, 0.35)], 8, G(k), T(-11 + i * 2, 12.3, 9.8))
    b.lathe([(0, 0), (1.3, 0), (1.3, 1.6), (0, 1.6)], 10, G('Brass'), T(11.5, -6.5, 5.6, rx=90))
    b.lathe([(0, 0), (1.2, 0), (1.2, 0.6), (0.6, 0.6), (0.6, 0.1), (0, 0.1)], 8, G('Black'), T(-10, 14, 3.5, rx=-90))
    b.done(col, root)
    b = B('Projector_Drum', cm)
    b.lathe([(3.2, 9.85), (11.4, 9.85), (11.8, 10.3), (11.8, 14.0), (11.3, 14.5), (10.2, 14.5), (10.0, 13.6), (4.6, 13.6), (4.4, 14.5), (3.2, 14.5)], 20, W, T(0, 3, 0))
    b.lathe([(0, 9.85), (3.0, 9.85), (3.0, 15.2), (2.2, 16.0), (0, 16.0)], 12, G('Brass'), T(0, 3, 0))
    for i in range(12):
        a = 2 * pi * i / 12
        b.box(0.35, 5.2, 0.9, G('Black'), T(7.3 * sin(a), 3 + 7.3 * cos(a), 13.5, rz=-math.degrees(a)))
    bone_parent(b.done(col), arm, 'drum')
    # Cozy pleated warm-linen shade variant (for repurposed nostalgic lamp look)
    b = B('Projector_PaperShade', cm)
    nseg = 36; r0, r1, z0, z1 = 13.5, 7.6, 16.5, 32.5
    vs = []; fs = []
    for k, (rr, zz) in enumerate(((r0, z0), (r1, z1))):
        for i in range(nseg):
            a = 2 * pi * i / nseg; rp = rr + (0.55 if i % 2 == 0 else -0.55)
            vs.append((rp * cos(a), 3 + rp * sin(a), zz))
    for i in range(nseg):
        i2 = (i + 1) % nseg; fs.append((i, i2, nseg + i2, nseg + i))
    b._add(vs, fs, G('PleatedShade'), smooth=False)
    for rr, zz in ((r0, z0), (r1, z1)):
        b.tube([(rr * cos(2 * pi * i / 24), 3 + rr * sin(2 * pi * i / 24), zz) for i in range(24)], 0.22, 6, mat=G('Brass'), closed=True, up=(0, 0, 1))
    b.sphere(2.2, 10, 5, G('Lamp'), T(0, 3, 23))
    b.done(col, root, wn=False, variant='shade', nodim=1)
    pose(arm, {'drum': (0, 0, 0)}, 1); pose(arm, {'drum': (0, 30, 0)}, 20)
    finish(AID, az=-38, el=22)


def flower():
    """Delicate 11-petal chamomile white daisy with slender arched petals & warm golden dome."""
    AID = 'T0_PRP_Flower'; col, root = asset(AID)

    def make(tag, ox, bend, variant=None):
        P = [V((ox + 0.30 * sin(z / 4.8), 0, z)) for z in (0, 5.5, 11, 16.5)]
        arm = armature('Flower%s_Rig' % tag, col, [('stem.0%d' % (i + 1), c(*P[i]), c(*P[i + 1]), 'stem.0%d' % i if i else None, (0, -1, 0)) for i in range(3)], root)
        for i in (1, 2, 3): limit(arm, 'stem.0%d' % i, x=(-90, 90), z=(-30, 30))
        b = B('Flower%s_Stem' % tag, cm); zs = [i * 16.5 / 12 for i in range(13)]
        f = b.tube([(ox + 0.30 * sin(z / 4.8), 0, z) for z in zs], 0.16, 6, mat=G('Stem'), rs=[0.19 - 0.004 * z for z in zs])

        def w(co):
            t = co.z / 5.5; d = {}
            for i in range(3): d['stem.0%d' % (i + 1)] = max(0.0, 1 - abs(t - (i + 0.5)) / 1.0) if 0 < i < 2 else (min(1, max(0, 1.5 - t)) if i == 0 else min(1, max(0, t - 1.5)))
            s = sum(d.values()); return {k: v / s for k, v in d.items()}
        b.weight(f, w)
        st = b.done(col, root, wn=False); m = st.modifiers.new('Armature', 'ARMATURE'); m.object = arm
        b = B('Flower%s_Bloom' % tag, cm); top = P[3]
        np_ = 11
        for i in range(np_):
            a = 2 * pi * i / np_ + 0.18; lift_v = 0.08 * sin(i * 2.1); vs = []
            for r in range(5):
                t = r / 4; rad_ = 0.36 + 1.92 * t ** 0.88
                up = 0.15 + 1.15 * t * (1 - 0.55 * t) + lift_v * t
                wd = 0.44 * sin(pi * (0.10 + 0.85 * t)) ** 0.72
                for s in (-1, 0, 1):
                    rr = rad_ - 0.08 * (1 - s * s) * t
                    vs.append((top.x + rr * cos(a) - s * wd * sin(a), rr * sin(a) + s * wd * cos(a), top.z - 0.55 + up + (0.16 * (1 - s * s) * (1 - t))))
            b._add(vs, [(r * 3 + s, r * 3 + s + 1, r * 3 + s + 4, r * 3 + s + 3) for r in range(4) for s in range(2)], G('PetalBruised' if variant else 'Petal'), recalc=False)
        b.sphere(0.55, 10, 5, G('Pollen'), T(top.x, 0, top.z - 0.32), 0.55)
        b.lathe([(0.16, -1.1), (0.48, -0.45), (0.56, 0.0)], 8, G('Stem'), T(top.x, 0, top.z - 0.45))
        bl = b.done(col, wn=False, angle=80); bone_parent(bl, arm, 'stem.03')
        b = B('Flower%s_Leaves' % tag, cm)
        for (z, a, ln) in ((4.0, 0.5, 3.8), (7.4, 3.5, 3.3), (10.2, 1.9, 2.5)):
            vs = []
            for r in range(4):
                t = r / 3; wd = 0.62 * sin(pi * min(t * 1.08 + 0.05, 1)); o = V((cos(a), sin(a), 0)); sd = V((-sin(a), cos(a), 0))
                cpt = V((ox + 0.30 * sin(z / 4.8), 0, z)) + o * (ln * t * 0.72) + V((0, 0, ln * t * 0.68 * (1 - 0.65 * t)))
                vs += [tuple(cpt - sd * wd + V((0, 0, 0.14))), tuple(cpt), tuple(cpt + sd * wd + V((0, 0, 0.14)))]
            b._add(vs, [(r * 3 + s, r * 3 + s + 1, r * 3 + s + 4, r * 3 + s + 3) for r in range(3) for s in range(2)], G('PlantLeaf'), recalc=False)
        lv = b.done(col, wn=False, angle=80); bone_parent(lv, arm, 'stem.01')
        obs = [st, bl, lv]
        if bend: pose(arm, {'stem.02': (bend[0], 0, 0), 'stem.03': (bend[1], 0, 8)})
        if variant:
            for o in obs + [arm]: o['variant'] = variant
            for o in obs: o['nodim'] = 1
        return arm

    arm = make('', 0, None)
    make('Broken', 9, (78, 42), 'broken')
    b = B('FlowerBroken_Petals', cm)
    for (x, y, a) in ((11.5, -2.2, 0.4), (13.0, 0.8, 2.2), (10.4, 1.8, 1.1)):
        vs = [(x + 0.85 * cos(a + k * pi / 2) * (1.0 if k % 2 == 0 else 0.48), y + 0.85 * sin(a + k * pi / 2) * (1.0 if k % 2 == 0 else 0.48), 0.05 + 0.08 * (k % 2)) for k in range(4)]
        b._add(vs, [(0, 1, 2, 3)], G('PetalBruised'), recalc=False)
    b.done(col, root, wn=False, variant='broken', nodim=1)
    pose(arm, {'stem.02': (0, 0, 0), 'stem.03': (0, 0, 0)}, 1); pose(arm, {'stem.02': (10, 0, 0), 'stem.03': (8, 0, 0)}, 20)
    pose(arm, {'stem.02': (25, 0, 0), 'stem.03': (12, 0, 0)}, 40); pose(arm, {'stem.02': (78, 0, 0), 'stem.03': (42, 0, 0)}, 60)
    arm['poses'] = '1 intact | 40 stem bends at 55% closure | 60 snapped at 70%'
    finish(AID, az=-20, el=8)


def star_mesh(b, r=1.02, M=None, mat=None):
    vs = [(0, 0, 0.05)] + [((r if i % 2 == 0 else r * 0.42) * sin(pi * i / 5), (r if i % 2 == 0 else r * 0.42) * cos(pi * i / 5) - 0.08, 0) for i in range(10)]
    return b._add(vs, [(0, 1 + i, 1 + (i + 1) % 10) for i in range(10)], mat or G('Foil'), M, smooth=False, recalc=False)


def goldstar():
    AID = 'T0_PRP_GoldStar'; col, root = asset(AID)
    b = B('GoldStar', cm); star_mesh(b); b.done(col, root, wn=False)
    finish(AID, az=-10, el=40)


def banner():
    """Handmade paper/cloth GOOD JOB! banner using custom Crayon font — cleanly offset so letters never clip."""
    AID = 'T0_PRP_Banner'; col, root = asset(AID)
    t = text('tmp_txt', 'GOOD JOB!', 0.185, col, font='crayon', res=2); t.data.update()
    b = B('Banner', cm); nx, nz = 18, 6
    vs = [(-80 + 160 * i / nx + (random.uniform(-0.35, 0.35) if i in (0, nx) else 0), 0.0,
           -30 * j / nz + (random.uniform(-0.4, 0.2) if j == nz else 0))
          for j in range(nz + 1) for i in range(nx + 1)]
    b._add(vs, [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i)
                for j in range(nz) for i in range(nx)], G('Paper'), recalc=False)
    # Offset letters cleanly 0.35 cm in front of the cloth so wave displacement NEVER clips them
    tv = [(v.co.x * 100, -0.35, v.co.y * 100 - 15.2) for v in t.data.vertices]
    b._add(tv, [tuple(p.vertices) for p in t.data.polygons], G('PaperRed'), recalc=False)
    bpy.data.objects.remove(t)
    # Subtle brass corner tacks
    for sx in (-76.5, 76.5):
        b.cyl(0.65, 0.35, 8, 0.08, G('Brass'), T(sx, -0.25, -2.5, rx=90))
    o = b.done(col, root, wn=False, angle=80)
    o.shape_key_add(name='Basis', from_mix=False)
    base = [v.co.copy() for v in o.data.vertices]

    def rolled(p):
        u = -p.z * 100; a = u / 1.5; r = 1.5 - 0.03 * u
        return V((p.x, p.y + (-r * sin(a)) * cm, (-1.5 + r * cos(a)) * cm))

    def dropped(p):
        s = max(0.0, -p.z / 0.30)
        # Preserve local front offset `p.y` cleanly relative to the wavy sheet
        return V((p.x, p.y - (0.75 * sin(p.x * 6.5) * s + 1.2 * s * s) * cm, p.z + 0.3 * cm * s * sin(p.x * 10)))

    for k, fn in (('rolled', rolled), ('dropped', dropped)):
        sk = o.shape_key_add(name=k, from_mix=False); sk.value = 0
        for i, p in enumerate(base): sk.data[i].co = fn(p)
    kb = o.data.shape_keys.key_blocks
    for fr, (r, d) in ((1, (0, 0)), (20, (0, 1)), (40, (1, 0)), (52, (0, 1)), (60, (0, 1))):
        kb['rolled'].value = r; kb['dropped'].value = d
        kb['rolled'].keyframe_insert('value', frame=fr); kb['dropped'].keyframe_insert('value', frame=fr)
    o['poses'] = '1 pinned flat | 40 rolled | 52 dropped (12-frame drop)'
    finish(AID, az=-18, el=6)


def laptop():
    """Warm champagne-cream vintage 4:3 clamshell laptop — tactile & approachable, not harsh tech."""
    AID = 'T0_PRP_Laptop'; col, root = asset(AID)
    arm = armature('Laptop_Rig', col, [('lid', c(0, 0, 0), c(0, -26, 0), None, (0, 0, 1))], root)
    limit(arm, 'lid', x=(0, 135))
    S = G('LaptopShell')
    b = B('Laptop_Base', cm)
    f = b.soap(32, 26, 1.6, (1.3, 1.3, 0.42), 2, xs=(-13.2, 13.2), ys=(-6.1, 9.3), mat=S, M=T(0, -13, -0.8))
    b.recess(b.pick(f, lambda p, n: n.z > 0.9 and abs(p.x) < 13.2 and -19.1 < p.y < -3.7), 0.28, G('Black'))
    for r in range(5):
        for k in range(12):
            if r == 2 and k >= 10: continue
            b.soap(1.82, 1.82, 0.26, 0.14, 1, mat=G('Key'), M=T(-12.1 + k * 2.2, -4.9 - r * 2.2, -0.14))
    b.soap(4.02, 1.82, 0.26, 0.14, 1, mat=G('KeyWorn'), M=T(11.0, -9.3, -0.14))
    b.soap(11, 1.82, 0.26, 0.14, 1, mat=G('Key'), M=T(-1.1, -15.9, -0.14))
    for x in (-10.4, -8.2, 6.0, 8.2, 10.4, 12.1): b.soap(1.82, 1.82, 0.26, 0.14, 1, mat=G('Key'), M=T(x, -15.9, -0.14))
    for x in (-11, 11): b.lathe([(0, 0), (0.62, 0), (0.62, 5), (0, 5)], 8, G('Brass'), T(x - 2.5, 0.05, 0.0, ry=90))
    b.lathe([(0, 0), (0.24, 0), (0.24, 0.08), (0, 0.08)], 6, G('LedAmber'), T(-14, -23.5, 0.0))
    b.done(col, root)
    b = B('Laptop_Lid', cm)
    f = b.soap(32, 26, 1.4, (1.3, 1.3, 0.40), 2, xs=(-12, 12), ys=(-9, 9), mat=S, M=T(0, -13, 0.7))
    b.recess(b.pick(f, lambda p, n: n.z < -0.9 and abs(p.x) < 12 and abs(p.y + 13) < 9), 0.22, G('Screen'))
    lid = b.done(col, on=1.0); bone_parent(lid, arm, 'lid')
    pose(arm, {'lid': (0, 0, 0)}, 1); pose(arm, {'lid': (104, 0, 0)}, 20)
    finish(AID, az=-28, el=18)


def tile():
    """Smoked-glass inlaid floor tile in a thin burnished-brass frame (luxury club floor, not neon squares)."""
    AID = 'T0_PRP_FloorTile'; col, root = asset(AID)
    b = B('FloorTile', cm)
    # Recessed brass perimeter frame (outer 60 x 60 x 4 cm)
    for (w, d, x, y) in ((60, 1.4, 0, -29.3), (60, 1.4, 0, 29.3), (1.4, 57.2, -29.3, 0), (1.4, 57.2, 29.3, 0)):
        b.box(w, d, 4.0, G('TileFrame'), T(x, y, 0))
    # Smoked reflective glass luminous panel sitting cleanly flush inside brass bezel
    b.soap(57.2, 57.2, 3.85, 0.25, 1, mat=G('Tile'), M=T(0, 0, 0.02))
    b.done(col, root, wn=False, glow=3.2, tint=hexc(PAL['II']['amber'])[:3])
    finish(AID, az=-30, el=28)


def dust():
    AID = 'T0_FX_Dust'; col, root = asset(AID)
    b = B('Dust_Motes', 1.0)
    for i in range(280):
        p = V((random.uniform(-.5, .5), random.uniform(-.5, .5), random.uniform(0, 1))); s = random.uniform(0.0005, 0.0013)
        q = Euler((random.uniform(0, 6.3), random.uniform(0, 6.3), 0)).to_matrix()
        b._add([p + q @ V((s, 0, 0)), p + q @ V((-s * .5, s * .87, 0)), p + q @ V((-s * .5, -s * .87, 0))], [(0, 1, 2)], G('Mote'), smooth=False, recalc=False)
    dm = b.done(col, root, wn=False, density=280); dm.visible_shadow = False
    b = B('Dust_Haze', 1.0); b.box(1, 1, 1, G('Haze'), T(0, 0, 0.5)); b.done(col, root, wn=False, variant='haze')
    light('Dust_TestBeam', col, 'SPOT', 60, look_at((-0.9, -0.2, 1.1), (0.3, 0, 0.35)), size=0.01, spot=18, blend=0.2, parent=root, K=4800)
    finish(AID, uv=None, az=-10, el=10)


for fn in sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ('door', 'chair', 'desk', 'avcart', 'projector', 'flower', 'goldstar', 'banner', 'laptop', 'tile', 'dust'):
    globals()[fn]()
save()
