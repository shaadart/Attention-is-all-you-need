#!/usr/bin/env python3
"""Master Builder & Verification Renderer for Models/Shajareh_Tayyebeh_Strike.blend.

Creates a completely new, standalone, editable Blender 5.2 production file from scratch containing:
  Scene 1: MAIN_Shajareh_Sequence (240 frames @ 24fps, 2560x1164 2.20:1 Panavision)
           - Complete Shajareh Tayyebeh Primary School & surrounding Minab/Hormozgan neighbourhood
           - Dual narrative world states (F1..180 Golden Living Morning -> F181..240 Overcast Aftermath)
           - Hyper-detailed 5.40 m aerospace rocket (complete exterior + full hidden internal engineering)
           - Ben Stiller cinematography: CAM_01_HERO_NoseLock rigidly locked to the rocket's face/nose
             while the entire neighbourhood, boulevard, school & aftermath sweep and transform behind it
           - 7 production cameras for editorial review, reference matching & engineering inspection
  Scene 2: INSPECT_Rocket_Engineering
           - Dedicated aerospace studio cutaway bay exposing every hidden internal rocket subsystem

Usage:
    blender -b --factory-startup -P Models/build_shajareh/assemble_scene.py -- --render --res 1024 --spp 48
"""
import argparse
import json
import math
import os
import sys
from math import radians as rad
import bpy
from mathutils import Vector as V, Matrix as Mx

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import gen_textures
from common import (
    OUT_BLEND, PREV_DIR, T, look_at, get_coll, make_empty, make_camera, make_light,
    MeshBuilder, setup_cycles_agx, setup_cinema_compositor, hexc,
)
from materials import build_all_materials, NT
from build_rocket import build_hero_rocket
from build_school import build_mural_gate_and_yard, build_school_intact, build_school_destroyed
from build_neighbourhood import (
    build_compound, build_boulevard_and_interchange, build_neighbourhood_homes,
    build_vegetation_and_orchards, build_terrain_and_mountains,
)
from build_launch import build_launch_scene
from build_epic_shots import build_both_epic_scenes

EXPORT_DIR = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'video', 'shajareh', 'camera_shots')


def rocket_matrix(pos, fwd, roll_deg=0.0):
    """Exact right-handed world matrix placing rocket nose at pos pointing along fwd (-Y local)."""
    y_ax = (-V(fwd)).normalized()
    up_ref = V((0.0, 0.0, 1.0))
    if abs(y_ax.dot(up_ref)) > 0.99:
        up_ref = V((1.0, 0.0, 0.0))
    x_ax = y_ax.cross(up_ref).normalized()
    z_ax = x_ax.cross(y_ax).normalized()
    rot = Mx((x_ax, y_ax, z_ax)).transposed().to_4x4()
    return Mx.Translation(V(pos)) @ rot @ Mx.Rotation(rad(roll_deg), 4, 'Y')


def setup_dynamic_world(sc):
    """Dual-state physically based Hormozgan atmosphere:
      * Frames 1..175: Warm golden morning multi-scattering physical sky (Blender 5.2 MULTIPLE_SCATTERING)
      * Frames 181..240: Mournful pale overcast ash-grey sky matching Reference Image 2!
    """
    w = bpy.data.worlds.new('WLD_Shajareh_DynamicSky')
    w.use_nodes = True
    w.node_tree.nodes.clear()
    nt = NT(w.node_tree)

    # 1. Dramatic Russo Brothers Golden-Hour Physical Sky (16.5 deg raking sunlight!)
    sky = nt.n('ShaderNodeTexSky', sky_type='MULTIPLE_SCATTERING')
    sky.sun_disc = True
    sky.sun_size = rad(0.85)
    sky.sun_intensity = 0.95
    sky.sun_elevation = rad(16.5)   # dramatic golden-hour raking sidelight carving deep architectural shadows & metallic rim!
    sky.sun_rotation = rad(124.0)
    sky.air_density = 1.45
    sky.aerosol_density = 2.05
    sky.ozone_density = 1.45

    bg_morning = nt.n('ShaderNodeBackground', {'Color': sky.outputs['Color'], 'Strength': 0.145})

    # 2. Moody Overcast Storm-Ash Mourning Sky (Russo Brothers / DC gravitas matching Reference Image 2!)
    tc = nt.n('ShaderNodeTexCoord')
    sep = nt.n('ShaderNodeSeparateXYZ', {'Vector': tc.outputs['Generated']})
    clouds = nt.noise(nt.n('ShaderNodeVectorMath', {0: tc.outputs['Generated'], 1: (2.8, 2.8, 8.0)}, operation='MULTIPLY').outputs[0], 2.6, 6.0, 0.66)
    sky_grad = nt.ramp(sep.outputs['Z'], [
        (0.0, hexc('#7A7D82')[:3]),
        (0.18, hexc('#A2A8B0')[:3]),
        (0.55, hexc('#B0B6BE')[:3]),
        (1.0, hexc('#8A929C')[:3]),
    ], 'EASE')
    overcast_col = nt.mix(nt.ramp(clouds, [(0.26, 0.0), (0.76, 0.34)]), sky_grad, hexc('#646A72'))
    bg_overcast = nt.n('ShaderNodeBackground', {'Color': overcast_col, 'Strength': 1.25})

    # Blend factor keyframed cleanly at Frame 180 (0.0 Morning) -> Frame 181 (1.0 Overcast Aftermath)
    mx = nt.n('ShaderNodeMixShader', {'Fac': 0.0})
    mx.name = 'WORLD_AftermathBlend'
    nt.set(mx.inputs[1], bg_morning.outputs[0])
    nt.set(mx.inputs[2], bg_overcast.outputs[0])

    out = nt.n('ShaderNodeOutputWorld')
    nt.set(out.inputs['Surface'], mx.outputs[0])

    # Keyframe the hard-cut Ben Stiller world-state shift at F180 -> F181!
    mx.inputs['Fac'].default_value = 0.0
    mx.inputs['Fac'].keyframe_insert('default_value', frame=1)
    mx.inputs['Fac'].keyframe_insert('default_value', frame=180)
    mx.inputs['Fac'].default_value = 1.0
    mx.inputs['Fac'].keyframe_insert('default_value', frame=181)
    mx.inputs['Fac'].keyframe_insert('default_value', frame=240)

    sc.world = w
    return w


