"""Dedicated Launch Sequence Scene Builder (Scene 3: LAUNCH_Rocket_Ignition).

Builds a photorealistic arid Hormozgan desert launch pad, concrete blast-deflector trench,
heavy 8x8 armored Mobile Transporter-Erector-Launcher (TEL) with elevated 38-deg steel launch rail,
hydraulic erector rams, warning beacons, linked Hero Rocket (01_HERO_ROCKET mesh datablocks),
colossal animated booster fire jet, blazing 3D spark spray, fire-lit billowing volumetric smoke clouds,
high-frequency launch thrust jitter, and 2 distinct Russo Brothers / Oppenheimer launch cameras:
  - CAM_LCH_01_LowPadBlast        (Low dramatic blast-apron hero angle looking up into the roaring liftoff)
  - CAM_LCH_02_WideDesertLiftoff  (Wide telephoto desert establishing shot showing TEL, mountains, fire & smoke column)
"""
import math
import random
from math import radians as rad, sin, cos, pi
import bpy
from mathutils import Vector as V, Matrix as Mx
from common import (
    MeshBuilder, T, look_at, get_coll, make_empty, make_camera, make_light,
    setup_cycles_agx, setup_cinema_compositor, hexc,
)
from materials import NT


def _build_launch_world(sc):
    """Dramatic golden-hour backlit Hormozgan desert launch sky (9.5 deg low sun so blazing fire pops!)."""
    w = bpy.data.worlds.new('WLD_Launch_GoldenBacklit')
    w.use_nodes = True
    w.node_tree.nodes.clear()
    nt = NT(w.node_tree)

    sky = nt.n('ShaderNodeTexSky', sky_type='MULTIPLE_SCATTERING')
    sky.sun_disc = True
    sky.sun_size = rad(1.0)
    sky.sun_intensity = 0.78
    sky.sun_elevation = rad(9.5)    # cinematic late-golden/dusk raking backlight — lets roaring fire dominate!
    sky.sun_rotation = rad(212.0)   # dramatic rim backlight behind the TEL launcher & rising smoke plume!
    sky.air_density = 1.65
    sky.aerosol_density = 2.65
    sky.ozone_density = 1.6

    bg = nt.n('ShaderNodeBackground', {'Color': sky.outputs['Color'], 'Strength': 0.135})
    out = nt.n('ShaderNodeOutputWorld')
    nt.set(out.inputs['Surface'], bg.outputs[0])
    sc.world = w
    return w


