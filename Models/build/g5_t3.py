"""Track III: aftermath props, plus the monitoring kit asked for in the 2026-11-15 brief. cm."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import mats
G = mats.get
random.seed(1204)
RACK_Z0, RACK_PITCH = 8.0, 15.6


def adultchair():
    AID = 'T3_PRP_AdultChair'; col, root = asset(AID); Wd = G('DarkWood')
    b = B('AdultChair', cm)
    for sx in (-1, 1):
        b.soap(4, 4, 44, 0.5, 1, mat=Wd, M=T(sx * 20.5, -22, 22))
        b.soap(4, 4, 85, 0.5, 1, mat=Wd, M=T(sx * 20.5, 22, 42.5))
    b.soap(45, 46, 3, 0.8, 1, mat=Wd, M=T(0, 0, 45.5))
    for z in (60, 71): b.box(37, 1.8, 6, Wd, T(0, 22, z))
    b.box(45, 2.6, 7, Wd, T(0, 22, 81.5))
    b.done(col, root, age=2, age_lock=2)       # 1,204 days of dust on the seat
    b = B('AdultChair_Cushion', cm)
    b.soap(40, 40, 6, (7, 7, 2.9), 2, mat=G('Teal'), M=T(0, -1, 50))
    b.done(col, root)                          # none on the cushion: it has never been sat on, only kept
    finish(AID, az=-34, el=14)


def dressing():
    AID = 'T3_PRP_Dressing'; col, root = asset(AID)

    def put(b, x, y, z=0, **kw):
        o = b.done(col, root, **kw); o.matrix_basis = Mx.Translation((x, y, z)); return o
    b = B('Dressing_Rug', cm)
    b.soap(160, 110, 1.0, 0.4, 1, mat=G('Rug'), M=T(0, 0, 0.5))
    for (w, d, x, y) in ((140, 3, 0, -45), (140, 3, 0, 45), (3, 93, -70, 0), (3, 93, 70, 0)): b.box(w, d, 0.1, G('RugPaper'), T(x, y, 1.03))
    put(b, 0, 0)
    for i, m in enumerate(('Ceramic', 'BookTeal')):
        b = B('Dressing_Cup_%s' % 'AB'[i], cm)
        b.lathe([(0, 0), (3.0, 0), (3.9, 0.5), (4.1, 8.3), (4.0, 8.5), (3.7, 8.3), (3.5, 1.0), (0, 0.8)], 12, G(m))
        b.tube([(3.9, 0, 6.6), (6.2, 0, 6.2), (6.2, 0, 2.8), (3.8, 0, 2.2)], 0.45, 5, 1.0, 2, caps=(0, 0), mat=G(m))
        put(b, -0.25 + i * 0.2, -0.35, 0.011)
    for i in range(5):
        b = B('Dressing_Tin_%d' % (i + 1), cm)
        b.lathe([(0, 0), (4.3, 0), (4.4, 0.4), (4.4, 9.6), (4.6, 10), (4.2, 10), (4.1, 0.6), (0, 0.6)], 10, G('TinTeal'))
        b.lathe([(0, 8.3), (4.1, 8.1)], 10, G('Soil'))
        put(b, -0.5 + i * 0.25, 0.3, 0.011)
    b = B('Dressing_Books', cm); n = 0   # 40 books on the 12 shelves of T2_PRP_Rack12; gaps let the standby strips show
    per = [4, 3, 4, 3, 3, 4, 3, 4, 3, 3, 3, 3]
    for i, k in enumerate(per):
        z = RACK_Z0 + i * RACK_PITCH + 1.2; x = random.uniform(-24, -14)
        for j in range(k):
            w = random.uniform(2.0, 4.6); h = random.uniform(9.5, 13.4); d = random.uniform(13, 18.5); lean = random.choice((0, 0, 0, 9)) if j == k - 1 else 0
            m = G(random.choice(('BookTeal', 'BookTeal', 'BookPaper', 'BookGrey')))
            b.box(w, d, h, m, T(x + w / 2, -21 + d / 2, z + h / 2, ry=lean))
            b.box(w - 0.5, d - 0.6, 0.1, G('Paper'), T(x + w / 2, -21 + d / 2 + 0.2, z + h + 0.02, ry=lean))
            x += w + (random.uniform(4, 9) if j % 2 == 1 else 0.15); n += 1
    assert n == 40
    put(b, 1.3, 0.3)
    b = B('Dressing_Frame', cm)
    for (w, h, x, z) in ((36, 3, 0, 12), (36, 3, 0, -12), (3, 21, -16.5, 0), (3, 21, 16.5, 0)): b.box(w, 1.8, h, G('DarkWood'), T(x, 0, z))
    b.box(30, 0.3, 21, G('Paper'), T(0, 0.5, 0))
    fr = put(b, -0.4, 0.75, 0.2)
    sm = place_obj('Drawing_9_Smiley', col, None, 'Dressing_FrameSmiley'); sm.parent = fr; sm.matrix_basis = T(0, 0.0015, 0); sm['nodim'] = 1
    b = B('Dressing_WedgeBook', cm)
    b.soap(14, 20, 3.2, 0.3, 1, mat=G('BookGrey'), M=T(0, 0, 1.6)); b.box(13.4, 19.4, 2.4, G('Paper'), T(0.5, 0, 1.6))
    put(b, 0.55, -0.4, 0.011)
    for o in asset_meshes(AID): o['age'] = 2
    finish(AID, az=-30, el=24)


def cable():
    AID = 'T3_PRP_Cable'; col, root = asset(AID)
    P = [V(p) for p in SPEC['stage']['cable_world_m']]
    b = B('Cable', 1.0); b.tube([p - P[0] for p in P], 0.006, 5, 0.07, 2, mat=G('Cable'))
    b.lathe([(0, 0), (0.011, 0), (0.011, 0.03), (0, 0.03)], 6, G('Rubber'), look_at((0, 0, 0), P[0] - P[1]) @ T(0, 0, -0.03))
    o = b.done(col, root, wn=False)
    o['length_m'] = round(sum((a - e).length for a, e in zip(P, P[1:])), 2)
    finish(AID, uv=None, az=-30, el=30)


def monitoring():
    AID = 'T3_PRP_Monitoring'; col, root = asset(AID); Wp = G('WhitePlastic')

    def put(b, x, y, z=0, **kw):
        o = b.done(col, root, **kw); o.matrix_basis = Mx.Translation((x, y, z)); return o
    b = B('Mon_CCTV', cm)   # looks down -Z (use look_at); bracket rises along +Y to the ceiling plate
    b.soap(7.5, 7.5, 17, (1.6, 1.6, 1.2), 2, mat=Wp, M=T(0, 0, 0))
    b.box(9, 0.6, 20, Wp, T(0, 4.0, -1.5))                                             # sun hood
    b.lathe([(0, 0), (2.9, 0), (2.9, 0.8), (2.2, 0.8), (2.0, 0.2), (0, 0.2)], 12, G('Black'), T(0, 0, -8.5, rx=180))
    b.lathe([(0, 0), (1.9, 0), (0, 0.5)], 12, G('Lens'), T(0, 0, -8.6, rx=180))
    b.lathe([(0, 0), (0.35, 0), (0.35, 0.15), (0, 0.15)], 6, G('LedRed'), T(2.6, 2.6, -8.55, rx=180))
    b.tube([(0, 3.7, 4), (0, 9, 4), (0, 13, 7)], 1.0, 6, 1.5, 3, caps=(0, 0), mat=Wp)
    b.lathe([(0, 0), (4.2, 0), (4.2, 1.2), (0, 1.2)], 10, Wp, T(0, 13.5, 7.5, rx=-60))
    b.tube([(0, 2.5, 8.5), (0, 6, 12), (0, 13, 9)], 0.35, 5, 2, 3, caps=(0, 0), mat=G('Cable'))
    put(b, -0.5, 0, 0.3)
    b = B('Mon_Monitor', cm)
    f = b.soap(36, 30, 29, (2.2, 2.2, 2.2), 2, xs=(-15, 15), zs=(-11.2, 11.2), mat=G('LaptopShell'), M=T(0, 0, 14.5))
    b.recess(b.pick(f, lambda p, n: n.y < -0.9 and abs(p.x) < 15 and abs(p.z - 14.5) < 11.2), 1.2, G('Feed'))
    b.lathe([(0, 0), (0.4, 0), (0.4, 0.2), (0, 0.2)], 6, G('LedRed'), T(15.5, -15.02, 2.2, rx=90))
    put(b, 0.0, 0, 0)
    b = B('Mon_Tray', cm)   # 1 m of cable ladder with its load
    for sy in (-1, 1): b.box(100, 0.4, 5, G('Pressed'), T(0, sy * 10, 2.5))
    for i in range(5): b.box(1.6, 20, 0.5, G('Pressed'), T(-40 + i * 20, 0, 0.3))
    for k, (y, r, m) in enumerate(((-7, 0.9, 'Cable'), (-4.6, 0.7, 'CableGrey'), (-2.2, 1.1, 'Cable'), (0.8, 0.6, 'CableTeal'), (3.0, 0.9, 'CableGrey'), (5.6, 0.7, 'Cable'), (7.6, 0.5, 'CableTeal'))):
        b.tube([(-50, y, 0.6 + r), (-17, y + 0.5 * sin(k), 0.6 + r), (17, y - 0.5 * cos(k), 0.6 + r), (50, y, 0.6 + r)], r, 5, 6, 1, caps=(0, 0), mat=G(m))
    put(b, 0.3, 0.5, 0.2)
    b = B('Mon_JunctionBox', cm)
    b.soap(20, 8, 28, 0.6, 1, mat=G('Pressed'), M=T(0, 0, 14))
    for i, m in enumerate(('LedGreen', 'LedGreen', 'LedAmber', 'LedRed')): b.box(1, 0.3, 1, G(m), T(-6 + i * 2.2, -4.1, 22))
    b.box(14, 0.3, 8, G('Black'), T(0, -4.05, 10))
    b.tube([(0, 0, 28), (0, 0, 40)], 1.6, 6, caps=(0, 0), mat=G('Steel'))
    put(b, 0.75, 0, 0)
    finish(AID, az=-25, el=14)


for fn in sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ('adultchair', 'dressing', 'cable', 'monitoring'):
    globals()[fn]()
save()