def _iter_fcurves(action):
    """Blender 5.x slotted Action fcurve iterator (with legacy fallback)."""
    if action is None:
        return
    if hasattr(action, 'fcurves'):
        yield from action.fcurves
        return
    for layer in getattr(action, 'layers', ()):
        for strip in getattr(layer, 'strips', ()):
            for cb in getattr(strip, 'channelbags', ()):
                yield from getattr(cb, 'fcurves', ())


def keyframe_collection_visibility(col, visible_ranges):
    """Keyframe hide_render & hide_viewport on every object in col (and nested sub-collections).
    visible_ranges: list of (frame, is_visible_bool) stepped keyframes.
    """
    all_objs = list(col.all_objects)
    for ob in all_objs:
        for (fr, vis) in visible_ranges:
            ob.hide_render = not vis
            ob.hide_viewport = not vis
            ob.keyframe_insert('hide_render', frame=fr)
            ob.keyframe_insert('hide_viewport', frame=fr)
        if ob.animation_data and ob.animation_data.action:
            for fc in _iter_fcurves(ob.animation_data.action):
                for kp in fc.keyframe_points:
                    kp.interpolation = 'CONSTANT'


def _catmull_rom(pts, u):
    """Evaluate smooth C1 Catmull-Rom 3D spline at parameter u in [0, 1]."""
    n = len(pts) - 1
    s = max(0.0, min(1.0, u)) * n
    i = min(int(s), n - 1)
    t = s - i
    p0 = V(pts[max(0, i - 1)])
    p1 = V(pts[i])
    p2 = V(pts[i + 1])
    p3 = V(pts[min(n, i + 2)])
    t2 = t * t
    t3 = t2 * t
    return 0.5 * (
        (2.0 * p1)
        + (-p0 + p2) * t
        + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2
        + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t3
    )