def _build_launch_pad_and_terrain(col, M):
    """Concrete blast apron, scorched sloped flame trench, jersey barriers, desert plain & distant Hormozgan peaks."""
    pb = MeshBuilder('LCH_ConcreteBlastPadAndTrench')
    # Heavy concrete launch apron (28 m x 20 m)
    pb.soap(28.0, 20.0, 0.32, 0.04, 1, mat=M['SHJ_Concrete'], M=T(0.0, 0.0, -0.14))
    # Scorched recessed concrete & steel flame-deflector blast apron directly behind TEL tail (Y = +4.5..+14.5)
    pb.soap(7.5, 11.5, 0.08, 0.02, 1, mat=M['SHJ_Soot'], M=T(0.0, 7.2, 0.04))
    # Sloped steel-armored blast deflector wedge redirecting exhaust smoke skyward behind launcher!
    pb.soap(4.2, 3.6, 0.22, 0.03, 1, mat=M['RKT_DarkSteel'], M=T(0.0, 6.4, 0.92, rx=-34.0))
    for rx in (-1.6, 0.0, 1.6):
        pb.soap(0.18, 3.2, 1.4, 0.02, 1, mat=M['RKT_DarkSteel'], M=T(rx, 7.4, 0.65))
    # Yellow/black safety hazard striping curb around concrete blast pad
    for sx in (-13.6, 13.6):
        pb.soap(0.45, 19.6, 0.14, 0.02, 1, mat=M['RKT_YellowHazard'], M=T(sx, 0.0, 0.08))
    # Perimeter concrete jersey barriers & floodlight towers
    for bx in (-12.5, -8.5, -4.5, 4.5, 8.5, 12.5):
        pb.soap(3.2, 0.65, 1.05, 0.05, 1, mat=M['ENV_Curb'], M=T(bx, -9.6, 0.52))
        pb.soap(3.2, 0.65, 1.05, 0.05, 1, mat=M['ENV_Curb'], M=T(bx, +10.2, 0.52))
    # Two tall steel perimeter launch floodlight masts positioned cleanly on back pad corners (clear of both launch cameras!)
    for (mx, my) in [(-14.8, 9.5), (15.2, 8.5)]:
        pb.cyl(0.14, 12.5, seg=10, bevel=0.01, mat=M['RKT_DarkSteel'], M=T(mx, my, 0.0))
        pb.soap(1.6, 0.45, 0.42, 0.04, 1, mat=M['RKT_Titanium'], M=T(mx, my, 12.5))
    # Heavy umbilical cable reels & concrete junction bunker off port side
    pb.soap(2.4, 1.8, 1.35, 0.05, 1, mat=M['RKT_OlivePayload'], M=T(-6.2, 1.8, 0.68))
    pb.tube([(-5.1, 1.8, 0.55), (-3.2, 2.2, 0.08), (-1.4, 2.4, 0.08), (-1.1, 2.5, 1.8)],
            r=0.075, seg=8, fillet=0.25, mat=M['RKT_WireBlack'])
    pb.done(col, angle=36.0)

    # Arid coastal desert floor + rugged stratified Hormozgan mountain ring (same visual world!)
    tb = MeshBuilder('LCH_DesertTerrain')

    def _d_fn(x, y):
        r = math.hypot(x, y)
        if r < 34.0:
            return (x, y, -0.04)
        t = min(1.0, (r - 34.0) / 160.0)
        h = (t ** 1.8) * (8.0 + 4.5 * math.sin(x * 0.015) * math.cos(y * 0.014))
        return (x, y, h - 0.04)

    tb.plane(1200.0, 1200.0, 44, 44, mat=M['ENV_TerrainPlain'], M=T(0, 0, 0.0), fn=_d_fn, smooth=True)
    tb.done(col, angle=55.0)

    # Distant craggy Hormozgan mountain range silhouetting the desert horizon
    mb = MeshBuilder('LCH_HormozganMountains')
    n_az, n_rad = 96, 14
    vs, fs = [], []
    for ir in range(n_rad + 1):
        tr = ir / n_rad
        rad_m = 420.0 + tr * 1050.0
        env = math.sin(tr * pi) ** 1.15
        for ia in range(n_az):
            ang = 2.0 * pi * ia / n_az
            r1 = 1.0 - abs(math.sin(ang * 5.0 + tr * 2.8))
            r2 = 1.0 - abs(math.cos(ang * 13.0 - tr * 5.6))
            ridge = 95.0 + 75.0 * (r1 ** 1.35) + 32.0 * (r2 ** 1.6)
            vs.append((rad_m * cos(ang), rad_m * sin(ang), max(-3.0, ridge * env - 3.0)))
    for ir in range(n_rad):
        for ia in range(n_az):
            ia2 = (ia + 1) % n_az
            fs.append((ir * n_az + ia, ir * n_az + ia2, (ir + 1) * n_az + ia2, (ir + 1) * n_az + ia))
    mb._add(vs, fs, mat=M['ENV_Mountain'], smooth=False)
    mb.done(col, angle=42.0)


