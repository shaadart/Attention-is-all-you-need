"""Hero Aerospace Rocket Builder — Complete Exterior + Full Hidden Internal Engineering.
Length: 5.40 m, Hull Diameter: 0.52 m (R = 0.26 m), Wing Span: 2.38 m.
Local Coordinate Convention:
  - Nose optical tip at Y = 0.00 m (rocket flies along -Y!)
  - Tail nozzle exit at Y = +5.40 m
  - Wings extend along +/-X; Dorsal spine along +Z; Ventral belly along -Z.

Every subsystem — including components completely sealed inside the outer fuselage — is modeled
in full 3D mechanical detail and organized cleanly into sub-collections 01A..01J under 01_HERO_ROCKET.
"""
import math
from math import radians as rad, sin, cos, pi
import bpy
import bmesh
from mathutils import Vector as V, Matrix as Mx
from common import MeshBuilder, T, get_coll, make_empty, uv_quad_obj

R_HULL = 0.260       # outer hull radius (520 mm diameter)
R_INNER = 0.244      # inner skin wall radius (16 mm composite/alloy wall)


def _ogive_r(y, y_start=0.14, y_end=0.74, r0=0.142, r1=R_HULL):
    """Smooth aerodynamic tangent-ogive radius profile from nose collar to main cylinder."""
    if y <= y_start:
        return r0
    if y >= y_end:
        return r1
    t = (y - y_start) / (y_end - y_start)
    # Smooth tangent curve arriving horizontally at y_end
    s = math.sin(t * pi * 0.5) ** 0.78
    return r0 + (r1 - r0) * s


