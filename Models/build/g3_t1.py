"""Track I: Cozy pastel botanical/PCB classroom (3-image palette: airy sky-mist, celadon lotus-leaf mint,
blush lotus pink, periwinkle/electric cobalt, orchid-magenta hidden PCB layer, warm honey-sepia oak)
dressed with detailed short & big hidden Easter eggs, viewed under stark interrogatory lighting.
100% compatible with _video/track1/build_track1_blend.py. cm."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import mats
import numpy as np
G = mats.get
random.seed(1204)
L = LAY['class']


def _framed_poster(col, root, name, pos_cm, rot_z, w_cm, h_cm, art_mat, frame_mat):
    """Build a crisp honey-oak wall frame + preserved-UV artwork quad (coords in cm)."""
    b = B(name + '_Frame', cm)
    fw = 2.6
    for w_, h_, x_, z_ in (
        (w_cm + fw * 2, fw, 0, h_cm * 0.5 + fw * 0.5),
        (w_cm + fw * 2, fw, 0, -h_cm * 0.5 - fw * 0.5),
        (fw, h_cm, -w_cm * 0.5 - fw * 0.5, 0),
        (fw, h_cm, w_cm * 0.5 + fw * 0.5, 0),
    ):
        b.soap(w_, 2.2, h_, 0.35, 1, mat=frame_mat, M=T(x_, 0, z_))
    b.box(w_cm, 0.5, h_cm, G('CreamTrimI'), T(0, 0.6, 0))
    fr = b.done(col, root, grain=1.0)
    fr.matrix_basis = T(pos_cm[0] * cm, pos_cm[1] * cm, pos_cm[2] * cm, rz=rot_z)
    M_art = fr.matrix_basis @ T(0.0, -0.55 * cm, 0.0)
    uv_quad(name + '_Art', col, w_cm * cm, h_cm * cm, art_mat, M=M_art, parent=root)


def _potted_plant(b, x, y, z, pot_mat, bloom_mat, scale=1.0, seed=1):
    """Glazed pastel ceramic sill pot with leafy sprigs & delicate lotus/daisy petals (cm)."""
    rng = random.Random(seed)
    s = scale
    b.lathe([(0, 0), (3.4 * s, 0), (4.4 * s, 7.6 * s), (4.7 * s, 8.6 * s), (3.9 * s, 8.6 * s), (3.4 * s, 1.0 * s), (0, 1.0 * s)],
            12, pot_mat, T(x, y, z))
    b.cyl(3.8 * s, 0.8 * s, 10, 0.15, G('Soil'), T(x, y, z + 7.2 * s))
    # Lush mint-sage leaves fanning cleanly around rim
    for k in range(7):
        a = 2 * pi * k / 7 + rng.uniform(-0.2, 0.2)
        r_ = (2.6 + rng.uniform(0.4, 2.2)) * s
        b.sphere(1.8 * s, 7, 4, G('PlantLeaf'),
                 T(x + r_ * cos(a), y + r_ * sin(a), z + (9.2 + rng.uniform(0, 2.4)) * s, rz=math.degrees(a))
                 @ Mx.Diagonal((1.4, 0.75, 0.35, 1)))
    # Two slender stems topped with miniature pastel lotus/daisy blooms
    for dx, dy, h_ in ((-1.0 * s, 0.4 * s, 14.5 * s), (1.4 * s, -0.6 * s, 11.8 * s)):
        b.tube([(x + dx * 0.4, y + dy * 0.4, z + 7.8 * s), (x + dx, y + dy, z + h_)], 0.16 * s, 5, mat=G('Stem'))
        for p in range(6):
            pa = 2 * pi * p / 6
            b.sphere(0.95 * s, 6, 4, bloom_mat,
                     T(x + dx + 1.15 * s * cos(pa), y + dy + 1.15 * s * sin(pa), z + h_ + 0.3 * s)
                     @ Mx.Diagonal((1.1, 0.65, 0.45, 1)))
        b.sphere(0.55 * s, 6, 4, G('T1_PollenGold'), T(x + dx, y + dy, z + h_ + 0.4 * s))


def _origami_crane(b, x, y, z, rz_deg, mat, s=1.0):
    """Tiny stylized folded origami crane/lotus bird (cm)."""
    M = T(x, y, z, rz=rz_deg)
    b.soap(2.4 * s, 4.2 * s, 1.8 * s, 0.25 * s, 1, mat=mat, M=M @ T(0, 0, 1.0 * s))
    for sx in (-1, 1):
        b.box(4.0 * s, 2.4 * s, 0.22 * s, mat, M @ T(sx * 2.5 * s, 0.2 * s, 2.0 * s, ry=sx * -26))
    b.box(0.55 * s, 0.55 * s, 3.0 * s, mat, M @ T(0, -2.0 * s, 2.5 * s, rx=-22))
    b.box(0.55 * s, 0.55 * s, 2.8 * s, mat, M @ T(0, 2.1 * s, 2.4 * s, rx=28))


def classroom():
    AID = 'T1_SET_Classroom'; col, root = asset(AID)
    W, D, H, t = L['W'] * 100, L['D'] * 100, L['H'] * 100, L['t'] * 100
    P, Dd, Dg, Cr, Tr = G('PlasterI'), G('DadoI'), G('DadoGrooveI'), G('CreamTrimI'), G('TrimWood')
    kw = dict(mat_lo=Dd, mat_hi=P, zsplit=110)

    # Warm honey-oak floorboards & airy sky-mist plaster ceiling with cream crown molding
    b = B('Classroom_Floor', cm); b.plane(W, D, 6, 8, G('Lino')); b.done(col, root, wn=False)
    b = B('Classroom_Ceiling', cm)
    b.plane(W, D, 1, 1, P, T(0, 0, H, rx=180))
    for sy in (-1, 1): b.soap(W - 2 * t, 5.5, 6.5, 0.6, 1, mat=Cr, M=T(0, sy * (D / 2 - t - 2.75), H - 3.25))
    for sx in (-1, 1): b.soap(5.5, D - 2 * t, 6.5, 0.6, 1, mat=Cr, M=T(sx * (W / 2 - t - 2.75), 0, H - 3.25))
    ceil = b.done(col, root, wn=False)

    # BIG EASTER EGG #3 (Image 2 DNA): Recessed brass-trimmed floor PCB inspection conduit + under-desk tile!
    # Reveals the luminous orchid-magenta & electric-cobalt PCB subfloor right beneath the oak floorboards.
    b = B('Classroom_PCB_FloorFrame', cm)
    # 1. Under-desk inspection tile centered at (0, 38) right beneath Unit 4417's desk & feet!
    for w_, d_, x_, y_ in ((54, 1.8, 0, 56), (54, 1.8, 0, 20), (1.8, 36, -26.1, 38), (1.8, 36, 26.1, 38)):
        b.box(w_, d_, 0.45, G('Brass'), T(x_, y_, 0.22))
    b.plane(50.4, 34.2, 1, 1, G('T1_FloorGlass'), T(0, 38, 0.40))
    # 2. Narrow brass cable-path conduit strip running diagonally toward the North Wall power socket (-220, 366)
    for px, py, ang, ln in ((-62, 112, 32, 145), (-148, 250, 32, 168)):
        for s in (-7.2, 7.2):
            b.box(1.3, ln, 0.35, G('Brass'), T(px + s * cos(rad(ang)), py + s * sin(rad(ang)), 0.18, rz=ang))
        b.plane(13.0, ln, 1, 1, G('T1_FloorGlass'), T(px, py, 0.34, rz=ang))
    b.done(col, root, wn=False)
    uv_quad('Classroom_PCB_UnderDesk', col, 0.504, 0.342, G('T1_MagentaPCB'), M=T(0.0, 0.38, 0.0020, rx=-90), parent=root)
    uv_quad('Classroom_PCB_Strip1', col, 0.128, 1.44, G('T1_MagentaPCB'), M=T(-0.62, 1.12, 0.0018, rx=-90, rz=32), parent=root)
    uv_quad('Classroom_PCB_Strip2', col, 0.128, 1.66, G('T1_MagentaPCB'), M=T(-1.48, 2.50, 0.0018, rx=-90, rz=32), parent=root)

    # NORTH WALL: indigo-slate blackboard w/ chalk wings, pastel chalk & origami crane, 4:17 clock, PCB socket window,
    # framed Koi-Lotus poster (left), framed Floral-Circuit growth chart (right), and upper origami lotus-koi garland!
    b = B('Classroom_Wall_N', cm); yn = D / 2 - t
    wall(b, 'x', D / 2 - t / 2, -W / 2, W / 2, 0, H, t, **kw)
    b.box(W - 2 * t, 2.2, 11.5, Cr, T(0, yn - 1.1, 5.75))                                         # cream skirting baseboard
    b.soap(W - 2 * t, 3.0, 5.2, 0.5, 1, mat=Cr, M=T(0, yn - 1.5, 110))                            # cream dado rail
    for bx in range(-282, 286, 24):
        b.box(0.8, 0.45, 92, Dg, T(bx, yn - 0.25, 60))                                            # celadon beadboard grooves
    b.soap(W - 2 * t, 2.2, 5.2, 0.4, 1, mat=Tr, M=T(0, yn - 1.1, H - 14.0))                       # warm oak picture rail
    # Blackboard wood frame & tray
    b.soap(304, 3.2, 122, 0.5, 1, mat=Tr, M=T(0, yn - 1.6, 162))
    b.box(290, 0.8, 108, G('CrayonDark'), T(0, yn - 3.0, 162))
    b.soap(296, 7.6, 2.2, 0.4, 1, mat=Tr, M=T(0, yn - 5.2, 103))                                  # chalk tray
    # Pastel chalk sticks (blush, mint, sky, pollen gold, cream) + felt duster + tiny orchid origami crane!
    chalk_specs = ((-118, 8, 'T1_LotusPink'), (-96, -5, 'T1_MintLeaf'), (-65, 6, 'Paper'),
                   (-48, -4, 'T1_SkyMist'), (42, 3, 'T1_PollenGold'), (78, -9, 'T1_LotusPink'))
    for cx, ang, mk in chalk_specs:
        b.cyl(0.55, 7.2, 6, 0.08, G(mk), T(cx, yn - 6.2, 104.6, ry=90, rz=ang))
    b.soap(13, 4.4, 2.4, 0.4, 1, mat=Tr, M=T(105, yn - 6.2, 105.4, rz=4))
    b.box(12.6, 4.2, 1.4, G('Cork'), T(105, yn - 6.2, 104.3, rz=4))
    _origami_crane(b, 128, yn - 6.0, 104.1, -28, G('T1_OrchidGlaze'), s=0.95)

    # SHORT EASTER EGG #4: Vintage honey-oak round schoolroom clock permanently stopped at 4:17!
    b.lathe([(0, 0), (16.5, 0), (16.5, 3.2), (14.6, 3.6), (14.6, 2.4), (0, 2.4)], 20, Tr, T(215, yn, 245, rx=90))
    b.cyl(14.2, 0.5, 20, 0.05, Cr, T(215, yn - 2.4, 245, rx=90))
    for k in range(12):
        a = 2 * pi * k / 12
        b.box(0.75 if k % 3 == 0 else 0.5, 0.35, 2.2 if k % 3 == 0 else 1.5, G('T1_CobaltGlaze'),
              T(215 + 11.4 * sin(a), yn - 2.8, 245 + 11.4 * cos(a), ry=math.degrees(a)))
    # Hour hand at 4:17 (128.5 deg clockwise), minute hand at 17 min (102 deg clockwise in lotus rose!)
    b.box(0.85, 0.4, 7.6, G('CrayonDark'), T(215 + 2.8, yn - 3.15, 245 - 2.2, ry=-128.5))
    b.box(0.65, 0.4, 10.8, G('RedPlastic'), T(215 + 5.1, yn - 3.35, 245 - 1.1, ry=-102.0))
    b.cyl(0.9, 0.6, 8, 0.1, G('Brass'), T(215, yn - 3.3, 245, rx=90))

    # SHORT EASTER EGG #8: Wall power socket with clear inspection window peeking into hidden Magenta-Cobalt PCB!
    b.soap(12.5, 1.4, 14.0, 0.35, 1, mat=Cr, M=T(-220, yn - 0.7, 30))
    for x in (-221.5, -218.5): b.box(0.6, 0.3, 1.6, G('Black'), T(x, yn - 1.45, 28))
    b.soap(9.2, 0.4, 4.6, 0.15, 1, mat=G('Brass'), M=T(-220, yn - 1.45, 34.0))
    b.box(8.0, 0.25, 3.4, G('Glass'), T(-220, yn - 1.62, 34.0))

    # BIG EASTER EGG #8: Delicate origami lotus & paper-koi bunting garland draped high along North picture rail!
    garland_mats = ('T1_LotusPink', 'T1_MintLeaf', 'T1_SkyMist', 'T1_Periwinkle', 'T1_PollenGold', 'T1_LotusDeep')
    g_pts = [(-265 + i * 26.5, yn - 6.5, 283 - 14.0 * abs(sin(pi * i / 6.66))) for i in range(21)]
    b.tube(g_pts, 0.16, 4, mat=G('Brass'))
    for idx, (gx, gy, gz) in enumerate(g_pts[1:-1]):
        gm = G(garland_mats[idx % len(garland_mats)])
        if idx % 3 == 0:
            # Tiny hanging folded origami lotus blossom
            for k in range(5):
                a = 2 * pi * k / 5
                b.sphere(2.2, 6, 4, gm, T(gx + 2.0 * cos(a), gy, gz - 4.2 + 1.2 * sin(a)) @ Mx.Diagonal((1.2, 0.35, 0.8, 1)))
            b.sphere(1.0, 6, 4, G('T1_PollenGold'), T(gx, gy - 0.5, gz - 4.2))
        else:
            # Cute triangular pastel paper pennant flag
            b.box(5.6, 0.3, 7.2, gm, T(gx, gy, gz - 4.2, ry=(12 if idx % 2 else -12)))
    wn = b.done(col, root, grain=1.0)

    # UV-mapped Blackboard Chalk Art + Socket PCB peek + Framed Koi-Lotus Poster & Floral-Circuit Growth Chart!
    uv_quad('Classroom_Blackboard_Chalk', col, 2.90, 1.08, G('T1_BlackboardArt'),
            M=T(0.0, (yn - 3.48) * cm, 1.62), parent=root)
    uv_quad('Classroom_Socket_PCB', col, 0.080, 0.034, G('T1_MagentaPCB'),
            M=T(-2.20, (yn - 1.50) * cm, 0.34), parent=root)
    _framed_poster(col, root, 'T1_EE_KoiLotusPoster', (-218, yn - 1.2, 166), 0, 58, 78, G('T1_KoiLotusPoster'), Tr)
    _framed_poster(col, root, 'T1_EE_FloralCircuitChart', (216, yn - 1.2, 166), 0, 56, 74, G('T1_FloralCircuitChart'), Tr)

    # SOUTH WALL: cream moldings, beadboard wainscoting, overflowing pastel children's cubby shelf & reading corner!
    b = B('Classroom_Wall_S', cm); ys = -D / 2 + t
    wall(b, 'x', -D / 2 + t / 2, -W / 2, W / 2, 0, H, t, **kw)
    b.box(W - 2 * t, 2.2, 11.5, Cr, T(0, ys + 1.1, 5.75))
    b.soap(W - 2 * t, 3.0, 5.2, 0.5, 1, mat=Cr, M=T(0, ys + 1.5, 110))
    for bx in range(-282, 286, 24):
        b.box(0.8, 0.45, 92, Dg, T(bx, ys + 0.25, 60))
    # Low warm honey-oak classroom cubby shelf (x = -195..-15)
    cw, cd, ch = 176, 32, 84
    b.soap(cw, cd, 2.4, 0.4, 1, mat=Tr, M=T(-105, ys + cd / 2 + 1, ch))
    b.box(cw, cd, 2.2, Tr, T(-105, ys + cd / 2 + 1, 6))
    b.box(cw - 4, cd - 2, 2.0, Tr, T(-105, ys + cd / 2 + 1, 45))
    for cx in (-191.5, -148, -105, -62, -18.5):
        b.box(2.4, cd - 1, ch - 6, Tr, T(cx, ys + cd / 2 + 1, ch / 2 + 3))
    # 3-image pastel palette picture books & colored art-supply cubby bins!
    bk_mats = ('T1_LotusPink', 'T1_MintLeaf', 'T1_Periwinkle', 'T1_CobaltGlaze', 'T1_OrchidGlaze', 'T1_PollenGold', 'T1_CreamGlaze', 'T1_BerryPlum')
    bin_mats = ('T1_SakuraGlaze', 'T1_MintGlaze', 'T1_Periwinkle', 'T1_PollenGold')
    for ci, x0 in enumerate((-188, -144, -101, -58)):
        bx = x0 + 2
        for j in range(7):
            bw = random.uniform(2.5, 4.1); bh = random.uniform(20, 29); bd = random.uniform(18, 24)
            b.soap(bw, bd, bh, 0.25, 1, mat=G(bk_mats[(ci * 3 + j) % len(bk_mats)]),
                   M=T(bx + bw / 2, ys + bd / 2 + 4, 46 + bh / 2, ry=(9 if j == 6 else 0)))
            bx += bw + 0.55
        # Cozy pastel art-supply cubby bin with brass label pull on lower shelf
        b.soap(34, 24, 15, 0.6, 1, mat=G(bin_mats[ci % len(bin_mats)]), M=T(x0 + 20, ys + 16, 14.5))
        b.soap(8, 0.8, 3.2, 0.2, 1, mat=G('Brass'), M=T(x0 + 20, ys + 28.2, 16.5))
    # Top of cubby shelf: watercolor sketchbook stack, potted lotus sprout & cobalt ceramic vase!
    for k, mk in enumerate(('T1_SkyMist', 'T1_LotusPink', 'T1_CreamGlaze')):
        b.soap(24, 18, 2.2, 0.3, 1, mat=G(mk), M=T(-162, ys + 16, ch + 2.3 + k * 2.3, rz=k * 7 - 5))
    _potted_plant(b, -46, ys + 16, ch + 1.2, G('T1_CobaltGlaze'), G('T1_LotusPink'), scale=1.1, seed=21)
    # Cozy reading corner floor cushions (Sakura Blush & Celadon Mint velvet) resting on the woven rug!
    for cx_, cy_, rz_, vm in ((-158, ys + 76, 18, 'T1_VelvetBlush'), (-104, ys + 92, -24, 'T1_VelvetMint')):
        b.soap(44, 44, 11, (8, 8, 5), 2, mat=G(vm), M=T(cx_, cy_, 6.8, rz=rz_))
        b.sphere(1.6, 8, 4, G('T1_PollenGold'), T(cx_, cy_, 12.2))
    # Woven reading-corner rug base + fringed edges
    b.soap(214, 144, 1.1, 0.5, 1, mat=Cr, M=T(-118, ys + 96, 0.55, rz=2))
    for sx in (-1, 1):
        for ty in range(-62, 66, 9):
            b.soap(6.5, 1.4, 0.4, 0.15, 1, mat=G('T1_LotusPink'), M=T(-118 + sx * 110, ys + 96 + ty, 0.35, rz=2))
    ws = b.done(col, root, grain=1.0)
    uv_quad('Classroom_ReadingRug_Art', col, 2.02, 1.34, G('T1_WovenRug'),
            M=T(-1.18, (ys + 96) * cm, 0.012, rx=-90, rz=2), parent=root)

    # WEST WALL: door opening, beadboard moldings, warm cork pinboard, coat-hook rail with cute pastel backpacks!
    b = B('Classroom_Wall_W', cm); xw = -W / 2 + t
    d0, d1 = L['door_y'][0] * 100, L['door_y'][1] * 100
    wall(b, 'y', -W / 2 + t / 2, -D / 2, D / 2, 0, H, t, [(d0, d1, 0, 205)], **kw)
    for (ya, yb) in ((-D / 2 + t, d0), (d1, D / 2 - t)):
        b.box(2.2, yb - ya, 11.5, Cr, T(xw + 1.1, (ya + yb) / 2, 5.75))
        b.soap(3.0, yb - ya, 5.2, 0.5, 1, mat=Cr, M=T(xw + 1.5, (ya + yb) / 2, 110))
        for by in range(int(ya) + 16, int(yb) - 10, 24):
            b.box(0.45, 0.8, 92, Dg, T(xw + 0.25, by, 60))
    b.soap(2.4, 248, 128, 0.5, 1, mat=Tr, M=T(xw + 1.2, -60, 152))                                # corkboard wood frame
    b.box(1.0, 238, 118, G('Cork'), T(xw + 2.2, -60, 152))
    # Wooden coat-hook peg rail + 2 miniature pastel children's backpacks (Sakura Blush & Periwinkle Cobalt)!
    b.soap(2.0, 120, 8.5, 0.35, 1, mat=Tr, M=T(xw + 1.0, 90, 116))
    for hy in range(40, 145, 22):
        b.cyl(0.55, 5.5, 6, 0.12, G('Brass'), T(xw + 2.0, hy, 116, ry=72))
    for by, body_m, pkt_m, trim_m in (
        (62, 'T1_VelvetBlush', 'T1_MintLeaf', 'T1_PollenGold'),
        (106, 'T1_VelvetPeri', 'T1_LotusPink', 'T1_PollenGold'),
    ):
        b.soap(11, 24, 30, (3.0, 4.0, 4.5), 2, mat=G(body_m), M=T(xw + 9.5, by, 92))
        b.soap(4.5, 17, 13, (1.5, 2.5, 2.0), 1, mat=G(pkt_m), M=T(xw + 15.2, by, 85))
        b.soap(2.0, 16, 1.4, 0.4, 1, mat=G(trim_m), M=T(xw + 17.0, by, 91))
        b.tube([(xw + 6.5, by - 4, 106), (xw + 4.8, by, 116), (xw + 6.5, by + 4, 106)], 0.7, 6, 1.5, 2, mat=G(pkt_m))
    ww = b.done(col, root, grain=1.0)

    # EAST WALL: 3 opaque blush-ivory Venetian-blind windows, honey-oak sills, 6 pastel windowsill flower pots,
    # ceramic koi figurine & painted periwinkle-cobalt cast-iron radiators with brass valves!
    b = B('Classroom_Wall_E', cm); xe = W / 2 - t
    wz = [z * 100 for z in L['win_z']]
    wall(b, 'y', W / 2 - t / 2, -D / 2, D / 2, 0, H, t, [(a * 100, e * 100, wz[0], wz[1]) for a, e in L['win_y']], **kw)
    b.box(2.2, D - 2 * t, 11.5, Cr, T(xe - 1.1, 0, 5.75))
    for by in range(-358, 362, 24):
        b.box(0.45, 0.8, 76, Dg, T(xe - 0.25, by, 50))
    pot_cycle = ('T1_SakuraGlaze', 'T1_MintGlaze', 'T1_CobaltGlaze', 'T1_OrchidGlaze', 'T1_PollenGold', 'T1_CreamGlaze')
    bloom_cycle = ('Petal', 'T1_LotusPink', 'T1_LotusPink', 'Petal', 'T1_LotusDeep', 'T1_SkyMist')
    for wi, (a, e) in enumerate(L['win_y']):
        a *= 100; e *= 100; yc = (a + e) / 2; x = W / 2 - t / 2
        b.box(1.0, e - a, wz[1] - wz[0], G('Glass'), T(x + 2, yc, (wz[0] + wz[1]) / 2))
        for (d, h, y, z) in ((e - a, 4.5, yc, wz[0] + 2.2), (e - a, 4.5, yc, wz[1] - 2.2),
                             (4.5, wz[1] - wz[0], a + 2.2, 160), (4.5, wz[1] - wz[0], e - 2.2, 160),
                             (3.2, wz[1] - wz[0], yc, 160)):
            b.soap(5.5, d, h, 0.3, 1, mat=Cr, M=T(x + 0.5, y, z))
        # Deep warm honey-oak windowsill (20 cm deep!)
        b.soap(19, e - a + 10, 3.4, 0.5, 1, mat=Tr, M=T(xe - 6.8, yc, wz[0] - 1.7))
        # Opaque blush-ivory Venetian blinds tilted at -24 deg (aligned with incoming moonlight!) -> razor-sharp prison bars!
        for i in range(28):
            b.box(2.8, e - a - 6, 0.28, G('BlindI'), T(x - 4.2, yc, wz[0] + 3 + i * 4.9, ry=-24))
        b.box(3.8, e - a - 4, 3.2, Cr, T(x - 4.2, yc, wz[1] - 1.5))
        # Two cute pastel glazed botanical pots on every windowsill (6 total across the East Wall!)
        for pi_, yoff in enumerate((-44, 44)):
            idx = wi * 2 + pi_
            _potted_plant(b, xe - 10.5, yc + yoff, wz[0], G(pot_cycle[idx]), G(bloom_cycle[idx]),
                          scale=(0.95 if pi_ == 0 else 1.08), seed=40 + idx)
        # SHORT EASTER EGG #7: Tiny glazed blush-and-white ceramic koi figurine on the center East windowsill!
        if wi == 1:
            kx, ky, kz = xe - 10.5, yc - 2.0, wz[0] + 2.2
            b.sphere(2.8, 10, 6, G('T1_CreamGlaze'), T(kx, ky, kz, rz=18) @ Mx.Diagonal((0.75, 1.85, 0.85, 1)))
            b.sphere(1.6, 8, 5, G('T1_SakuraGlaze'), T(kx - 0.5, ky - 1.2, kz + 0.9) @ Mx.Diagonal((0.8, 1.3, 0.7, 1)))
            b.box(0.5, 3.2, 2.8, G('T1_LotusPink'), T(kx + 0.6, ky + 5.6, kz + 0.2, rz=-22))
        # Periwinkle-cobalt cast-iron school radiator + brass handwheel valve beneath each window
        for fi in range(13):
            ry_ = yc - 54 + fi * 9.0
            b.soap(12, 4.2, 56, 1.2, 1, mat=G('CastIron'), M=T(xe - 9.5, ry_, 42))
        for rz_ in (18, 66):
            b.cyl(1.8, 118, 8, 0.2, G('CastIron'), T(xe - 9.5, yc - 59, rz_, rx=-90))
        b.cyl(2.6, 1.2, 10, 0.2, G('Brass'), T(xe - 9.5, yc - 61, 66, rx=90))
        for ry_ in (yc - 52, yc + 52):
            b.cyl(1.5, 15, 6, 0.1, G('CastIron'), T(xe - 9.5, ry_, 0))
    we = b.done(col, root, grain=1.0)

    b = B('Classroom_NightSky', cm); b.plane(300, D, 1, 1, G('Night'), T(W / 2 + 40, 0, 150, ry=-90))
    ns = b.done(col, root, wn=False, nodim=1); ns.visible_shadow = False
    b = B('Classroom_Tubes', cm)
    for x in (-150, 150):
        for y in (-190, 190):
            b.box(16, 126, 5, G('WhitePlastic'), T(x, y, H - 2.5))
            for s in (-3.6, 3.6): b.lathe([(0, 0), (1.3, 0), (1.3, 120), (0, 120)], 6, G('Tube'), T(x + s, y - 60, H - 6.2, rx=-90))
    b.done(col, root, on=0.0)
    for o in (ceil, ws, ww): o.visible_camera = False
    finish(AID, room=True, az=-40)


def screen():
    AID = 'T1_PRP_Screen'; col, root = asset(AID)
    b = B('Screen', cm)
    b.lathe([(0, 0), (1.2, 0), (1.2, 180), (0, 180)], 8, G('WhitePlastic'), T(-90, 0, -1.2, ry=90))
    b.plane(172, 126, 2, 2, G('Chalk'), T(0, -0.6, -68, rx=90))
    b.box(174, 1.6, 2.2, G('Black'), T(0, -0.6, -132.4))
    b.tube([(0, -0.9, -133.5), (0, -0.9, -134.9)], 0.5, 4, mat=G('Black'))
    b.done(col, root, wn=False)
    finish(AID, az=-22, el=6)


def crayon_atlas():
    """Nine wax-crayon drawings rasterised in our 3-image pastel palette (blush lotus, mint, cobalt, orchid, pollen gold)."""
    cw, ch = 384, 269; img = np.ones((ch * 3, cw * 3, 4), np.float32); img[..., :3] = (0.97, 0.95, 0.94)
    rng = np.random.default_rng(34)
    img[..., :3] *= (0.96 + 0.04 * rng.random((ch * 3, cw * 3, 1), dtype=np.float32))
    ROSE = (0.86, 0.34, 0.52)
    PINK = (0.94, 0.62, 0.76)
    COB = (0.18, 0.38, 0.84)
    PERI = (0.50, 0.62, 0.90)
    MINT = (0.48, 0.76, 0.60)
    GOLD = (0.94, 0.78, 0.34)
    ORCH = (0.82, 0.38, 0.78)
    SEPIA = (0.34, 0.26, 0.24)
    WHT = (0.99, 0.98, 0.97)
    RED_EYE = (0.82, 0.16, 0.24)

    def stroke(cell, pts, colr, w=5):
        ox = (cell % 3) * cw; oy = (2 - cell // 3) * ch
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = int(max(abs(x1 - x0), abs(y1 - y0)) * cw) + 2
            for i in range(n):
                t = i / n; x = ox + (x0 + (x1 - x0) * t) * cw + rng.normal(0, 0.7); y = oy + (y0 + (y1 - y0) * t) * ch + rng.normal(0, 0.7)
                xa, xb, ya, yb = int(x - w), int(x + w + 1), int(y - w), int(y + w + 1)
                if xa < ox or ya < oy or xb > ox + cw or yb > oy + ch: continue
                yy, xx = np.mgrid[ya:yb, xa:xb]
                m = (((xx - x) ** 2 + (yy - y) ** 2) < (w * 0.5) ** 2) * (rng.random((yb - ya, xb - xa)) < 0.48) * 0.85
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

    # 0: Cozy pastel house + pollen sun
    stroke(0, [(0.25, 0.15), (0.25, 0.5), (0.6, 0.5), (0.6, 0.15), (0.25, 0.15)], ROSE); stroke(0, [(0.2, 0.5), (0.425, 0.78), (0.65, 0.5)], COB)
    stroke(0, [(0.38, 0.15), (0.38, 0.33), (0.47, 0.33), (0.47, 0.15)], MINT); circ(0, 0.82, 0.78, 0.11, GOLD, 6, True)
    stroke(0, [(0.05, 0.12), (0.95, 0.12)], MINT, 7)
    # 1: Family holding hands
    for i, (x, s, k) in enumerate(((0.2, 1.0, COB), (0.42, 1.1, ROSE), (0.62, 0.7, MINT), (0.8, 0.6, ORCH))): figure(1, x, 0.3, s, k)
    stroke(1, [(0.3, 0.54), (0.32, 0.56)], SEPIA); stroke(1, [(0.05, 0.14), (0.95, 0.14)], MINT, 7)
    # 2: Pastel Lotus-Circuit Flower (Easter egg!)
    stroke(2, [(0.5, 0.1), (0.5, 0.32), (0.44, 0.40), (0.44, 0.56)], COB, 5)
    stroke(2, [(0.54, 0.1), (0.54, 0.56)], MINT, 6); stroke(2, [(0.54, 0.3), (0.68, 0.4), (0.55, 0.36)], MINT)
    for a in range(7): circ(2, 0.52 + 0.1 * cos(a * 0.9), 0.68 + 0.13 * sin(a * 0.9), 0.07, PINK, 6, True)
    circ(2, 0.52, 0.68, 0.04, GOLD, 5, True)
    for i in range(14): stroke(2, [(0.04, 0.95 - i * 0.065), (0.96, 0.99 - i * 0.065)], PERI, 4) if i % 2 == 0 and not (4 <= i <= 9) else None
    # 3: Mint blossom tree + birds
    stroke(3, [(0.35, 0.1), (0.36, 0.5)], SEPIA, 8); stroke(3, [(0.42, 0.1), (0.41, 0.5)], SEPIA, 8)
    for (x, y, colr) in ((0.3, 0.62, MINT), (0.45, 0.66, PINK), (0.38, 0.78, MINT)): circ(3, x, y, 0.14, colr, 7, True)
    stroke(3, [(0.7, 0.78), (0.76, 0.84), (0.82, 0.78), (0.88, 0.84), (0.94, 0.78)], COB)
    # 4: Unit 4417 holding a lotus flower!
    stroke(4, [(0.36, 0.56), (0.36, 0.82), (0.64, 0.82), (0.64, 0.56), (0.36, 0.56)], PERI, 6); stroke(4, [(0.43, 0.7), (0.57, 0.7)], COB, 7)
    stroke(4, [(0.38, 0.2), (0.38, 0.52), (0.62, 0.52), (0.62, 0.2), (0.38, 0.2)], ORCH, 6)
    stroke(4, [(0.44, 0.2), (0.44, 0.06), (0.3, 0.06)], COB); stroke(4, [(0.56, 0.2), (0.56, 0.06), (0.42, 0.06)], COB)
    stroke(4, [(0.62, 0.46), (0.78, 0.4), (0.88, 0.5)], COB); circ(4, 0.9, 0.57, 0.07, PINK, 6, True)
    stroke(4, [(0.3, 0.9), (0.33, 0.83), (0.26, 0.87), (0.34, 0.87), (0.27, 0.83), (0.3, 0.9)], GOLD, 5)
    # 5: Cobalt handprint
    hp = [(0.3, 0.08), (0.28, 0.4), (0.2, 0.56), (0.25, 0.6), (0.34, 0.47), (0.33, 0.82), (0.39, 0.83), (0.42, 0.52), (0.45, 0.9), (0.51, 0.9), (0.52, 0.52),
          (0.58, 0.85), (0.64, 0.84), (0.61, 0.5), (0.7, 0.72), (0.75, 0.7), (0.68, 0.38), (0.66, 0.08)]
    stroke(5, hp, COB, 6)
    # 6: 3-Image Pastel Rainbow (Rose, Orchid, Gold, Mint, Cobalt)
    for k, colr in enumerate((ROSE, ORCH, GOLD, MINT, COB)):
        stroke(6, [(0.5 + (0.4 - k * 0.05) * cos(pi * a / 16), 0.15 + (0.75 - k * 0.09) * sin(pi * a / 16)) for a in range(17)], colr, 7)
    # 7: Swimming Koi fish doodle (Easter egg replacing generic dog!)
    stroke(7, [(0.22, 0.45), (0.38, 0.62), (0.62, 0.64), (0.78, 0.50), (0.62, 0.34), (0.38, 0.36), (0.22, 0.45)], ROSE, 6)
    stroke(7, [(0.22, 0.45), (0.10, 0.64), (0.14, 0.46), (0.10, 0.28), (0.22, 0.45)], ORCH, 6)
    circ(7, 0.50, 0.50, 0.07, PINK, 5, True); circ(7, 0.68, 0.53, 0.018, COB, 5, True)
    circ(7, 0.85, 0.72, 0.04, PERI, 4); circ(7, 0.89, 0.84, 0.025, PERI, 4)
    # 8: Iconic red-eyed smiley (kept unmistakable!)
    circ(8, 0.5, 0.5, 0.36, SEPIA, 7, ax=1.0); circ(8, 0.4, 0.6, 0.038, RED_EYE, 7, True); circ(8, 0.6, 0.6, 0.038, RED_EYE, 7, True)
    stroke(8, [(0.5 + 0.2 * cos(pi + pi * a / 12) * 0.7, 0.44 + 0.14 * sin(pi + pi * a / 12)) for a in range(13)], SEPIA, 7)
    im = bpy.data.images.new('T1_TEX_Drawings', cw * 3, ch * 3, alpha=False)
    im.pixels.foreach_set(img.ravel()); im.pack()
    m, nt, p = mats.new('T1_MAT_Drawings'); m['key'] = 'Drawings'
    tex = nt.n('ShaderNodeTexImage'); tex.image = im
    nt.set(p.inputs['Base Color'], tex.outputs['Color']); nt.set(p.inputs['Roughness'], 0.88)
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
    b.tube([(-4.5, 0, 6.5), (-4.5, 0, 7.6), (4.5, 0, 7.6), (4.5, 0, 6.5)], 0.38, 6, 0.9, 2, mat=G('RedPlastic'))
    b.box(2.2, 0.4, 2.2, G('Brass'), T(0, -6.1, 4.6))
    b.done(col, root)
    # SHORT EASTER EGG #6: tiny lotus-koi enamel decal on the lunchbox lid!
    uv_quad('Lunchbox_Decal', col, 0.068, 0.068, G('T1_LunchboxDecal'),
            M=T(-0.02, 0.0, 0.0668, rx=-90, rz=8), parent=root, nodim=1)
    finish(AID, az=-30, el=22)


def redpen():
    AID = 'T1_PRP_RedPen'; col, root = asset(AID)
    b = B('RedPen', cm)
    b.lathe([(0, -6.5), (0.42, -6.5), (0.46, 1.5)], 8, G('WhitePlastic'))
    b.lathe([(0.5, 1.5), (0.5, 6.1), (0.3, 6.5), (0, 6.5)], 8, G('RedPlastic'))
    b.box(0.16, 0.22, 3.8, G('Brass'), T(0.54, 0, 4.0))
    b.done(col, root)
    finish(AID, az=-30, el=25)


# =====================================================================
# TRACK 1 STAGE PROPS, INTERROGATION LAMP & SHORT+BIG EASTER EGGS
# Called by g6_stage.py::track1() so BOTH Master.blend & Track1_Training_Data.blend inherit them!
# =====================================================================
def add_t1_stage_props(sub):
    """Add cozy pastel classroom props, hidden short & big Easter eggs, and the stark overhead interrogation lamp."""
    props_col = sub['Props']
    rx_, ry_ = 0.0, L['rows'][3]  # Unit 4417 desk center = (0.0, 0.45), tabletop at z = 0.640 m

    # 1. STARK HANGING INDUSTRIAL INTERROGATION PENDANT LAMP directly above Unit 4417's desk (z=1.98..3.00m, 22cm clear above beam!)
    lx, ly = 0.0, 0.22
    b = B('T1_PRP_InterrogLamp', cm)
    b.cyl(6.2, 2.0, 16, 0.3, G('T1_InterrogShade'), T(lx * 100, ly * 100, 298.0))
    b.cyl(0.55, 86.0, 8, 0.05, G('Black'), T(lx * 100, ly * 100, 214.0))
    b.cyl(3.2, 5.2, 14, 0.3, G('Brass'), T(lx * 100, ly * 100, 212.0))
    # Matte dark-indigo industrial metal interrogation cone + bright reflective inner liner
    b.lathe([(3.4, 214.0), (5.5, 212.5), (19.6, 198.5), (20.2, 197.8), (19.2, 197.5), (5.0, 211.2), (3.0, 212.5)],
            28, G('T1_InterrogShade'), T(lx * 100, ly * 100, 0.0))
    b.lathe([(4.6, 210.6), (18.4, 198.0), (17.9, 198.0), (4.2, 210.6)],
            24, G('T1_InterrogInner'), T(lx * 100, ly * 100, 0.0))
    b.done(props_col, wn=False)
    b = B('T1_PRP_InterrogBulb', cm)
    b.sphere(3.6, 14, 8, G('T1_InterrogBulb'), T(lx * 100, ly * 100, 203.8))
    bulb = b.done(props_col, wn=False)
    bulb['on_state'] = 'beam'; bulb['on'] = 1.0

    # 2. SHORT EASTER EGG #1: Open Student Workbook right on Unit 4417's desk (front-left, zero hand clipping!)
    nb_x, nb_y = rx_ - 0.145, ry_ + 0.12
    b = B('T1_EE_NotebookBase', cm)
    b.soap(19.6, 13.8, 0.45, 0.12, 1, mat=G('T1_Periwinkle'), M=T(nb_x * 100, nb_y * 100, 64.22, rz=-7))
    b.soap(19.0, 13.2, 0.35, 0.08, 1, mat=G('Paper'), M=T(nb_x * 100, nb_y * 100, 64.44, rz=-7))
    b.done(props_col, wn=False)
    uv_quad('T1_EE_OpenNotebook', props_col, 0.188, 0.130, G('T1_NotebookSpread'),
            M=T(nb_x, nb_y, 0.6466, rx=-90, rz=-7))

    # 3. SHORT EASTER EGG #2: Sakura Ceramic Pencil Cup + 5 Pastel Pencils + Brass Sharpener + Folded Mint Lotus
    # Placed cleanly on front-RIGHT corner so CAM_02_Portrait_Front34 stays unobstructed!
    b = B('T1_EE_DeskAccents', cm)
    px, py = (rx_ + 0.248) * 100, (ry_ + 0.165) * 100
    b.lathe([(0, 0), (2.2, 0), (2.5, 1.2), (2.4, 6.0), (2.1, 6.3), (1.85, 5.8), (1.8, 0.7), (0, 0.7)],
            14, G('T1_SakuraGlaze'), T(px, py, 64.0))
    for dx, dy, rxp, ryp, mk in (
        (-0.7, 0.35, 9, -11, 'T1_CobaltGlaze'), (0.8, -0.35, -10, 9, 'T1_LotusDeep'),
        (0.1, 0.7, -7, -8, 'T1_MintGlaze'), (-0.5, -0.7, 12, 6, 'T1_OrchidGlaze'),
        (0.5, 0.5, -9, 10, 'T1_PollenGold'),
    ):
        b.cyl(0.28, 11.2, 6, 0.05, G(mk), T(px + dx, py + dy, 64.8, rx=rxp, ry=ryp))
    # Tiny brass pencil sharpener + folded mint origami lotus beside notebook on left edge
    b.soap(2.2, 1.5, 1.1, 0.15, 1, mat=G('Brass'), M=T((rx_ - 0.255) * 100, (ry_ + 0.145) * 100, 64.55, rz=26))
    for k in range(5):
        a = 2 * pi * k / 5
        b.sphere(1.25, 6, 4, G('T1_MintLeaf'), T((rx_ - 0.252) * 100 + 1.35 * cos(a), (ry_ + 0.055) * 100 + 1.35 * sin(a), 64.85) @ Mx.Diagonal((1.3, 0.7, 0.45, 1)))
    b.sphere(0.60, 6, 4, G('T1_PollenGold'), T((rx_ - 0.252) * 100, (ry_ + 0.055) * 100, 65.15))
    b.done(props_col)

    # 4. BIG COZY VIGNETTE ON TEACHER'S FRONT DESK (x=0, y=2.0, 1.2x scaled -> tabletop at exact z = 0.768 m!)
    fx, fy, fz = L['front_desk'][0] * 100, L['front_desk'][1] * 100, 76.8
    b = B('T1_EE_TeacherDeskProps', cm)
    # 4a. Vintage Pastel Classroom Globe (celadon ocean, brass tilted meridian arc, turned honey-oak pedestal!)
    gx, gy = fx - 21.0, fy + 6.0
    b.lathe([(0, 0), (5.8, 0), (5.2, 1.6), (2.2, 3.2), (1.8, 6.2), (0, 6.2)], 16, G('TrimWood'), T(gx, gy, fz))
    b.sphere(9.8, 18, 10, G('T1_MintGlaze'), T(gx, gy, fz + 18.0))
    # Subtle stylized blush-pink & pollen-gold landmass bands wrapped tightly on globe
    for lat, lon, sx, sy, mk in ((22, 20, 4.4, 3.0, 'T1_LotusPink'), (-15, 145, 4.0, 2.8, 'T1_LotusPink'),
                                 (30, -90, 4.2, 3.2, 'T1_PollenGold'), (-20, -45, 3.6, 2.4, 'T1_Periwinkle')):
        lr, ar = rad(lat), rad(lon)
        b.sphere(1.0, 8, 5, G(mk), T(gx + 9.65 * cos(lr) * cos(ar), gy + 9.65 * cos(lr) * sin(ar), fz + 18.0 + 9.65 * sin(lr))
                 @ Mx.Diagonal((sx, sy, 1.6, 1)))
    arc_pts = [(gx + 11.2 * sin(rad(a)), gy, fz + 18.0 + 11.2 * cos(rad(a))) for a in range(-22, 165, 14)]
    b.tube(arc_pts, 0.52, 6, mat=G('Brass'))

    # 4b. 27-Bead Wooden Classroom Abacus (3 rows x 9 pastel beads — echoing Unit 4417's 27-bead hand!)
    ax, ay = fx + 19.0, fy + 4.0
    M_ab = T(ax, ay, fz, rz=-20)
    for sx in (-10.5, 10.5):
        b.soap(1.6, 4.8, 16.5, 0.3, 1, mat=G('TrimWood'), M=M_ab @ T(sx, 0, 8.25))
    for sz in (1.2, 15.8):
        b.soap(22.6, 3.8, 1.6, 0.3, 1, mat=G('TrimWood'), M=M_ab @ T(0, 0, sz))
    ab_mats = ('T1_LotusPink', 'T1_CobaltGlaze', 'T1_MintGlaze')
    for row, rz_ in enumerate((5.2, 8.8, 12.4)):
        b.cyl(0.24, 20.4, 6, 0.04, G('Brass'), M_ab @ T(-10.2, 0, rz_, ry=90))
        for k in range(9):
            bx_ = (-8.2 + k * 1.45) if k < (row + 3) else (1.2 + (k - row - 3) * 1.45)
            b.sphere(0.82, 8, 5, G(ab_mats[row]), M_ab @ T(bx_, 0, rz_) @ Mx.Diagonal((0.68, 1.0, 1.0, 1)))

    # 4c. Cobalt Ceramic Bud Vase + Stacked Pastel Storybooks + Brass Teacher Bell
    _potted_plant(b, fx + 1.0, fy + 12.0, fz, G('T1_CobaltGlaze'), G('T1_LotusPink'), scale=0.82, seed=77)
    for k, mk in enumerate(('T1_LotusPink', 'T1_SkyMist', 'T1_MintLeaf')):
        b.soap(15.5, 11.5, 2.2, 0.25, 1, mat=G(mk), M=T(fx - 1.5, fy - 9.0, fz + 1.1 + k * 2.25, rz=k * 8 - 6))
    b.lathe([(0, 0), (3.4, 0), (3.2, 1.8), (1.8, 3.4), (0.8, 4.0), (0, 4.0)], 14, G('Brass'), T(fx + 24.0, fy - 12.0, fz))
    b.done(props_col)

    # 5. SHORT & MEDIUM EASTER EGGS ON NEIGHBORING DESKS & PROJECTOR AV CART!
    b = B('T1_EE_RoomMicroProps', cm)
    # 5a. Cute Celadon-Mint Mini Thermos standing right beside the Periwinkle Lunchbox on desk (-1.5, -0.6)
    tx, ty = (L['cols'][0] + 0.18) * 100, (L['rows'][2] + 0.04) * 100
    b.lathe([(0, 0), (3.1, 0), (3.2, 13.5), (2.7, 15.2), (2.7, 18.8), (2.4, 19.2), (0, 19.2)], 14, G('T1_MintGlaze'), T(tx, ty, 64.0))
    b.lathe([(2.78, 14.8), (2.78, 19.0), (2.4, 19.3), (0, 19.3)], 14, G('T1_CreamGlaze'), T(tx, ty, 64.0))
    # 5b. Pastel Sketchbook + scattered pastel crayons on front-right desk (+1.5, 0.45)
    sx_, sy_ = L['cols'][2] * 100, L['rows'][3] * 100
    b.soap(22, 16, 1.2, 0.2, 1, mat=G('Paper'), M=T(sx_ - 4, sy_ + 2, 64.6, rz=14))
    for i, (dx, dy, ang, mk) in enumerate(((12, -4, 34, 'T1_LotusDeep'), (15, 2, -18, 'T1_CobaltGlaze'), (11, 8, 62, 'T1_MintGlaze'))):
        b.cyl(0.45, 7.6, 6, 0.08, G(mk), T(sx_ + dx, sy_ + dy, 64.45, ry=90, rz=ang))
    # 5c. Tiny folded origami cranes resting gently on two empty desks
    _origami_crane(b, L['cols'][2] * 100 - 12, L['rows'][2] * 100 + 6, 64.0, 42, G('T1_LotusPink'), s=1.15)
    _origami_crane(b, L['cols'][0] * 100 + 8, L['rows'][3] * 100 - 4, 64.0, -35, G('T1_SkyMist'), s=1.15)
    # 5d. Projector AV Cart lower shelf (z = 49.7 cm): Color-coded archival Kodak slide boxes (001-070) + PCB frame!
    cx, cy = L['cart'][0] * 100, L['cart'][1] * 100
    for i, mk in enumerate(('T1_LotusPink', 'T1_MintLeaf', 'T1_Periwinkle', 'T1_CreamGlaze')):
        b.soap(18, 13, 5.2, 0.35, 1, mat=G(mk), M=T(cx - 14, cy - 8, 52.3 + i * 5.4, rz=i * 4 - 6))
        b.box(8.5, 0.2, 2.2, G('Paper'), T(cx - 14, cy - 14.6, 52.3 + i * 5.4, rz=i * 4 - 6))
    # Brushed aluminum tray holding the glowing Orchid-Magenta & Cobalt PCB decoder card on AV Cart lower shelf!
    b.soap(24, 24, 0.8, 0.15, 1, mat=G('MachAlum'), M=T(cx + 12, cy + 6, 50.2, rz=12))
    b.done(props_col)
    # Luminous Image-2 Magenta-Cobalt PCB decoder boards: (a) on AV Cart lower shelf, (b) inside propped-open desk (-1.5, -1.65)!
    uv_quad('T1_EE_CartPCB', props_col, 0.22, 0.22, G('T1_MagentaPCB'),
            M=T(L['cart'][0] + 0.12, L['cart'][1] + 0.06, 0.507, rx=-90, rz=12))
    uv_quad('T1_EE_OpenDeskPCB', props_col, 0.38, 0.28, G('T1_MagentaPCB'),
            M=T(L['cols'][0], L['rows'][1], 0.528, rx=-90, rz=4))


if __name__ == '__main__':
    for fn in sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ('classroom', 'screen', 'drawings', 'lunchbox', 'redpen'):
        globals()[fn]()
    save()