def _build_mobile_tel_launcher(col, M, elev_deg=38.0):
    """Heavy 8x8 Armored Mobile Transporter-Erector-Launcher (TEL) + Elevated Steel Launch Rail!
    Faces -Y (rocket climbs toward -Y, +Z at elev_deg=38 deg!).
    """
    tb = MeshBuilder('LCH_Armored_TEL_Launcher')

    # 1. Heavy steel chassis frame (width 2.95 m, length 11.4 m, deck Z = 1.25..1.85 m)
    tb.soap(2.85, 11.2, 0.62, 0.06, 2, mat=M['RKT_OlivePayload'], M=T(0.0, 0.0, 1.48))
    # Armored angular cab at forward (-Y) end of chassis (Y = -5.6..-3.0)
    tb.soap(2.90, 2.75, 1.55, 0.08, 2, mat=M['RKT_OlivePayload'], M=T(0.0, -4.35, 2.42))
    tb.soap(2.55, 0.14, 0.64, 0.03, 1, mat=M['VEH_Glass'], M=T(0.0, -5.70, 2.68, rx=-14.0))
    tb.soap(2.94, 1.40, 0.56, 0.02, 1, mat=M['VEH_Glass'], M=T(0.0, -4.40, 2.66))
    # Armored front bumper, brush guard, tow shackles & twin headlights
    tb.soap(3.05, 0.42, 0.48, 0.04, 1, mat=M['RKT_DarkSteel'], M=T(0.0, -5.75, 1.22))
    # Equipment/electronics generator shelters flanking mid-deck
    for sx in (-1.15, 1.15):
        tb.soap(0.68, 5.4, 0.92, 0.04, 1, mat=M['RKT_OlivePayload'], M=T(sx, 0.85, 2.15))

    # 2. Eight massive heavy off-road military tires (4 axles, R = 0.64 m!) + hubs
    for wy in (-4.4, -2.2, +1.8, +4.0):
        tb.cyl(0.14, 2.95, seg=10, bevel=0.01, mat=M['RKT_DarkSteel'], M=T(-1.475, wy, 0.64, ry=90.0))
        for sx in (-1.38, 1.38):
            tb.cyl(0.64, 0.46, seg=20, bevel=0.06, mat=M['VEH_Tire'], M=T(sx, wy, 0.64, ry=90.0), centered=True)
            tb.cyl(0.32, 0.49, seg=14, bevel=0.03, mat=M['RKT_OlivePayload'], M=T(sx, wy, 0.64, ry=90.0), centered=True)
            tb.cyl(0.16, 0.52, seg=10, bevel=0.02, mat=M['RKT_DarkSteel'], M=T(sx, wy, 0.64, ry=90.0), centered=True)

    # 3. Four extended heavy hydraulic stabilizer outrigger jacks planted firmly on blast pad!
    for (jx, jy) in [(-1.95, -2.9), (1.95, -2.9), (-1.95, 4.9), (1.95, 4.9)]:
        tb.soap(0.95, 0.34, 0.28, 0.03, 1, mat=M['RKT_DarkSteel'], M=T(jx * 0.78, jy, 1.28))
        tb.cyl(0.12, 1.32, seg=14, bevel=0.01, mat=M['RKT_YellowHazard'], M=T(jx, jy, 0.14))
        tb.cyl(0.08, 0.65, seg=12, bevel=0.01, mat=M['RKT_Chrome'], M=T(jx, jy, 0.08))
        tb.soap(0.76, 0.76, 0.12, 0.02, 1, mat=M['RKT_DarkSteel'], M=T(jx, jy, 0.06))

    # 4. Elevated Heavy Steel Erector Launch Rail (pivoted at Y = +4.4, Z = 2.15, elevated UP +38 deg via rx=-elev_deg!)
    piv = T(0.0, 4.4, 2.15, rx=-elev_deg)
    # Main twin steel box-girder rails (6.8 m long) + cross-bracing trusses + rear exhaust blast collar
    for sx in (-0.42, 0.42):
        tb.soap(0.18, 6.8, 0.28, 0.02, 1, mat=M['RKT_DarkSteel'], M=piv @ T(sx, -3.4, 0.0))
    for k in range(10):
        ry = -0.35 - k * 0.68
        tb.soap(0.96, 0.14, 0.18, 0.02, 1, mat=M['RKT_Titanium'], M=piv @ T(0.0, ry, -0.06))
    # Rear steel launch blast-deflector hood + open hold-down release clamps
    tb.hollow_cyl(0.58, 0.44, 0.55, seg=24, mat=M['RKT_DarkSteel'], M=piv @ T(0.0, -0.45, 0.36), axis='Y')
    # Twin heavy gleaming chrome hydraulic erector rams lifting the rail from the chassis deck!
    for sx in (-0.56, 0.56):
        p_deck = V((sx, 0.6, 1.78))
        p_rail = piv @ V((sx, -3.6, -0.14))
        p_mid = p_deck.lerp(p_rail, 0.52)
        tb.cyl_between(p_deck, p_mid, 0.11, seg=14, mat=M['RKT_OlivePayload'])
        tb.cyl_between(p_mid, p_rail, 0.068, seg=14, mat=M['RKT_Chrome'])

    # Glowing red launch-armed warning beacons on chassis corners
    for (bx, by) in [(-1.42, -5.3), (1.42, -5.3), (-1.42, 5.3), (1.42, 5.3)]:
        tb.cyl(0.08, 0.18, seg=12, bevel=0.02, mat=M['RKT_SeekerLaserEye'], M=T(bx, by, 2.02))

    tb.done(col, angle=36.0, wn=True)
    return piv