def _build_arc_panel(name, y0, y1, ang0_deg, ang1_deg, r_out, r_in, ny=10, na=16,
                     mat_out=None, mat_in=None, u_range=(0.0, 1.0), r_fn=None):
    """Create a real-thickness curved cylindrical/ogive fuselage panel with exact cylindrical UV mapping."""
    mb = MeshBuilder(name)
    a0, a1 = rad(ang0_deg), rad(ang1_deg)
    # Outer surface, inner surface, and closed thickness walls
    v_out = []
    v_in = []
    for iy in range(ny + 1):
        ty = iy / ny
        y = y0 + (y1 - y0) * ty
        ro = r_fn(y) if r_fn else r_out
        ri = ro - (r_out - r_in)
        row_o, row_i = [], []
        for ia in range(na + 1):
            ta = ia / na
            ang = a0 + (a1 - a0) * ta
            ca, sa = cos(ang), sin(ang)
            row_o.append((ro * ca, y, ro * sa))
            row_i.append((ri * ca, y, ri * sa))
        v_out.append(row_o)
        v_in.append(row_i)

    # Flatten vertices
    vs = []
    o_idx = []
    i_idx = []
    for iy in range(ny + 1):
        ro_i, ri_i = [], []
        for ia in range(na + 1):
            ro_i.append(len(vs))
            vs.append(v_out[iy][ia])
            ri_i.append(len(vs))
            vs.append(v_in[iy][ia])
        o_idx.append(ro_i)
        i_idx.append(ri_i)

    fs_out, uvs_out = [], []
    fs_in = []
    fs_edge = []
    for iy in range(ny):
        u0 = u_range[0] + (u_range[1] - u_range[0]) * (iy / ny)
        u1 = u_range[0] + (u_range[1] - u_range[0]) * ((iy + 1) / ny)
        for ia in range(na):
            va = (ang0_deg + (ang1_deg - ang0_deg) * (ia / na)) / 360.0 % 1.0
            vb = (ang0_deg + (ang1_deg - ang0_deg) * ((ia + 1) / na)) / 360.0
            if vb > 1.0:
                vb = vb - math.floor(vb) if vb > 1.001 else 1.0
            if vb < va:
                vb += 1.0
            # Outer quad
            fs_out.append((o_idx[iy][ia], o_idx[iy + 1][ia], o_idx[iy + 1][ia + 1], o_idx[iy][ia + 1]))
            uvs_out.append(((u0, va), (u1, va), (u1, vb), (u0, vb)))
            # Inner quad (reversed winding)
            fs_in.append((i_idx[iy][ia], i_idx[iy][ia + 1], i_idx[iy + 1][ia + 1], i_idx[iy + 1][ia]))

    # Edge end-caps along axial and circumferential seams
    for ia in range(na):
        fs_edge.append((o_idx[0][ia], o_idx[0][ia + 1], i_idx[0][ia + 1], i_idx[0][ia]))
        fs_edge.append((o_idx[ny][ia + 1], o_idx[ny][ia], i_idx[ny][ia], i_idx[ny][ia + 1]))
    for iy in range(ny):
        fs_edge.append((o_idx[iy + 1][0], o_idx[iy][0], i_idx[iy][0], i_idx[iy + 1][0]))
        fs_edge.append((o_idx[iy][na], o_idx[iy + 1][na], i_idx[iy + 1][na], i_idx[iy][na]))

    mb._add(vs, fs_out, mat=mat_out, smooth=True, recalc=False, uvs=uvs_out)
    mb._add(vs, fs_in, mat=mat_in or mat_out, smooth=True, recalc=False)
    mb._add(vs, fs_edge, mat=mat_in or mat_out, smooth=False, recalc=False)
    bmesh.ops.remove_doubles(mb.bm, verts=mb.bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(mb.bm, faces=mb.bm.faces)
    return mb


def build_hero_rocket(root_coll, M):
    """Build complete Hero Rocket inside root_coll and return (rocket_root_empty, sub_collections_dict)."""
    c_root = get_coll('01_HERO_ROCKET', root_coll)
    subs = {
        'nose_ext': get_coll('01A_Rocket_Nose_Seeker_Exterior', c_root),
        'hull_ext': get_coll('01B_Rocket_Outer_Hull_Panels', c_root),
        'aero': get_coll('01C_Rocket_Aerodynamics_Wings_Fins', c_root),
        'int_seeker': get_coll('01D_Rocket_Internal_Seeker_Optics_Gimbal', c_root),
        'int_struct': get_coll('01E_Rocket_Internal_Structure_Frames_Stringers', c_root),
        'int_avionics': get_coll('01F_Rocket_Internal_Avionics_PCBs_Battery_Harness', c_root),
        'int_payload': get_coll('01G_Rocket_Internal_Payload_WingMech', c_root),
        'int_fuel': get_coll('01H_Rocket_Internal_FuelTank_COPV_Plumbing', c_root),
        'int_prop': get_coll('01I_Rocket_Internal_Propulsion_Turbopump_Nozzle_TVC', c_root),
        'fx': get_coll('01J_Rocket_Propulsion_Plume_FX', c_root),
    }
    rocket_root = make_empty('ROCKET_ROOT', c_root, size=0.45, kind='ARROWS')
    # Dedicated high-frequency combustion & aerodynamic buffet jitter rig under ROCKET_ROOT!
    # Cameras lock onto ROCKET_ROOT while the hot rocket airframe shudders realistically inside!
    rocket_body = make_empty('ROCKET_BODY_JITTER', c_root, parent=rocket_root, size=0.30, kind='PLAIN_AXES')

    # =========================================================================
    # 01A. NOSE & OPTICAL SEEKER EXTERIOR — THE CAMERA-LOCKED "FACE" (Y: 0.00..0.74)
    # =========================================================================
    # 1. Sapphire hemispherical optical seeker dome (real 8 mm glass shell!)
    dome_b = MeshBuilder('RKT_Nose_SapphireDome')
    r_d_out, r_d_in = 0.132, 0.124
    y_center = 0.132
    prof_out = []
    prof_in = []
    n_arc = 18
    for i in range(n_arc + 1):
        # 0 deg at tip (-Y) to 84 deg at titanium retaining bezel
        th = rad(84.0 * i / n_arc)
        prof_out.append((r_d_out * sin(th), y_center - r_d_out * cos(th)))
    for i in range(n_arc, -1, -1):
        th = rad(84.0 * i / n_arc)
        prof_in.append((r_d_in * sin(th), y_center - r_d_in * cos(th)))
    dome_b.lathe(prof_out + prof_in + [prof_out[0]], seg=48, mat=M['RKT_SapphireDome'], axis='Y')
    dome_b.done(subs['nose_ext'], parent=rocket_root, angle=60.0)

    # 2. Machined Titanium Retaining Bezel Collar, 16 Countersunk Bolts, Thermal Ring & Nose Ogive
    nose_b = MeshBuilder('RKT_Nose_TitaniumBezelAndCollar')
    # Stepped machined titanium bezel clasping the dome rim (Y = 0.118 .. 0.215)
    bezel_prof = [
        (0.123, 0.128), (0.133, 0.120), (0.146, 0.124), (0.156, 0.140),
        (0.166, 0.162), (0.163, 0.168), (0.172, 0.174), (0.184, 0.215),
        (0.168, 0.215), (0.154, 0.195), (0.132, 0.170), (0.123, 0.128),
    ]
    nose_b.lathe(bezel_prof, seg=48, mat=M['RKT_Titanium'], axis='Y')
    # Dark Viton thermal seal gasket between dome and titanium bezel
    nose_b.hollow_cyl(0.135, 0.126, 0.012, seg=48, mat=M['RKT_Rubber'], M=T(0, 0.123, 0), axis='Y')

    # 16 precision machined hex-socket titanium bezel bolts + countersunk washers around face!
    for k in range(16):
        ang = 2.0 * pi * k / 16.0
        ca, sa = cos(ang), sin(ang)
        bx, bz = 0.149 * ca, 0.149 * sa
        # Bolt tilted normal to bezel bevel (~34 deg)
        rot_m = Mx.Rotation(ang, 4, 'Y') @ T(0.149, 0.134, 0.0, ry=-34.0)
        nose_b.cyl(0.0068, 0.005, seg=12, bevel=0.001, mat=M['RKT_DarkSteel'], M=rot_m, axis='Y')
        nose_b.cyl(0.0042, 0.008, seg=6, bevel=0.0008, mat=M['RKT_Chrome'], M=rot_m @ T(0, -0.002, 0), axis='Y')

    # 8 recessed dark sapphire laser-rangefinder / proximity-fuze optical sensor windows around collar!
    y_sens = 0.255
    r_sens = _ogive_r(y_sens)
    for k in range(8):
        ang = 2.0 * pi * (k + 0.5) / 8.0
        rot_m = Mx.Rotation(ang, 4, 'Y') @ T(r_sens - 0.002, y_sens, 0.0, rz=-13.0)
        # Beveled titanium housing surround + dark reflective AR optical window
        nose_b.soap(0.012, 0.056, 0.028, 0.003, 1, mat=M['RKT_Titanium'], M=rot_m)
        nose_b.soap(0.014, 0.044, 0.018, 0.001, 1, mat=M['RKT_SensorGlass'], M=rot_m @ T(0.002, 0, 0))

    # 2 machined L-shaped stainless steel pitot-static air-data probes (+/-45 deg forward ogive!)
    for sign_x in (-1, 1):
        ang_p = rad(42.0 if sign_x > 0 else 138.0)
        ca, sa = cos(ang_p), sin(ang_p)
        rp = _ogive_r(0.36)
        base_m = Mx.Rotation(ang_p, 4, 'Y') @ T(rp - 0.004, 0.36, 0.0)
        # Fairing foot pad
        nose_b.soap(0.022, 0.072, 0.026, 0.005, 2, mat=M['RKT_DarkSteel'], M=base_m)
        # Swept pylon strut + forward needle probe pointing into airflow (-Y)
        nose_b.tube([(0.0, 0.0, 0.0), (0.048, -0.018, 0.0), (0.052, -0.145, 0.0)],
                    r=0.0062, seg=12, fillet=0.014, fseg=5, mat=M['RKT_Chrome'], M=base_m)
        nose_b.cyl(0.0038, 0.032, seg=12, bevel=0.001, mat=M['RKT_Titanium'], M=base_m @ T(0.052, -0.175, 0.0), axis='Y')

    # 4 flush brass/titanium static pressure ports around Y = 0.44 m
    r_st = _ogive_r(0.44)
    for k in range(4):
        ang = rad(90.0 * k)
        pm = Mx.Rotation(ang, 4, 'Y') @ T(r_st - 0.002, 0.44, 0.0)
        nose_b.cyl(0.013, 0.006, seg=16, bevel=0.001, mat=M['RKT_Copper'], M=pm @ T(0, 0, 0, ry=90.0), axis='Z')
        nose_b.cyl(0.004, 0.008, seg=12, bevel=0.0005, mat=M['RKT_DarkSteel'], M=pm @ T(0.001, 0, 0, ry=90.0), axis='Z')

    nose_b.done(subs['nose_ext'], parent=rocket_root, angle=35.0, wn=True)

    # Ogive skin fairing split into 2 halves (upper-port removable for cutaway, rest stays on!)
    ogive_main = _build_arc_panel(
        'RKT_Nose_OgiveSkin_Main', 0.205, 0.74, -90.0, 150.0, R_HULL, R_INNER,
        ny=14, na=28, mat_out=M['RKT_Hull'], mat_in=M['RKT_MachAlum'],
        u_range=(0.038, 0.137), r_fn=_ogive_r,
    )
    ogive_main.done(subs['nose_ext'], parent=rocket_root, angle=42.0)

    ogive_cut = _build_arc_panel(
        'RKT_Hull_Cutaway_01_Ogive', 0.205, 0.74, 150.0, 270.0, R_HULL, R_INNER,
        ny=14, na=14, mat_out=M['RKT_Hull'], mat_in=M['RKT_MachAlum'],
        u_range=(0.038, 0.137), r_fn=_ogive_r,
    )
    ogive_cut.done(subs['hull_ext'], parent=rocket_root, angle=42.0)

    # =========================================================================
    # 01B. OUTER HULL PANELS, SPLICE RINGS, CABLE RACEWAYS & EXTERNAL HARDWARE
    # =========================================================================
    # Split cylindrical fuselage bays into Main (always on or toggleable) + Cutaway Upper-Port Shell
    bays = [
        ('Bay2_Avionics', 0.74, 1.56),
        ('Bay3_Payload', 1.56, 2.86),
        ('Bay4_Fuel', 2.86, 4.16),
        ('Bay5_Propulsion', 4.16, 4.86),
    ]
    for bname, y0, y1 in bays:
        u0, u1 = y0 / 5.40, y1 / 5.40
        # Main 240-deg arc (-90 to +150 deg)
        p_main = _build_arc_panel(
            f'RKT_Hull_Main_{bname}', y0, y1, -90.0, 150.0, R_HULL, R_INNER,
            ny=10, na=28, mat_out=M['RKT_Hull'], mat_in=M['RKT_MachAlum'], u_range=(u0, u1),
        )
        p_main.done(subs['hull_ext'], parent=rocket_root, angle=40.0)
        # Upper-Port 120-deg removable cutaway panel (+150 to +270 deg)
        p_cut = _build_arc_panel(
            f'RKT_Hull_Cutaway_{bname}', y0, y1, 150.0, 270.0, R_HULL, R_INNER,
            ny=10, na=14, mat_out=M['RKT_Hull'], mat_in=M['RKT_MachAlum'], u_range=(u0, u1),
        )
        p_cut.done(subs['hull_ext'], parent=rocket_root, angle=40.0)

    # External hull hardware: circumferential splice rings, dorsal & ventral cable raceways,
    # hoist lugs, umbilical receptacle, fuel fill/drain caps, cooling louvers & aft boat-tail shroud
    ext_hw = MeshBuilder('RKT_Hull_ExternalHardware')
    # Bolted circumferential titanium splice bands + 24 visible flush bolts at each bay station
    for ys in (0.74, 1.56, 2.86, 4.16, 4.86):
        ext_hw.hollow_cyl(R_HULL + 0.0045, R_HULL - 0.002, 0.036, seg=48, mat=M['RKT_Titanium'], M=T(0, ys - 0.018, 0), axis='Y')
        for k in range(24):
            ang = 2.0 * pi * k / 24.0
            bm = Mx.Rotation(ang, 4, 'Y') @ T(R_HULL + 0.004, ys, 0.0, ry=90.0)
            ext_hw.cyl(0.0042, 0.004, seg=6, bevel=0.0005, mat=M['RKT_DarkSteel'], M=bm, axis='Z')

    # Dorsal & Ventral aerodynamic external cable raceway fairings (Y = 0.85..4.75)
    for sz in (1.0, -1.0):
        # Tapered fore and aft noses + long rectangular beveled tunnel
        ext_hw.soap(0.068, 3.70, 0.034, 0.008, 2, mat=M['RKT_SlateComposite'], M=T(0, 2.75, sz * (R_HULL + 0.010)))
        ext_hw.soap(0.044, 0.22, 0.022, 0.006, 2, mat=M['RKT_Titanium'], M=T(0, 0.84, sz * (R_HULL + 0.004), rx=sz * 5.0))
        ext_hw.soap(0.044, 0.22, 0.022, 0.006, 2, mat=M['RKT_Titanium'], M=T(0, 4.66, sz * (R_HULL + 0.004), rx=-sz * 5.0))

    # Forged titanium hoist lugs (lifting shackles) at Y = 1.72 and Y = 3.68 on top spine
    for yh in (1.72, 3.68):
        ext_hw.soap(0.038, 0.095, 0.032, 0.005, 2, mat=M['RKT_DarkSteel'], M=T(0, yh, R_HULL + 0.028))
        ext_hw.cyl(0.011, 0.044, seg=14, bevel=0.002, mat=M['RKT_Chrome'], M=T(-0.022, yh, R_HULL + 0.034, ry=90.0), axis='Z')

    # Recessed umbilical data/power port + red anodized fuel fill & vent quick-disconnect caps
    ext_hw.soap(0.024, 0.11, 0.085, 0.006, 2, mat=M['RKT_DarkSteel'], M=T(R_HULL - 0.002, 1.24, 0.06))
    ext_hw.cyl(0.022, 0.026, seg=18, bevel=0.003, mat=M['RKT_AnodRed'], M=T(R_HULL - 0.002, 1.24, 0.06, ry=90.0), axis='Z')
    for yf in (3.18, 3.84):
        ext_hw.cyl(0.024, 0.018, seg=18, bevel=0.003, mat=M['RKT_AnodRed'], M=T(R_HULL - 0.004, yf, 0.05, ry=90.0), axis='Z')
        ext_hw.cyl(0.032, 0.008, seg=18, bevel=0.002, mat=M['RKT_Titanium'], M=T(R_HULL - 0.006, yf, 0.05, ry=90.0), axis='Z')

    # Ventral flush NACA-style engine air intake scoop fairing under fuel/propulsion bay (Y = 3.55..4.55)
    ext_hw.soap(0.18, 0.92, 0.095, 0.018, 2, mat=M['RKT_SlateComposite'], M=T(0, 4.10, -(R_HULL + 0.030)))
    ext_hw.soap(0.145, 0.06, 0.065, 0.008, 1, mat=M['RKT_DarkSteel'], M=T(0, 3.63, -(R_HULL + 0.028)))
    # Intake splitter vane & protective FOD grille bars
    for gx in (-0.045, 0.0, 0.045):
        ext_hw.box(0.006, 0.08, 0.058, mat=M['RKT_Titanium'], M=T(gx, 3.66, -(R_HULL + 0.028)))

    # Aft heat-shielded boat-tail shroud (tapers from R=0.260 at Y=4.86 down to R=0.218 at Y=5.06)
    bt_prof = [
        (0.244, 4.86), (0.260, 4.86), (0.252, 4.94), (0.228, 5.04),
        (0.216, 5.08), (0.204, 5.08), (0.214, 5.02), (0.236, 4.86), (0.244, 4.86),
    ]
    ext_hw.lathe(bt_prof, seg=48, mat=M['RKT_DarkSteel'], axis='Y')
    # Cooling louver slots around aft shroud
    for k in range(12):
        ang = 2.0 * pi * k / 12.0
        lm = Mx.Rotation(ang, 4, 'Y') @ T(0.252, 4.74, 0.0)
        ext_hw.soap(0.014, 0.11, 0.024, 0.003, 1, mat=M['RKT_Titanium'], M=lm)

    ext_hw.done(subs['hull_ext'], parent=rocket_root, angle=36.0, wn=True)

    # =========================================================================
    # 01C. AERODYNAMIC SURFACES: 4 CANARDS, 2 DEPLOYED WINGS, 4 TAIL FINS
    # =========================================================================
    aero_b = MeshBuilder('RKT_Aero_WingsCanardsFins')
    # 1. Four forward precision-milled cruciform canard control fins (X-config +/-45, +/-135 deg at Y=0.56 m!)
    for ang_deg in (45.0, 135.0, 225.0, 315.0):
        cm_m = Mx.Rotation(rad(ang_deg), 4, 'Y') @ T(R_HULL - 0.025, 0.56, 0.0)
        aero_b.airfoil_fin(root_chord=0.22, tip_chord=0.075, span=0.245, sweep=0.085,
                           thick_root=0.019, thick_tip=0.006, mat=M['RKT_Titanium'], M=cm_m, axis_span='X')
        # Root actuator spindle fairing & collar
        aero_b.cyl(0.024, 0.036, seg=16, bevel=0.003, mat=M['RKT_DarkSteel'], M=cm_m @ T(0.0, 0.0, 0.0, ry=90.0), axis='Z')

    # 2. Two deployed swept-back cruising mid-wings (100% mathematically symmetric port & starboard!)
    for sx in (-1.0, 1.0):
        is_port = (sx < 0)
        aero_b.airfoil_fin(
            root_chord=0.42, tip_chord=0.18, span=0.96, sweep=0.38,
            thick_root=0.036, thick_tip=0.012, mat=M['RKT_SlateComposite'],
            M=T(sx * (R_HULL - 0.03), 2.34, -0.02), axis_span='X', mirror_x=is_port,
        )
        # Exact leading-edge titanium reinforcement strip hugging root (-0.21) -> tip (+0.38 - 0.09 = +0.29)
        aero_b.strut_between(
            (sx * (R_HULL - 0.02), 2.34 - 0.21, -0.02),
            (sx * (R_HULL + 0.93), 2.34 + 0.29, -0.02),
            0.014, 0.022, mat=M['RKT_Titanium'],
        )
        # Wingtip static discharger wick extending aft from trailing wingtip (+0.38 + 0.09 = +0.47)
        aero_b.cyl(0.003, 0.095, seg=8, bevel=0.001, mat=M['RKT_Chrome'],
                   M=T(sx * (R_HULL + 0.925), 2.34 + 0.47, -0.02), axis='Y')
        # Root wing-box strake fairing & pivot pin housing
        aero_b.soap(0.075, 0.56, 0.068, 0.012, 2, mat=M['RKT_DarkSteel'], M=T(sx * (R_HULL + 0.01), 2.36, -0.02))

    # 3. Four cruciform rear stabilizing & steering tail fins (with articulated trailing-edge elevon flaps!)
    for ang_deg in (45.0, 135.0, 225.0, 315.0):
        tm = Mx.Rotation(rad(ang_deg), 4, 'Y') @ T(R_HULL - 0.025, 4.62, 0.0)
        aero_b.airfoil_fin(root_chord=0.46, tip_chord=0.19, span=0.44, sweep=0.22,
                           thick_root=0.028, thick_tip=0.009, mat=M['RKT_SlateComposite'], M=tm, axis_span='X')
        # Trailing-edge hinged control surface (slightly deflected 4 deg for realism!) + actuator linkage horn
        aero_b.airfoil_fin(root_chord=0.095, tip_chord=0.055, span=0.38, sweep=0.14,
                           thick_root=0.014, thick_tip=0.006, mat=M['RKT_Titanium'],
                           M=tm @ T(0.03, 0.285, 0.0, rx=4.0), axis_span='X')
        # Root aerodynamic strake + torque shaft boss
        aero_b.soap(0.052, 0.52, 0.044, 0.008, 2, mat=M['RKT_DarkSteel'], M=tm @ T(0.02, 0.02, 0.0))

    aero_b.done(subs['aero'], parent=rocket_root, angle=34.0, wn=True)

    # =========================================================================
    # 01D. INTERNAL SEEKER OPTICS, GIMBAL, CRYOCOOLER, IMU & CANARD SERVOS
    #      (Visible through sapphire dome + in engineering cutaway!)
    # =========================================================================
    sk_b = MeshBuilder('RKT_Int_SeekerGimbalOptics')
    # Outer azimuth gimbal yoke fork (anodized aluminum U-bracket)
    sk_b.hollow_cyl(0.118, 0.104, 0.032, seg=32, mat=M['RKT_MachAlum'], M=T(0, 0.25, 0), axis='Y')
    for sx in (-1.0, 1.0):
        sk_b.soap(0.016, 0.135, 0.032, 0.004, 1, mat=M['RKT_MachAlum'], M=T(sx * 0.108, 0.19, 0.0))
        # Gimbal bearing housing & anodized blue torque motor cap
        sk_b.cyl(0.022, 0.020, seg=18, bevel=0.002, mat=M['RKT_AnodBlue'], M=T(sx * 0.116, 0.155, 0.0, ry=90.0), axis='Z', centered=True)
        sk_b.cyl(0.012, 0.026, seg=14, bevel=0.002, mat=M['RKT_Chrome'], M=T(sx * 0.116, 0.155, 0.0, ry=90.0), axis='Z', centered=True)

    # Inner Cassegrain IR/EO telescope barrel (positioned close behind sapphire dome so gold mirror & spider
    # vanes read as an unforgettable mechanical eye in CAM_01_HERO_NoseLock!)
    gm = T(0.0, 0.132, 0.0, rx=-2.5, rz=4.0)
    # Telescope outer housing cylinder & baffled black lens hood
    sk_b.hollow_cyl(0.098, 0.088, 0.115, seg=36, mat=M['RKT_DarkSteel'], M=gm @ T(0, -0.032, 0), axis='Y')
    # Bright anodized gold-aluminum front lens bezel ring inside dome
    sk_b.hollow_cyl(0.096, 0.084, 0.012, seg=36, mat=M['RKT_Titanium'], M=gm @ T(0, -0.036, 0), axis='Y')
    # Concave parabolic primary gold-coated infrared mirror!
    m_prof = [(0.028, 0.014)] + [(0.028 + 0.060 * (i / 10.0), 0.014 - 0.022 * ((i / 10.0) ** 2)) for i in range(1, 11)]
    m_prof_back = [(0.088, 0.020), (0.028, 0.020), (0.028, 0.014)]
    sk_b.lathe(m_prof + m_prof_back, seg=36, mat=M['RKT_GoldMirror'], M=gm, axis='Y')
    # Central optical baffle tube + dark multi-coated inner focal lens + chilling crimson laser-diode eye!
    sk_b.hollow_cyl(0.028, 0.021, 0.062, seg=24, mat=M['RKT_DarkSteel'], M=gm @ T(0, -0.035, 0), axis='Y')
    sk_b.cyl(0.020, 0.008, seg=24, bevel=0.001, mat=M['RKT_SensorGlass'], M=gm @ T(0, -0.030, 0), axis='Y')
    sk_b.sphere(0.0055, seg=12, rings=8, mat=M['RKT_SeekerLaserEye'], M=gm @ T(0.0, -0.029, 0.0))
    # Secondary mirror cap suspended on 4 crisp spider vanes right behind sapphire dome!
    sk_b.cyl(0.030, 0.014, seg=24, bevel=0.002, mat=M['RKT_Titanium'], M=gm @ T(0, -0.056, 0), axis='Y')
    sk_b.cyl(0.024, 0.004, seg=24, bevel=0.001, mat=M['RKT_GoldMirror'], M=gm @ T(0, -0.044, 0), axis='Y')
    for k in range(4):
        ang = rad(90.0 * k + 45.0)
        p0 = (0.028 * cos(ang), -0.050, 0.028 * sin(ang))
        p1 = (0.090 * cos(ang), -0.038, 0.090 * sin(ang))
        sk_b.strut_between(gm @ V(p0), gm @ V(p1), 0.004, 0.009, mat=M['RKT_DarkSteel'])

    # Cryogenic Stirling cooler copper cold-finger & finned radiator behind gimbal (Y = 0.28..0.44)
    sk_b.cyl(0.038, 0.12, seg=20, bevel=0.003, mat=M['RKT_Copper'], M=T(0, 0.28, 0), axis='Y')
    for i in range(9):
        sk_b.cyl(0.058, 0.004, seg=24, bevel=0.0005, mat=M['RKT_Copper'], M=T(0, 0.295 + i * 0.012, 0), axis='Y')
    # Ring-laser gyroscope / IMU anodized block on rubber isolation mounts (Y = 0.44)
    sk_b.soap(0.115, 0.115, 0.095, 0.008, 2, mat=M['RKT_AnodBlue'], M=T(0, 0.46, 0.01))
    sk_b.soap(0.085, 0.085, 0.016, 0.003, 1, mat=M['RKT_GoldMirror'], M=T(0, 0.46, 0.062))
    for sx in (-1, 1):
        for sy in (-1, 1):
            sk_b.cyl(0.012, 0.022, seg=12, bevel=0.002, mat=M['RKT_Rubber'], M=T(sx * 0.052, 0.46 + sy * 0.045, -0.048))

    # 4 internal canard brushless servo-actuator assemblies + shafts + pushrod clevises (Y = 0.56..0.68)
    for ang_deg in (45.0, 135.0, 225.0, 315.0):
        sm = Mx.Rotation(rad(ang_deg), 4, 'Y')
        # Radial actuator shaft passing from hull wall into gearbox
        sk_b.cyl(0.014, 0.13, seg=14, bevel=0.002, mat=M['RKT_Chrome'], M=sm @ T(0.115, 0.56, 0.0, ry=90.0), axis='Z')
        # Servo motor cylinder + copper winding collar + red encoder cap
        sk_b.cyl(0.024, 0.095, seg=16, bevel=0.003, mat=M['RKT_DarkSteel'], M=sm @ T(0.135, 0.59, 0.0), axis='Y')
        sk_b.cyl(0.026, 0.016, seg=16, bevel=0.002, mat=M['RKT_AnodRed'], M=sm @ T(0.135, 0.682, 0.0), axis='Y')
        # Brass crank arm & linkage rod
        sk_b.strut_between(sm @ V((0.115, 0.56, 0.0)), sm @ V((0.135, 0.61, 0.022)), 0.010, 0.010, mat=M['RKT_GoldMirror'])

    sk_b.done(subs['int_seeker'], parent=rocket_root, angle=35.0, wn=True)

    # =========================================================================
    # 01E. INTERNAL STRUCTURAL AIRFRAME: BULKHEAD RINGS & LONGITUDINAL STRINGERS
    # =========================================================================
    st_b = MeshBuilder('RKT_Int_AirframeStructure')
    # 10 CNC-machined circular structural bulkhead rings along Y = 0.34 .. 4.84
    ring_specs = [
        (0.34, _ogive_r(0.34) - 0.016, 0.105, 0.024),
        (0.54, _ogive_r(0.54) - 0.016, 0.135, 0.026),
        (0.74, R_INNER, 0.155, 0.032),
        (1.16, R_INNER, 0.178, 0.024),
        (1.56, R_INNER, 0.140, 0.034),  # Avionics/Payload pressure bulkhead
        (2.18, R_INNER, 0.165, 0.030),  # Wing-box load-bearing carry-through ring
        (2.50, R_INNER, 0.165, 0.030),
        (2.86, R_INNER, 0.110, 0.036),  # Forward fuel tank dome bulkhead
        (4.16, R_INNER, 0.115, 0.038),  # Aft firewall & propulsion thrust bulkhead
        (4.78, R_INNER - 0.006, 0.150, 0.032),
    ]
    for (yr, ro, ri, th) in ring_specs:
        st_b.hollow_cyl(ro, ri, th, seg=36, mat=M['RKT_MachAlum'], M=T(0, yr - th * 0.5, 0), axis='Y')
        # Radial stiffening ribs / web gussets (6 around circumference)
        for k in range(6):
            ang = rad(60.0 * k)
            gm_r = Mx.Rotation(ang, 4, 'Y') @ T((ro + ri) * 0.5, yr, 0.0)
            st_b.soap(ro - ri - 0.004, th * 0.65, 0.014, 0.002, 1, mat=M['RKT_Titanium'], M=gm_r)

    # 6 continuous machined longitudinal longeron I-beam stringers running Y = 0.74 .. 4.78!
    for k in range(6):
        ang = rad(60.0 * k + 30.0)
        ca, sa = cos(ang), sin(ang)
        r_str = R_INNER - 0.014
        lm = Mx.Rotation(ang, 4, 'Y') @ T(r_str, 2.76, 0.0)
        st_b.soap(0.024, 4.04, 0.014, 0.002, 1, mat=M['RKT_MachAlum'], M=lm)
        st_b.soap(0.008, 4.04, 0.030, 0.001, 1, mat=M['RKT_Titanium'], M=lm @ T(-0.008, 0, 0))

    st_b.done(subs['int_struct'], parent=rocket_root, angle=36.0)

    # =========================================================================
    # 01F. INTERNAL AVIONICS BAY: 3-TIER PCB CAGE, BATTERY PACK, RF MODULES & HARNESSES
    #      (Y = 0.78 .. 1.52 m)
    # =========================================================================
    av_b = MeshBuilder('RKT_Int_AvionicsRackAndBattery')
    # Machined aluminum avionics chassis frame rails
    for sx in (-0.135, 0.135):
        for sz in (-0.095, 0.095):
            av_b.soap(0.016, 0.68, 0.016, 0.002, 1, mat=M['RKT_MachAlum'], M=T(sx, 1.15, sz))
    # Backplane motherboard plate & gold connectors
    av_b.soap(0.26, 0.014, 0.21, 0.002, 1, mat=M['RKT_DarkSteel'], M=T(0, 1.49, 0.0))

    # 5 stacked high-density avionics PCBs with real UV-mapped PCB texture + 3D ICs & aluminum heat sinks!
    for idx, z_card in enumerate((-0.072, -0.024, 0.024, 0.072)):
        # Card substrate with packed emerald/gold PCB map
        uv_quad_obj(subs['int_avionics'], f'RKT_Int_AvionicsPCB_{idx+1:02d}', 0.24, 0.42, M['RKT_PCB'],
                    M=T(0, 1.10, z_card + 0.003), parent=rocket_root, facing='+Z')
        av_b.soap(0.245, 0.425, 0.005, 0.001, 1, mat=M['RKT_DarkSteel'], M=T(0, 1.10, z_card))
        # 3D processor heatsinks, capacitors & RF shield cans seated on each board
        for cx, cy, cw, cd, ch, cm in [
            (-0.055, 0.98, 0.048, 0.048, 0.014, M['RKT_DarkSteel']),
            (0.048, 1.02, 0.056, 0.044, 0.012, M['RKT_MachAlum']),
            (-0.042, 1.18, 0.064, 0.052, 0.015, M['RKT_GoldMirror']),
            (0.058, 1.21, 0.042, 0.068, 0.014, M['RKT_AnodBlue']),
        ]:
            av_b.soap(cw, cd, ch, 0.002, 1, mat=cm, M=T(cx, cy, z_card + ch * 0.5 + 0.003))

    # Cylindrical Li-Ion thermal flight battery pack tucked below rack (Y = 0.86..1.42, Z = -0.155)
    for sx in (-0.055, 0.0, 0.055):
        av_b.cyl(0.026, 0.52, seg=18, bevel=0.003, mat=M['RKT_AnodRed'], M=T(sx, 0.88, -0.155), axis='Y')
        av_b.cyl(0.028, 0.018, seg=18, bevel=0.002, mat=M['RKT_MachAlum'], M=T(sx, 0.94, -0.155), axis='Y')
        av_b.cyl(0.028, 0.018, seg=18, bevel=0.002, mat=M['RKT_MachAlum'], M=T(sx, 1.32, -0.155), axis='Y')
    # Copper high-current bus bars linking battery cells
    av_b.soap(0.14, 0.024, 0.010, 0.002, 1, mat=M['RKT_Copper'], M=T(0, 0.875, -0.155))
    av_b.soap(0.14, 0.024, 0.010, 0.002, 1, mat=M['RKT_Copper'], M=T(0, 1.405, -0.155))

    # Insulated orange high-voltage & black telemetry wiring harnesses routed nose-to-tail!
    av_b.tube([(-0.14, 0.48, 0.08), (-0.18, 0.85, 0.09), (-0.19, 1.56, 0.08),
               (-0.20, 2.86, 0.07), (-0.19, 4.16, 0.06), (-0.14, 4.65, 0.04)],
              r=0.009, seg=10, fillet=0.06, mat=M['RKT_WireOrange'])
    av_b.tube([(0.13, 0.48, -0.07), (0.18, 0.90, -0.08), (0.19, 1.60, -0.08),
               (0.19, 2.90, -0.07), (0.18, 4.20, -0.05), (0.13, 4.68, -0.04)],
              r=0.010, seg=10, fillet=0.06, mat=M['RKT_WireBlack'])
    av_b.tube([(0.0, 0.34, 0.12), (0.04, 0.78, 0.14), (0.04, 1.46, 0.12)],
              r=0.007, seg=8, fillet=0.04, mat=M['RKT_Copper'])

    av_b.done(subs['int_avionics'], parent=rocket_root, angle=36.0)

    # =========================================================================
    # 01G. INTERNAL PAYLOAD STRUCTURAL VESSEL, S&A INTERLOCKS & WING DEPLOY MECHANISM
    #      (Y = 1.60 .. 2.82 m)
    # =========================================================================
    pl_b = MeshBuilder('RKT_Int_PayloadAndWingMechanism')
    # Heavy ribbed forged cylindrical structural payload pressure vessel (Y = 1.62 .. 2.78, R = 0.178 m)
    pv_prof = [
        (0.0, 1.62), (0.095, 1.63), (0.155, 1.68), (0.178, 1.76),
        (0.178, 2.66), (0.155, 2.74), (0.095, 2.79), (0.0, 2.80),
    ]
    pl_b.lathe(pv_prof, seg=32, mat=M['RKT_OlivePayload'], axis='Y')
    # Circumferential shock-mount cradle rings, tension straps & forged mounting lugs
    for yc in (1.82, 2.16, 2.54):
        pl_b.hollow_cyl(0.196, 0.177, 0.036, seg=32, mat=M['RKT_DarkSteel'], M=T(0, yc - 0.018, 0), axis='Y')
        for k in range(4):
            ang = rad(90.0 * k + 45.0)
            p0 = (0.194 * cos(ang), yc, 0.194 * sin(ang))
            p1 = (0.236 * cos(ang), yc, 0.236 * sin(ang))
            pl_b.cyl_between(p0, p1, 0.012, seg=10, mat=M['RKT_Titanium'])

    # Dual electromechanical Safe & Arm (S&A) actuator blocks + yellow hazard collars + copper leads
    for y_sa in (1.64, 2.78):
        pl_b.cyl(0.054, 0.048, seg=20, bevel=0.004, mat=M['RKT_AnodRed'], M=T(0, y_sa - 0.024, 0), axis='Y')
        pl_b.cyl(0.032, 0.062, seg=16, bevel=0.002, mat=M['RKT_YellowHazard'], M=T(0, y_sa - 0.031, 0), axis='Y')
    pl_b.tube([(0.0, 1.62, 0.04), (0.0, 1.72, 0.205), (0.0, 2.68, 0.205), (0.0, 2.78, 0.04)],
              r=0.007, seg=8, fillet=0.04, mat=M['RKT_Copper'])

    # Internal wing-box carry-through beam, titanium pivot spindles & pneumatic deployment cylinders (Y = 2.24..2.44)
    pl_b.soap(0.46, 0.16, 0.056, 0.008, 2, mat=M['RKT_Titanium'], M=T(0, 2.34, -0.195))
    for sx in (-1.0, 1.0):
        # Vertical wing pivot shaft & coil-spring collar
        pl_b.cyl(0.020, 0.12, seg=16, bevel=0.002, mat=M['RKT_Chrome'], M=T(sx * 0.19, 2.34, -0.22), axis='Z')
        # Pneumatic deployment actuator piston
        pl_b.cyl(0.018, 0.18, seg=14, bevel=0.002, mat=M['RKT_AnodBlue'], M=T(sx * 0.09, 2.25, -0.195, ry=90.0), axis='Z', centered=True)
        pl_b.cyl(0.009, 0.28, seg=12, bevel=0.001, mat=M['RKT_Chrome'], M=T(sx * 0.14, 2.25, -0.195, ry=90.0), axis='Z', centered=True)

    pl_b.done(subs['int_payload'], parent=rocket_root, angle=36.0)

    # =========================================================================
    # 01H. INTERNAL FUEL/PROPELLANT TANK, ANTI-SLOSH BAFFLES, HELIUM COPV & PLUMBING
    #      (Y = 2.90 .. 4.12 m)
    # =========================================================================
    fl_b = MeshBuilder('RKT_Int_FuelTankCOPVAndPlumbing')
    # Cylindrical aluminum-lithium propellant tank with cutaway viewing window on upper-port side
    # so the internal anti-slosh ring baffles are genuinely modeled & visible in cutaway!
    tk_main = _build_arc_panel(
        'RKT_Int_FuelTankShell', 2.96, 3.84, -85.0, 165.0, 0.212, 0.204,
        ny=10, na=26, mat_out=M['RKT_MachAlum'], mat_in=M['RKT_Titanium'],
    )
    tk_main.done(subs['int_fuel'], parent=rocket_root, angle=38.0)

    # Forward & Aft elliptical tank end domes
    dom_f = [(0.0, 2.89), (0.11, 2.90), (0.185, 2.93), (0.212, 2.965), (0.204, 2.965), (0.175, 2.938), (0.10, 2.908), (0.0, 2.898)]
    fl_b.lathe(dom_f, seg=32, mat=M['RKT_MachAlum'], axis='Y')
    dom_a = [(0.0, 3.91), (0.11, 3.90), (0.185, 3.87), (0.212, 3.835), (0.204, 3.835), (0.175, 3.862), (0.10, 3.892), (0.0, 3.902)]
    fl_b.lathe(dom_a, seg=32, mat=M['RKT_MachAlum'], axis='Y')

    # 4 internal perforated anti-slosh circular ring baffles + central standpipe inside fuel tank!
    fl_b.cyl(0.022, 0.94, seg=18, bevel=0.002, mat=M['RKT_Titanium'], M=T(0, 2.94, 0), axis='Y')
    for yb in (3.12, 3.30, 3.48, 3.66):
        fl_b.hollow_cyl(0.203, 0.088, 0.008, seg=32, mat=M['RKT_Titanium'], M=T(0, yb, 0), axis='Y')
        # Flow-damping swirl vanes on baffle
        for k in range(6):
            ang = rad(60.0 * k)
            bm_v = Mx.Rotation(ang, 4, 'Y') @ T(0.145, yb + 0.004, 0.0)
            fl_b.box(0.095, 0.024, 0.004, mat=M['RKT_MachAlum'], M=bm_v)

    # Spherical Carbon-Fiber Composite Overwrapped Pressure Vessel (Helium COPV) at Y = 4.02 m!
    fl_b.sphere(0.112, seg=26, rings=16, mat=M['RKT_CarbonCOPV'], M=T(0.0, 4.02, 0.03))
    # Metallic polar boss & high-pressure regulator valve atop COPV
    fl_b.cyl(0.028, 0.042, seg=18, bevel=0.003, mat=M['RKT_Titanium'], M=T(0.0, 4.02, 0.135), axis='Z')
    fl_b.soap(0.056, 0.044, 0.044, 0.006, 1, mat=M['RKT_AnodRed'], M=T(0.0, 4.02, 0.175))

    # Stainless steel fuel feed pipes, pressurization line, solenoid check valves & pressure transducers!
    fl_b.tube([(0.0, 4.02, 0.175), (0.08, 3.96, 0.17), (0.14, 3.88, 0.14), (0.14, 2.94, 0.14), (0.04, 2.90, 0.05)],
              r=0.011, seg=10, fillet=0.035, mat=M['RKT_Chrome'])
    fl_b.tube([(0.0, 3.90, -0.06), (0.0, 4.06, -0.14), (-0.09, 4.18, -0.13), (-0.08, 4.34, -0.08)],
              r=0.018, seg=12, fillet=0.04, mat=M['RKT_Chrome'])
    # Solenoid valve manifold blocks
    for (vx, vy, vz) in [(-0.085, 4.05, -0.13), (0.105, 3.94, 0.155)]:
        fl_b.soap(0.052, 0.068, 0.048, 0.006, 1, mat=M['RKT_AnodBlue'], M=T(vx, vy, vz))
        fl_b.cyl(0.014, 0.036, seg=12, bevel=0.002, mat=M['RKT_GoldMirror'], M=T(vx, vy, vz + 0.032))

    fl_b.done(subs['int_fuel'], parent=rocket_root, angle=36.0)

    # =========================================================================
    # 01I. PROPULSION CORE: TURBOPUMP, REGENERATIVE COMBUSTION CHAMBER,
    #      TAIL FIN ACTUATORS, 4 HYDRAULIC TVC PISTONS & 16-PETAL NOZZLE
    #      (Y = 4.18 .. 5.40 m)
    # =========================================================================
    pr_b = MeshBuilder('RKT_Int_PropulsionEngineAndNozzle')
    # 1. Machined dome injector plate & concentric fuel/ox manifold rings (Y = 4.22..4.34)
    inj_prof = [(0.0, 4.21), (0.105, 4.22), (0.142, 4.26), (0.148, 4.34), (0.130, 4.34), (0.0, 4.30)]
    pr_b.lathe(inj_prof, seg=32, mat=M['RKT_Titanium'], axis='Y')
    # High-speed spiral turbopump volute assembly mounted port-ventral beside injector!
    pr_b.cyl(0.062, 0.095, seg=22, bevel=0.006, mat=M['RKT_DarkSteel'], M=T(-0.115, 4.26, -0.065), axis='Y')
    pr_b.cyl(0.048, 0.045, seg=20, bevel=0.004, mat=M['RKT_Copper'], M=T(-0.115, 4.355, -0.065), axis='Y')
    # Braided discharge line from turbopump into injector dome
    pr_b.tube([(-0.115, 4.33, -0.065), (-0.15, 4.27, 0.02), (-0.08, 4.22, 0.08), (0.0, 4.22, 0.08)],
              r=0.014, seg=10, fillet=0.03, mat=M['RKT_Chrome'])

    # 2. Ribbed regenerative-cooling combustion chamber + converging throat (Y = 4.34 .. 4.92)
    cc_prof = [
        (0.145, 4.34), (0.145, 4.70), (0.125, 4.78), (0.092, 4.86), (0.096, 4.94),
        (0.084, 4.94), (0.080, 4.86), (0.112, 4.77), (0.130, 4.69), (0.130, 4.34), (0.145, 4.34),
    ]
    pr_b.lathe(cc_prof, seg=36, mat=M['RKT_Copper'], axis='Y')
    # 7 external Inconel stiffening hoops around combustion chamber + thermocouple sensors
    for yh in (4.38, 4.44, 4.50, 4.56, 4.62, 4.68, 4.74):
        pr_b.hollow_cyl(0.153, 0.144, 0.014, seg=36, mat=M['RKT_Titanium'], M=T(0, yh, 0), axis='Y')
    # Incandescent inner ceramic throat glow disc deep inside nozzle (Y = 4.89)
    pr_b.cyl(0.080, 0.012, seg=28, bevel=0.001, mat=M['RKT_ThroatGlow'], M=T(0, 4.88, 0), axis='Y')

    # 3. Four hydraulic Thrust-Vectoring (TVC) linear actuators linking aft bulkhead to nozzle collar!
    for k in range(4):
        ang = rad(90.0 * k)
        ca, sa = cos(ang), sin(ang)
        p_bulk = (0.195 * ca, 4.62, 0.195 * sa)
        p_noz = (0.145 * ca, 5.04, 0.145 * sa)
        p_mid = (0.172 * ca, 4.82, 0.172 * sa)
        pr_b.cyl_between(p_bulk, p_mid, 0.016, seg=12, mat=M['RKT_AnodBlue'])
        pr_b.cyl_between(p_mid, p_noz, 0.009, seg=12, mat=M['RKT_Chrome'])
        pr_b.sphere(0.016, seg=10, rings=6, mat=M['RKT_DarkSteel'], M=T(*p_bulk))
        pr_b.sphere(0.014, seg=10, rings=6, mat=M['RKT_DarkSteel'], M=T(*p_noz))

    # 4. Four tail-fin rotary torque actuators inside propulsion bay (Y = 4.62)
    for ang_deg in (45.0, 135.0, 225.0, 315.0):
        fm = Mx.Rotation(rad(ang_deg), 4, 'Y')
        pr_b.soap(0.055, 0.075, 0.048, 0.006, 1, mat=M['RKT_DarkSteel'], M=fm @ T(0.195, 4.62, 0.0))
        pr_b.cyl(0.016, 0.070, seg=12, bevel=0.002, mat=M['RKT_Chrome'], M=fm @ T(0.215, 4.62, 0.0, ry=90.0), axis='Z')

    # 5. Convergent-Divergent De Laval Exhaust Nozzle: Inner liner + 16 Overlapping Heat-Blued Titanium Petals!
    # Inner fluted expansion bell (Y = 4.92 .. 5.36)
    bell_prof = [
        (0.092, 4.92), (0.124, 5.04), (0.154, 5.20), (0.172, 5.36),
        (0.162, 5.36), (0.144, 5.20), (0.114, 5.04), (0.082, 4.92), (0.092, 4.92),
    ]
    pr_b.lathe(bell_prof, seg=36, mat=M['RKT_DarkSteel'], axis='Y')

    # External synchronization actuator collar ring at Y = 5.05
    pr_b.hollow_cyl(0.202, 0.184, 0.028, seg=36, mat=M['RKT_Titanium'], M=T(0, 5.04, 0), axis='Y')

    # 16 articulated overlapping turkey-feather titanium petals (alternating outer/inner stagger!)
    for k in range(16):
        ang = 2.0 * pi * k / 16.0
        stagger = 0.006 if (k % 2 == 0) else 0.0
        r_base = 0.192 + stagger
        # Petal tilts gently inward toward nozzle exit lip (Y = 5.04 .. 5.40)
        pm = Mx.Rotation(ang, 4, 'Y') @ T(r_base, 5.22, 0.0, rz=-5.5)
        pr_b.soap(0.011, 0.36, 0.068, 0.0025, 1, mat=M['RKT_NozzleHeatTi'], M=pm)
        # External actuator pushrod linking collar to petal mid-rib
        p0 = Mx.Rotation(ang, 4, 'Y') @ V((0.198, 5.05, 0.0))
        p1 = Mx.Rotation(ang, 4, 'Y') @ V((r_base + 0.004, 5.24, 0.0))
        pr_b.cyl_between(p0, p1, 0.0045, seg=8, mat=M['RKT_Chrome'])

    pr_b.done(subs['int_prop'], parent=rocket_root, angle=34.0, wn=True)

    # =========================================================================
    # 01J. ROARING MULTI-LAYERED ROCKET FIRE, MACH-DIAMOND CORE, SPARKS & WINGTIP VORTICES
    # =========================================================================
    import random as _rnd
    fx_b = MeshBuilder('RKT_FX_ExhaustFirePlume')
    # 1. Blinding white-yellow supersonic inner core + 5 pulsing Mach-diamond shock pinches!
    core_prof = [
        (0.165, 5.28), (0.112, 5.56), (0.158, 5.84), (0.102, 6.18),
        (0.140, 6.54), (0.088, 6.96), (0.110, 7.40), (0.055, 8.05), (0.0, 8.55),
    ]
    fx_b.lathe(core_prof, seg=28, mat=M['RKT_FireCore'], axis='Y')
    # 2. Roaring turbulent orange-crimson outer licking flame sheath (extends 4.8 m behind nozzle!)
    outer_prof = [
        (0.195, 5.26), (0.245, 5.65), (0.295, 6.35), (0.320, 7.25),
        (0.285, 8.25), (0.205, 9.25), (0.095, 9.95), (0.0, 10.35),
    ]
    fx_b.lathe(outer_prof, seg=32, mat=M['RKT_FireOuter'], axis='Y')
    # 3. Blazing Mach-diamond glowing throat shock nodes
    for (yd, rd, ld) in [(5.52, 0.078, 0.28), (5.92, 0.062, 0.24), (6.36, 0.048, 0.20)]:
        fx_b.sphere(rd, seg=16, rings=10, mat=M['RKT_ThroatGlow'], M=T(0, yd, 0, rx=90.0), sz=ld / rd)
    plume_ob = fx_b.done(subs['fx'], parent=rocket_body, angle=60.0)
    plume_ob.visible_shadow = False

    # 4. 48 blazing incandescent fire spark streaks whipping behind the flame!
    rng_sp = _rnd.Random(4417)
    sp_b = MeshBuilder('RKT_FX_FireSparks')
    for _ in range(48):
        sy = rng_sp.uniform(5.7, 11.4)
        rad_s = (sy - 5.2) * 0.14
        sx = rng_sp.uniform(-rad_s, rad_s)
        sz = rng_sp.uniform(-rad_s, rad_s)
        sp_b.cyl(rng_sp.uniform(0.006, 0.015), rng_sp.uniform(0.16, 0.58), seg=5, bevel=0.002,
                 mat=M['RKT_FireSpark'], M=T(sx, sy, sz), axis='Y')
    sparks_ob = sp_b.done(subs['fx'], parent=rocket_body, angle=45.0)
    sparks_ob.visible_shadow = False

    # 5. Dynamic physical orange-gold exhaust firelight inside the flame plume (washes real firelight onto fins, wings & smoke!)
    from common import make_light as _mk_lgt
    fire_lgt = _mk_lgt(
        'LGT_RKT_ExhaustFireLight', subs['fx'], 'POINT', energy=6500.0,
        M=T(0.0, 6.45, 0.0), color=(1.0, 0.52, 0.14), size=0.55, parent=rocket_body,
    )

    # 6. Wispy translucent aerodynamic wingtip condensation vortex ribbons streaming aft off both deployed wings!
    vp_b = MeshBuilder('RKT_FX_WingtipVortices')
    for sx in (-1.0, 1.0):
        tx = sx * (R_HULL + 0.93)
        pts_v = [(tx, 2.82 + i * 0.62, -0.02 + 0.03 * math.sin(i * 1.1)) for i in range(9)]
        rs_v = [0.008, 0.015, 0.024, 0.036, 0.048, 0.062, 0.078, 0.095, 0.112]
        vp_b.tube(pts_v, r=0.02, seg=8, caps=(0, 0), mat=M['RKT_VaporTrail'], rs=rs_v)
    vp_ob = vp_b.done(subs['fx'], parent=rocket_body, angle=60.0)
    vp_ob.visible_shadow = False

    # Re-parent all rocket mesh parts cleanly under rocket_body (so high-frequency thrust jitter shakes the rocket!)
    for k_sub, c_sub in subs.items():
        for ob in c_sub.objects:
            if ob.parent == rocket_root and ob != rocket_body:
                ob.parent = rocket_body

    return rocket_root, rocket_body, plume_ob, fire_lgt, subs