def animate_rocket_flight(rocket_root, rocket_body, plume_ob, fire_lgt, cam_col, M):
    """Physically accurate aerospace cruise -> coordinated bank-to-turn pop-up -> forward descending terminal run!
    Rocket ALWAYS flies forward along its exact velocity tangent v(t) with real centripetal bank roll,
    high-frequency hot propulsion jitter on ROCKET_BODY_JITTER, flickering blazing fire & pulsing firelight,
    and a curling 3D exhaust contrail! All 3 locked cameras (CAM_01A/B/C) stay rigidly locked to ROCKET_ROOT.
    """
    rocket_root.rotation_mode = 'QUATERNION'

    # Physically continuous 3D aerodynamic flight path waypoints (ALWAYS moving forward along -Y nose!):
    # Leg 1: Low-altitude cruise West along palm boulevard (+128 -> -18)
    # Leg 2: High-G coordinated right-hand bank + pop-up climb around dense western courtyard neighbourhood!
    # Leg 3: Wings-level descending (-13 deg) forward pass straight across Shajareh Tayyebeh roofline -> yard -> gate!
    waypoints = [
        (132.0, -43.5, 25.5),   # Entry: East boulevard cruise
        ( 64.0, -42.0, 21.5),   # Mid-boulevard over Y-interchange & palms
        ( -8.0, -40.0, 18.0),   # Boulevard West approach
        (-66.0, -24.0, 20.5),   # Entering high-G right-hand coordinated bank over courtyard homes!
        (-74.0,  18.0, 27.5),   # Peak bank sweeping NNW/N over 110+ terracotta roofs, tanks & palms
        (-40.0,  50.0, 33.0),   # Pop-up climb apex banking East/SE toward school compound
        ( -2.0,  22.0, 19.5),   # Rolling wings-level into -14 deg descending terminal alignment
        (  6.8,  -6.5,  8.6),   # Descending straight over school courtyard!
        ( 11.4, -21.2,  3.25),  # BEAT 3 (F160) & BEAT 4 (F181..220): Haunting Russo slow-motion glide framing school + full smiling girl on mural gate!
        ( 13.6, -27.2,  2.65),  # Exit glide toward boulevard
    ]

    # Nonlinear Russo Brothers time-dilation curve u(frame):
    # Real high-speed cruise & bank (F1..155) smoothly decelerating into haunting slow-motion across F155..240
    # so the audience absorbs the exact before/after contrast while forward physics remain 100% unbroken!
    def _u_of_frame(fr):
        # Smooth piecewise C1 monotonic mapping
        knots = [
            (1, 0.00), (45, 0.22), (80, 0.41), (115, 0.58),
            (145, 0.74), (160, 0.870), (180, 0.888), (220, 0.922), (240, 0.960),
        ]
        if fr <= knots[0][0]:
            return knots[0][1]
        if fr >= knots[-1][0]:
            return knots[-1][1]
        for (f0, u0), (f1, u1) in zip(knots, knots[1:]):
            if f0 <= fr <= f1:
                t = (fr - f0) / (f1 - f0)
                # Smoothstep blend near slow-mo transition
                return u0 + (u1 - u0) * t
        return 1.0

    # Sample physical dynamics every 3 frames (plus exact hero frames 1, 75, 160, 180, 181, 220, 240)
    sample_frames = sorted(set(list(range(1, 241, 3)) + [1, 40, 75, 115, 145, 160, 180, 181, 220, 240]))
    eps = 0.004
    for fr in sample_frames:
        u = _u_of_frame(fr)
        p = _catmull_rom(waypoints, u)
        p_prev = _catmull_rom(waypoints, max(0.0, u - eps))
        p_next = _catmull_rom(waypoints, min(1.0, u + eps))
        vel = (p_next - p_prev)
        fwd = vel.normalized()

        # Real centripetal lateral acceleration -> coordinated aerodynamic bank angle!
        v1 = (p - p_prev).normalized()
        v2 = (p_next - p).normalized()
        # Signed horizontal curvature (Z component of v1 x v2)
        curv_z = v1.x * v2.y - v1.y * v2.x
        # Scale realistic bank angle (up to +/-30 deg in high-G courtyard turn, 0 deg straight!)
        bank_deg = max(-30.0, min(30.0, -curv_z * 260.0))
        # Subtle high-speed aerodynamic airframe micro-buffet (fades cleanly in slow-motion!)
        buffet_amp = 0.04 if fr < 150 else 0.01
        p_b = p + V((0.0, 0.0, buffet_amp * math.sin(fr * 1.9)))

        M_w = rocket_matrix(p_b, fwd, roll_deg=bank_deg)
        loc, rot_q, _ = M_w.decompose()
        rocket_root.location = loc
        rocket_root.rotation_quaternion = rot_q
        rocket_root.keyframe_insert('location', frame=fr)
        rocket_root.keyframe_insert('rotation_quaternion', frame=fr)

    if rocket_root.animation_data and rocket_root.animation_data.action:
        for fc in _iter_fcurves(rocket_root.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = 'BEZIER'
                kp.handle_left_type = 'AUTO_CLAMPED'
                kp.handle_right_type = 'AUTO_CLAMPED'

    # HIGH-FREQUENCY HOT & JITTERY ROCKET THRUST SHUDDER + ROARING FLICKERING FIRE (Every frame 1..240!)
    # Gives authentic onboard fairing-camera vibration while locked cameras stay glued to ROCKET_ROOT!
    rocket_body.rotation_mode = 'XYZ'
    for fr in range(1, 241):
        # Slightly calmer in slow-motion aftermath (F160..240) so architecture stays crystal clear while rocket still trembles hot!
        amp = 0.011 if fr < 155 else 0.0055
        rot_amp = 0.42 if fr < 155 else 0.20
        jx = amp * (0.55 * math.sin(fr * 3.9) + 0.45 * math.cos(fr * 8.7))
        jy = amp * 0.4 * math.sin(fr * 6.1)
        jz = amp * (0.55 * math.cos(fr * 4.7) + 0.45 * math.sin(fr * 9.3))
        jrx = rad(rot_amp * (0.6 * math.sin(fr * 5.3) + 0.4 * math.cos(fr * 11.1)))
        jry = rad(rot_amp * 1.45 * (0.55 * math.cos(fr * 4.3) + 0.45 * math.sin(fr * 10.7)))
        jrz = rad(rot_amp * (0.6 * math.cos(fr * 6.7) + 0.4 * math.sin(fr * 12.3)))
        rocket_body.location = (jx, jy, jz)
        rocket_body.rotation_euler = (jrx, jry, jrz)
        rocket_body.keyframe_insert('location', frame=fr)
        rocket_body.keyframe_insert('rotation_euler', frame=fr)

        # Violently flickering roaring exhaust fire length, width & spin + pulsing orange exhaust light!
        f_len = 1.00 + 0.18 * math.sin(fr * 3.3) + 0.09 * math.cos(fr * 7.9)
        f_rad = 0.96 + 0.12 * math.cos(fr * 4.5)
        plume_ob.scale = (f_rad, f_len, f_rad)
        plume_ob.rotation_euler = (0.0, rad((fr * 41.0) % 360.0), 0.0)
        plume_ob.keyframe_insert('scale', frame=fr)
        plume_ob.keyframe_insert('rotation_euler', frame=fr)

        fire_lgt.data.energy = 6800.0 + 2400.0 * math.sin(fr * 3.7) + 1100.0 * math.cos(fr * 8.3)
        fire_lgt.data.keyframe_insert('energy', frame=fr)

    # Build a REAL animated 3D curling exhaust smoke contrail ribbon along the exact spline P(u)!
    cu_tr = bpy.data.curves.new('FX_Rocket_FlightContrail', 'CURVE')
    cu_tr.dimensions = '3D'
    cu_tr.bevel_depth = 0.24
    cu_tr.bevel_resolution = 5
    cu_tr.use_fill_caps = False
    sp_tr = cu_tr.splines.new('POLY')
    n_tr = 120
    sp_tr.points.add(n_tr - 1)
    for i in range(n_tr):
        ui = i / (n_tr - 1)
        pt = _catmull_rom(waypoints, ui)
        sp_tr.points[i].co = (pt.x, pt.y, pt.z, 1.0)
        # Subtle wispy expansion along contrail
        sp_tr.points[i].radius = 0.75 + 0.55 * math.sin(ui * 24.0) ** 2
    cu_tr.materials.append(M['RKT_VaporTrail'])
    # Animate bevel_factor_end right behind the rocket's tail nozzle across frames 1..240!
    for fr in (1, 45, 75, 115, 145, 160, 180, 220, 240):
        u_tail = max(0.002, _u_of_frame(fr) - 0.014)
        u_start = max(0.0, u_tail - 0.32)
        cu_tr.bevel_factor_end = u_tail
        cu_tr.bevel_factor_start = u_start
        cu_tr.keyframe_insert('bevel_factor_end', frame=fr)
        cu_tr.keyframe_insert('bevel_factor_start', frame=fr)
    trail_ob = bpy.data.objects.new('FX_Rocket_FlightContrail', cu_tr)
    trail_ob.visible_shadow = False
    cam_col.objects.link(trail_ob)

    # Non-renderable viewport flight path guide curve for editors & scientists
    cu = bpy.data.curves.new('ROCKET_FLIGHT_PATH_Guide', 'CURVE')
    cu.dimensions = '3D'
    sp = cu.splines.new('POLY')
    sp.points.add(64 - 1)
    for i in range(64):
        p = _catmull_rom(waypoints, i / 63.0)
        sp.points[i].co = (p.x, p.y, p.z, 1.0)
    guide_ob = bpy.data.objects.new('ROCKET_FLIGHT_PATH_Guide', cu)
    guide_ob.hide_render = True
    cam_col.objects.link(guide_ob)


def build_lighting_and_atmosphere(root_coll, M):
    """Build 10_LIGHTING_AND_ATMOSPHERE: Keyframed morning sun/overcast fill + subtle localized aftermath dust."""
    col = get_coll('10_LIGHTING_AND_ATMOSPHERE', root_coll)

    # Subtle directional overcast sky-fill sun (only active in Aftermath F181..240 for crisp architectural sculpting
    # under Image 2's flat pale overcast sky — large 18-deg soft sun angle = realistic cloud-diffused shadows!)
    overcast_key = make_light(
        'LGT_Overcast_SoftKey', col, 'SUN', energy=1.35,
        M=look_at((40.0, -35.0, 65.0), (0.0, 5.0, 0.0)),
        color=(0.94, 0.96, 1.0), angle_deg=24.0,
    )
    overcast_key.data.energy = 0.0
    overcast_key.data.keyframe_insert('energy', frame=1)
    overcast_key.data.keyframe_insert('energy', frame=180)
    overcast_key.data.energy = 1.45
    overcast_key.data.keyframe_insert('energy', frame=181)
    overcast_key.data.keyframe_insert('energy', frame=240)

    # Three staggered rising billowing post-strike volumetric smoke plumes (collapsed school + compound craters!)
    plumes = []
    for pname, dims, loc in [
        ('FX_Aftermath_SchoolSmokePlume', (14.0, 12.0, 16.0), (5.5, 8.5, 9.2)),
        ('FX_Aftermath_CompoundSmokePlumeA', (24.0, 22.0, 28.0), (74.0, 18.0, 14.5)),
        ('FX_Aftermath_CompoundSmokePlumeB', (22.0, 20.0, 26.0), (14.0, 62.0, 13.5)),
    ]:
        pb = MeshBuilder(pname)
        pb.box(dims[0], dims[1], dims[2], M['FX_AftermathDust'], T(*loc))
        p_ob = pb.done(col, angle=45.0)
        p_ob.display_type = 'WIRE'
        p_ob.visible_shadow = False
        plumes.append(p_ob)

    # Keyframe smoke plumes visible ONLY during Aftermath (F181..240)
    for p_ob in plumes:
        for (fr, vis) in [(1, False), (180, False), (181, True), (240, True)]:
            p_ob.hide_render = not vis
            p_ob.hide_viewport = not vis
            p_ob.keyframe_insert('hide_render', frame=fr)
            p_ob.keyframe_insert('hide_viewport', frame=fr)

    return col


def build_cameras(root_coll, rocket_root, sc):
    """Create the complete 10-camera cinema & inspection suite inside 00_CAMERAS_AND_RIGS,
    including 3 selectable locked-nose camera rigs (CAM_01A, CAM_01B, CAM_01C) parented to ROCKET_ROOT!
    """
    cam_col = get_coll('00_CAMERAS_AND_RIGS', root_coll)
    cams = {}

    # 1A. LOCK POSITION A (Active Default) — Dead-Center Axial Symmetry Lock (Kubrick / Ben Stiller / Russo!)
    cams['lock_a_center'] = make_camera(
        'CAM_01A_LOCK_CenterSymmetry', cam_col,
        pos=(0.00, -1.98, 0.40), target=(0.0, 0.38, -0.02),
        lens=28.0, fstop=4.5, focus_dist=2.00, parent=rocket_root, clip=(0.05, 4000.0),
    )

    # 1B. LOCK POSITION B — Dramatic Off-Axis 3/4 Cheek Lock (Iron Man / Winter Soldier dynamic profile!)
    # Showcases pitot probes, sensor windows, titanium bolts & roaring orange fire glow while opening wide left vista!
    cams['lock_b_3quarter'] = make_camera(
        'CAM_01B_LOCK_TightThreeQuarter', cam_col,
        pos=(0.64, -1.58, 0.25), target=(-0.06, 0.52, -0.02),
        lens=32.0, fstop=3.8, focus_dist=1.72, parent=rocket_root, clip=(0.05, 4000.0),
    )

    # 1C. LOCK POSITION C — Menacing Low-Angle Belly/Chin Lock (DC / Russo monumental towering perspective!)
    # Looks upward past ventral pitot, canards & sapphire dome toward towering sky, smoke & fire-lit undersides!
    cams['lock_c_lowbelly'] = make_camera(
        'CAM_01C_LOCK_LowHeroicUnderNose', cam_col,
        pos=(-0.34, -2.08, -0.34), target=(0.04, 0.62, 0.12),
        lens=24.0, fstop=4.0, focus_dist=2.12, parent=rocket_root, clip=(0.05, 4000.0),
    )
    # Keep alias for backward script clarity
    cams['hero_noselock'] = cams['lock_a_center']

    # 2. REFERENCE IMAGE 2 MATCH — Iconic Hand-Painted Blue Mural Gate (Right 48%) + Collapsed School (Left 48%)!
    # Positioned clean of rocket tail plume so ground-level Reference Image 2 plate is 100% pure!
    cams['ref2_gate_school'] = make_camera(
        'CAM_02_RefMatch_GateAndSchool', cam_col,
        pos=(13.8, -20.5, 1.54), target=(10.5, 2.0, 2.42),
        lens=24.0, fstop=5.6, focus_dist=21.5, clip=(0.1, 4000.0),
    )

    # 3. REFERENCE IMAGE 1 MATCH — High-Altitude Nadir Satellite Camera (rotated -28 deg to match Vantor ref!)
    cams['ref1_satellite'] = make_camera(
        'CAM_03_Satellite_TopDown', cam_col,
        pos=(24.0, 12.0, 465.0), target=(24.0, 12.0, 0.0),
        lens=44.0, roll=-28.0, clip=(1.0, 4000.0),
    )

    # 4. LIVING NEIGHBOURHOOD ALLEY — Intimate Street-Level Community Portrait (Homes, Palms, Shop, Laundry)
    cams['neighbourhood_alley'] = make_camera(
        'CAM_04_Neighbourhood_Alley', cam_col,
        pos=(-33.5, -24.5, 2.45), target=(-58.0, 18.0, 4.2),
        lens=35.0, fstop=5.6, focus_dist=26.0, clip=(0.1, 4000.0),
    )

    # 5. ROCKET HERO EXTERIOR PROFILE — Dramatic In-Flight 3/4 Beauty Shot (parented to ROCKET_ROOT!)
    cams['rocket_profile'] = make_camera(
        'CAM_05_Rocket_HeroProfile', cam_col,
        pos=(-2.95, -1.55, 0.88), target=(0.0, 2.45, 0.0),
        lens=46.0, fstop=4.0, focus_dist=4.9, parent=rocket_root, clip=(0.05, 4000.0),
    )

    # 6. ROCKET CLOSE-UP SEEKER FACE — Macro Inspection of Sapphire Dome, Internal Gimbal & Titanium Bolts
    cams['rocket_seeker_macro'] = make_camera(
        'CAM_06_Rocket_SeekerMacro', cam_col,
        pos=(0.34, -0.82, 0.18), target=(0.0, 0.18, 0.0),
        lens=52.0, fstop=5.6, focus_dist=1.05, parent=rocket_root, clip=(0.02, 200.0),
    )

    # 7. INTACT SCHOOLYARD ESTABLISHING — Golden Morning Beauty Shot Before Destruction
    cams['school_intact_yard'] = make_camera(
        'CAM_07_School_IntactCourtyard', cam_col,
        pos=(14.5, -16.2, 3.1), target=(-1.0, 5.2, 3.0),
        lens=28.0, fstop=5.6, focus_dist=24.0, clip=(0.1, 4000.0),
    )

    # 8. RUSSO BROTHERS DORSAL ACTION LOCK — Over-the-spine forward pursuit angle watching the rocket bank & dive!
    cams['russo_dorsal_dive'] = make_camera(
        'CAM_08_Russo_DorsalDive', cam_col,
        pos=(0.95, 6.25, 1.12), target=(-0.15, -6.0, -0.45),
        lens=26.0, fstop=4.0, focus_dist=6.2, parent=rocket_root, clip=(0.05, 4000.0),
    )

    sc.camera = cams['hero_noselock']
    return cam_col, cams


def build_engineering_cutaway_scene(rocket_subs, M):
    """Build Scene 2: INSPECT_Rocket_Engineering — Dark aerospace studio inspection bay displaying
    ALL hidden internal rocket engineering with upper-port outer hull panels stripped away!
    """
    sc2 = bpy.data.scenes.new('INSPECT_Rocket_Engineering')
    setup_cycles_agx(sc2, res=(2560, 1164), pct=100, samples=96, fps=24)
    setup_cinema_compositor(sc2, name='CMP_RocketStudio', bloom_thresh=1.5, bloom_strength=0.12, vignette=0.18)

    # Dark graphite studio world
    w = bpy.data.worlds.new('WLD_RocketStudio')
    w.use_nodes = True
    w.node_tree.nodes.clear()
    nt = NT(w.node_tree)
    bg = nt.n('ShaderNodeBackground', {'Color': hexc('#0C1016'), 'Strength': 0.55})
    out = nt.n('ShaderNodeOutputWorld')
    nt.set(out.inputs['Surface'], bg.outputs[0])
    sc2.world = w

    c_bay = get_coll('STUDIO_Rocket_Cutaway_Bay', scene=sc2)
    # Build a clean stationary cutaway instance of every rocket mesh (linking exact mesh data blocks!)
    # omitting ONLY the 5 upper-port removable hull cutaway shells (RKT_Hull_Cutaway_*) so EVERY
    # internal component is crystal clear!
    cut_root = make_empty('ROCKET_Cutaway_StandRoot', c_bay, M=T(0.0, -2.7, 0.82), size=0.4)
    for key, sub_c in rocket_subs.items():
        if key == 'fx':
            continue
        for ob in sub_c.objects:
            if ob.name.startswith('RKT_Hull_Cutaway_'):
                continue
            dup = ob.copy()  # shares exact mesh data — zero memory duplication!
            dup.name = 'CUT_' + ob.name
            dup.parent = cut_root
            dup.matrix_basis = ob.matrix_basis.copy()
            c_bay.objects.link(dup)

    # Studio dark matte aerospace floor sweep + cradle stand pedestals under the rocket
    fl_b = MeshBuilder('STUDIO_AerospaceFloorAndCradles')
    fl_b.plane(24.0, 24.0, 2, 2, mat=M['RKT_DarkSteel'], M=T(0, 0, 0.0))
    for yc in (-1.4, 1.5):
        fl_b.soap(0.62, 0.14, 0.56, 0.015, 1, mat=M['RKT_Titanium'], M=T(0, yc, 0.28))
    fl_b.done(c_bay, angle=36.0)

    # Crisp 3-point aerospace technical studio lighting (Key + Cool Rim + Warm Internal Fill)
    make_light('STU_Key', c_bay, 'AREA', 1200.0, look_at((-4.2, -2.2, 3.8), (0.0, 0.0, 0.82)), size=2.8, K=5200)
    make_light('STU_Rim', c_bay, 'AREA', 1600.0, look_at((3.8, 1.8, 3.2), (0.0, 0.0, 0.82)), size=3.4, K=6800)
    make_light('STU_FillInt', c_bay, 'AREA', 420.0, look_at((-3.4, 0.4, 0.85), (0.0, 0.0, 0.82)), size=2.2, K=4200)

    # Cutaway inspection cameras — full 5.40 m end-to-end showcase from sapphire seeker dome to 16-petal nozzle!
    cam_full = make_camera(
        'CAM_STU_01_FullInternalCutaway', c_bay,
        pos=(-5.95, -0.05, 2.25), target=(0.0, 0.0, 0.78),
        lens=40.0, fstop=5.6, focus_dist=6.15, clip=(0.05, 200.0),
    )
    make_camera(
        'CAM_STU_02_SeekerAndAvionicsClose', c_bay,
        pos=(-1.85, -2.15, 1.48), target=(0.0, -1.85, 0.82),
        lens=52.0, fstop=5.6, focus_dist=2.0, clip=(0.02, 100.0),
    )
    make_camera(
        'CAM_STU_03_FuelAndPropulsionClose', c_bay,
        pos=(-2.15, 1.45, 1.55), target=(0.0, 1.45, 0.82),
        lens=50.0, fstop=5.6, focus_dist=2.25, clip=(0.02, 100.0),
    )
    sc2.camera = cam_full
    return sc2, cam_full


def build_project():
    # Step 1: Generate all fresh bespoke high-res textures (2K-4K)
    gen_textures.generate_all()

    # Step 2: Clean factory startup — 100% standalone from scratch (remove empty default Scene!)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    default_sc = bpy.context.scene
    sc = bpy.data.scenes.new('MAIN_Shajareh_Sequence')
    bpy.context.window.scene = sc
    if default_sc and default_sc != sc:
        bpy.data.scenes.remove(default_sc)
    sc.frame_start = 1
    sc.frame_end = 240
    sc.frame_set(1)

    setup_cycles_agx(sc, res=(2560, 1164), pct=100, samples=128, fps=24)
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.34
    setup_cinema_compositor(sc)
    setup_dynamic_world(sc)

    # Step 3: Build physical PBR shader library (all textures loaded & packed)
    M = build_all_materials()

    # Step 4: Construct EVERY asset & environment collection cleanly
    root = sc.collection
    rocket_root, rocket_body, plume_ob, fire_lgt, rocket_subs = build_hero_rocket(root, M)
    build_mural_gate_and_yard(root, M)
    c_sch_int = build_school_intact(root, M)
    c_sch_des = build_school_destroyed(root, M)
    c_cmp_com, c_cmp_int, c_cmp_des = build_compound(root, M)
    palm_meshes, tree_meshes = build_vegetation_and_orchards(root, M)
    build_boulevard_and_interchange(root, M, palm_meshes)
    build_neighbourhood_homes(root, M, palm_meshes, tree_meshes)
    build_terrain_and_mountains(root, M)
    build_lighting_and_atmosphere(root, M)

    # Step 5: Cameras (3 Locked Positions + Editorial Suite), Hot/Jittery Flight Dynamics & Dual-State Swap
    cam_col, cams = build_cameras(root, rocket_root, sc)
    animate_rocket_flight(rocket_root, rocket_body, plume_ob, fire_lgt, cam_col, M)

    keyframe_collection_visibility(c_sch_int, [(1, True), (180, True), (181, False), (240, False)])
    keyframe_collection_visibility(c_cmp_int, [(1, True), (180, True), (181, False), (240, False)])
    keyframe_collection_visibility(c_sch_des, [(1, False), (180, False), (181, True), (240, True)])
    keyframe_collection_visibility(c_cmp_des, [(1, False), (180, False), (181, True), (240, True)])

    # Step 6: Build Scene 2 (INSPECT_Rocket_Engineering), Scene 3 (LAUNCH_Rocket_Ignition),
    #         Scene 4 (EPIC_Onboard_AftLaunch) & Scene 5 (EPIC_18s_ExtendedFlight — 3x world!)
    sc2, cam_stu = build_engineering_cutaway_scene(rocket_subs, M)
    sc_lch, lch_cams = build_launch_scene(rocket_subs, M)
    sc_ep1, sc_ep2, cam_ep1, cam_ep2 = build_both_epic_scenes(sc, rocket_subs, M)

    # Step 7: Pack ALL external image textures & save standalone editable .blend!
    sc.frame_set(160)
    bpy.context.window.scene = sc
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=True)

    # Step 8: Emit structured scene & polygon audit
    n_objs = len(sc.objects)
    n_meshes = len(bpy.data.meshes)
    n_mats = len(bpy.data.materials)
    n_imgs = len(bpy.data.images)
    packed_imgs = sum(1 for im in bpy.data.images if im.packed_file is not None)
    rocket_objs = sum(len(c.objects) for c in rocket_subs.values())
    rocket_tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons)
                      for c in rocket_subs.values() for o in c.objects if o.type == 'MESH')
    total_tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons)
                     for o in sc.objects if o.type == 'MESH')
    audit = {
        'blend_file': OUT_BLEND,
        'blend_size_mb': round(os.path.getsize(OUT_BLEND) / (1024 * 1024), 2),
        'scenes': [s.name for s in bpy.data.scenes],
        'main_objects': n_objs,
        'unique_meshes': n_meshes,
        'materials': n_mats,
        'packed_images': f'{packed_imgs}/{n_imgs}',
        'rocket_objects': rocket_objs,
        'rocket_tris': rocket_tris,
        'total_scene_instanced_tris': total_tris,
    }
    print('BUILD_AUDIT:', json.dumps(audit, indent=2))
    return sc, sc2, sc_lch, cams, cam_stu, lch_cams, audit


