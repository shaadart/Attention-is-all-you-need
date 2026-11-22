"""Surrounding Neighbourhood, Institutional Compound, Palm-Lined Boulevard, Y-Interchange,
Date Palms, Citrus Groves, Vehicles, Terrain & Distant Hormozgan Mountains Builder.

Spatially mapped directly to Reference Image 1 (Vantor Before/After Satellite) & Image 2 (horizon):
  - Central Walled Compound (X: -25..+145 m, Y: -26..+135 m):
      * SW Sub-Compound: Shajareh Tayyebeh Primary School (built in build_school.py)
      * Central Dark Rectangular Sports Court (X = +36, Y = +8)
      * Flanking Twin Long Rectangular Classroom/Compound Blocks & Northern/Eastern Compound Buildings
      * Dual-state: 05A_COMPOUND_BUILDINGS_INTACT vs 05B_COMPOUND_BUILDINGS_DESTROYED (rubble + blast craters!)
  - Diagonal Dual-Carriageway Palm-Lined Boulevard (running full width along Y = -32..-56 m)
      * Planted median island, date palms, double-arm streetlamps, crosswalks, vehicles
      * Sweeping Y-Interchange Off-Ramp branching South around X = +46 m, Y = -56..-160 m!
  - Dense Western & Southwestern Residential Neighbourhood (X: -215..-30 m, Y: -145..+175 m):
      * 90+ distinct 1-2 story southern Iranian courtyard homes (ochre/cream/terracotta plaster,
        walled courtyards, arched painted doors, roof parapets, staircase penthouses, blue/white water tanks,
        evaporative coolers, satellite dishes, fluttering laundry lines, corner grocery awning, power lines!)
  - NE Walled Orchard Parcel (X: +155..+245 m, Y: +15..+145 m) & SE Palm/Citrus Grove Grid (X: +65..+185 m, Y: -78..-175 m)
  - Undulating Hormozgan Coastal Plain + Distant Stratified Arid Mountain Ridge (Image 2 right horizon!)
"""
import math
import random
from math import radians as rad, sin, cos, pi
import bpy
from mathutils import Vector as V, Matrix as Mx
from common import MeshBuilder, T, get_coll, link_instance


# =============================================================================
# 1. REUSABLE INSTANCED PROPS: DATE PALMS, SHADE TREES, VEHICLES, ROOFTOP GEAR
# =============================================================================
def _make_date_palm_mesh(M, seed=1, height=9.5, lean=0.45):
    """Authentic Phoenix dactylifera date palm with ringed curved trunk & 18 graceful arching fronds."""
    rng = random.Random(seed)
    mb = MeshBuilder(f'VEG_DatePalm_{seed}')
    # Curved ringed fibrous trunk
    n_seg = 10
    pts = []
    rs = []
    ang_lean = rng.uniform(0, 2 * pi)
    for i in range(n_seg + 1):
        t = i / n_seg
        z = t * height
        dr = lean * (t ** 1.6)
        pts.append((dr * cos(ang_lean), dr * sin(ang_lean), z))
        # Taper slightly upward with slight crown bulge
        r = 0.28 * (1.0 - 0.35 * t) + (0.04 if i == n_seg else 0.0)
        rs.append(r)
    mb.tube(pts, r=0.22, seg=8, caps=(1, 1), mat=M['VEG_PalmTrunk'], rs=rs)
    # Leaf-scar collars up trunk
    for i in range(1, n_seg):
        p = V(pts[i])
        mb.cyl(rs[i] * 1.12, 0.22, seg=8, bevel=0.04, mat=M['VEG_PalmTrunk'], M=T(p.x, p.y, p.z - 0.11))

    top = V(pts[-1])
    # 3 tiers of gracefully arching pinnate date-palm fronds (18 fronds total!)
    for tier, (n_f, pitch_deg, length) in enumerate([(6, 48.0, 2.7), (7, 18.0, 3.3), (5, -16.0, 3.0)]):
        for k in range(n_f):
            az = 2.0 * pi * (k + tier * 0.37) / n_f + rng.uniform(-0.14, 0.14)
            ca, sa = cos(az), sin(az)
            # Spine curve arching out & drooping down
            f_pts = []
            for j in range(6):
                u = j / 5.0
                r_xy = length * u
                dz = math.sin(rad(pitch_deg)) * length * u - (0.95 + tier * 0.25) * (u ** 2.1)
                f_pts.append((top.x + ca * r_xy, top.y + sa * r_xy, top.z + dz))
            mb.tube(f_pts, r=0.025, seg=4, caps=(0, 1), mat=M['VEG_PalmFrond'],
                    rs=[0.042, 0.034, 0.026, 0.020, 0.014, 0.008])
            # V-folded frond leaflet blade ribbon along spine
            for j in range(1, 5):
                p0, p1 = V(f_pts[j]), V(f_pts[j + 1])
                mid = (p0 + p1) * 0.5
                tang = (p1 - p0).normalized()
                side = V((-sa, ca, 0.0))
                w_leaf = 0.42 * math.sin(pi * (j / 5.2))
                for sgn in (-1.0, 1.0):
                    v0 = p0
                    v1 = p1
                    v2 = p1 + side * (sgn * w_leaf) - V((0, 0, 0.18 * w_leaf))
                    v3 = p0 + side * (sgn * w_leaf) - V((0, 0, 0.18 * w_leaf))
                    mb._add([v0, v1, v2, v3], [(0, 1, 2, 3)], mat=M['VEG_PalmFrond'], smooth=True)
    return mb.to_mesh(angle=55.0)


