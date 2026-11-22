"""Track II: Seductive Velvet Mirror Hall — deep colonnaded crimson/oxblood velvet & smoked-mirror lounge,
brass wall sconces, glossy sunken smoked-glass dance floor, art-deco 12-tier light cabinet,
12-ring brass chandelier, and a sculpted ethereal backlit silk silhouette for Her (zero WordArt slop). cm."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from lib import _fillet
import mats
G = mats.get
L = LAY['ops']


def opsroom():
    """Deep 11m x 7.6m x 4.2m seductive velvet mirror hall with 12 arched bays, velvet drapes, booths & sconces."""
    AID = 'T2_SET_OpsRoom'; col, root = asset(AID)
    W, D, H, t = L['W'] * 100, L['D'] * 100, L['H'] * 100, L['t'] * 100
    Vw, Wl, Br, Sm, Vc, Vb, Ob = (G('WallII'), G('Walnut'), G('AntiqueBrass'), G('SmokedMirror'),
                                  G('VelvetCurtain'), G('VelvetBooth'), G('ObsidianFloor'))

    # 1. Floor: sunken subfloor pit for the 8x6 smoked-glass dance floor (x in [-280..200], y in [-180..180])
    #    surrounded by sleek glossy obsidian stone floor with inlaid brass border curb
    b = B('OpsRoom_Subfloor', cm)
    b.plane(W, D, 1, 1, G('FloorII'), T(0, 0, -4.1))
    px0, px1, py0, py1 = -280, 200, -180, 180
    # Outer obsidian perimeter floor slabs (flush at z=0, 4 cm thick down to subfloor)
    b.box(px0 - (-W / 2), D, 4.0, Ob, T((-W / 2 + px0) / 2, 0, -2.0))          # West apron
    b.box(W / 2 - px1, D, 4.0, Ob, T((px1 + W / 2) / 2, 0, -2.0))              # East apron
    b.box(px1 - px0, py0 - (-D / 2), 4.0, Ob, T((px0 + px1) / 2, (-D / 2 + py0) / 2, -2.0))  # South apron
    b.box(px1 - px0, D / 2 - py1, 4.0, Ob, T((px0 + px1) / 2, (py1 + D / 2) / 2, -2.0))      # North apron
    # Gleaming antique-brass border curb framing the sunken dance floor
    for (w, d, x, y) in ((px1 - px0 + 8, 4.0, (px0 + px1) / 2, py0 - 2.0),
                         (px1 - px0 + 8, 4.0, (px0 + px1) / 2, py1 + 2.0),
                         (4.0, py1 - py0, px0 - 2.0, 0),
                         (4.0, py1 - py0, px1 + 2.0, 0)):
        b.soap(w, d, 0.8, 0.2, 1, mat=Br, M=T(x, y, 0.25))
    b.done(col, root, wn=False, nodim=1)

    # 2. Deep Coffered Dark Walnut & Brass Ceiling
    b = B('OpsRoom_Ceiling', cm)
    b.plane(W, D, 1, 1, G('CeilII'), T(0, 0, H, rx=180))
    for bx in (-480, -320, -160, 0, 160, 320, 480):
        b.soap(22, D - 2 * t, 18, 0.8, 1, mat=Wl, M=T(bx, 0, H - 9))
        b.box(24, D - 2 * t, 1.4, Br, T(bx, 0, H - 18.2))
    for by in (-210, 210):
        b.soap(W - 2 * t, 20, 16, 0.8, 1, mat=Wl, M=T(0, by, H - 8))
        b.box(W - 2 * t, 22, 1.4, Br, T(0, by, H - 16.2))
    ceil = b.done(col, root, wn=False)

    # Daylight snap-on ceiling strips (dark in seductive club mode; stark cold white in lights_on state)
    b = B('OpsRoom_Panels', cm)
    for x in (-240, -80, 80, 240):
        for y in (-110, 110):
            b.box(76, 36, 0.8, G('Tube'), T(x, y, H - 1.0))
    b.done(col, root, wn=False, on=0.0)

    # 3. North & South Velvet Colonnade Walls (6 deep bays per side = 12 bays total!)
    #    Each bay: dark velvet wall, tall smoked-bronze mirror, draped crimson velvet curtains,
    #    walnut pilasters with brass trim, curved velvet banquette booths & candlelit bistro tables.
    sconce_b = B('OpsRoom_Sconces', cm)
    candle_b = B('OpsRoom_Candles', cm)

    for side, sy in (('N', 1), ('S', -1)):
        b = B('OpsRoom_Wall_' + side, cm)
        wy = sy * (D / 2 - t / 2); wi = sy * (D / 2 - t)
        wall(b, 'x', wy, -W / 2, W / 2, 0, H, t, mat_hi=Vw)
        # Continuous walnut baseboard & upper brass curtain cornice
        b.soap(W - 2 * t, 6, 18, 0.5, 1, mat=Wl, M=T(0, wi - sy * 3, 9))
        b.soap(W - 2 * t, 12, 16, 0.6, 1, mat=Wl, M=T(0, wi - sy * 6, H - 24))
        b.cyl(1.4, W - 2 * t - 20, 10, 0.2, Br, T(-W / 2 + t + 10, wi - sy * 16, 378, ry=90))

        # 7 fluted walnut-and-brass pilasters dividing the 6 recessed bays
        for px in (-480, -320, -160, 0, 160, 320, 480):
            b.soap(26, 22, H - 18, 0.8, 1, mat=Wl, M=T(px, wi - sy * 11, (H - 18) / 2))
            b.soap(30, 26, 22, 0.8, 1, mat=Wl, M=T(px, wi - sy * 13, 11))                # plinth
            b.soap(29, 25, 5, 0.4, 1, mat=Br, M=T(px, wi - sy * 12.5, 24))               # brass plinth ring
            b.soap(29, 25, 6, 0.4, 1, mat=Br, M=T(px, wi - sy * 12.5, H - 30))           # brass capital ring
            # Vertical brass inlay stripe up pilaster face
            b.box(2.4, 1.0, H - 70, Br, T(px, wi - sy * 22.3, H / 2))
            # Art-deco brass & warm frosted amber wall sconce (skip outermost edges)
            if abs(px) <= 360:
                sy_f = wi - sy * 24.5
                b.soap(9.0, 2.2, 34, 0.5, 1, mat=Br, M=T(px, wi - sy * 22.8, 215))       # brass backplate
                for sz in (198, 232):
                    b.cyl(3.2, 2.2, 10, 0.2, Br, T(px, sy_f, sz))
                sconce_b.cyl(2.5, 32, 12, 0.3, G('SconceGlow'), T(px, sy_f, 199))

        # 6 recessed bays per side: tall smoked mirror + flanking swept crimson velvet curtains
        for bi, cx in enumerate(L['bays_x']):
            cx *= 100
            # Recessed smoked-bronze architectural mirror with brass arch-frame
            b.soap(112, 3.0, 286, 0.6, 1, mat=Br, M=T(cx, wi - sy * 2.5, 196))
            b.box(104, 1.4, 278, Sm, T(cx, wi - sy * 4.2, 196))
            # Flanking sweeping crimson velvet drapery panels (tied gently toward pilasters!)
            for sx_c in (-1, 1):
                M_cur = T(cx + sx_c * 52, wi - sy * 15, 2, rz=(0 if sy == 1 else 180))
                b.curtain(46, 374, folds=4, depth=5.5, nx=14, nz=8, tie_y=0.38,
                          tie_pull=(0.32 * sx_c * (1 if sy == 1 else -1)), mat=Vc, M=M_cur)
            # Cozy curved oxblood-velvet banquette booth & candlelit brass bistro table in the 4 inner bays
            if 1 <= bi <= 4:
                by_b = wi - sy * 44
                b.soap(126, 62, 16, 4.0, 2, mat=Wl, M=T(cx, by_b, 8))                    # dark walnut base
                b.soap(124, 58, 28, (6, 6, 5), 2, mat=Vb, M=T(cx, by_b, 30))             # plush velvet seat
                b.soap(124, 18, 66, (5, 5, 6), 2, mat=Vb, M=T(cx, wi - sy * 22, 68))     # velvet backrest
                # Vertical channel tuft ribs on velvet booth backrest
                for tx in range(-48, 52, 16):
                    b.cyl(3.2, 60, 8, 0.8, Vb, T(cx + tx, wi - sy * 31, 38))
                # Round walnut & brass cocktail table with warm glowing amber votive candle
                ty_t = wi - sy * 106
                b.cyl(24, 2.4, 18, 0.4, Wl, T(cx, ty_t, 56))
                b.tube([(cx + 24.1 * cos(2 * pi * i / 24), ty_t + 24.1 * sin(2 * pi * i / 24), 57.2) for i in range(24)],
                       0.65, 6, mat=Br, closed=True, up=(0, 0, 1))
                b.cyl(1.8, 55, 10, 0.2, Br, T(cx, ty_t, 1.5))
                b.cyl(15, 2.2, 16, 0.4, Br, T(cx, ty_t, 0))
                # Tiny warm glowing amber glass votive candle on each cocktail table
                b.cyl(3.6, 1.2, 12, 0.2, Br, T(cx + 4, ty_t - sy * 3, 58.4))
                candle_b.cyl(3.1, 7.2, 12, 0.4, G('CandleGlow'), T(cx + 4, ty_t - sy * 3, 59.4))

        ob_w = b.done(col, root)
        if side == 'S':
            ws = ob_w

    sconce_b.done(col, root, wn=False, on=1.0, on_state='club')
    candle_b.done(col, root, wn=False, on=1.0, on_state='club')

    # 4. East Wall (behind the robot's walnut cabaret table): grand recessed velvet stage apse + walnut panels
    b = B('OpsRoom_Wall_E', cm); xe = W / 2 - t
    wall(b, 'y', W / 2 - t / 2, -D / 2, D / 2, 0, H, t, mat_hi=Vw)
    b.soap(6, D - 2 * t, 18, 0.5, 1, mat=Wl, M=T(xe - 3, 0, 9))
    # Fluted walnut paneling flanks & tall central backlit crimson velvet drapery stage
    for sy in (-1, 1):
        b.soap(18, 195, H - 18, 0.8, 1, mat=Wl, M=T(xe - 9, sy * 265, (H - 18) / 2))
        b.soap(3.5, 130, 290, 0.6, 1, mat=Br, M=T(xe - 18.5, sy * 265, 196))
        b.box(1.5, 122, 282, Sm, T(xe - 20.4, sy * 265, 196))
    # Grand sweeping crimson velvet stage drape behind the robot's table (y in [-160..160])
    b.curtain(320, 386, folds=11, depth=8.0, nx=32, nz=10, mat=Vc, M=T(xe - 12, 0, 2, rz=-90))
    b.cyl(1.6, 330, 10, 0.2, Br, T(xe - 16, -165, 390, rx=-90))
    b.done(col, root)

    # 5. West Wall (far doorway + tall twilight arched Venetian-blind windows for Lights On reality snap)
    b = B('OpsRoom_Wall_W', cm); xw = -W / 2 + t
    d0, d1 = L['door_y'][0] * 100, L['door_y'][1] * 100
    wins_w = ((-280, -135, 70, 310), (135, 280, 70, 310))
    wall(b, 'y', -W / 2 + t / 2, -D / 2, D / 2, 0, H, t, [(d0, d1, 0, 205)] + list(wins_w), mat_hi=Vw)
    # Walnut & brass door surround + tall Venetian-blind windows
    b.soap(12, 118, 14, 0.6, 1, mat=Wl, M=T(xw + 6, 0, 212))
    b.box(13, 120, 2.2, Br, T(xw + 6.5, 0, 205.5))
    for (ya, yb, za, zb) in wins_w:
        yc = (ya + yb) / 2; zc = (za + zb) / 2
        b.box(1.0, yb - ya, zb - za, G('Glass'), T(-W / 2 + t / 2, yc, zc))
        for (dw, hw, yy, zz) in ((yb - ya + 12, 6, yc, za - 2), (yb - ya + 12, 6, yc, zb + 2),
                                 (6, zb - za + 12, ya - 2, zc), (6, zb - za + 12, yb + 2, zc)):
            b.soap(10, dw, hw, 0.4, 1, mat=Wl, M=T(xw + 4, yy, zz))
        for i in range(36):
            b.box(3.2, yb - ya - 6, 0.3, G('Blind'), T(xw + 4, yc, za + 4 + i * 6.4, ry=52))
    ww = b.done(col, root)
    b = B('OpsRoom_Sky', cm); b.plane(D, 360, 1, 1, G('Strip'), T(-W / 2 - 45, 0, 190, ry=90))
    b.done(col, root, wn=False, nodim=1, glow=0.05, tint=hexc('#1B283A')[:3])

    # 6. Intimate Dark Walnut & Brass Cabaret Writing Table (exact z = 64 cm top for robot kinematics!)
    tx, ty, td, tl, th = [v * 100 for v in L['table']]
    b = B('OpsRoom_Table', cm)
    b.soap(td, tl, 3.6, (2.2, 2.2, 0.8), 2, mat=Wl, M=T(tx, ty, th - 1.8))
    # Subtle inlaid antique-brass edge trim around the cabaret table
    for (w, d, x, y) in ((td - 8, 0.8, tx, ty - tl / 2 + 4), (td - 8, 0.8, tx, ty + tl / 2 - 4),
                         (0.8, tl - 8, tx - td / 2 + 4, ty), (0.8, tl - 8, tx + td / 2 - 4, ty)):
        b.box(w, d, 0.15, Br, T(x, y, th + 0.04))
    # Sculpted tapered walnut legs with brass ferrules
    for sx in (-1, 1):
        for sy in (-1, 1):
            lx, ly = tx + sx * (td / 2 - 9), ty + sy * (tl / 2 - 12)
            b.lathe([(0, 0), (1.7, 0), (2.2, 10), (2.8, th - 4), (0, th - 4)], 12, Wl, T(lx, ly, 0))
            b.cyl(1.85, 8.5, 12, 0.15, Br, T(lx, ly, 0))
    b.soap(td - 22, tl - 28, 6.5, 0.5, 1, mat=Wl, M=T(tx, ty, th - 6.8))
    # Small seductive brass & frosted-amber cabaret lamp on the far corner of the table
    lx0, ly0 = tx + 16, ty + 54
    b.lathe([(0, 0), (6.5, 0), (6.0, 1.8), (2.2, 3.5), (1.2, 26), (0, 26)], 14, Br, T(lx0, ly0, th))
    b.lathe([(10.5, 22), (11.2, 22.5), (7.0, 34), (6.4, 34), (10.0, 22)], 18, G('VelvetCurtain'), T(lx0, ly0, th))
    b.sphere(3.0, 10, 6, G('CandleGlow'), T(lx0, ly0, th + 26.5))
    b.done(col, root, grain=1.0)

    for o in (ceil, ws, ww): o.visible_camera = False
    finish(AID, room=True, az=-38)


def rack12():
    """Art-Deco 12-Tier Walnut & Brass Illuminated Lounge Cabinet (replaces IT server rack; preserves 12 glowing tiers)."""
    AID = 'T2_PRP_Rack12'; col, root = asset(AID); Wl, Br = G('Walnut'), G('AntiqueBrass')
    b = B('Rack_Frame', cm)
    # Sleek walnut outer case & plinth (72 x 42 x 235 cm)
    b.soap(72, 42, 10, 0.8, 1, mat=Wl, M=T(0, 0, 5))
    b.soap(72, 42, 7, 0.8, 1, mat=Wl, M=T(0, 0, 231.5))
    for sx in (-1, 1):
        b.soap(4.0, 40, 218, 0.5, 1, mat=Wl, M=T(sx * 34, 0, 119))
        b.box(1.4, 1.4, 218, Br, T(sx * 33.8, -20.2, 119))
    b.box(64, 2.0, 218, G('SmokedMirror'), T(0, 18.5, 119))                      # mirrored cabinet back!
    for i in range(12):
        z = 14 + i * 17.6
        b.soap(64, 36, 1.8, 0.3, 1, mat=Wl, M=T(0, -1, z))
        b.box(64, 1.2, 1.8, Br, T(0, -19.2, z))
        # Subtle vintage amber/smoked glassware silhouettes resting naturally on alternating shelves
        for k in range(3):
            gx = -20 + k * 20 + ((i * 7) % 7 - 3)
            gh = 9.5 + ((i + k) % 3) * 1.8
            b.lathe([(0, 0), (2.4, 0), (2.6, gh * 0.55), (1.1, gh * 0.78), (1.1, gh), (0, gh)],
                    10, G('Glass' if (i + k) % 2 else 'SmokedMirror'), T(gx, -4 + (k % 2) * 5, z + 0.9))
    b.done(col, root)
    for i in range(12):
        z = 14 + i * 17.6
        b = B('Rack_Strip_%02d' % (i + 1), cm)
        b.box(61, 1.2, 1.1, G('Strip'), T(0, -16.8, z + 15.8))
        b.done(col, root, wn=False, glow=2.6, tint=hexc(PAL['II']['amber'])[:3], unit=i + 1)
    finish(AID, az=-28, el=8)


def mirrordrum():
    """Sculptural 12-Ring Vintage Antique-Brass & Faceted Crystal Chandelier Drum (preserves MirrorDrum_Rig)."""
    AID = 'T2_PRP_MirrorDrum'; col, root = asset(AID)
    arm = armature('MirrorDrum_Rig', col, [('spin', (0, 0, -0.08), (0, 0, -0.44), None, (0, -1, 0))], root)
    limit(arm, 'spin', y=(-360, 360))
    b = B('MirrorDrum_Mount', cm)
    b.lathe([(0, 0), (9.5, 0), (9.5, -2.5), (5.5, -4.5), (1.8, -5.0), (1.8, -11.0), (0, -11.0)], 16, G('AntiqueBrass'))
    b.done(col, root)
    b = B('MirrorDrum_Drum', cm)
    # Inner warm golden chandelier core
    b.lathe([(0, -11.0), (13.0, -11.0), (15.0, -28.0), (9.0, -42.0), (0, -44.0)], 18, G('SconceGlow'))
    # 12 stepped faceted antique-brass & mirror-crystal chandelier rings (tiered art-deco silhouette)
    for i in range(12):
        t = i / 11.0
        zt = -12.0 - i * 3.0
        rad_r = 38.0 * sin(pi * (0.18 + 0.68 * t)) ** 0.72
        rad_r = max(13.0, rad_r)
        # Brass ring frame + faceted mirror crystal facets
        b.tube([(rad_r * cos(2 * pi * k / 24), rad_r * sin(2 * pi * k / 24), zt) for k in range(24)],
               0.55, 6, mat=G('AntiqueBrass'), closed=True, up=(0, 0, 1))
        f = b.lathe([(rad_r - 1.2, zt - 0.3), (rad_r + 0.6, zt - 1.4), (rad_r - 1.2, zt - 2.6)],
                    20, G('Chrome'), T(rz=i * 9.0))
        for x in f: x.smooth = False
    bone_parent(b.done(col, wn=False, angle=12, on=1.0), arm, 'spin')
    pose(arm, {'spin': (0, 0, 0)}, 1); pose(arm, {'spin': (0, 32, 0)}, 20)
    finish(AID, az=-25, el=10)


def wallscreen():
    """Brass-Framed Smoked Cinema Mirror Alcove (no harsh Windows-blue rectangle)."""
    AID = 'T2_PRP_WallScreen'; col, root = asset(AID)
    b = B('WallScreen', cm)
    b.soap(240, 8.0, 145, 0.8, 1, mat=G('Walnut'), M=T(0, 0, 0))
    b.soap(228, 3.0, 133, 0.5, 1, mat=G('AntiqueBrass'), M=T(0, -3.2, 0))
    b.plane(218, 123, 1, 1, G('SmokedMirror'), T(0, -4.1, 0, rx=90))
    b.done(col, root, wn=False, on=1.0)
    finish(AID, az=-22, el=5)


def her():
    """Sculpted Haute-Couture Luminous Dancer Silhouette — smooth Subsurf midnight-velvet gown with
    sweeping off-shoulder silk stole/cape, sculpted chignon-hair poised head (never bald alien egg!),
    whisper-thin golden gossamer light threads (never clunky neon noodles), and subtle bokeh motes."""
    AID = 'T2_CHR_Her'; col, root = asset(AID)
    arm = armature('Her_Rig', col, [('spin', (0, 0, 0), (0, 0, 0.35), None, (0, -1, 0))], root)
    limit(arm, 'spin', y=(-360, 360))

    # 1. Flowing couture evening gown + draped silk stole/shoulders + poised head & chignon hair (z = 1..167 cm)
    b = B('Her_Silhouette', cm)
    # Profile: (z_cm, rx_cm, ry_cm, x_sway, y_sway, pleat_amp, pleat_freq)
    prof = [
        (1.0,  34.0, 31.5,  0.0,  0.5, 3.8, 11),   # lush sweeping floor-length silk hem
        (12.0, 30.5, 28.0,  0.4,  0.2, 3.3, 11),
        (26.0, 25.5, 23.2,  0.9, -0.3, 2.6, 11),
        (44.0, 20.8, 18.4,  1.5, -0.6, 1.9, 11),
        (64.0, 17.5, 15.0,  1.9, -0.3, 1.2, 11),
        (82.0, 16.4, 13.8,  1.8,  0.4, 0.6, 11),   # hip curve with graceful contrapposto sway
        (94.0, 13.4, 11.2,  1.0,  0.6, 0.28, 11),
        (104.0, 9.6,  8.0,  0.3,  0.4, 0.14, 11),  # slender sculpted couture waist
        (114.0, 11.8, 9.6, -0.4, -0.1, 0.10, 11),
        (124.0, 14.4, 10.8, -0.8, -0.4, 0.08, 11), # bodice
        (132.0, 17.2, 10.6, -0.7, -0.1, 0.35, 7),  # soft draped off-shoulder silk wrap
        (136.5, 14.8, 8.6,  -0.5,  0.0, 0.15, 7),  # delicate collarbone/shoulders
        (140.5, 4.8,  4.5,  -0.2,  0.0, 0.0,  7),  # slender neck base
        (147.0, 4.1,  4.2,   0.0, -0.3, 0.0,  7),  # neck
        (151.0, 6.2,  6.8,   0.3, -0.9, 0.0,  7),  # soft chin & tilted jawline
        (156.5, 7.6,  8.6,   0.5, -1.2, 0.0,  7),  # serene head silhouette
        (162.0, 7.4,  8.4,   0.4, -0.8, 0.0,  7),
        (166.2, 4.4,  4.8,   0.2, -0.4, 0.0,  7),
        (167.4, 0.0,  0.0,   0.1, -0.3, 0.0,  7),
    ]
    seg = 48
    vs = []; fs = []; rings = []
    for k, (z, rx, ry, ox, oy, pa, pf) in enumerate(prof):
        if rx < 1e-4:
            rings.append((len(vs), 1)); vs.append((ox, oy, z))
        else:
            twist = (1.0 - z / 132.0) * 1.45 if z < 132.0 else 0.0
            rings.append((len(vs), seg))
            for j in range(seg):
                a = 2 * pi * j / seg
                pleat = 1.0 + (pa / max(rx, 1.0)) * sin(pf * a + twist)
                dz = (1.0 * sin(pf * a + twist)) if k == 0 else 0.0
                vs.append((ox + rx * pleat * cos(a), oy + ry * pleat * sin(a), z + dz))
    for r0, r1 in zip(rings, rings[1:]):
        for j in range(seg):
            j2 = (j + 1) % seg
            if r1[1] == 1: fs.append((r0[0] + j, r0[0] + j2, r1[0]))
            else: fs.append((r0[0] + j, r0[0] + j2, r1[0] + j2, r1[0] + j))
    b._add(vs, fs, G('Her'), smooth=True)

    # Sculpted Wong Kar-wai low chignon bun & soft swept-back silk-shadow hair silhouette (gives unmistakable human poise!)
    b.sphere(5.8, 16, 10, G('Her'), T(0.6, 5.4, 156.2, rx=14) @ Mx.Diagonal((1.05, 0.92, 0.95, 1)))
    b.sphere(3.6, 12, 8, G('Her'), T(0.4, 8.6, 154.0) @ Mx.Diagonal((1.0, 0.85, 0.9, 1)))
    # Flowing off-shoulder opera silk shawl draping softly from upper arms/elbows down one flank (never sticks above shoulders!)
    stole_v = []
    nu, nv = 28, 14
    for j in range(nv + 1):
        v = j / nv  # 0 soft upper wrap below shoulders .. 1 trailing silk cascade
        z = 126.5 - v * 58.0 - 4.0 * sin(v * pi)
        for i in range(nu + 1):
            u = i / nu
            ang = -0.30 * pi + u * 1.35 * pi + v * 0.45
            # Tuck upper edge smoothly around upper-arm silhouette, flaring organically as it drapes downward
            rad_s = (13.2 + 5.2 * (v ** 0.7) + 2.0 * sin(v * pi)) * (1.0 + 0.10 * sin(u * 5 * pi + v * 2.2))
            rad_s *= (1.0 + 0.25 * v * sin(u * pi))
            sx_ = min(max(rad_s * cos(ang), -33.0), 33.0)
            sy_ = min(max(rad_s * sin(ang), -33.0), 33.0)
            stole_v.append((sx_, sy_, z - 2.2 * (1 - sin(u * pi)) * (1 - v)))
    stole_f = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i)
               for j in range(nv) for i in range(nu)]
    b._add(stole_v, stole_f, G('Her'), smooth=True)

    sil = b.done(col, angle=75)
    sub_m = sil.modifiers.new('Subsurf', 'SUBSURF'); sub_m.levels = 1; sub_m.render_levels = 1
    bone_parent(sil, arm, 'spin')

    # 2. Twelve Whisper-Fine Golden-Amber Gossamer Silk Threads (delicate perfume/light trails, NEVER thick worms!)
    b = B('Her_Ribbons', cm)
    for k in range(12):
        a0 = 2 * pi * k / 12.0
        z0 = 4.0 + (k % 4) * 12.0
        z1 = 104.0 + (k % 3) * 16.0
        npts = 32
        pts = []; rs = []
        for i in range(npts):
            t = i / (npts - 1)
            z = z0 + (z1 - z0) * t
            env = (34.2 * (1 - t) ** 1.35 + 11.2 + 3.2 * sin(t * pi)) * (0.95 + 0.06 * (k % 3))
            ang = a0 + t * 2.85
            pts.append((min(max(env * cos(ang), -35.0), 35.0), min(max(env * sin(ang), -35.0), 35.0), z))
            rs.append(0.11 * sin(pi * (0.05 + 0.90 * t)) + 0.03)
        b.tube(pts, 0.09, 6, caps=(1, 1), mat=G('HerRibbon'), rs=rs)
    rib = b.done(col, wn=False); bone_parent(rib, arm, 'spin')

    # 3. Delicate micro golden-rose bokeh sparks drifting gently in her spotlight
    b = B('Her_Sparks', cm)
    rng = random.Random(4417)
    for i in range(36):
        ang = rng.uniform(0, 2 * pi); rr = rng.uniform(15.0, 34.0); zz = rng.uniform(14.0, 158.0)
        b.sphere(rng.uniform(0.20, 0.44), 6, 4, G('HerSpark'), T(rr * cos(ang), rr * sin(ang), zz))
    sp = b.done(col, wn=False, nodim=1); bone_parent(sp, arm, 'spin')

    pose(arm, {'spin': (0, 0, 0)}, 1); pose(arm, {'spin': (0, 28, 0)}, 20)
    finish(AID, uv=None, az=-18, el=6)


for fn in sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ('opsroom', 'rack12', 'mirrordrum', 'wallscreen', 'her'):
    globals()[fn]()
save()