def _render_shot_list(shots, out_dir, sheet_name, cols=2, spp=40):
    from PIL import Image, ImageDraw, ImageFont

    os.makedirs(out_dir, exist_ok=True)
    rendered = []
    for (fname, target_sc, cam_ob, fr, (rw, rh), label) in shots:
        bpy.context.window.scene = target_sc
        target_sc.camera = cam_ob
        target_sc.frame_set(fr)
        target_sc.render.resolution_x = rw
        target_sc.render.resolution_y = rh
        target_sc.render.resolution_percentage = 100
        target_sc.cycles.samples = spp
        out_p = os.path.join(out_dir, fname)
        target_sc.render.filepath = out_p
        bpy.ops.render.render(write_still=True)
        rendered.append((out_p, label))
        print('RENDERED:', fname)

    if sheet_name:
        rows = math.ceil(len(rendered) / cols)
        cw, ch = 820, 376
        pad = 20
        bar_h = 32
        sheet = Image.new('RGB', (cols * cw + (cols + 1) * pad, rows * (ch + bar_h) + (rows + 1) * pad), (10, 12, 16))
        dr = ImageDraw.Draw(sheet)
        try:
            font = ImageFont.truetype('/usr/share/fonts/TTF/DejaVuSansMono-Bold.ttf', 15)
        except Exception:
            font = ImageFont.load_default()
        for idx, (img_p, label) in enumerate(rendered):
            r, c = divmod(idx, cols)
            x0 = pad + c * (cw + pad)
            y0 = pad + r * (ch + bar_h + pad)
            im = Image.open(img_p).convert('RGB')
            im.thumbnail((cw, ch), Image.Resampling.LANCZOS)
            ox = x0 + (cw - im.width) // 2
            oy = y0 + (ch - im.height) // 2
            sheet.paste(im, (ox, oy))
            dr.rectangle([x0, y0 + ch, x0 + cw, y0 + ch + bar_h], fill=(18, 22, 28))
            dr.text((x0 + 10, y0 + ch + 7), label, fill=(224, 228, 236), font=font)
        sheet_path = os.path.join(out_dir, sheet_name)
        sheet.save(sheet_path)
        print('CONTACT_SHEET:', sheet_path)