def _make_shade_tree_mesh(M, seed=1, height=5.8, crown_r=2.8):
    """Hero photorealistic multi-branched southern Iranian neem/ficus shade tree with
    hundreds of angular intersecting leafy twig cards (zero smooth cartoon balls!).
    """
    rng = random.Random(seed + 100)
    mb = MeshBuilder(f'VEG_ShadeTree_{seed}')
    # Gnarled multi-segment main trunk + 6 primary spreading limbs + 18 secondary woody twigs
    mb.tube([(0, 0, 0), (0.08, -0.05, height * 0.24), (-0.03, 0.04, height * 0.44)],
            r=0.18, seg=8, mat=M['VEG_PalmTrunk'], rs=[0.26, 0.20, 0.14])
    twig_tips = []
    for k in range(6):
        az = 2.0 * pi * k / 6.0 + rng.uniform(-0.22, 0.22)
        br_r = crown_r * rng.uniform(0.45, 0.72)
        br_z = height * rng.uniform(0.64, 0.84)
        mid = (br_r * 0.48 * cos(az), br_r * 0.48 * sin(az), height * 0.55)
        tip = (br_r * cos(az), br_r * sin(az), br_z)
        mb.tube([(-0.03, 0.04, height * 0.42), mid, tip], r=0.07, seg=6, mat=M['VEG_PalmTrunk'], rs=[0.11, 0.068, 0.038])
        twig_tips.append(tip)
        # 3 forked secondary woody branches radiating off each main limb
        for j in range(3):
            az2 = az + rng.uniform(-0.85, 0.85)
            r2 = crown_r * rng.uniform(0.32, 0.55)
            t2 = (tip[0] + r2 * cos(az2), tip[1] + r2 * sin(az2), tip[2] + rng.uniform(-0.25, 0.65))
            mb.tube([tip, t2], r=0.025, seg=5, mat=M['VEG_PalmTrunk'], rs=[0.036, 0.016])
            twig_tips.append(t2)

    # Populate dense organic angular crossed leaf-spray diamond fronds around every twig tip (220+ leaf cards!)
    # Gives airy dappled sky-gaps and crisp ragged sunlit silhouettes (100% photorealistic from close-up & aerial!)
    leaf_centers = list(twig_tips) + [(0.0, 0.0, height * 0.86), (0.3, -0.2, height * 0.78), (-0.3, 0.25, height * 0.80)]
    for (cx, cy, cz) in leaf_centers:
        for _ in range(11):
            ox = cx + rng.uniform(-0.72, 0.72)
            oy = cy + rng.uniform(-0.72, 0.72)
            oz = cz + rng.uniform(-0.48, 0.52)
            w_l = rng.uniform(0.32, 0.64)
            h_l = rng.uniform(0.24, 0.52)
            # Tilted diamond/leaf-cluster quad with slight cup bend
            m_l = T(ox, oy, oz, rx=rng.uniform(-68, 68), ry=rng.uniform(-68, 68), rz=rng.uniform(0, 360))
            pts_q = [(-w_l * 0.5, 0.0, 0.0), (0.0, -h_l * 0.5, 0.07), (w_l * 0.5, 0.0, 0.0), (0.0, h_l * 0.5, -0.05)]
            mb._add(pts_q, [(0, 1, 2, 3)], mat=M['VEG_TreeLeaf'], M=m_l, smooth=False)
    return mb.to_mesh(angle=35.0)


def _make_vehicle_meshes(M):
    """Create 2 detailed instanced regional vehicle meshes: sedan (Peugeot/Pride style) & white pickup."""
    # 1. Sedan (4.25 m x 1.72 m x 1.44 m)
    sb = MeshBuilder('VEH_Sedan')
    sb.soap(1.70, 4.18, 0.56, 0.09, 2, mat=M['VEH_Paint'], M=T(0, 0, 0.54))
    sb.soap(1.48, 1.98, 0.52, 0.12, 2, mat=M['VEH_Paint'], M=T(0, 0.18, 1.02))
    # Windshield, rear glass & side windows
    sb.soap(1.42, 0.08, 0.44, 0.02, 1, mat=M['VEH_Glass'], M=T(0, -0.78, 1.02, rx=-28.0))
    sb.soap(1.40, 0.08, 0.42, 0.02, 1, mat=M['VEH_Glass'], M=T(0, 1.14, 1.02, rx=28.0))
    sb.soap(1.50, 1.56, 0.38, 0.02, 1, mat=M['VEH_Glass'], M=T(0, 0.18, 1.02))
    # Bumpers & 4 wheels
    sb.soap(1.72, 0.14, 0.22, 0.04, 1, mat=M['VEH_Tire'], M=T(0, -2.06, 0.36))
    sb.soap(1.72, 0.14, 0.22, 0.04, 1, mat=M['VEH_Tire'], M=T(0, +2.06, 0.36))
    for sx in (-0.82, 0.82):
        for sy in (-1.28, 1.28):
            sb.cyl(0.31, 0.20, seg=14, bevel=0.03, mat=M['VEH_Tire'], M=T(sx, sy, 0.31, ry=90.0), axis='Z', centered=True)
            sb.cyl(0.18, 0.22, seg=12, bevel=0.02, mat=M['NB_SatDish'], M=T(sx, sy, 0.31, ry=90.0), axis='Z', centered=True)
    sedan_me = sb.to_mesh(angle=38.0)

    # 2. Utility Pickup Truck (4.65 m x 1.78 m x 1.62 m)
    pb = MeshBuilder('VEH_Pickup')
    pb.soap(1.76, 4.55, 0.62, 0.08, 2, mat=M['VEH_Paint'], M=T(0, 0, 0.62))
    pb.soap(1.58, 1.48, 0.64, 0.10, 2, mat=M['VEH_Paint'], M=T(0, -0.45, 1.18))
    pb.soap(1.52, 1.22, 0.48, 0.02, 1, mat=M['VEH_Glass'], M=T(0, -0.46, 1.20))
    pb.box(1.54, 1.85, 0.42, M['SHJ_WinFrame'], T(0, 1.25, 0.78))  # dark truck bed interior
    for sx in (-0.86, 0.86):
        for sy in (-1.38, 1.42):
            pb.cyl(0.35, 0.22, seg=14, bevel=0.03, mat=M['VEH_Tire'], M=T(sx, sy, 0.35, ry=90.0), axis='Z', centered=True)
    pickup_me = pb.to_mesh(angle=38.0)
    return sedan_me, pickup_me


def _make_streetlamp_mesh(M):
    """Tall double-arm galvanized highway boulevard streetlamp pole (10.5 m high, casts crisp Image 1 shadows!)."""
    mb = MeshBuilder('ENV_BoulevardLamp')
    mb.cyl(0.14, 0.55, seg=10, bevel=0.02, mat=M['SHJ_Concrete'], M=T(0, 0, 0))
    mb.tube([(0, 0, 0.5), (0, 0, 10.4)], r=0.08, seg=10, mat=M['NB_SatDish'], rs=[0.11, 0.065])
    for sy in (-1.0, 1.0):
        mb.tube([(0, 0, 9.9), (0, sy * 0.9, 10.45), (0, sy * 2.1, 10.55)], r=0.042, seg=8, fillet=0.25, mat=M['NB_SatDish'])
        mb.soap(0.28, 0.64, 0.12, 0.03, 1, mat=M['SHJ_WinFrame'], M=T(0, sy * 2.22, 10.48))
    return mb.to_mesh(angle=38.0)


