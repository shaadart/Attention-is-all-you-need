"""Track III: Cozy, cute, real human bedroom-study (zero green servers, zero CCTV, zero cable ladders).
Honey-oak floorboards, butter-cream plaster & sage wainscoting, wooden sash window with flowing cream linen curtains
& twilight evening sky, plush mid-century cozy armchair with knit throw & pillow, real wooden bookcase with books,
trailing vine & fairy lights, warm wooden writing desk with pleated lamp, two ceramic mugs & cute flowerpots. cm."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import mats
G = mats.get
random.seed(1204)
L = LAY['cozy']


def cozyroom():
    """Real warm human apartment room (540 x 460 x 285 cm) with wainscot trim, wooden window, curtains & dusk sky."""
    AID = 'T3_SET_CozyRoom'; col, root = asset(AID)
    W, D, H, t = L['W'] * 100, L['D'] * 100, L['H'] * 100, L['t'] * 100
    Wa, Ws, Tr, Ok = G('CozyWall'), G('CozyWainscot'), G('CreamTrim'), G('HoneyOak')
    kw = dict(mat_lo=Ws, mat_hi=Wa, zsplit=104)

    # Honey-oak plank floorboards & warm cream ceiling with painted wooden crown molding
    b = B('CozyRoom_Floor', cm); b.plane(W, D, 6, 6, G('CozyOakFloor')); b.done(col, root, wn=False)
    b = B('CozyRoom_Ceiling', cm)
    b.plane(W, D, 1, 1, Wa, T(0, 0, H, rx=180))
    # Subtle warm cream plaster/wood crown molding around ceiling perimeter
    for sy in (-1, 1): b.soap(W - 2 * t, 6.5, 8.0, 0.8, 1, mat=Tr, M=T(0, sy * (D / 2 - t - 3.2), H - 4.0))
    for sx in (-1, 1): b.soap(6.5, D - 2 * t, 8.0, 0.8, 1, mat=Tr, M=T(sx * (W / 2 - t - 3.2), 0, H - 4.0))
    # Cute woven cream Akari pendant lantern shade hanging softly from ceiling center
    b.cyl(0.45, 42, 6, 0.05, G('Brass'), T(20, -10, H - 42))
    b.cyl(5.5, 2.0, 14, 0.2, G('Brass'), T(20, -10, H - 2.0))
    b.lathe([(0, -64), (10, -64), (21, -57), (24, -46), (20, -35), (8, -32), (0, -32)], 20, G('AkariPaper'), T(20, -10, H))
    ceil = b.done(col, root, wn=False)

    # NORTH WALL: Cottage/apartment 6-pane wooden window, deep oak sill, brass rod, flowing linen curtains & fairy arch!
    wx = [x * 100 for x in L['win_x']]; wz = [z * 100 for z in L['win_z']]
    xc = (wx[0] + wx[1]) / 2; zc = (wz[0] + wz[1]) / 2; ww_ = wx[1] - wx[0]; wh_ = wz[1] - wz[0]
    b = B('CozyRoom_Wall_N', cm); yn = D / 2 - t
    wall(b, 'x', D / 2 - t / 2, -W / 2, W / 2, 0, H, t, [(wx[0], wx[1], wz[0], wz[1])], **kw)
    b.soap(W - 2 * t, 2.4, 12.5, 0.35, 1, mat=Tr, M=T(0, yn - 1.2, 6.25))                         # baseboard
    for (xa, xb) in ((-W / 2 + t, wx[0] - 5), (wx[1] + 5, W / 2 - t)):
        b.soap(xb - xa, 3.2, 5.2, 0.5, 1, mat=Tr, M=T((xa + xb) / 2, yn - 1.6, 104))              # chair rail
    # Vertical subtle tone-on-tone beadboard trim strips on lower sage wainscoting
    Wg = G('WainscotGroove')
    for bx in range(int(-W / 2 + 24), int(W / 2 - 18), 26):
        b.box(0.8, 0.5, 86, Wg, T(bx, yn - 0.25, 56))
    # Real wooden 6-pane sash window frame & deep warm honey-oak sill for the 5 cute daisy pots!
    b.box(ww_, 0.8, wh_, G('Glass'), T(xc, D / 2 - t / 2, zc))
    # Outer cream window casing
    for (w, h, x, z) in ((ww_ + 16, 7.5, xc, wz[1] + 3.5), (7.5, wh_ + 8, wx[0] - 3.5, zc), (7.5, wh_ + 8, wx[1] + 3.5, zc)):
        b.soap(w, 2.8, h, 0.35, 1, mat=Tr, M=T(x, yn - 1.4, z))
    # Sash frame & divided wooden mullions (3 columns x 2 rows)
    for (w, h, x, z) in ((ww_, 4.2, xc, wz[0] + 2.1), (ww_, 4.2, xc, wz[1] - 2.1),
                         (4.2, wh_, wx[0] + 2.1, zc), (4.2, wh_, wx[1] - 2.1, zc),
                         (ww_, 2.8, xc, zc + 8), (2.4, wh_, wx[0] + ww_ / 3, zc), (2.4, wh_, wx[0] + 2 * ww_ / 3, zc)):
        b.soap(w, 4.6, h, 0.25, 1, mat=Tr, M=T(x, D / 2 - t / 2, z))
    # Wide deep honey-oak windowsill (28 cm deep!)
    b.soap(ww_ + 22, 28, 3.6, 0.7, 1, mat=Ok, M=T(xc, yn - 11.5, wz[0] - 1.8))
    b.soap(ww_ + 14, 3.0, 5.5, 0.4, 1, mat=Tr, M=T(xc, yn - 1.5, wz[0] - 6.0))
    # Brass curtain rod with finials & flowing sheer cream linen curtains sweeping both sides!
    rod_z = wz[1] + 15.0; rod_y = yn - 11.5
    b.cyl(1.1, ww_ + 54, 10, 0.15, G('Brass'), T(xc - ww_ / 2 - 27, rod_y, rod_z, ry=90))
    for sx in (-1, 1):
        b.sphere(2.4, 10, 6, G('Brass'), T(xc + sx * (ww_ / 2 + 27), rod_y, rod_z))
        b.box(1.8, 12, 2.2, G('Brass'), T(xc + sx * (ww_ / 2 + 16), yn - 6, rod_z))
        # Smooth high-res flowing sheer cream linen curtain panel gently gathered with a soft tie-back!
        b.curtain(66, rod_z - 18, folds=7, depth=4.4, nx=28, nz=22, tie_y=0.40,
                  tie_pull=(0.40 * sx), mat=G('LinenCurtain'),
                  M=T(xc + sx * (ww_ / 2 - 6), rod_y - 1.0, 18))
    # Delicate warm fairy-light wire & tiny golden bokeh bulbs curving softly above the window!
    fl_pts = [(xc - ww_ / 2 - 14 + (ww_ + 28) * i / 12, rod_y - 2.5,
               rod_z - 3.0 - 16.0 * sin(pi * i / 12)) for i in range(13)]
    b.tube(fl_pts, 0.16, 4, mat=G('Brass'))
    for p in fl_pts[1:-1]:
        b.sphere(1.05, 8, 5, G('FairyBulb'), T(*p))
    wn = b.done(col, root, grain=1.0)

    # Dreamy Twilight Dusk Sky + subtle out-of-focus warm evening neighborhood bokeh lights outside window!
    b = B('CozyRoom_DuskSky', cm)
    b.plane(340, 260, 1, 1, G('DuskSky'), T(xc, D / 2 + 65, zc + 10, rx=90))
    rng_s = random.Random(42)
    for _ in range(14):
        bx = xc + rng_s.uniform(-110, 110); bz = wz[0] + rng_s.uniform(6, 52)
        b.sphere(rng_s.uniform(1.8, 3.4), 8, 4, G('FairyBulb'), T(bx, D / 2 + 56, bz))
    b.done(col, root, wn=False, nodim=1)

    # SOUTH WALL: cream plaster, sage wainscot, baseboard, chair rail, discreet normal baseboard socket
    b = B('CozyRoom_Wall_S', cm); ys = -D / 2 + t
    wall(b, 'x', -D / 2 + t / 2, -W / 2, W / 2, 0, H, t, **kw)
    b.soap(W - 2 * t, 2.4, 12.5, 0.35, 1, mat=Tr, M=T(0, ys + 1.2, 6.25))
    b.soap(W - 2 * t, 3.2, 5.2, 0.5, 1, mat=Tr, M=T(0, ys + 1.6, 104))
    for bx in range(int(-W / 2 + 24), int(W / 2 - 18), 26):
        b.box(0.8, 0.5, 86, G('WainscotGroove'), T(bx, ys + 0.25, 56))
    # Normal household wall outlet tucked discreetly near desk corner
    b.soap(8.2, 1.0, 8.2, 0.3, 1, mat=Tr, M=T(195, ys + 0.5, 24))
    for x in (193.5, 196.5): b.box(0.5, 0.3, 1.4, G('Black'), T(x, ys + 1.05, 24))
    ws = b.done(col, root)

    # EAST WALL (behind the cozy writing desk): cream plaster, sage wainscot, moldings
    b = B('CozyRoom_Wall_E', cm); xe = W / 2 - t
    wall(b, 'y', W / 2 - t / 2, -D / 2, D / 2, 0, H, t, **kw)
    b.soap(2.4, D - 2 * t, 12.5, 0.35, 1, mat=Tr, M=T(xe - 1.2, 0, 6.25))
    b.soap(3.2, D - 2 * t, 5.2, 0.5, 1, mat=Tr, M=T(xe - 1.6, 0, 104))
    for by in range(int(-D / 2 + 24), int(D / 2 - 18), 26):
        b.box(0.5, 0.8, 86, G('WainscotGroove'), T(xe - 0.25, by, 56))
    b.done(col, root)

    # WEST WALL (ajar wooden door opening into quiet twilight hallway)
    b = B('CozyRoom_Wall_W', cm); xw = -W / 2 + t
    d0, d1 = L['door_y'][0] * 100, L['door_y'][1] * 100
    wall(b, 'y', -W / 2 + t / 2, -D / 2, D / 2, 0, H, t, [(d0, d1, 0, 205)], **kw)
    for (ya, yb) in ((-D / 2 + t, d0), (d1, D / 2 - t)):
        b.soap(2.4, yb - ya, 12.5, 0.35, 1, mat=Tr, M=T(xw + 1.2, (ya + yb) / 2, 6.25))
        b.soap(3.2, yb - ya, 5.2, 0.5, 1, mat=Tr, M=T(xw + 1.6, (ya + yb) / 2, 104))
    ww = b.done(col, root)

    for o in (ceil, ws, ww): o.visible_camera = False
    finish(AID, room=True, az=-38)


def cozydesk():
    """Cute honey-oak mid-century writing desk (136 x 68 x 66 cm, tabletop at z=64 cm) with sage linen desk mat,
    pleated ceramic bedside/desk lamp, pencil cup & glass bud vase."""
    AID = 'T3_PRP_CozyDesk'; col, root = asset(AID); Ok, Br = G('HoneyOak'), G('Brass')
    b = B('CozyDesk_Frame', cm)
    # Softly rounded honey-oak tabletop (top flush at z = 64.0 cm)
    b.soap(136, 68, 3.2, (2.2, 2.2, 0.8), 2, mat=Ok, M=T(0, 0, 62.4))
    # Subtle raised back pencil gallery ledge along rear edge (+Y) for cozy desk character (total H=66 cm)
    b.soap(132, 2.2, 2.0, 0.4, 1, mat=Ok, M=T(0, 32.0, 65.0))
    # Under-desk apron & two cute recessed drawers with turned antique-brass knobs
    b.soap(124, 58, 10.5, 0.6, 1, mat=Ok, M=T(0, 0, 55.6))
    for sx in (-1, 1):
        b.soap(44, 1.6, 8.2, 0.4, 1, mat=Ok, M=T(sx * 36, -29.5, 55.6))
        b.sphere(1.25, 10, 6, Br, T(sx * 36, -31.0, 55.6))
    # Four gently splayed tapered mid-century oak legs with brass foot tips
    for sx in (-1, 1):
        for sy in (-1, 1):
            p0 = V((sx * 62, sy * 29, 0.5)); p1 = V((sx * 56, sy * 24, 52.0))
            dv = p1 - p0; q = V((0, 0, 1)).rotation_difference(dv.normalized()).to_matrix().to_4x4()
            b.lathe([(0, 0), (1.4, 0), (2.4, dv.length), (0, dv.length)], 12, Ok, Mx.Translation(p0) @ q)
            b.cyl(1.5, 5.5, 10, 0.15, Br, Mx.Translation(p0) @ q)
    # Soft sage-linen stitched desk mat (flat at z = 64.0..64.25 cm)
    b.soap(72, 42, 0.25, 0.1, 1, mat=G('Teal'), M=T(0, -3, 64.12))
    b.done(col, root, grain=1.0)

    # Cute desk accents (nodim=1 so desk bbox stays exact 136 x 68 x 66 cm):
    # 1. Warm pleated-shade ceramic desk lamp on back-left corner (-48, +16, 64)
    b = B('CozyDesk_Lamp', cm)
    lx, ly, lz = -48, 16, 64.0
    b.lathe([(0, 0), (5.8, 0), (7.6, 5.5), (7.2, 12.5), (4.2, 18.0), (2.2, 20.0), (0, 20.0)],
            18, G('GlazeSage'), T(lx, ly, lz))
    b.cyl(1.1, 7.5, 10, 0.15, Br, T(lx, ly, lz + 19.5))
    # Fluted pleated cream-linen shade glowing warm 2600K amber!
    nseg = 36; r0, r1, z0, z1 = 13.8, 7.4, 24.0, 41.5
    vs = []; fs = []
    for rr, zz in ((r0, z0), (r1, z1)):
        for i in range(nseg):
            a = 2 * pi * i / nseg; rp = rr + (0.62 if i % 2 == 0 else -0.62)
            vs.append((lx + rp * cos(a), ly + rp * sin(a), lz + zz))
    for i in range(nseg):
        i2 = (i + 1) % nseg; fs.append((i, i2, nseg + i2, nseg + i))
    b._add(vs, fs, G('PleatedShade'), smooth=False)
    for rr, zz in ((r0, z0), (r1, z1)):
        b.tube([(lx + rr * cos(2 * pi * i / 24), ly + rr * sin(2 * pi * i / 24), lz + zz) for i in range(24)],
               0.22, 6, mat=Br, closed=True, up=(0, 0, 1))
    b.sphere(2.4, 10, 6, G('Lamp'), T(lx, ly, lz + 31.5))
    b.done(col, root, wn=False, nodim=1)

    # 2. Cute cream stoneware pencil jar with colored wooden pencils + tiny glass bud vase on right (+48, +18, 64)
    b = B('CozyDesk_Accents', cm)
    px, py = 46, 17
    b.lathe([(0, 0), (3.4, 0), (4.0, 1.5), (3.8, 9.8), (3.5, 10.2), (3.1, 9.6), (3.0, 1.0), (0, 1.0)],
            14, G('Ceramic'), T(px, py, 64.0))
    for i, (dx, dy, rx_, ry_, mk) in enumerate(((-1.0, 0.6, 8, -10, 'Crayon'), (1.2, -0.5, -10, 8, 'BookOchre'),
                                                (0.2, 1.0, -6, -8, 'CrayonBlue'), (-0.8, -1.0, 11, 7, 'PlantLeaf'))):
        b.cyl(0.38, 15.5, 6, 0.06, G(mk), T(px + dx, py + dy, 65.5, rx=rx_, ry=ry_))
    # Tiny clear glass bud vase next to pencil cup
    vx, vy = 34, 21
    b.lathe([(0, 0), (2.2, 0), (3.2, 3.2), (2.8, 6.8), (1.3, 10.2), (1.6, 11.4), (1.3, 11.4), (1.0, 9.8), (0, 1.0)],
            14, G('Glass'), T(vx, vy, 64.0))
    # Small flat stacked notepad & coaster
    b.soap(15, 20, 1.4, 0.25, 1, mat=G('BookPaper'), M=T(-48, -12, 64.7, rz=11))
    b.done(col, root, nodim=1)

    finish(AID, az=-34, el=18)


def adultchair():
    """Cute, plump, genuinely cozy mid-century wooden armchair with rounded armrests, plush sage-velvet cushions,
    cream knitted throw pillow, and folded knit throw blanket draped affectionately across the arm."""
    AID = 'T3_PRP_AdultChair'; col, root = asset(AID); Ok = G('HoneyOak')
    b = B('AdultChair_Frame', cm)
    # Four slightly splayed tapered wooden legs + rounded mid-century side frames & gentle armrests
    for sx in (-1, 1):
        x = sx * 32.5
        b.tube([(x, -29, 0.5), (x, -26, 36), (x, -25, 58), (x, 26, 56), (x, 30, 0.5)],
               2.2, 10, 6.0, 4, mat=Ok)
        # Sculpted gently wider curved armrest pad
        b.soap(5.6, 54, 2.8, (1.4, 2.6, 1.1), 2, mat=Ok, M=T(x, 0.5, 58.6, rx=-2))
        b.tube([(x, -25, 34), (x, 26, 31)], 1.8, 8, caps=(0, 0), mat=Ok)
    for y, z in ((-25, 34), (25, 31)):
        b.tube([(-32.5, y, z), (32.5, y, z)], 1.8, 8, caps=(0, 0), mat=Ok)
    b.tube([(-26.5, 30.5, 72), (26.5, 30.5, 72)], 1.6, 8, caps=(0, 0), mat=Ok)
    # Slatted wooden seat deck & slightly reclined back rails
    for y in range(-20, 24, 9):
        b.soap(61, 5.5, 1.6, 0.4, 1, mat=Ok, M=T(0, y, 33.5 - y * 0.06))
    b.done(col, root, grain=1.0)

    # Plump, inviting sage-velvet seat & backrest cushions (soft pillow curvature, NOT rigid blocks!)
    b = B('AdultChair_Cushion', cm)
    def puff_seat(v):
        fx = max(0.0, 1.0 - (v.x / 30.0) ** 2); fy = max(0.0, 1.0 - (v.y / 28.0) ** 2)
        return V((v.x, v.y, v.z + (2.4 if v.z > 0 else -0.6) * fx * fy))
    b.soap(59, 55, 12.5, (7.5, 7.5, 5.8), 3, xs=(-18, 0, 18), ys=(-16, 0, 16),
           mat=G('Teal'), M=T(0, -1.5, 41.2, rx=-3), warp=puff_seat)
    def puff_back(v):
        fx = max(0.0, 1.0 - (v.x / 29.0) ** 2); fz = max(0.0, 1.0 - (v.z / 21.0) ** 2)
        return V((v.x, v.y + (-2.5 if v.y < 0 else 0.8) * fx * fz, v.z))
    b.soap(58, 13.5, 42, (7.0, 6.2, 7.0), 3, xs=(-16, 0, 16), zs=(-12, 0, 12),
           mat=G('Teal'), M=T(0, 22.5, 62.5, rx=-12), warp=puff_back)
    # Cute plump cream-knitted throw pillow tucked welcomingly at an angle in the corner!
    def puff_pil(v):
        fx = max(0.0, 1.0 - (v.x / 16.5) ** 2); fz = max(0.0, 1.0 - (v.z / 15.5) ** 2)
        return V((v.x, v.y * (0.45 + 0.85 * fx * fz), v.z))
    b.soap(32, 13, 30, (6.0, 5.8, 6.0), 3, xs=(-8, 0, 8), zs=(-8, 0, 8),
           mat=G('KnitCream'), M=T(-11, 10.5, 60.5, rx=-18, ry=8, rz=22), warp=puff_pil)
    # Soft folded dusty-rose knitted throw blanket draped gracefully & naturally over the right armrest!
    b.soap(9.2, 29, 2.4, (2.8, 3.2, 1.15), 3, mat=G('KnitRose'), M=T(32.5, -2, 60.8, rz=4))
    b.soap(2.4, 28, 24, (1.1, 2.6, 2.4), 3, mat=G('KnitRose'), M=T(35.9, -2, 49.0, ry=-5, rz=4))
    b.soap(2.2, 27, 15, (1.0, 2.4, 2.2), 3, mat=G('KnitRose'), M=T(29.0, -2, 54.0, ry=8, rz=4))
    b.done(col, root)
    finish(AID, az=-36, el=16)


def bookcase():
    """Tall warm honey-oak home bookcase (120 x 36 x 196 cm) brimming with colorful cloth-bound books,
    trailing green potted vine, tiny wooden music box, framed keepsake & twinkling golden fairy lights!"""
    AID = 'T3_PRP_Bookcase'; col, root = asset(AID); Ok = G('HoneyOak')
    b = B('Bookcase_Frame', cm)
    # Warm honey-oak cabinet shell, cornice, tapered short legs & beadboard cream backing
    b.soap(120, 36, 4.2, 0.9, 1, mat=Ok, M=T(0, 0, 193.9))                        # rounded top cornice
    b.soap(114, 33, 3.0, 0.5, 1, mat=Ok, M=T(0, 0, 13.5))                         # base shelf
    for sx in (-1, 1):
        b.soap(3.2, 33, 180, 0.4, 1, mat=Ok, M=T(sx * 55.4, 0, 102))              # side cheeks
        for sy in (-1, 1):
            b.lathe([(0, 0), (1.6, 0), (2.4, 12.2), (0, 12.2)], 10, Ok, T(sx * 50, sy * 12, 0))
    b.box(110, 1.2, 179, G('CozyWall'), T(0, 15.6, 102))                          # warm cream back panel
    shelf_zs = (15.0, 50.0, 85.0, 120.0, 155.0)
    for sz in shelf_zs[1:]:
        b.soap(108, 31, 2.4, 0.35, 1, mat=Ok, M=T(0, -0.5, sz))
    b.done(col, root, grain=1.0)

    # Charming lived-in books & cozy human knick-knacks (zero uniform server blocks!)
    b = B('Bookcase_Contents', cm)
    bmats = ('BookTerra', 'BookTeal', 'BookOchre', 'BookPaper', 'BookNavy', 'BookGrey')
    rng = random.Random(77)
    for si, sz in enumerate(shelf_zs):
        z0 = sz + 1.2
        if si == 3:
            # Shelf 4: books on left + cute vintage wooden music box & ceramic bird in center + books right
            x = -51.0
            for j in range(9):
                bw = rng.uniform(2.6, 4.6); bh = rng.uniform(19, 27); bd = rng.uniform(17, 23)
                lean = 10 if j == 8 else 0
                b.soap(bw, bd, bh, 0.3, 1, mat=G(bmats[(si * 5 + j) % len(bmats)]), M=T(x + bw / 2, -13 + bd / 2, z0 + bh / 2, ry=lean))
                b.box(bw - 0.5, bd - 1.0, 0.2, G('Paper'), T(x + bw / 2, -13 + bd / 2, z0 + bh + 0.05, ry=lean))
                x += bw + 0.35
            # Cute tiny wooden music box with brass winding key
            b.soap(13, 9.5, 6.2, 0.6, 1, mat=G('DarkWood'), M=T(10, -4, z0 + 3.1, rz=-12))
            b.cyl(1.4, 2.4, 8, 0.1, G('Brass'), T(16.8, -5.5, z0 + 3.1, ry=90, rz=-12))
            # Cute round glazed cream ceramic bird figurine beside it
            b.sphere(3.6, 12, 8, G('Ceramic'), T(28, -5, z0 + 3.4) @ Mx.Diagonal((1.2, 0.85, 0.9, 1)))
            b.sphere(2.1, 10, 6, G('Ceramic'), T(24.5, -5.8, z0 + 6.4))
            # Small horizontal stack of 3 books on right
            hz = z0
            for k in range(3):
                bh_ = rng.uniform(2.8, 3.8)
                b.soap(16, 22, bh_, 0.3, 1, mat=G(bmats[(k + 2) % len(bmats)]), M=T(42, -3, hz + bh_ / 2, rz=rng.uniform(-6, 6)))
                hz += bh_ + 0.15
        elif si == 4:
            # Top shelf: books on right + small terracotta trailing potted pothos cascading gently over left shelf!
            px_, py_ = -38, -5
            b.lathe([(0, 0), (5.0, 0), (6.5, 11.5), (6.9, 12.5), (5.8, 12.5), (5.2, 1.0), (0, 1.0)], 14, G('Terracotta'), T(px_, py_, z0))
            b.cyl(5.6, 1.0, 12, 0.2, G('Soil'), T(px_, py_, z0 + 10.2))
            # Lush little leaf mound + 3 trailing green vine stems draping down over the shelf lip!
            for k in range(10):
                a = 2 * pi * k / 10; r_ = rng.uniform(2.0, 6.5)
                b.sphere(2.2, 8, 5, G('PlantLeaf'), T(px_ + r_ * cos(a), py_ + r_ * sin(a), z0 + 12.2 + rng.uniform(0, 2.5)) @ Mx.Diagonal((1.3, 0.9, 0.45, 1)))
            for vx_off, drop in ((-3.5, 22), (0.5, 30), (4.5, 18)):
                vpts = [(px_ + vx_off, py_ - 4, z0 + 11.5), (px_ + vx_off - 1.5, -16.5, z0 + 4),
                        (px_ + vx_off + 1.0, -17.5, z0 - drop * 0.5), (px_ + vx_off - 1.0, -17.0, z0 - drop)]
                b.tube(vpts, 0.28, 5, 2.0, 2, mat=G('Stem'))
                for lt in (0.35, 0.55, 0.78, 0.96):
                    lp = V(vpts[1]).lerp(V(vpts[3]), lt)
                    b.sphere(2.0, 8, 4, G('PlantLeaf'), T(lp.x + rng.uniform(-1.5, 1.5), lp.y - 0.8, lp.z, rx=30) @ Mx.Diagonal((1.2, 0.8, 0.35, 1)))
            # Small keepsake wooden frame & books on right half
            b.soap(13, 1.6, 17, 0.3, 1, mat=Ok, M=T(-8, -3, z0 + 8.5, rx=-10, rz=14))
            b.box(10, 0.4, 14, G('Paper'), T(-8, -3.7, z0 + 8.5, rx=-10, rz=14))
            x = 8.0
            for j in range(10):
                bw = rng.uniform(2.5, 4.4); bh = rng.uniform(18, 28); bd = rng.uniform(17, 23)
                if x + bw > 52: break
                b.soap(bw, bd, bh, 0.3, 1, mat=G(bmats[(si * 3 + j) % len(bmats)]), M=T(x + bw / 2, -13 + bd / 2, z0 + bh / 2))
                x += bw + 0.3
        else:
            # Lower shelves: natural clustered cloth books with breathing gaps & casual horizontal stacks
            x = -51.0
            for j in range(15):
                if x > 46: break
                if j in (5, 11) and si == 1:
                    x += 9.5; continue
                bw = rng.uniform(2.6, 4.8); bh = rng.uniform(18, 28); bd = rng.uniform(17, 24)
                lean = (9 if j in (4, 10) else 0)
                b.soap(bw, bd, bh, 0.3, 1, mat=G(bmats[(si * 4 + j) % len(bmats)]), M=T(x + bw / 2, -13 + bd / 2, z0 + bh / 2, ry=lean))
                b.box(bw - 0.5, bd - 1.0, 0.2, G('Paper'), T(x + bw / 2, -13 + bd / 2, z0 + bh + 0.05, ry=lean))
                x += bw + (0.35 if j % 4 != 3 else rng.uniform(2.5, 6.5))

    # Warm string of fairy lights draped gracefully along the bookcase cornice & top shelf lip!
    fpts = [(-54 + 108 * i / 10, -17.5, 191.5 - 8.5 * abs(sin(pi * i / 5))) for i in range(11)]
    b.tube(fpts, 0.14, 4, mat=G('Brass'))
    for p in fpts[1:-1]:
        b.sphere(0.95, 8, 5, G('FairyBulb'), T(*p))
    b.done(col, root)
    finish(AID, az=-30, el=12)


def dressing():
    """Warm, cute human room homewares: plush fringed area rug, two ceramic mugs on wooden coasters,
    5 mismatched terracotta & pastel stoneware daisy pots, round oak side table, Akari paper floor lantern,
    woven blanket basket, floating wall shelf, framed smiley drawing, round wall clock & doorstop book."""
    AID = 'T3_PRP_Dressing'; col, root = asset(AID)

    def put(b, x, y, z=0, **kw):
        o = b.done(col, root, **kw); o.matrix_basis = Mx.Translation((x, y, z)); return o

    # 1. Plush thick woven oatmeal-cream area rug with sage & terracotta border bands and cute end tassels!
    b = B('Dressing_Rug', cm)
    b.soap(220, 155, 1.4, (2.2, 2.2, 0.65), 2, mat=G('Rug'), M=T(0, 0, 0.7))
    for sx in (-1, 1):
        b.box(8.0, 146, 0.16, G('RugBorder'), T(sx * 94, 0, 1.42))
        b.box(3.2, 146, 0.16, G('RugTerra'), T(sx * 84, 0, 1.42))
        # Cute woven end fringe tassels along left and right edges
        for ty in range(-70, 74, 8):
            b.soap(7.5, 1.6, 0.5, 0.25, 1, mat=G('KnitCream'), M=T(sx * 113.5, ty, 0.35))
    put(b, 0, 0)

    # 2. Two cute curved handmade stoneware mugs on round honey-oak coasters (cream & dusty terracotta/sage)
    for i, m in enumerate(('Ceramic', 'GlazeRose')):
        b = B('Dressing_Cup_%s' % 'AB'[i], cm)
        b.cyl(5.2, 0.7, 16, 0.15, G('HoneyOak'), T(0, 0, 0))                                     # wooden coaster
        b.lathe([(0, 0.7), (3.4, 0.7), (4.5, 2.6), (4.6, 6.2), (4.2, 9.2), (3.9, 9.4),
                 (3.6, 9.0), (3.8, 2.0), (0, 1.6)], 18, G(m))
        b.tube([(4.2, 0, 7.6), (6.8, 0, 7.2), (6.9, 0, 3.8), (4.1, 0, 3.0)], 0.55, 8, 1.4, 3, caps=(0, 0), mat=G(m))
        put(b, -0.35 + i * 0.22, -0.45, 0.015)

    # 3. Five cute mismatched handmade glazed ceramic & terracotta flowerpots for the windowsill!
    pot_specs = [
        ('Terracotta', 5.2, 6.4, 11.2),
        ('Ceramic',    5.8, 5.4, 10.2),
        ('GlazeSage',  4.8, 6.0, 12.0),
        ('GlazeButter', 5.5, 6.2, 9.8),
        ('GlazeBlue',  5.0, 5.8, 11.0),
    ]
    for i, (pm, r0, r1, ph) in enumerate(pot_specs):
        b = B('Dressing_Tin_%d' % (i + 1), cm)  # keep object name prefix for clean staging
        b.lathe([(0, 0), (r0 * 0.9, 0), (r0, 0.6), (r1, ph - 1.4), (r1 + 0.5, ph - 0.8),
                 (r1 + 0.5, ph), (r1 - 0.4, ph), (r1 - 0.5, 1.0), (0, 1.0)], 16, G(pm))
        b.lathe([(0, ph - 1.8), (r1 - 0.5, ph - 2.0)], 14, G('Soil'))
        # Cute little lush rosette base leaves peeking over each flowerpot rim
        for k in range(5):
            a = 2 * pi * k / 5 + i * 0.5
            b.sphere(1.8, 8, 4, G('PlantLeaf'), T(2.4 * cos(a), 2.4 * sin(a), ph - 0.8, rx=18, rz=math.degrees(a)) @ Mx.Diagonal((1.4, 0.75, 0.35, 1)))
        put(b, -0.60 + i * 0.28, 0.35, 0.015)

    # 4. Cute round honey-oak mid-century side table (with coaster & small closed notebook)
    b = B('Dressing_SideTable', cm)
    b.cyl(22, 2.6, 22, 0.55, G('HoneyOak'), T(0, 0, 48.0))
    for k in range(3):
        a = 2 * pi * k / 3 + 0.4
        p0 = V((17.5 * cos(a), 17.5 * sin(a), 0)); p1 = V((11.5 * cos(a), 11.5 * sin(a), 48.2))
        dv = p1 - p0; q = V((0, 0, 1)).rotation_difference(dv.normalized()).to_matrix().to_4x4()
        b.lathe([(0, 0), (1.1, 0), (1.9, dv.length), (0, dv.length)], 10, G('HoneyOak'), Mx.Translation(p0) @ q)
    b.soap(13, 18, 1.6, 0.25, 1, mat=G('BookOchre'), M=T(-3, 2, 51.4, rz=18))
    b.cyl(4.5, 0.6, 14, 0.1, G('Cork'), T(10, -6, 50.6))
    put(b, 0.9, -0.5, 0)

    # 5. Warm cream Japanese-style Akari paper floor lantern (gives dreamy warm amber ambient depth!)
    b = B('Dressing_FloorLantern', cm)
    for k in range(3):
        a = 2 * pi * k / 3
        p0 = V((13 * cos(a), 13 * sin(a), 0)); p1 = V((8 * cos(a), 8 * sin(a), 18))
        dv = p1 - p0; q = V((0, 0, 1)).rotation_difference(dv.normalized()).to_matrix().to_4x4()
        b.cyl(0.85, dv.length, 8, 0.1, G('HoneyOak'), Mx.Translation(p0) @ q)
    b.lathe([(0, 14), (9, 15), (16.5, 25), (17.5, 38), (16.5, 51), (10, 61), (0, 63)], 22, G('AkariPaper'))
    for z in (22, 30, 38, 46, 54):
        rr = 17.6 * sin(pi * (z - 14) / 49.0) ** 0.55
        b.tube([(rr * cos(2 * pi * i / 24), rr * sin(2 * pi * i / 24), z) for i in range(24)], 0.12, 4, mat=G('HoneyOak'), closed=True, up=(0, 0, 1))
    b.sphere(3.0, 10, 6, G('Lamp'), T(0, 0, 38))
    put(b, -1.0, -0.4, 0)

    # 6. Cute woven wicker floor basket with a soft rolled cream blanket peeking warmly out
    b = B('Dressing_Basket', cm)
    b.lathe([(0, 0), (14, 0), (17.5, 14), (16.5, 28), (15.0, 28), (15.5, 2.0), (0, 2.0)], 18, G('Wicker'))
    for z in (6, 12, 18, 24):
        rr = 16.5 + 1.2 * sin(pi * z / 28)
        b.tube([(rr * cos(2 * pi * i / 24), rr * sin(2 * pi * i / 24), z) for i in range(24)], 0.75, 6, mat=G('Wicker'), closed=True, up=(0, 0, 1))
    # Soft rolled cream knit throw blanket peeking out!
    b.soap(23, 21, 14, (6.5, 6.5, 5.5), 2, mat=G('KnitCream'), M=T(1.5, -1.0, 26.5, rx=12, ry=-14))
    b.soap(16, 15, 10, (5.0, 5.0, 4.5), 2, mat=G('KnitRose'), M=T(-4.5, 2.5, 28.0, rx=-10, ry=16))
    put(b, -0.95, 0.35, 0)

    # 7. Cozy honey-oak floating wall shelf with brass brackets, tiny framed prints & mini succulent pot
    b = B('Dressing_WallShelf', cm)
    b.soap(86, 16, 2.6, 0.45, 1, mat=G('HoneyOak'), M=T(0, 0, 0))
    for sx in (-30, 30):
        b.box(1.4, 13, 1.6, G('Brass'), T(sx, -1, -2.1))
        b.box(1.4, 1.6, 12, G('Brass'), T(sx, 6.8, -7.2))
    # Leaning mini framed keepsake & cute mini succulent pot on the shelf
    b.soap(14, 1.4, 18, 0.3, 1, mat=G('HoneyOak'), M=T(-20, 3.0, 10.3, rx=-8, rz=4))
    b.box(11, 0.4, 15, G('Paper'), T(-20, 2.2, 10.3, rx=-8, rz=4))
    b.lathe([(0, 0), (3.4, 0), (4.2, 7.2), (3.8, 7.6), (0, 7.6)], 12, G('Terracotta'), T(24, -1, 1.3))
    for k in range(7):
        a = 2 * pi * k / 7
        b.sphere(1.6, 8, 4, G('PlantLeaf'), T(24 + 2.0 * cos(a), -1 + 2.0 * sin(a), 9.0) @ Mx.Diagonal((1.3, 0.8, 0.5, 1)))
    b.soap(15, 11, 3.0, 0.25, 1, mat=G('BookTeal'), M=T(3, 0, 2.8, rz=-5))
    b.soap(14, 10, 2.4, 0.25, 1, mat=G('BookTerra'), M=T(2, 0, 5.5, rz=6))
    put(b, 0.2, 0.9, 0.6)

    # 8. Warm honey-oak picture frame holding the robot's red-eyed crayon smiley drawing
    b = B('Dressing_Frame', cm)
    for (w, h, x, z) in ((37, 3.2, 0, 12.2), (37, 3.2, 0, -12.2), (3.2, 22, -16.9, 0), (3.2, 22, 16.9, 0)):
        b.soap(w, 2.2, h, 0.35, 1, mat=G('HoneyOak'), M=T(x, 0, z))
    b.box(31, 0.3, 21.5, G('Paper'), T(0, 0.5, 0))
    fr = put(b, -0.45, 0.85, 0.2)
    sm = place_obj('Drawing_9_Smiley', col, None, 'Dressing_FrameSmiley'); sm.parent = fr; sm.matrix_basis = T(0, -0.002, 0); sm['nodim'] = 1

    # 9. Cute round honey-oak & cream wall clock
    b = B('Dressing_WallClock', cm)
    b.lathe([(0, 0), (14.5, 0), (14.5, 3.4), (13.0, 3.8), (13.0, 2.2), (0, 2.2)], 22, G('HoneyOak'), T(0, 0, 0, rx=90))
    b.cyl(12.8, 0.4, 22, 0.05, G('Paper'), T(0, -2.3, 0, rx=90))
    for k in range(12):
        a = 2 * pi * k / 12
        b.sphere(0.45 if k % 3 == 0 else 0.25, 6, 4, G('Brass'), T(10.2 * sin(a), -2.7, 10.2 * cos(a)))
    b.box(0.65, 0.35, 7.2, G('DarkWood'), T(0, -3.0, 2.6, ry=35))
    b.box(0.55, 0.35, 9.6, G('DarkWood'), T(-1.8, -3.1, -1.8, ry=-125))
    put(b, 0.8, 0.85, 0.3)

    # 10. Vintage terracotta cloth-bound hardcover doorstop book
    b = B('Dressing_WedgeBook', cm)
    b.soap(15, 21, 3.6, 0.35, 1, mat=G('BookTerra'), M=T(0, 0, 1.8))
    b.box(14.2, 20.2, 2.8, G('Paper'), T(0.5, 0, 1.8))
    put(b, 0.55, -0.45, 0.015)

    # 11. Tall cozy indoor potted leafy corner plant in woven wicker basket (instant real-apartment warmth!)
    b = B('Dressing_CornerPlant', cm)
    b.lathe([(0, 0), (11.5, 0), (14.5, 14), (13.8, 25), (12.4, 25), (12.8, 2.0), (0, 2.0)], 16, G('Wicker'))
    b.cyl(12.2, 1.2, 14, 0.2, G('Soil'), T(0, 0, 22.0))
    rng_p = random.Random(303)
    for k, (ang, lean, h_st) in enumerate(((0.2, 14, 86), (2.3, 18, 72), (4.4, 16, 62))):
        p_pts = [(0, 0, 22), (lean * 0.45 * cos(ang), lean * 0.45 * sin(ang), 22 + h_st * 0.5),
                 (lean * cos(ang), lean * sin(ang), 22 + h_st)]
        b.tube(p_pts, 0.65, 6, 4.0, 2, mat=G('DarkWood'))
        for li in range(7):
            t_ = 0.32 + 0.68 * li / 6.0
            lp = V(p_pts[0]).lerp(V(p_pts[2]), t_)
            la = ang + li * 2.25
            b.sphere(6.8 + rng_p.uniform(-1.2, 1.5), 10, 6, G('PlantLeaf'),
                     T(lp.x + 6.5 * cos(la), lp.y + 6.5 * sin(la), lp.z + 2.0, rx=28, rz=math.degrees(la)) @ Mx.Diagonal((1.45, 0.92, 0.16, 1)))
    put(b, -1.1, 0.85, 0)

    # 12. Charming honey-wood framed wall botanical/sunset prints for the cozy sitting corner!
    for ai, (aw, ah, bg_m, ac_m) in enumerate(((42, 52, 'Paper', 'PlantLeaf'), (34, 42, 'Paper', 'Terracotta'))):
        b = B('Dressing_WallArt_%d' % (ai + 1), cm)
        for (w, h, x, z) in ((aw + 4, 2.8, 0, ah / 2 + 1.2), (aw + 4, 2.8, 0, -ah / 2 - 1.2),
                             (2.8, ah, -aw / 2 - 1.2, 0), (2.8, ah, aw / 2 + 1.2, 0)):
            b.soap(w, 2.2, h, 0.3, 1, mat=G('HoneyOak'), M=T(x, 0, z))
        b.box(aw, 0.4, ah, G(bg_m), T(0, 0.4, 0))
        # Minimalist mid-century botanical/sun geometric art motif inside the frame
        if ai == 0:
            b.tube([(0, -0.1, -15), (1.5, -0.1, 2), (-0.5, -0.1, 14)], 0.45, 6, 3.0, 2, mat=G('DarkWood'))
            for lx_, lz_, lr_ in ((-6, -6, 35), (6, -1, -35), (-5, 6, 30), (5, 10, -28)):
                b.sphere(5.2, 10, 4, G(ac_m), T(lx_, -0.15, lz_, ry=lr_) @ Mx.Diagonal((1.2, 0.12, 0.65, 1)))
        else:
            b.sphere(8.5, 14, 6, G(ac_m), T(0, -0.15, 5) @ Mx.Diagonal((1.0, 0.1, 1.0, 1)))
            b.box(24, 0.2, 10, G('GlazeSage'), T(0, -0.1, -10))
        put(b, 0.3 + ai * 0.5, 1.1, 0.3)

    for o in asset_meshes(AID): o['age'] = 2
    finish(AID, az=-32, el=24)


def cable():
    """Single quiet woven-fabric power cord running unobtrusively from the robot's back to the wall baseboard outlet."""
    AID = 'T3_PRP_Cable'; col, root = asset(AID)
    P = [V(p) for p in SPEC['stage']['cable_world_m']]
    b = B('Cable', 1.0); b.tube([p - P[0] for p in P], 0.0055, 6, 0.08, 3, mat=G('Cable'))
    b.lathe([(0, 0), (0.010, 0), (0.010, 0.028), (0, 0.028)], 8, G('Rubber'), look_at((0, 0, 0), P[0] - P[1]) @ T(0, 0, -0.028))
    o = b.done(col, root, wn=False)
    o['length_m'] = round(sum((a - e).length for a, e in zip(P, P[1:])), 2)
    finish(AID, uv=None, az=-30, el=30)


for fn in sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ('cozyroom', 'cozydesk', 'adultchair', 'bookcase', 'dressing', 'cable'):
    globals()[fn]()
save()