def render_preview_new(sc, sc2, sc_lch, cams, cam_stu, lch_cams, res_w=960, spp=32):
    """Fast visual look-dev pass for the 6 new/updated hero views (3 Lock positions + 2 Launch shots + Fire)."""
    res_h = int(round(res_w / 2.20))
    shots = [
        ('NEW_01_LockA_Center_F220.png', sc, cams['lock_a_center'], 220, (res_w, res_h), 'LOCK A (CENTER SYMMETRY) — F220 AFTERMATH'),
        ('NEW_02_LockB_ThreeQuarter_F220.png', sc, cams['lock_b_3quarter'], 220, (res_w, res_h), 'LOCK B (3/4 CHEEK LOCK) — F220 AFTERMATH'),
        ('NEW_03_LockC_LowBelly_F220.png', sc, cams['lock_c_lowbelly'], 220, (res_w, res_h), 'LOCK C (LOW BELLY CHIN LOCK) — F220 AFTERMATH'),
        ('NEW_04_Rocket_FireHot_F078.png', sc, cams['rocket_profile'], 78, (res_w, res_h), 'HOT JITTERY ROCKET — ROARING FIRE, GLOWING NOZZLE & SPARKS'),
        ('NEW_05_Launch_Shot1_LowBlast.png', sc_lch, lch_cams['lch_low_blast'], 46, (res_w, res_h), 'LAUNCH SHOT 1 (F046) — LOW PAD BLAST & ROARING FIRE'),
        ('NEW_06_Launch_Shot2_WideLiftoff.png', sc_lch, lch_cams['lch_wide_liftoff'], 58, (res_w, res_h), 'LAUNCH SHOT 2 (F058) — WIDE DESERT LIFTOFF & SMOKE COLUMN'),
    ]
    _render_shot_list(shots, PREV_DIR, 'contact_NewFeatures_Preview.png', cols=2, spp=spp)