def _make_rooftop_gear_meshes(M):
    """Instanced rooftop water tanks, evaporative coolers & satellite dishes for realistic Iranian roofs!"""
    # Blue polyethylene water tank on steel stand
    tb = MeshBuilder('NB_WaterTankBlue')
    tb.cyl(0.58, 1.35, seg=16, bevel=0.06, mat=M['NB_TankBlue'], M=T(0, 0, 0.22))
    for sx in (-0.42, 0.42):
        for sy in (-0.42, 0.42):
            tb.box(0.05, 0.05, 0.24, M['SHJ_WinFrame'], T(sx, sy, 0.12))
    tank_b = tb.to_mesh(angle=40.0)

    tw = MeshBuilder('NB_WaterTankWhite')
    tw.cyl(0.54, 1.25, seg=16, bevel=0.06, mat=M['NB_TankWhite'], M=T(0, 0, 0.15))
    tank_w = tw.to_mesh(angle=40.0)

    # Evaporative desert air cooler (Kooler Abi — iconic Iranian rooftop unit!)
    ac = MeshBuilder('NB_EvapCooler')
    ac.soap(0.86, 0.86, 0.82, 0.02, 1, mat=M['NB_ACUnit'], M=T(0, 0, 0.41))
    ac.soap(0.90, 0.90, 0.08, 0.02, 1, mat=M['SHJ_CorrMetal'], M=T(0, 0, 0.84))
    ac.box(0.45, 0.42, 0.36, M['SHJ_CorrMetal'], T(0, 0.58, 0.32))
    cooler = ac.to_mesh(angle=36.0)

    # Parabolic satellite dish
    sd = MeshBuilder('NB_SatDishUnit')
    sd.cyl(0.03, 0.72, seg=8, bevel=0.002, mat=M['SHJ_WinFrame'], M=T(0, 0, 0))
    prof = [(0.0, 0.0), (0.16, 0.02), (0.34, 0.08), (0.46, 0.16), (0.46, 0.18), (0.32, 0.10), (0.0, 0.02)]
    sd.lathe(prof, seg=18, mat=M['NB_SatDish'], M=T(0, 0, 0.72, rx=48.0))
    sd.cyl(0.022, 0.34, seg=8, bevel=0.002, mat=M['SHJ_WinFrame'], M=T(0, -0.18, 0.88, rx=48.0))
    dish = sd.to_mesh(angle=45.0)
    return tank_b, tank_w, cooler, dish