def build_launch_scene(rocket_subs, M):
    """Build Scene 3: LAUNCH_Rocket_Ignition with 2 distinct Russo/Oppenheimer launch cameras,
    colossal booster fire jet, blazing spark spray, fire-lit volumetric smoke clouds & violent thrust jitter.
    """
    sc_l = bpy.data.scenes.new('LAUNCH_Rocket_Ignition')
    setup_cycles_agx(sc_l, res=(2560, 1164), pct=100, samples=112, fps=24)
    sc_l.render.use_motion_blur = True
    sc_l.render.motion_blur_shutter = 0.42
    setup_cinema_compositor(sc_l, name='CMP_Launch_IMAX', bloom_thresh=1.15, bloom_strength=0.22,
                            bloom_size=0.68, vignette=0.26)
    _build_launch_world(sc_l)
    sc_l.frame_start = 1
    sc_l.frame_end = 96
    sc_l.frame_set(46)

    c_pad = get_coll('LCH_01_LaunchPad_And_TEL', scene=sc_l)
    c_rkt = get_coll('LCH_02_Launching_Rocket', scene=sc_l)
    c_fx = get_coll('LCH_03_Launch_Fire_Smoke_Sparks', scene=sc_l)
    c_cam = get_coll('LCH_04_Launch_Cameras_Lights', scene=sc_l)

    _build_launch_pad_and_terrain(c_pad, M)
    elev_deg = 38.0
    piv_m = _build_mobile_tel_launcher(c_pad, M, elev_deg=elev_deg)

    # =========================================================================
    # LINK THE EXACT HERO ROCKET (all 83k tris shared — zero duplicate memory!)
    # =========================================================================
    lch_root = make_empty('LCH_ROCKET_ROOT', c_rkt, size=0.45, kind='ARROWS')
    lch_jitter = make_empty('LCH_ROCKET_JITTER', c_rkt, parent=lch_root, size=0.25)

    for key, sub_c in rocket_subs.items():
        if key == 'fx':
            continue  # Launch gets its own colossal multi-layered booster fire jet!
        for ob in sub_c.objects:
            dup = ob.copy()
            dup.name = 'LCH_' + ob.name
            dup.parent = lch_jitter
            dup.matrix_basis = ob.matrix_basis.copy()
            c_rkt.objects.link(dup)

    # =========================================================================
    # COLOSSAL ROARING LAUNCH BOOSTER FIRE JET + INCANDESCENT SHOCK DIAMONDS + SPARKS
    # =========================================================================
    fb = MeshBuilder('LCH_FX_BoosterFireJet')
    # Blinding white-hot supersonic inner core with 6 Mach-diamond shock pinches (length 6.8 m!)
    core_prof = [
        (0.18, 5.30), (0.14, 5.75), (0.21, 6.25), (0.14, 6.85),
        (0.20, 7.45), (0.13, 8.15), (0.17, 8.90), (0.11, 9.85), (0.05, 11.2), (0.0, 11.9),
    ]
    fb.lathe(core_prof, seg=28, mat=M['RKT_FireCore'], axis='Y')
    # Roaring turbulent multi-lobe orange-crimson outer fire sheath (11.5 m colossal booster flame!)
    outer_prof = [
        (0.22, 5.26), (0.34, 5.85), (0.48, 6.95), (0.62, 8.40),
        (0.72, 10.2), (0.66, 12.2), (0.46, 14.2), (0.20, 15.6), (0.0, 16.4),
    ]
    fb.lathe(outer_prof, seg=32, mat=M['RKT_FireOuter'], axis='Y')
    fire_ob = fb.done(c_fx, parent=lch_jitter, angle=60.0)
    fire_ob.visible_shadow = False

    # 85 blazing flying incandescent exhaust spark & ember streaks spraying out behind the booster flame!
    rng = random.Random(909)
    sp_b = MeshBuilder('LCH_FX_LaunchSparks')
    for i in range(85):
        sy = rng.uniform(5.8, 16.5)
        spread = (sy - 5.2) * 0.24
        sx = rng.uniform(-spread, spread)
        sz = rng.uniform(-spread, spread)
        ln = rng.uniform(0.22, 0.95)
        sp_b.cyl(rng.uniform(0.012, 0.032), ln, seg=5, bevel=0.004, mat=M['RKT_FireSpark'],
                 M=T(sx, sy, sz, rx=rng.uniform(-12, 12), rz=rng.uniform(-12, 12)), axis='Y')
    sparks_ob = sp_b.done(c_fx, parent=lch_jitter, angle=45.0)
    sparks_ob.visible_shadow = False

    # Blazing dynamic orange-gold booster firelight attached directly inside the flame jet (casts real firelight!)
    fire_lgt_core = make_light(
        'LGT_LCH_BoosterFireCore', c_cam, 'POINT', energy=48000.0,
        M=T(0.0, 7.6, 0.0), color=(1.0, 0.56, 0.16), size=0.85, parent=lch_jitter,
    )
    fire_lgt_pad = make_light(
        'LGT_LCH_BlastTrenchBounce', c_cam, 'AREA', energy=55000.0,
        M=look_at((0.0, 5.8, 2.2), (0.0, -1.5, 4.5)), color=(1.0, 0.44, 0.12), size=4.8,
    )

    # =========================================================================
    # MASSIVE BILLOWING VOLUMETRIC LAUNCH SMOKE & DUST CLOUDS (Fire-lit from within!)
    # =========================================================================
    smoke_specs = [
        ('LCH_FX_BlastSmoke_Core',  (12.0, 13.0, 10.5), ( 0.0,  5.6, 4.4)),
        ('LCH_FX_BlastSmoke_Left',  (12.0, 12.0,  8.8), (-6.8,  7.2, 3.8)),
        ('LCH_FX_BlastSmoke_Right', (12.0, 12.0,  8.8), ( 6.8,  7.0, 3.8)),
        ('LCH_FX_BlastSmoke_Plume', (15.0, 18.0, 14.5), ( 0.0, 12.8, 7.2)),
        ('LCH_FX_DesertDust_Wash',  (28.0, 22.0,  5.8), ( 0.0,  1.8, 2.4)),
    ]
    smoke_obs = []
    for sname, sdims, sloc in smoke_specs:
        sb = MeshBuilder(sname)
        sb.box(sdims[0], sdims[1], sdims[2], M['FX_LaunchSmoke'], T(*sloc))
        sob = sb.done(c_fx, angle=45.0)
        sob.display_type = 'WIRE'
        sob.visible_shadow = False
        smoke_obs.append(sob)

    # =========================================================================
    # ANIMATE REALISTIC IGNITION, VIOLENT LAUNCH JITTER & ACCELERATING LIFTOFF (F1..96)
    # =========================================================================
    # Rocket nose starts on TEL rail at local (0, -6.25, 0.44) in piv_m frame -> shoots UPWARD along -Y local (+Z world)!
    rail_dir = (piv_m.to_3x3() @ V((0.0, -1.0, 0.0))).normalized()   # (0, -cos 38, +sin 38)
    start_pos = piv_m @ V((0.0, -6.25, 0.44))
    lch_root.rotation_mode = 'XYZ'
    lch_root.rotation_euler = (rad(-elev_deg), 0.0, 0.0)

    for fr in range(1, 97):
        if fr < 20:
            dist = 0.0
            f_scale = 0.01
            l_pow = 0.0
            sm_sc = 0.05
            jit_amp = 0.003
        elif fr < 32:
            # Main booster ignition spool-up — violent shudder before clamp release!
            t_ig = (fr - 20) / 12.0
            dist = 0.15 * (t_ig ** 3)
            f_scale = 0.35 + 0.85 * t_ig
            l_pow = 55000.0 * t_ig
            sm_sc = 0.35 + 0.65 * t_ig
            jit_amp = 0.032
        else:
            # Accelerating rocket liftoff off the steel launch rails (s = 0.5 * a * t^2)!
            dt = (fr - 32) / 24.0
            dist = 0.15 + 14.5 * (dt ** 1.85)
            f_scale = 1.05 + 0.22 * math.sin(fr * 2.7)
            l_pow = 62000.0 + 18000.0 * math.sin(fr * 3.1)
            sm_sc = min(1.45, 1.0 + 0.35 * dt)
            jit_amp = 0.024

        pos = start_pos + rail_dir * dist
        lch_root.location = pos
        lch_root.keyframe_insert('location', frame=fr)

        # Violent multi-harmonic combustion thrust jitter on the rocket body!
        jx = jit_amp * (math.sin(fr * 3.7) * 0.6 + math.cos(fr * 7.3) * 0.4)
        jz = jit_amp * (math.cos(fr * 4.3) * 0.6 + math.sin(fr * 8.1) * 0.4)
        jrx = rad(jit_amp * 18.0 * math.sin(fr * 5.1))
        jry = rad(jit_amp * 24.0 * math.cos(fr * 6.3))
        jrz = rad(jit_amp * 16.0 * math.sin(fr * 4.7))
        lch_jitter.location = (jx, 0.0, jz)
        lch_jitter.rotation_euler = (jrx, jry, jrz)
        lch_jitter.keyframe_insert('location', frame=fr)
        lch_jitter.keyframe_insert('rotation_euler', frame=fr)

        # Flickering roaring flame length & rotation + pulsing orange firelight
        fire_ob.scale = (0.94 + 0.14 * math.sin(fr * 4.1), max(0.01, f_scale), 0.94 + 0.14 * math.cos(fr * 3.5))
        fire_ob.rotation_euler = (0.0, rad((fr * 37.0) % 360.0), 0.0)
        fire_ob.keyframe_insert('scale', frame=fr)
        fire_ob.keyframe_insert('rotation_euler', frame=fr)

        fire_lgt_core.data.energy = max(0.0, l_pow)
        fire_lgt_core.data.keyframe_insert('energy', frame=fr)
        fire_lgt_pad.data.energy = max(0.0, l_pow * 1.15 * max(0.25, 1.0 - dist / 28.0))
        fire_lgt_pad.data.keyframe_insert('energy', frame=fr)

        if fr in (1, 19, 25, 34, 46, 58, 76, 96):
            for sob in smoke_obs:
                sob.scale = (sm_sc, sm_sc, sm_sc)
                sob.keyframe_insert('scale', frame=fr)

    # =========================================================================
    # 2 DISTINCT CINEMA LAUNCH CAMERAS (Zero foreground poles, zero cropped nose!)
    # =========================================================================
    # Shot 1: Low Dramatic Blast-Apron Ignition & Rail Clearance (Frame 42 hero — FULL rocket + roaring flame + TEL + smoke!)
    cam_lch1 = make_camera(
        'CAM_LCH_01_LowPadBlast', c_cam,
        pos=(-11.2, -12.4, 1.58), target=(0.0, 0.2, 5.8),
        lens=22.0, fstop=4.0, focus_dist=16.5, clip=(0.1, 4000.0),
    )
    # Shot 2: Epic Wide Telephoto Desert Liftoff — Entire TEL, Colossal Fire Tail, Mushrooming Smoke & Mountains (Frame 52 hero!)
    cam_lch2 = make_camera(
        'CAM_LCH_02_WideDesertLiftoff', c_cam,
        pos=(-34.5, -13.5, 3.6), target=(0.0, -3.5, 8.8),
        lens=34.0, fstop=5.6, focus_dist=37.0, clip=(0.1, 4000.0),
    )

    sc_l.camera = cam_lch1
    sc_l.frame_set(42)
    return sc_l, {'lch_low_blast': cam_lch1, 'lch_wide_liftoff': cam_lch2}