def export_all_clean_shots(sc, sc2, sc_lch, cams, cam_stu, lch_cams, res_w=1600, spp=48):
    """Export ALL 16 distinct clean borderless cinema camera shots directly into 2/Shajareh_Camera_Shots/."""
    res_h = int(round(res_w / 2.20))
    res_169 = (res_w, int(round(res_w * 9 / 16)))
    res_sat = (int(round(res_h * 1.15)), res_h)

    shots = [
        # --- 3 SELECTABLE LOCKED-NOSE CAMERAS ---
        ('01_LockA_Center_F010_Boulevard.png', sc, cams['lock_a_center'], 10, (res_w, res_h), '01 | LOCK A (CENTER) — F010 BOULEVARD CRUISE'),
        ('02_LockA_Center_F078_BankedCity.png', sc, cams['lock_a_center'], 78, (res_w, res_h), '02 | LOCK A (CENTER) — F078 28° BANK OVER HOMES'),
        ('03_LockA_Center_F160_SchoolBefore.png', sc, cams['lock_a_center'], 160, (res_w, res_h), '03 | LOCK A (CENTER) — F160 INTACT SCHOOL'),
        ('04_LockA_Center_F220_SchoolAfter.png', sc, cams['lock_a_center'], 220, (res_w, res_h), '04 | LOCK A (CENTER) — F220 AFTERMATH & GATE'),
        ('05_LockB_ThreeQuarter_F160_SchoolBefore.png', sc, cams['lock_b_3quarter'], 160, (res_w, res_h), '05 | LOCK B (3/4 CHEEK) — F160 INTACT SCHOOL'),
        ('06_LockB_ThreeQuarter_F220_SchoolAfter.png', sc, cams['lock_b_3quarter'], 220, (res_w, res_h), '06 | LOCK B (3/4 CHEEK) — F220 AFTERMATH & GATE'),
        ('07_LockC_LowBelly_F160_SchoolBefore.png', sc, cams['lock_c_lowbelly'], 160, (res_w, res_h), '07 | LOCK C (LOW CHIN) — F160 INTACT SCHOOL'),
        ('08_LockC_LowBelly_F220_SchoolAfter.png', sc, cams['lock_c_lowbelly'], 220, (res_w, res_h), '08 | LOCK C (LOW CHIN) — F220 AFTERMATH & GATE'),
        # --- 2 DEDICATED LAUNCH SHOTS ---
        ('09_Launch_Shot1_LowPadBlast.png', sc_lch, lch_cams['lch_low_blast'], 42, (res_w, res_h), '09 | LAUNCH SHOT 1 — LOW BLAST APRON IGNITION'),
        ('10_Launch_Shot2_WideDesertLiftoff.png', sc_lch, lch_cams['lch_wide_liftoff'], 52, (res_w, res_h), '10 | LAUNCH SHOT 2 — WIDE DESERT LIFTOFF'),
        # --- RUSSO ACTION, FIRE PROFILE, ARCHITECTURE & ENGINEERING ---
        ('11_Russo_DorsalDive_F132.png', sc, cams['russo_dorsal_dive'], 132, (res_w, res_h), '11 | RUSSO DORSAL PURSUIT — F132 SCHOOL DIVE'),
        ('12_Rocket_HeroProfile_Fire_F078.png', sc, cams['rocket_profile'], 78, (res_w, res_h), '12 | HERO ROCKET — ROARING FIRE & HOT NOZZLE'),
        ('13_Ref2_MuralGate_CollapsedSchool.png', sc, cams['ref2_gate_school'], 240, res_169, '13 | REF 2 GROUND PLATE — MURAL GATE & RUIN'),
        ('14_Ref1_Satellite_Aftermath.png', sc, cams['ref1_satellite'], 220, res_sat, '14 | REF 1 SATELLITE — COMPOUND & BOULEVARD'),
        ('15_Neighbourhood_Alley_Morning.png', sc, cams['neighbourhood_alley'], 78, (res_w, res_h), '15 | LIVING NEIGHBOURHOOD — STREET PORTRAIT'),
        ('16_Rocket_InternalCutaway_Engineering.png', sc2, cam_stu, 1, (res_w, res_h), '16 | INTERNAL ENGINEERING — FULL 5.4M CUTAWAY'),
    ]
    _render_shot_list(shots, EXPORT_DIR, '00_Contact_Sheet_All_16_Shots.png', cols=4, spp=spp)

    # Write clean shot index README in 2/Shajareh_Camera_Shots/
    md_lines = [
        '# Shajareh Tayyebeh — Exported Camera Shots',
        '',
        f'Clean borderless Cycles AgX renders (`{res_w}px` wide cinema masters, `{spp} spp`, OpenImageDenoise `ACCURATE`) exported from `Models/Shajareh_Tayyebeh_Strike.blend`.',
        '',
        '| File | Scene | Camera | Frame | Description |',
        '|---|---|---|---|---|',
    ]
    for (fname, target_sc, cam_ob, fr, _, label) in shots:
        md_lines.append(f'| `{fname}` | `{target_sc.name}` | `{cam_ob.name}` | `F{fr:03d}` | {label.split("|", 1)[-1].strip()} |')
    with open(os.path.join(EXPORT_DIR, 'README.md'), 'w') as f:
        f.write('\n'.join(md_lines) + '\n')
    print('EXPORTED_ALL_16_SHOTS_TO:', EXPORT_DIR)


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument('--preview-new', action='store_true')
    ap.add_argument('--export-shots', action='store_true')
    ap.add_argument('--res', type=int, default=1600)
    ap.add_argument('--spp', type=int, default=48)
    args = ap.parse_args(argv)

    sc, sc2, sc_lch, cams, cam_stu, lch_cams, _ = build_project()
    if args.preview_new:
        render_preview_new(sc, sc2, sc_lch, cams, cam_stu, lch_cams, res_w=args.res, spp=args.spp)
    if args.export_shots:
        export_all_clean_shots(sc, sc2, sc_lch, cams, cam_stu, lch_cams, res_w=args.res, spp=args.spp)


if __name__ == '__main__':
    main()