# =============================================================================
# 2. COMPOUND COMMON + DUAL-STATE COMPOUND BUILDINGS (Satellite Image 1!)
# =============================================================================
def build_compound(root_coll, M):
    """Build 04_COMPOUND_COMMON, 05A_COMPOUND_BUILDINGS_INTACT, 05B_COMPOUND_BUILDINGS_DESTROYED."""
    c_com = get_coll('04_COMPOUND_COMMON', root_coll)
    c_int = get_coll('05A_COMPOUND_BUILDINGS_INTACT', root_coll)
    c_des = get_coll('05B_COMPOUND_BUILDINGS_DESTROYED', root_coll)

    # Outer walled institutional complex matching Satellite Image 1 (X: -25..+145, Y: -22..+128)
    cb = MeshBuilder('CMP_PerimeterWallsAndRoads')
    # South compound wall along boulevard (X = -25..+145, Y = -22, with main entry gates at X=+11 & X=+68)
    cb.box(32.0, 0.35, 2.7, M['NB_CourtyardWall'], T(-9.0, -22.0, 1.35))
    cb.box(46.0, 0.35, 2.7, M['NB_CourtyardWall'], T(39.0, -22.0, 1.35))
    cb.box(71.0, 0.35, 2.7, M['NB_CourtyardWall'], T(109.5, -22.0, 1.35))
    # East compound wall along NE avenue (X = +145, Y = -22..+128)
    cb.box(0.35, 150.0, 2.7, M['NB_CourtyardWall'], T(145.0, 53.0, 1.35))
    # North compound wall (X = -25..+145, Y = +128)
    cb.box(170.0, 0.35, 2.7, M['NB_CourtyardWall'], T(60.0, 128.0, 1.35))
    # West compound wall north of school (X = -25, Y = +22..+128)
    cb.box(0.35, 106.0, 2.7, M['NB_CourtyardWall'], T(-25.0, 75.0, 1.35))
    # Internal sub-compound partition walls (dividing SW school, central yard & north sub-compounds as in Image 1!)
    cb.box(126.0, 0.28, 2.3, M['NB_CourtyardWall'], T(82.0, 44.0, 1.15))
    cb.box(0.28, 84.0, 2.3, M['NB_CourtyardWall'], T(64.0, 86.0, 1.15))

    # Dark rectangular paved sports court / canopy plaza (UNMISTAKABLE dark rectangle in Image 1 center-south!)
    cb.soap(16.5, 28.0, 0.14, 0.02, 1, mat=M['NB_SportsCourt'], M=T(40.0, 14.0, 0.07))
    cb.soap(17.5, 29.0, 0.08, 0.01, 1, mat=M['ENV_Curb'], M=T(40.0, 14.0, 0.03))
    # Internal paved compound driveways
    cb.box(8.5, 145.0, 0.06, M['ENV_AsphaltPlain'], T(68.0, 50.0, 0.03))
    cb.box(164.0, 7.5, 0.06, M['ENV_AsphaltPlain'], T(58.0, 38.0, 0.03))
    # Boulevard entry guardhouse kiosk
    cb.box(5.2, 4.2, 3.2, M['SHJ_Stucco'], T(62.0, -18.5, 1.60))
    cb.box(6.4, 5.4, 0.24, M['NB_RoofTar'], T(62.0, -18.5, 3.32))
    cb.done(c_com, angle=36.0)

    # Compound buildings layout directly matching Satellite Image 1 (Top = Intact, Bottom = Destroyed!)
    # (name, x, y, w, d, h, rz, destroyed_in_aftermath)
    comp_specs = [
        ('CMP_TwinBlock_West', 23.0, 10.0, 8.2, 26.0, 4.4, 0.0, True),
        ('CMP_TwinBlock_South', 34.0, -8.0, 24.0, 7.5, 4.2, 0.0, True),
        ('CMP_Central_HQ', 74.0, 16.0, 22.0, 16.0, 6.8, -6.0, True),
        ('CMP_North_LongHall', 10.0, 62.0, 9.5, 28.0, 4.8, 4.0, True),
        ('CMP_North_WestPavilion', -9.0, 68.0, 15.0, 9.5, 4.4, 0.0, False),
        ('CMP_North_EastBlock', 94.0, 68.0, 26.0, 11.5, 6.2, -12.0, False),
        ('CMP_TopNorth_Main', 88.0, 108.0, 24.0, 12.5, 6.5, 4.0, True),
        ('CMP_East_AnnexA', 124.0, 14.0, 11.0, 14.0, 4.2, 0.0, False),
        ('CMP_East_AnnexB', 112.0, 4.0, 9.0, 10.0, 3.8, 0.0, False),
        # NE orchard caretaker house (upper-right parcel of Image 1!)
        ('CMP_NE_OrchardHouse', 188.0, 96.0, 13.0, 10.5, 4.4, 2.0, False),
        ('CMP_NE_WallBlock', 166.0, 22.0, 11.0, 34.0, 4.6, 0.0, False),
    ]

    # Intact compound buildings (05A) + persistent surviving buildings (04)
    for (name, bx, by, bw, bd, bh, brz, gets_hit) in comp_specs:
        target_c = c_int if gets_hit else c_com
        bm = MeshBuilder(name)
        M_b = T(bx, by, 0.0, rz=brz)
        bm.box(bw, bd, bh, M['SHJ_Stucco'], M_b @ T(0, 0, bh * 0.5))
        bm.box(bw + 0.25, bd + 0.25, 0.30, M['NB_RoofTar'], M_b @ T(0, 0, bh + 0.15))
        # Parapet walls
        bm.box(bw, 0.25, 0.55, M['SHJ_Stucco'], M_b @ T(0, bd * 0.5 - 0.12, bh + 0.45))
        bm.box(bw, 0.25, 0.55, M['SHJ_Stucco'], M_b @ T(0, -bd * 0.5 + 0.12, bh + 0.45))
        bm.box(0.25, bd, 0.55, M['SHJ_Stucco'], M_b @ T(bw * 0.5 - 0.12, 0, bh + 0.45))
        bm.box(0.25, bd, 0.55, M['SHJ_Stucco'], M_b @ T(-bw * 0.5 + 0.12, 0, bh + 0.45))
        # Recessed window bays along long facades
        n_win = max(2, int(max(bw, bd) // 4.0))
        for k in range(n_win):
            u = -0.38 + 0.76 * (k / max(1, n_win - 1))
            if bw >= bd:
                bm.box(1.5, bd + 0.12, 1.35, M['SHJ_WinFrame'], M_b @ T(u * bw, 0, bh * 0.58))
            else:
                bm.box(bw + 0.12, 1.5, 1.35, M['SHJ_WinFrame'], M_b @ T(0, u * bd, bh * 0.58))
        bm.done(target_c, angle=36.0)

    # Destroyed compound rubble footprints + radial scorched blast craters (05B — Image 1 Bottom!)
    rng = random.Random(2026)
    for (name, bx, by, bw, bd, bh, brz, gets_hit) in comp_specs:
        if not gets_hit:
            continue
        rb = MeshBuilder(name + '_DestroyedCrater')
        M_b = T(bx, by, 0.0, rz=brz)
        # Radial dark blast-ejecta scorch disc on the ground (unmistakable Image 1 bottom scars!)
        rb.cyl(max(bw, bd) * 0.78, 0.06, seg=24, bevel=0.01, mat=M['ENV_CraterScorch'], M=M_b @ T(0, 0, 0.02))
        # Pulverized white-grey irregular rubble pile where the building stood
        def _c_fn(u, v, rw=bw, rd=bd):
            r_n = math.hypot(u / (rw * 0.55), v / (rd * 0.55))
            h = 2.1 * math.exp(-(r_n ** 2) * 1.4) + 0.32 * math.sin(u * 0.9) * math.cos(v * 0.85)
            return (u, v, max(0.0, h))
        rb.plane(bw * 1.25, bd * 1.25, 16, 16, mat=M['SHJ_Rubble'], M=M_b @ T(0, 0, 0.05), fn=_c_fn, smooth=True)
        # 2-3 surviving jagged partial CMU wall stubs
        for _ in range(3):
            sx = rng.uniform(-bw * 0.35, bw * 0.35)
            sy = rng.uniform(-bd * 0.35, bd * 0.35)
            rb.soap(rng.uniform(2.2, 4.5), 0.34, rng.uniform(1.4, 2.9), 0.06, 1,
                    mat=M['SHJ_CMU'], M=M_b @ T(sx, sy, 0.9, rz=rng.uniform(-25, 25)))
        rb.done(c_des, angle=45.0)

    return c_com, c_int, c_des


# =============================================================================
# 3. DIAGONAL PALM-LINED BOULEVARD, SWEEPING Y-INTERCHANGE & TRAFFIC (Image 1!)
# =============================================================================
def build_boulevard_and_interchange(root_coll, M, palm_meshes):
    col = get_coll('06_BOULEVARD_AND_INTERCHANGE', root_coll)
    sedan_me, pickup_me = _make_vehicle_meshes(M)
    lamp_me = _make_streetlamp_mesh(M)

    bb = MeshBuilder('ENV_MainBoulevard')
    # Dual carriageway running X = -240 .. +250 m along Y = -38.5 m (northbound) & Y = -49.5 m (southbound)
    L_road = 490.0
    # Tiled UV segments along X so asphalt lane markings repeat crisply without stretching!
    for seg_i in range(24):
        sx = -230.0 + seg_i * 20.0
        bb.plane(20.1, 8.8, 2, 2, mat=M['ENV_Asphalt'], M=T(sx, -35.8, 0.05), uv_box=True)
        bb.plane(20.1, 8.8, 2, 2, mat=M['ENV_Asphalt'], M=T(sx, -48.6, 0.05), uv_box=True)
    # Central planted median island (Y = -42.2 m, width 3.8 m) with raised concrete curbs
    bb.soap(L_road, 3.8, 0.24, 0.04, 1, mat=M['ENV_Curb'], M=T(5.0, -42.2, 0.12))
    bb.box(L_road - 1.0, 3.1, 0.26, M['ENV_TerrainPlain'], T(5.0, -42.2, 0.14))
    # Outer sidewalks along north & south curbs
    bb.soap(L_road, 3.2, 0.18, 0.03, 1, mat=M['ENV_Curb'], M=T(5.0, -29.8, 0.09))
    bb.soap(L_road, 3.2, 0.18, 0.03, 1, mat=M['ENV_Curb'], M=T(5.0, -54.6, 0.09))

    # Perpendicular West-side street bordering SW edge of school compound (starts cleanly at north curb Y = -28.0 — zero Z-fighting!)
    for seg_i in range(11):
        sy = -18.5 + seg_i * 19.0
        bb.plane(19.1, 9.2, 2, 2, mat=M['ENV_Asphalt'], M=T(-32.5, sy, 0.048, rz=90.0), uv_box=True)
    # East-side straight avenue bordering NE edge of compound (starts cleanly at north curb Y = -28.0)
    for seg_i in range(11):
        sy = -18.5 + seg_i * 19.0
        bb.plane(19.1, 8.6, 2, 2, mat=M['ENV_Asphalt'], M=T(152.0, sy, 0.048, rz=90.0), uv_box=True)

    # SWEEPING Y-INTERCHANGE OFF-RAMP branching smoothly south from boulevard at X = +46 m (EXACT Image 1!)
    # West sweeping curve (from X=+12, Y=-51 curving smoothly south to X=+42, Y=-180)
    def _build_curved_road(pts, width):
        n = len(pts)
        vs, fs = [], []
        for i, p in enumerate(pts):
            a = V(pts[max(0, i - 1)])
            b = V(pts[min(n - 1, i + 1)])
            t = (b - a).normalized()
            side = V((-t.y, t.x, 0.0)) * (width * 0.5)
            vs.append(V(p) - side)
            vs.append(V(p) + side)
        for i in range(n - 1):
            fs.append((i * 2, i * 2 + 1, (i + 1) * 2 + 1, (i + 1) * 2))
        bb._add(vs, fs, mat=M['ENV_AsphaltPlain'], smooth=False)

    west_ramp = [
        (4.0, -50.0, 0.055), (16.0, -53.0, 0.055), (27.0, -61.0, 0.055),
        (35.0, -74.0, 0.055), (39.0, -94.0, 0.055), (41.0, -125.0, 0.055), (42.0, -185.0, 0.055),
    ]
    east_ramp = [
        (88.0, -50.0, 0.055), (72.0, -54.0, 0.055), (60.0, -63.0, 0.055),
        (53.0, -78.0, 0.055), (50.0, -98.0, 0.055), (49.0, -128.0, 0.055), (49.0, -185.0, 0.055),
    ]
    _build_curved_road(west_ramp, 7.6)
    _build_curved_road(east_ramp, 7.6)
    bb.done(col, angle=38.0)

    # Boulevard median date palms + double-arm highway streetlamps (casting crisp rhythmic shadows!)
    rng = random.Random(303)
    for i, lx in enumerate(range(-210, 235, 22)):
        link_instance(f'ENV_Lamp_{i:02d}', lamp_me, col, M=T(float(lx), -42.2, 0.22))
        # Alternate tall date palms along central median between lamps
        px = lx + 11.0
        sc = rng.uniform(0.85, 1.18)
        link_instance(f'ENV_MedianPalm_{i:02d}', palm_meshes[i % len(palm_meshes)], col,
                      M=T(px, -42.2, 0.20, rz=rng.uniform(0, 360), sx=sc, sy=sc, sz=sc))

    # Realistic regional cars & pickups driving along both carriageways & parked along school street
    car_spots = [
        # Northbound lane (-Y -> traveling -X)
        (-135, -34.0, 90), (-82, -37.2, 90), (-18, -34.2, 90), (26, -37.0, 90),
        (74, -34.0, 90), (118, -37.0, 90), (168, -34.2, 90),
        # Southbound lane (traveling +X)
        (-160, -47.0, -90), (-105, -50.2, -90), (-48, -47.2, -90), (8, -50.0, -90),
        (56, -47.2, -90), (96, -50.2, -90), (144, -47.0, -90), (195, -50.0, -90),
        # Y-interchange cars
        (37, -86, 175), (51, -92, -6), (41, -135, 180),
        # Parked cars near school & residential collector street
        (-28.8, -12, 0), (-28.8, -4, 0), (-28.8, 12, 180), (-36.0, 26, 180),
        (-36.0, -18, 0), (148.5, 18, 0), (148.5, 42, 180),
    ]
    for idx, (cx, cy, crz) in enumerate(car_spots):
        me = pickup_me if idx % 4 == 0 else sedan_me
        link_instance(f'VEH_Traffic_{idx:02d}', me, col, M=T(float(cx), float(cy), 0.05, rz=float(crz)))

    return col


# =============================================================================
# 4. DENSE WESTERN & SOUTHWESTERN COURTYARD NEIGHBOURHOOD (90+ Authentic Homes!)
# =============================================================================
def build_neighbourhood_homes(root_coll, M, palm_meshes, tree_meshes):
    """Build 07_NEIGHBOURHOOD_HOMES: Organic dense Middle Eastern / southern Iranian residential fabric
    with walled private courtyards, varied warm stucco hues, rooftop parapets, staircase boxes,
    water tanks, evaporative coolers, satellite dishes, laundry lines, utility poles & corner shop!
    """
    col = get_coll('07_NEIGHBOURHOOD_HOMES', root_coll)
    tank_b, tank_w, cooler_me, dish_me = _make_rooftop_gear_meshes(M)
    rng = random.Random(4417)

    # Create 6 distinct architectural courtyard-home module meshes so instancing + per-object
    # ObjectInfo->Random stucco color & door color yields 90+ rich, genuinely distinct houses!
    def _build_home_template(idx, w, d, stories, has_courtyard=True, has_balcony=True):
        mb = MeshBuilder(f'NB_HomeTemplate_{idx}')
        h_fl = 3.25
        h_tot = stories * h_fl
        if has_courtyard:
            # Walled private courtyard occupying front 38% of plot (y = -d/2 .. -d*0.12)
            cy_split = -d * 0.12
            house_d = d * 0.62
            house_yc = d * 0.19
            # Courtyard perimeter wall (2.4 m high) with recessed painted steel entry gate
            mb.box(w, 0.24, 2.35, M['NB_CourtyardWall'], T(0, -d * 0.5 + 0.12, 1.175))
            mb.box(0.24, d * 0.38, 2.35, M['NB_CourtyardWall'], T(-w * 0.5 + 0.12, -d * 0.31, 1.175))
            mb.box(0.24, d * 0.38, 2.35, M['NB_CourtyardWall'], T(+w * 0.5 - 0.12, -d * 0.31, 1.175))
            # Painted arched/rectangular residential entry door + threshold step
            mb.box(1.45, 0.30, 2.10, M['NB_PaintedDoor'], T(w * 0.22, -d * 0.5 + 0.08, 1.05))
            mb.box(1.75, 0.36, 0.22, M['ENV_Curb'], T(w * 0.22, -d * 0.5 + 0.06, 2.22))
        else:
            house_d = d
            house_yc = 0.0

        # Main stucco house volume
        mb.box(w, house_d, h_tot, M['NB_HomeStucco'], T(0, house_yc, h_tot * 0.5))
        # Flat concrete/tar roof slab + 0.85 m regional privacy parapet wall around roof edge!
        mb.box(w - 0.3, house_d - 0.3, 0.18, M['NB_RoofTar'], T(0, house_yc, h_tot + 0.09))
        p_h = 0.85
        mb.box(w, 0.22, p_h, M['NB_HomeStucco'], T(0, house_yc - house_d * 0.5 + 0.11, h_tot + p_h * 0.5))
        mb.box(w, 0.22, p_h, M['NB_HomeStucco'], T(0, house_yc + house_d * 0.5 - 0.11, h_tot + p_h * 0.5))
        mb.box(0.22, house_d, p_h, M['NB_HomeStucco'], T(-w * 0.5 + 0.11, house_yc, h_tot + p_h * 0.5))
        mb.box(0.22, house_d, p_h, M['NB_HomeStucco'], T(+w * 0.5 - 0.11, house_yc, h_tot + p_h * 0.5))
        # Rooftop staircase access box (khar-posht — signature roof massing of Iranian homes!)
        mb.box(2.5, 3.2, 2.35, M['NB_HomeStucco'], T(-w * 0.26, house_yc + house_d * 0.18, h_tot + 1.18))
        mb.box(2.7, 3.4, 0.18, M['NB_RoofTar'], T(-w * 0.26, house_yc + house_d * 0.18, h_tot + 2.40))
        mb.box(0.92, 0.12, 1.95, M['NB_PaintedDoor'], T(-w * 0.26, house_yc + house_d * 0.18 - 1.62, h_tot + 1.00))

        # Recessed windows & optional shaded 2nd-story balcony with wrought-iron railing
        for fl in range(stories):
            zw = fl * h_fl + 1.55
            for wx in (-w * 0.28, 0.0, w * 0.28):
                mb.box(1.15, 0.16, 1.32, M['SHJ_WinFrame'], T(wx, house_yc - house_d * 0.5 - 0.01, zw))
                mb.box(1.02, 0.04, 1.18, M['SHJ_Glass'], T(wx, house_yc - house_d * 0.5 - 0.02, zw))
                mb.box(1.28, 0.24, 0.10, M['ENV_Curb'], T(wx, house_yc - house_d * 0.5 - 0.06, zw - 0.70))
                # Back facade windows
                mb.box(1.05, 0.16, 1.25, M['SHJ_WinFrame'], T(wx, house_yc + house_d * 0.5 + 0.01, zw))
        if has_balcony and stories >= 2:
            by = house_yc - house_d * 0.5 - 0.58
            mb.soap(w * 0.56, 1.15, 0.16, 0.02, 1, mat=M['SHJ_Concrete'], M=T(w * 0.12, by, h_fl + 0.08))
            mb.box(w * 0.56, 0.05, 0.05, M['SHJ_WinFrame'], T(w * 0.12, by - 0.52, h_fl + 1.02))
            for k in range(9):
                rx = w * 0.12 - w * 0.26 + k * (w * 0.52 / 8.0)
                mb.box(0.03, 0.03, 0.90, M['SHJ_WinFrame'], T(rx, by - 0.52, h_fl + 0.56))
        return mb.to_mesh(angle=36.0), h_tot, house_yc

    templates = [
        _build_home_template(0, 10.5, 12.5, 1, True, False),
        _build_home_template(1, 11.8, 13.8, 2, True, True),
        _build_home_template(2, 9.2, 11.2, 1, True, False),
        _build_home_template(3, 13.0, 14.5, 2, True, True),
        _build_home_template(4, 10.0, 9.8, 2, False, True),
        _build_home_template(5, 12.4, 11.5, 1, True, False),
    ]

    # Small fluttering rooftop laundry line mesh
    lb = MeshBuilder('NB_LaundryLine')
    lb.cyl(0.025, 1.55, seg=6, bevel=0.002, mat=M['SHJ_WinFrame'], M=T(-1.8, 0, 0))
    lb.cyl(0.025, 1.55, seg=6, bevel=0.002, mat=M['SHJ_WinFrame'], M=T(+1.8, 0, 0))
    lb.tube([(-1.8, 0, 1.48), (0.0, 0, 1.24), (1.8, 0, 1.48)], r=0.008, seg=4, mat=M['SHJ_WinFrame'])
    for lx, lw, lh in [(-1.25, 0.52, 0.68), (-0.55, 0.44, 0.56), (0.15, 0.62, 0.72), (0.95, 0.48, 0.60)]:
        lb.plane(lw, lh, 3, 3, mat=M['NB_Laundry'], M=T(lx, 0, 1.28 - lh * 0.45, rx=90.0),
                 fn=lambda u, v: (u, v, 0.05 * math.sin(u * 6.0 + v * 4.0)))
    laundry_me = lb.to_mesh(angle=55.0)

    # Organic oblique western & southwestern residential street grid matching Satellite Image 1!
    # Also includes smaller villas south of boulevard (Y < -62 m) and residential blocks north of compound (Y > 136 m)
    home_id = 0
    alley_b = MeshBuilder('NB_ResidentialAlleysAndPoles')

    # 1. Dense Western & SW Neighbourhood (X = -195..-42, Y = -22..+165) — smooth curving collector street!
    # Smooth continuous west collector ribbon around X = -118 m (zero stair-stepping in satellite view!)
    coll_pts = [(-118.0 + 7.5 * math.sin(sy * 0.022), float(sy), 0.05) for sy in range(-130, 185, 10)]
    vs_r, fs_r = [], []
    for i, p in enumerate(coll_pts):
        a = V(coll_pts[max(0, i - 1)])
        b = V(coll_pts[min(len(coll_pts) - 1, i + 1)])
        t = (b - a).normalized()
        side = V((-t.y, t.x, 0.0)) * 4.2
        vs_r.append(V(p) - side)
        vs_r.append(V(p) + side)
    for i in range(len(coll_pts) - 1):
        fs_r.append((i * 2, i * 2 + 1, (i + 1) * 2 + 1, (i + 1) * 2))
    alley_b._add(vs_r, fs_r, mat=M['ENV_AsphaltPlain'], smooth=False)

    # Place dense residential blocks east & west of the curving collector street (tight authentic urban fabric!)
    for row_i, base_y in enumerate(range(-20, 166, 15)):
        for col_i, base_x in enumerate([-194, -176, -158, -140, -100, -83, -66, -49]):
            curve_shift = 6.2 * math.sin(base_y * 0.022)
            hx = base_x + curve_shift + rng.uniform(-1.4, 1.4)
            hy = base_y + rng.uniform(-1.2, 1.2)
            hrz = rng.choice([0.0, 90.0, 180.0, -90.0]) + rng.uniform(-8.0, 8.0)
            tpl_me, h_tot, hyc = templates[(home_id + rng.randint(0, 5)) % len(templates)]
            sc_xy = rng.uniform(0.86, 1.06)
            M_h = T(hx, hy, 0.0, rz=hrz, sx=sc_xy, sy=sc_xy, sz=1.0)
            link_instance(f'NB_Home_{home_id:03d}', tpl_me, col, M=M_h)

            # Populate rooftop details (water tanks, evaporative cooler, satellite dish, laundry line!)
            roof_z = h_tot + 0.16
            rc_world = M_h @ V((rng.uniform(1.2, 2.8), hyc + rng.uniform(-1.0, 1.8), roof_z))
            link_instance(f'NB_Tank_{home_id:03d}', tank_b if home_id % 3 != 0 else tank_w, col,
                          M=T(rc_world.x, rc_world.y, roof_z, rz=rng.uniform(0, 360)))
            ac_w = M_h @ V((rng.uniform(-2.6, -0.4), hyc - rng.uniform(0.5, 1.8), roof_z))
            link_instance(f'NB_Cooler_{home_id:03d}', cooler_me, col, M=T(ac_w.x, ac_w.y, roof_z, rz=hrz))
            if home_id % 2 == 0:
                ds_w = M_h @ V((rng.uniform(-3.0, 3.0), hyc + rng.uniform(-2.0, 2.0), roof_z))
                link_instance(f'NB_Dish_{home_id:03d}', dish_me, col, M=T(ds_w.x, ds_w.y, roof_z, rz=210.0 + rng.uniform(-12, 12)))
            if home_id % 3 == 1:
                ln_w = M_h @ V((0.6, hyc, roof_z))
                link_instance(f'NB_Laundry_{home_id:03d}', laundry_me, col, M=T(ln_w.x, ln_w.y, roof_z, rz=hrz + 12.0))

            # Lush date palm or shade tree rising gracefully out of half the private courtyards!
            if home_id % 2 == 0:
                tr_w = M_h @ V((rng.uniform(-2.5, 2.5), -3.8, 0.0))
                tsc = rng.uniform(0.72, 1.08)
                t_me = palm_meshes[home_id % len(palm_meshes)] if home_id % 4 == 0 else tree_meshes[home_id % len(tree_meshes)]
                link_instance(f'NB_YardTree_{home_id:03d}', t_me, col,
                              M=T(tr_w.x, tr_w.y, 0.0, rz=rng.uniform(0, 360), sx=tsc, sy=tsc, sz=tsc))
            home_id += 1

    # 2. SW Residential Block (South of Boulevard, West of Interchange: X = -195..-55, Y = -130..-68)
    for base_y in (-74, -94, -114):
        for base_x in (-182, -160, -138, -110, -88, -66):
            hx = base_x + rng.uniform(-2.0, 2.0)
            hy = base_y + rng.uniform(-2.0, 2.0)
            hrz = rng.choice([0.0, 180.0]) + rng.uniform(-6, 6)
            tpl_me, h_tot, hyc = templates[home_id % len(templates)]
            M_h = T(hx, hy, 0.0, rz=hrz)
            link_instance(f'NB_Home_SW_{home_id:03d}', tpl_me, col, M=M_h)
            if home_id % 2 == 0:
                rc_w = M_h @ V((2.0, hyc, h_tot + 0.16))
                link_instance(f'NB_Tank_SW_{home_id:03d}', tank_b, col, M=T(rc_w.x, rc_w.y, h_tot + 0.16))
            home_id += 1

    # 3. Northern Neighbourhood Cluster (North of compound, Y = +145..+175) & SE Garden Villas (Y = -74..-130, X = +65..+185)
    for (vx, vy, vrz) in [
        (-10, 148, 0), (14, 152, 90), (40, 148, 0), (66, 154, 180), (96, 150, 0), (126, 148, -90),
        (74, -76, 180), (104, -78, 180), (148, -82, 180), (182, -88, 90), (174, -124, 0), (92, -138, 180),
    ]:
        tpl_me, h_tot, hyc = templates[home_id % len(templates)]
        M_h = T(float(vx), float(vy), 0.0, rz=float(vrz))
        link_instance(f'NB_Villa_{home_id:03d}', tpl_me, col, M=M_h)
        home_id += 1

    # Concrete residential utility poles + sagging overhead power lines along the western school street (X = -27.5)!
    pole_ys = list(range(-22, 128, 22))
    for i, py in enumerate(pole_ys):
        alley_b.soap(0.24, 0.24, 8.6, 0.02, 1, mat=M['SHJ_Concrete'], M=T(-27.8, float(py), 4.3))
        alley_b.box(1.5, 0.12, 0.12, M['SHJ_WinFrame'], T(-27.8, float(py), 8.2))
        if i + 1 < len(pole_ys):
            py2 = pole_ys[i + 1]
            for ox in (-0.55, 0.0, 0.55):
                alley_b.tube([(-27.8 + ox, py, 8.25), (-27.8 + ox, (py + py2) * 0.5, 7.65), (-27.8 + ox, py2, 8.25)],
                             r=0.014, seg=4, mat=M['RKT_WireBlack'])

    # Warm corner neighbourhood shop awning (baqali) with steel support posts + fruit crates at (-39.5, -15.0)
    alley_b.soap(5.8, 2.2, 0.08, 0.02, 1, mat=M['NB_PaintedDoor'], M=T(-39.5, -15.0, 2.85, rx=14.0))
    for px in (-42.2, -36.8):
        for py_p, ph_p in [(-15.9, 2.62), (-14.1, 3.08)]:
            alley_b.cyl(0.045, ph_p, seg=8, bevel=0.005, mat=M['SHJ_WinFrame'], M=T(px, py_p, 0.0))
    for kx in (-41.5, -40.4, -39.3, -38.2):
        alley_b.soap(0.75, 0.52, 0.42, 0.02, 1, mat=M['SHJ_DeskWood'], M=T(kx, -14.8, 0.22))
    # Organic multi-cluster flowering bougainvillea sprays spilling over courtyard walls (zero single balls!)
    for (bx, by, bz) in [(-44.0, -8.0, 2.45), (-44.0, 14.0, 2.55), (-68.0, 6.0, 2.45), (-24.5, -6.0, 2.45)]:
        for k in range(14):
            ox, oy, oz = rng.uniform(-0.9, 0.9), rng.uniform(-0.8, 0.8), rng.uniform(-0.4, 0.5)
            alley_b.soap(rng.uniform(0.28, 0.55), rng.uniform(0.22, 0.45), rng.uniform(0.18, 0.36), 0.06, 1,
                         mat=M['VEG_Bougainvillea'] if k % 3 != 0 else M['VEG_TreeLeaf'],
                         M=T(bx + ox, by + oy, bz + oz, rx=rng.uniform(-40, 40), rz=rng.uniform(0, 360)))

    alley_b.done(col, angle=38.0)
    return col


# =============================================================================
# 5. VEGETATION: DATE PALM GROVES, CITRUS ORCHARD GRID & COMPOUND TREES (Image 1!)
# =============================================================================
def build_vegetation_and_orchards(root_coll, M):
    """Build 08_VEGETATION_PALMS_ORCHARDS and return (palm_meshes, tree_meshes) for neighbourhood reuse."""
    col = get_coll('08_VEGETATION_PALMS_ORCHARDS', root_coll)
    palm_meshes = [
        _make_date_palm_mesh(M, seed=1, height=9.2, lean=0.45),
        _make_date_palm_mesh(M, seed=2, height=11.0, lean=0.68),
        _make_date_palm_mesh(M, seed=3, height=7.8, lean=0.30),
    ]
    tree_meshes = [
        _make_shade_tree_mesh(M, seed=1, height=5.8, crown_r=2.8),
        _make_shade_tree_mesh(M, seed=2, height=4.6, crown_r=2.3),
        _make_shade_tree_mesh(M, seed=3, height=6.6, crown_r=3.3),
    ]
    rng = random.Random(808)

    # 1. Lush Date Palms & Shade Trees inside Shajareh Tayyebeh Schoolyard & Compound (Image 1 & 2!)
    yard_trees = [
        # Schoolyard corners & framing palms (carefully keeping sightlines from Gate -> School crystal clear!)
        (-16.5, -13.0, 'palm', 1.05), (-14.8, 12.5, 'palm', 1.12), (-12.5, 16.5, 'tree', 1.15),
        (15.2, 13.5, 'palm', 1.08), (16.2, 5.5, 'tree', 0.95), (-21.0, -8.0, 'tree', 1.0),
        (20.5, -13.5, 'palm', 0.95), (-19.5, 14.5, 'palm', 1.15),
        # Central & Northern compound palms & shade trees (matching Image 1!)
        (26.0, -14.0, 'palm', 1.0), (50.0, -12.0, 'palm', 1.1), (56.0, 26.0, 'tree', 1.15),
        (82.0, -8.0, 'palm', 1.15), (96.0, -10.0, 'palm', 1.0), (112.0, 28.0, 'tree', 1.1),
        (128.0, 38.0, 'palm', 1.2), (108.0, 88.0, 'palm', 1.15), (54.0, 94.0, 'tree', 1.2),
        (32.0, 92.0, 'palm', 1.05), (14.0, 102.0, 'tree', 1.1), (-8.0, 96.0, 'palm', 1.12),
        (76.0, 52.0, 'palm', 1.05), (44.0, 48.0, 'tree', 1.0), (126.0, 82.0, 'palm', 1.18),
    ]
    for idx, (tx, ty, kind, sc) in enumerate(yard_trees):
        me = palm_meshes[idx % 3] if kind == 'palm' else tree_meshes[idx % 3]
        link_instance(f'VEG_CmpTree_{idx:02d}', me, col,
                      M=T(tx, ty, 0.0, rz=rng.uniform(0, 360), sx=sc, sy=sc, sz=sc))

    # 2. Regular Grid-Planted SE Palm & Citrus Orchard (EXACT bottom-right orchard grid of Satellite Image 1!)
    orch_i = 0
    for gx in range(96, 156, 9):
        for gy in range(-128, -76, 9):
            me = tree_meshes[orch_i % 3] if orch_i % 3 != 0 else palm_meshes[orch_i % 3]
            sc = rng.uniform(0.75, 1.05)
            link_instance(f'VEG_SEOrchard_{orch_i:02d}', me, col,
                          M=T(gx + rng.uniform(-0.8, 0.8), gy + rng.uniform(-0.8, 0.8), 0.0,
                              rz=rng.uniform(0, 360), sx=sc, sy=sc, sz=sc))
            orch_i += 1

    # 3. Scattered palms & scrub trees in NE walled parcel + along southern highway edge
    for i in range(42):
        if i < 24:
            tx = rng.uniform(162.0, 232.0)
            ty = rng.uniform(10.0, 145.0)
        else:
            tx = rng.uniform(-190.0, 220.0)
            ty = rng.uniform(-168.0, -64.0)
            if 34.0 < tx < 62.0:  # clear Y-interchange roadbed
                continue
        me = palm_meshes[i % 3] if i % 2 == 0 else tree_meshes[i % 3]
        sc = rng.uniform(0.75, 1.25)
        link_instance(f'VEG_Outer_{i:02d}', me, col,
                      M=T(tx, ty, 0.0, rz=rng.uniform(0, 360), sx=sc, sy=sc, sz=sc))

    return palm_meshes, tree_meshes


# =============================================================================
# 6. HORMOZGAN COASTAL PLAIN TERRAIN & DISTANT STRATIFIED ARID MOUNTAINS
# =============================================================================
def build_terrain_and_mountains(root_coll, M):
    """Build 09_TERRAIN_AND_MOUNTAINS — Flat urban plain smoothly rising into the distant
    low arid Hormozgan mountain ridges silhouetted on the far right horizon of Image 2!
    """
    col = get_coll('09_TERRAIN_AND_MOUNTAINS', root_coll)

    # 1. Ground plain (1.2 km x 1.2 km) kept perfectly level (Z=0) across the urban core (r < 260 m)
    tb = MeshBuilder('ENV_CoastalPlain_Terrain')

    def _plain_fn(x, y):
        r = math.hypot(x, y)
        if r < 260.0:
            return (x, y, 0.0)
        t = min(1.0, (r - 260.0) / 280.0)
        h = (t ** 2) * (12.0 + 9.0 * math.sin(x * 0.008) * math.cos(y * 0.007) + 4.5 * math.sin(x * 0.021 + y * 0.017))
        return (x, y, max(0.0, h))

    tb.plane(1650.0, 1650.0, 52, 52, mat=M['ENV_TerrainPlain'], M=T(0, 0, -0.02), fn=_plain_fn, smooth=True)
    tb.done(col, angle=55.0)

    # 2. Distant stratified craggy arid Hormozgan mountain ring (radius 540..1650 m, multi-octave sharp ridges!)
    mb = MeshBuilder('ENV_Hormozgan_MountainRidge')
    n_az = 120
    n_rad = 18
    vs, fs = [], []
    for ir in range(n_rad + 1):
        tr = ir / n_rad
        rad_m = 520.0 + tr * 1150.0
        env = math.sin(tr * pi) ** 1.15
        for ia in range(n_az):
            ang = 2.0 * pi * ia / n_az
            ca, sa = cos(ang), sin(ang)
            x, y = rad_m * ca, rad_m * sa
            dir_boost = 0.70 + 0.56 * max(0.0, math.sin(ang - 0.32)) + 0.42 * max(0.0, math.cos(ang - 0.55))
            # Multi-octave ridged multifractal crags (1 - |sin| sharp geological mountain spine ridges!)
            r1 = 1.0 - abs(math.sin(ang * 5.0 + tr * 3.1))
            r2 = 1.0 - abs(math.cos(ang * 13.0 - tr * 6.4))
            r3 = 1.0 - abs(math.sin(ang * 27.0 + tr * 11.2))
            ridge = 78.0 * dir_boost + 68.0 * (r1 ** 1.4) * dir_boost + 28.0 * (r2 ** 1.6) + 12.0 * r3
            z = max(-3.0, ridge * env - 3.5)
            vs.append((x, y, z))
    for ir in range(n_rad):
        for ia in range(n_az):
            ia2 = (ia + 1) % n_az
            i00 = ir * n_az + ia
            i10 = ir * n_az + ia2
            i11 = (ir + 1) * n_az + ia2
            i01 = (ir + 1) * n_az + ia
            fs.append((i00, i10, i11, i01))
    mb._add(vs, fs, mat=M['ENV_Mountain'], smooth=False)
    mb.done(col, angle=42.0)

    return col
