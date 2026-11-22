"""Build Models/Track2_Track3_Observation_Reveal.blend — ONE self-contained Blender 5.2 file containing:
  Scene 1: T2_ObservationRoom   — Track 2 Camera Observation Room:
                                  Dark obsidian/cold-blue/cyan facility, 50% smaller FLAT RECTANGULAR
                                  4.40m x 2.48m (16:9) monitoring wall with 16 rectangular slots (>13),
                                  perpendicular side-profile Unit 4417, dynamic reflections, thick dorsal cable.
  Scene 2: T3_SimulationReveal  — Track 3 Whole-Room Simulation Reveal:
                                  ONE complete, lush, cozy, detailed pastel/emerald/cobalt/blush Track 3 room
                                  set (using the 4 reference palette boards + hidden Easter eggs) connected
                                  AS ONE WHOLE SET via a massive exterior umbilical trunk to the central system.
                                  Exact 3 final shots: Shot 01 The Connection, Shot 02 The Bigger Picture,
                                  Shot 03 The Realization (same 16-slot rectangular control wall).

Usage:
    blender -b --factory-startup -P Models/build/build_observation_reveal.py -- --cctv-feeds
    blender -b --factory-startup -P Models/build/build_observation_reveal.py -- --render --res 960 --spp 56
"""
import sys
import os
import math
import random
import bpy
import bmesh
from math import radians as rad, sin, cos, pi
from mathutils import Vector as V, Matrix as Mx, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lib import (
    ROOT, MASTER, SPEC, cm, B, T, _mx, _fillet, hexc,
    look_at, light, camera, cam, place, place_obj, pose, reach, bone_tip,
    film_compositor, world, render_setup, stage, coll, wall,
)
import mats

OUT_BLEND = os.path.join(ROOT, 'Track2_Track3_Observation_Reveal.blend')
TEX_DIR = os.path.join(ROOT, 'textures')
PREV_DIR = os.path.join(ROOT, 'previews', 'observation_reveal')
CCTV_TMP = '/tmp/t3_cozy_cctv_feeds'
SEAT = 0.372

APPEND_COLLECTIONS = [
    'T0_CHR_Robot',
    'T0_PRP_Chair',
    'T0_PRP_Flower',
    'T0_PRP_Laptop',
    'T0_PRP_Door',
    'T0_PRP_Banner',
    'T0_PRP_GoldStar',
    'T3_PRP_CozyDesk',
    'T3_PRP_AdultChair',
    'T3_PRP_Bookcase',
    'T3_PRP_Dressing',
]


def load_source_assets():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    src_scene = bpy.data.scenes.new('ASSETS_SRC')
    bpy.context.window.scene = src_scene
    with bpy.data.libraries.load(MASTER, link=False) as (data_from, data_to):
        data_to.collections = [c for c in APPEND_COLLECTIONS if c in data_from.collections]
    for c in data_to.collections:
        if c is not None:
            src_scene.collection.children.link(c)
    mats.ALIAS.clear()
    print('APPENDED collections:', [c.name for c in data_to.collections if c])


def make_image_mat(name, img_path, rough=0.45, metal=0.0, coat=0.0, coat_rough=0.1,
                   emit_strength=0.0, bump_scale=280.0, bump_str=0.04):
    m, nt, p = mats.new(name)
    uv = nt.n('ShaderNodeTexCoord').outputs['UV']
    tex = nt.n('ShaderNodeTexImage', {'Vector': uv})
    img = bpy.data.images.load(img_path, check_existing=True)
    img.colorspace_settings.name = 'sRGB'
    img.pack()
    tex.image = img
    nt.set(p.inputs['Base Color'], tex.outputs['Color'])
    nt.set(p.inputs['Roughness'], rough)
    nt.set(p.inputs['Metallic'], metal)
    if coat > 0:
        nt.set(p.inputs['Coat Weight'], coat)
        nt.set(p.inputs['Coat Roughness'], coat_rough)
    if emit_strength > 0:
        nt.set(p.inputs['Emission Color'], tex.outputs['Color'])
        nt.set(p.inputs['Emission Strength'], emit_strength)
    if bump_str > 0:
        P = nt.n('ShaderNodeTexCoord').outputs['Object']
        bn = nt.n('ShaderNodeBump', {'Strength': bump_str, 'Distance': 0.0005, 'Height': nt.noise(P, bump_scale, 3, 0.55)})
        nt.set(p.inputs['Normal'], bn.outputs[0])
    return m


def build_materials():
    M = {}

    # --- DARK OBSERVATION FACILITY MATERIALS (Track 2 strictly obsidian/cold-blue/cyan/white) ---
    m, nt, p = mats.new('OBS_MAT_BasaltFloor')
    P = nt.n('ShaderNodeTexCoord').outputs['Object']
    br = nt.n('ShaderNodeTexBrick', {
        'Vector': P,
        'Color1': hexc('#0A0E14'), 'Color2': hexc('#0E141C'), 'Mortar': hexc('#030406'),
        'Scale': 0.85, 'Mortar Size': 0.008, 'Mortar Smooth': 0.15,
        'Brick Width': 1.0, 'Row Height': 1.0, 'Bias': 0.0,
    }, offset=0.0)
    n_lo = nt.noise(P, 2.2, 3, 0.55)
    n_hi = nt.noise(P, 68.0, 3, 0.6)
    rough = nt.mixf(br.outputs['Fac'], nt.math('ADD', 0.16, nt.math('MULTIPLY', n_lo, 0.13)), 0.72)
    h = nt.math('SUBTRACT', nt.math('MULTIPLY', n_hi, 0.16), nt.math('MULTIPLY', br.outputs['Fac'], 0.9))
    nt.set(p.inputs['Base Color'], br.outputs['Color'])
    nt.set(p.inputs['Metallic'], 0.18)
    nt.set(p.inputs['Roughness'], rough)
    nt.set(p.inputs['Coat Weight'], 0.58)
    nt.set(p.inputs['Coat Roughness'], nt.math('ADD', 0.07, nt.math('MULTIPLY', n_lo, 0.08)))
    nt.set(p.inputs['Normal'], nt.n('ShaderNodeBump', {'Strength': 0.07, 'Distance': 0.002, 'Height': h}).outputs[0])
    M['BasaltFloor'] = m

    M['ObsWall'] = mats.surface('OBS_MAT_Wall', '#090C11', 0.78, metal=0.10, bump=0.05, bump_scale=95, var=0.04, dirt=0.18, dust=0)
    M['DarkSteel'] = mats.surface('OBS_MAT_DarkSteel', '#1A2029', 0.34, metal=0.92,
                                  wear=('#3A4552', 0.95, 0.28, 0.24), bump=0.04, bump_scale=280, var=0.05, dirt=0.22, dust=0)
    M['MutedAlum'] = mats.surface('OBS_MAT_MutedAlum', '#4C5664', 0.26, metal=0.94,
                                  wear=('#7A8694', 0.96, 0.22, 0.2), bump=0.03, bump_scale=340, var=0.04, dirt=0.18, dust=0)

    m, nt, p = mats.new('OBS_MAT_HeavyCable')
    P = nt.n('ShaderNodeTexCoord').outputs['Object']
    n1 = nt.noise(P, 42.0, 4, 0.62); n2 = nt.noise(P, 260.0, 2, 0.55)
    nt.set(p.inputs['Base Color'], nt.mix(nt.ramp(n1, [(0.25, 0.0), (0.8, 1.0)]), hexc('#0B0D11'), hexc('#171D26')))
    nt.set(p.inputs['Metallic'], 0.06)
    nt.set(p.inputs['Roughness'], nt.math('ADD', 0.32, nt.math('MULTIPLY', n1, 0.16)))
    nt.set(p.inputs['Coat Weight'], 0.30); nt.set(p.inputs['Coat Roughness'], 0.22)
    nt.set(p.inputs['Normal'], nt.n('ShaderNodeBump', {'Strength': 0.15, 'Distance': 0.001, 'Height': n2}).outputs[0])
    M['HeavyCable'] = m

    M['PinAmber'] = mats.emit('OBS_MAT_PinAmber', '#E88B30', 14.0, base='#2E1806', rough=0.15)
    M['PinRed'] = mats.emit('OBS_MAT_PinRed', '#E0322A', 16.0, base='#2E0806', rough=0.15)
    M['PinCyan'] = mats.emit('OBS_MAT_PinCyan', '#4ED6EC', 10.0, base='#0A2430', rough=0.15)
    M['DarkGlass'] = mats.flat('OBS_MAT_DarkGlass', '#081018', 0.03, 0.12, Coat_Weight=1.0, Coat_Roughness=0.02)

    # --- 16-SLOT RECTANGULAR MONITORING WALL SHADERS ---
    def wall_screen_mat(name, img_paths, strength=3.2, is_seq=False):
        m_, nt_, p_ = mats.new(name)
        uv = nt_.n('ShaderNodeTexCoord').outputs['UV']
        tex = nt_.n('ShaderNodeTexImage', {'Vector': uv})
        img = bpy.data.images.load(img_paths[0], check_existing=True)
        img.colorspace_settings.name = 'sRGB'
        img.pack()
        tex.image = img
        col_out = tex.outputs['Color']
        if is_seq and len(img_paths) > 1:
            prev_col = col_out
            for idx, pth in enumerate(img_paths[1:], start=1):
                im_k = bpy.data.images.load(pth, check_existing=True)
                im_k.colorspace_settings.name = 'sRGB'
                im_k.pack()
                tx_k = nt_.n('ShaderNodeTexImage', {'Vector': uv})
                tx_k.image = im_k
                mx_k = nt_.n('ShaderNodeMix', data_type='RGBA')
                mx_k.name = f'ScreenFrameMix_{idx}'
                mx_k.inputs[0].default_value = 0.0
                nt_.set(mx_k.inputs[6], prev_col)
                nt_.set(mx_k.inputs[7], tx_k.outputs['Color'])
                prev_col = mx_k.outputs[2]
            col_out = prev_col
        nt_.set(p_.inputs['Base Color'], hexc('#04070B'))
        nt_.set(p_.inputs['Roughness'], 0.14)
        nt_.set(p_.inputs['Specular IOR Level'], 0.42)
        nt_.set(p_.inputs['Coat Weight'], 0.35)
        nt_.set(p_.inputs['Coat Roughness'], 0.08)
        nt_.set(p_.inputs['Emission Color'], col_out)
        nt_.set(p_.inputs['Emission Strength'], strength)
        return m_

    t2_frames = [os.path.join(TEX_DIR, f'obs_wall_t2_{i:04d}.png') for i in range(1, 5)]
    M['WallScreenT2'] = wall_screen_mat('OBS_MAT_WallScreen_T2', t2_frames, strength=3.3, is_seq=True)
    M['WallScreenT3'] = wall_screen_mat('OBS_MAT_WallScreen_T3', [os.path.join(TEX_DIR, 'obs_wall_t3_reveal.png')], strength=3.2, is_seq=False)

    # --- TRACK 3 COZY PALETTE FROM ARTIST'S 4 REFERENCE IMAGES ---
    # Image 1: airy sky-mist (#EAF4FE), blush sakura (#F4A6C4), mint pistachio (#BCE8CA), periwinkle (#89A4E8)
    # Image 2: orchid magenta (#E25AC6), pale lilac (#F2D2F8), electric cobalt (#1E54D8)
    # Image 3: PCB emerald green (#1F7D56 / #166042), silkscreen ivory (#F5F0DF), gold brass (#D4B05C)
    # Image 4: gallery crisp white (#FAFBFD), vivid ultramarine cobalt (#1646C4)
    M['T3_SkyPlaster'] = mats.surface('T3R_SkyPlaster', '#EAF3FC', 0.86, bump=0.07, bump_scale=65, var=0.03, var_scale=0.6, dirt=0.08, dust=0)
    M['T3_EmeraldWainscot'] = mats.surface('T3R_EmeraldWainscot', '#247A58', 0.54, bump=0.05, bump_scale=90, var=0.04, var_scale=0.8, dirt=0.10, dust=0, coat=0.18, coat_rough=0.28)
    M['T3_EmeraldGroove'] = mats.surface('T3R_EmeraldGroove', '#195E42', 0.62, bump=0.05, var=0.03, dirt=0.14, dust=0)
    M['T3_IvoryTrim'] = mats.surface('T3R_IvoryTrim', '#F6F1E6', 0.42, coat=0.26, coat_rough=0.24, bump=0.03, var=0.02, dirt=0.08, dust=0)
    M['T3_BlondeOak'] = mats.wood_floor('T3R_BlondeOak', '#D4A876', '#BD905E', '#5A3E24', rough=0.32, scale=1.55, coat=0.48)
    M['T3_WarmOak'] = mats.surface('T3R_WarmOak', '#CB9A64', 0.38, grain=True, coat=0.58, coat_rough=0.16, bump=0.05, var=0.05, dirt=0.10, dust=0)
    M['T3_PeriwinkleLinen'] = mats.velvet('T3R_PeriwinkleLinen', '#84A0E0', '#B6C9F6', rough=0.82, bump=0.16, scale=300)
    M['T3_BlushKnit'] = mats.velvet('T3R_BlushKnit', '#F2A2C2', '#FFD0E4', rough=0.88, bump=0.32, scale=220)
    M['T3_MintCushion'] = mats.velvet('T3R_MintCushion', '#B2E2C4', '#DDF7E6', rough=0.86, bump=0.26, scale=240)
    M['T3_BlushCurtain'] = mats.flat('T3R_BlushCurtain', '#FAF1F7', 0.82, Transmission_Weight=0.28, Subsurface_Weight=0.48,
                                     Subsurface_Scale=0.015, Sheen_Weight=0.65, bump=0.14, bump_scale=420)
    M['T3_GlazeSakura'] = mats.flat('T3R_GlazeSakura', '#F4A8C6', 0.20, Coat_Weight=0.88, Coat_Roughness=0.07, bump=0.03, bump_scale=300)
    M['T3_GlazeEmerald'] = mats.flat('T3R_GlazeEmerald', '#22825A', 0.20, Coat_Weight=0.88, Coat_Roughness=0.07, bump=0.03, bump_scale=300)
    M['T3_GlazeCobalt'] = mats.flat('T3R_GlazeCobalt', '#2458D6', 0.18, Coat_Weight=0.90, Coat_Roughness=0.06, bump=0.03, bump_scale=300)
    M['T3_GlazeMint'] = mats.flat('T3R_GlazeMint', '#B6E6C6', 0.22, Coat_Weight=0.85, Coat_Roughness=0.08, bump=0.03, bump_scale=300)
    M['T3_GlazeOrchid'] = mats.flat('T3R_GlazeOrchid', '#DC88D6', 0.22, Coat_Weight=0.85, Coat_Roughness=0.08, bump=0.03, bump_scale=300)

    # Dreamy Periwinkle-to-Sakura-Pink twilight sky backdrop outside the cozy window (Image 1 & 2 palette!)
    # Uses UV.y (bottom=0 -> top=1) on uv_quad_obj facing -Y so gradient renders warm sakura low -> periwinkle/indigo high!
    m_sky, nt_s, p_s = mats.new('T3R_PastelDuskSky')
    uv_s = nt_s.n('ShaderNodeTexCoord').outputs['UV']
    v_ = nt_s.n('ShaderNodeSeparateXYZ', {'Vector': uv_s}).outputs['Y']
    grad = nt_s.ramp(v_, [(0.0, hexc('#F6A8D4')), (0.34, hexc('#C8B4F8')), (0.72, hexc('#6E8AE6')), (1.0, hexc('#2B4292'))], 'EASE')
    nt_s.set(p_s.inputs['Base Color'], grad)
    nt_s.set(p_s.inputs['Emission Color'], grad)
    nt_s.set(p_s.inputs['Emission Strength'], 2.2)
    M['T3_PastelSky'] = m_sky

    # --- BESPOKE EASTER EGG TEXTURED MATERIALS (from gen_easter_textures.py) ---
    M['EE_FloralCircuit'] = make_image_mat('T3R_EE_FloralCircuit', os.path.join(TEX_DIR, 'ee_floral_circuit.png'),
                                           rough=0.68, coat=0.22, coat_rough=0.14, bump_str=0.03)
    M['EE_HalftonePrint'] = make_image_mat('T3R_EE_HalftonePrint', os.path.join(TEX_DIR, 'ee_halftone_bouquet.png'),
                                           rough=0.72, coat=0.18, coat_rough=0.16, bump_str=0.03)
    M['EE_HalftoneRug'] = make_image_mat('T3R_EE_HalftoneRug', os.path.join(TEX_DIR, 'ee_halftone_bouquet.png'),
                                         rough=0.94, coat=0.0, bump_scale=420.0, bump_str=0.28)
    M['EE_PcbEvBoard'] = make_image_mat('T3R_EE_PcbEvBoard', os.path.join(TEX_DIR, 'ee_pcb_evboard.png'),
                                        rough=0.26, metal=0.12, coat=0.72, coat_rough=0.10, emit_strength=0.04, bump_str=0.06)
    M['EE_MagentaPCB'] = make_image_mat('T3R_EE_MagentaPCB', os.path.join(TEX_DIR, 'ee_magenta_pcb_substrate.png'),
                                        rough=0.22, metal=0.24, coat=0.75, coat_rough=0.09, emit_strength=0.42, bump_str=0.08)
    M['EE_Dovecote'] = make_image_mat('T3R_EE_Dovecote', os.path.join(TEX_DIR, 'ee_dovecote_letter.png'),
                                      rough=0.35, coat=0.20, emit_strength=0.95, bump_str=0.0)

    return M


# ---------------------------------------------------------------------------
# UV-Mapped Flat Rectangular Quad Helper (zero mirroring, exact 0..1 UVs)
# ---------------------------------------------------------------------------
def uv_quad_obj(col, name, w, h, mat, M_world):
    """Create a clean 1-quad UV-mapped plane centered at local (0,0,0) facing -Y (normal = (0,-1,0))."""
    bm = bmesh.new()
    uv_lay = bm.loops.layers.uv.verify()
    hw, hh = w * 0.5, h * 0.5
    v00 = bm.verts.new((-hw, 0.0, -hh))
    v10 = bm.verts.new((+hw, 0.0, -hh))
    v11 = bm.verts.new((+hw, 0.0, +hh))
    v01 = bm.verts.new((-hw, 0.0, +hh))
    # Winding (v00, v10, v11, v01) -> normal points -Y, u left-to-right, v bottom-to-top!
    f = bm.faces.new((v00, v10, v11, v01))
    for lp, uv in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        lp[uv_lay].uv = uv
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    ob.matrix_world = _mx(M_world)
    col.objects.link(ob)
    return ob


def build_rectangular_wall_screen(col, name, center_xyz, w, h, mat_screen, mat_frame, mat_alum):
    """50%-smaller FLAT RECTANGULAR 16-slot monitoring screen (4.40m x 2.48m, 16:9) facing -Y,
    framed in machined matte-gunmetal with thin physical 4x4 rectangular bezel mullions."""
    cx, cy, cz = center_xyz
    ob_disp = uv_quad_obj(col, name + '_Display', w, h, mat_screen, T(cx, cy, cz))

    b = B(name + '_Bulkhead', 1.0)
    # Recessed rectangular dark-steel structural frame & solid rear cabinet
    b.box(w + 0.36, 0.28, h + 0.36, mat_frame, T(cx, cy + 0.16, cz))
    # Outer precision anodized bezel rails (top, bottom, left, right)
    b.soap(w + 0.38, 0.14, 0.16, 0.012, 1, mat=mat_frame, M=T(cx, cy + 0.02, cz + h * 0.5 + 0.08))
    b.soap(w + 0.38, 0.14, 0.16, 0.012, 1, mat=mat_frame, M=T(cx, cy + 0.02, cz - h * 0.5 - 0.08))
    for sx in (-1, 1):
        b.soap(0.16, 0.14, h + 0.32, 0.012, 1, mat=mat_frame, M=T(cx + sx * (w * 0.5 + 0.08), cy + 0.02, cz))
        b.box(0.018, 0.08, h + 0.04, mat_alum, T(cx + sx * (w * 0.5 + 0.01), cy - 0.02, cz))
    # Subtle razor-thin physical 4x4 rectangular mullions standing 6mm proud of the glass surface
    # (gives authentic multi-monitor wall reflections without obscuring any of the 16 feeds!)
    for i in (1, 2, 3):
        mx = cx - w * 0.5 + w * (i / 4.0)
        b.box(0.012, 0.014, h - 0.06, mat_frame, T(mx, cy - 0.005, cz + 0.03))
    for j in (1, 2, 3):
        mz = cz - h * 0.5 + 0.07 + (h - 0.10) * (j / 4.0)
        b.box(w - 0.02, 0.014, 0.012, mat_frame, T(cx, cy - 0.005, mz))
    # Structural floor pedestal legs anchoring the rectangular screen cleanly to the basalt deck
    for sx in (-1.45, 1.45):
        b.soap(0.16, 0.24, max(0.2, cz - h * 0.5), 0.012, 1, mat=mat_frame, M=T(cx + sx, cy + 0.14, 0.5 * (cz - h * 0.5)))
    b.soap(w + 0.6, 0.55, 0.10, 0.012, 1, mat=mat_frame, M=T(cx, cy + 0.08, 0.05))
    ob_frame = b.done(col, wn=False)
    return ob_disp, ob_frame


def build_heavy_cable(name, col, pts, r=0.023, mat_jacket=None, mat_collar=None, mat_alum=None,
                      mat_led=None, collar_start=True, floor_clamps=True, fillet_r=0.14, clamp_step=0.65):
    P = _fillet([V(p) for p in pts], fillet_r, 5)
    b = B(name, 1.0)
    b.tube(P, r, 16, 0.0, 1, mat=mat_jacket)

    lens = [0.0]
    for a, e in zip(P, P[1:]):
        lens.append(lens[-1] + (e - a).length)
    tot = lens[-1]

    def sample_at(dist):
        dist = max(0.0, min(tot, dist))
        for i in range(len(P) - 1):
            if lens[i] <= dist <= lens[i + 1]:
                t_ = (dist - lens[i]) / max(lens[i + 1] - lens[i], 1e-6)
                return P[i].lerp(P[i + 1], t_), (P[i + 1] - P[i]).normalized()
        return P[-1], (P[-1] - P[-2]).normalized()

    if collar_start and tot > 0.08:
        p0, d0 = sample_at(0.0)
        q0 = V((0, 0, 1)).rotation_difference(d0).to_matrix().to_4x4()
        M0 = Mx.Translation(p0) @ q0
        b.lathe([
            (r * 1.78, -0.016), (r * 1.78, 0.022), (r * 1.54, 0.030),
            (r * 1.54, 0.072), (r * 1.34, 0.080), (r * 1.34, 0.102), (0.0, 0.102),
        ], 18, mat_collar, M0)
        b.lathe([(r * 1.60, 0.038), (r * 1.60, 0.054), (r * 1.52, 0.054), (r * 1.52, 0.038)], 18, mat_alum, M0)
        for k in range(6):
            s_ = 0.108 + k * (r * 0.72)
            if s_ >= tot: break
            pk, dk = sample_at(s_)
            qk = V((0, 0, 1)).rotation_difference(dk).to_matrix().to_4x4()
            rk = r * (1.28 - k * 0.038)
            b.cyl(rk, r * 0.42, 16, r * 0.09, mat_jacket, Mx.Translation(pk - dk * (r * 0.21)) @ qk)
        if mat_led is not None:
            led_off = M0 @ V((r * 1.56, 0.0, 0.046))
            b.sphere(max(0.0035, r * 0.13), 8, 6, mat_led, T(*led_off))

    s = 0.55
    while s < tot - 0.22:
        ps, ds = sample_at(s)
        qs = V((0, 0, 1)).rotation_difference(ds).to_matrix().to_4x4()
        b.cyl(r * 1.12, max(0.018, r * 0.7), 14, 0.003, mat_alum, Mx.Translation(ps - ds * 0.01) @ qs)
        if floor_clamps and ps.z < r + 0.028 and abs(ds.z) < 0.15:
            yaw = math.degrees(math.atan2(ds.y, ds.x))
            b.soap(max(0.06, r * 2.2), r * 3.4, r * 1.68, 0.006, 1, mat=mat_collar, M=T(ps.x, ps.y, r * 0.84, rz=yaw))
        s += clamp_step

    return b.done(col, wn=False)


def build_observation_shell(col, prefix, cx, M, include_trench=True):
    W, D, H = 14.0, 13.0, 5.4
    b = B(prefix + '_Shell', 1.0)
    b.plane(W, D, 8, 8, M['BasaltFloor'], T(cx, -1.4, 0.0))

    if include_trench:
        b.box(0.74, 7.6, 0.016, M['DarkSteel'], T(cx, -3.0, 0.004))
        for sx in (-0.39, 0.39):
            b.soap(0.055, 7.6, 0.022, 0.004, 1, mat=M['MutedAlum'], M=T(cx + sx, -3.0, 0.011))
        for i in range(17):
            b.box(0.70, 0.024, 0.012, M['DarkSteel'], T(cx, 0.55 - i * 0.44, 0.010))

    b.box(W, 0.24, H, M['ObsWall'], T(cx, 4.6, H * 0.5))
    b.box(W, 0.24, H, M['ObsWall'], T(cx, -7.8, H * 0.5))
    for sx in (-1, 1):
        b.box(0.24, D, H, M['ObsWall'], T(cx + sx * (W * 0.5), -1.4, H * 0.5))
    b.plane(W, D, 1, 1, M['ObsWall'], T(cx, -1.4, H, rx=180))

    for py in (-5.6, -2.8, 0.0, 2.6):
        for sx in (-1, 1):
            px = cx + sx * 5.8
            b.soap(0.32, 0.38, H, 0.02, 1, mat=M['DarkSteel'], M=T(px, py, H * 0.5))
            b.box(0.035, 0.30, H - 0.5, M['MutedAlum'], T(px - sx * 0.17, py, H * 0.5))
        b.soap(11.8, 0.28, 0.30, 0.02, 1, mat=M['DarkSteel'], M=T(cx, py, H - 0.18))

    for rx_off in (-3.2, -1.9, -0.8, 0.8, 1.9, 3.2):
        b.soap(0.85, 0.68, 3.1, 0.02, 1, mat=M['DarkSteel'], M=T(cx + rx_off, -6.9, 1.55))
        b.sphere(0.010, 8, 4, M['PinCyan'] if abs(rx_off) > 1.3 else M['PinAmber'], T(cx + rx_off + 0.28, -6.54, 2.42))

    return b.done(col, wn=False)


def build_observation_seat(col, name, pos_xy, M):
    x, y = pos_xy
    b = B(name, 1.0)
    b.cyl(0.26, 0.028, 24, 0.006, M['DarkSteel'], T(x, y, 0.0))
    for k in range(6):
        a = 2 * pi * k / 6
        b.cyl(0.011, 0.034, 8, 0.003, M['MutedAlum'], T(x + 0.20 * cos(a), y + 0.20 * sin(a), 0.0))
    b.soap(0.082, 0.11, 0.34, 0.012, 1, mat=M['DarkSteel'], M=T(x, y - 0.04, 0.18, rx=8))
    b.box(0.016, 0.09, 0.28, M['MutedAlum'], T(x, y - 0.04, 0.18, rx=8))
    b.soap(0.35, 0.33, 0.028, 0.010, 2, mat=M['DarkSteel'], M=T(x, y + 0.02, SEAT - 0.014))
    for sx in (-1, 1):
        b.soap(0.020, 0.25, 0.040, 0.006, 1, mat=M['MutedAlum'], M=T(x + sx * 0.17, y + 0.02, SEAT + 0.008))
    return b.done(col, wn=False)


def place_hero_robot(sc, sub, pos, rz_deg, age=1, cursor=None, heat=1.8, mode='observe'):
    root, mp = place('T0_CHR_Robot', sub['Chars'], T(*pos, rz=rz_deg), age=age, skip=('badge',))
    arm = mp['Robot_Rig']
    cur = mp['Robot_Cursor']
    cur.data = cur.data.copy()
    if cur.data.shape_keys and cur.data.shape_keys.animation_data:
        cur.data.shape_keys.animation_data_clear()
    if cur.data.shape_keys:
        for kb in cur.data.shape_keys.key_blocks[1:]:
            kb.value = (cursor or {}).get(kb.name, 0.0)
    for o in mp.values():
        if o.type == 'MESH':
            o['heat'] = heat
    pose(arm, {b.name: (0, 0, 0) for b in arm.pose.bones})
    if mode == 'observe':
        pose(arm, {
            'neck': (-6, 0, 0),
            'shoulder.R': (34, 0, -4), 'elbow.R': (68, 0, 0), 'forearm_twist.R': (0, 18, 0), 'wrist.R': (-8, 0, 0),
            'shoulder.L': (24, 0, 5), 'elbow.L': (62, 0, 0), 'mitt_curl.L': (16, 0, 0),
            'index.01.R': (18, 0, 0), 'index.02.R': (14, 0, 0),
            'middle.01.R': (22, 0, 0), 'middle.02.R': (18, 0, 0),
            'ring.01.R': (26, 0, 0), 'ring.02.R': (20, 0, 0),
            'thumb.01.R': (14, 0, 0), 'thumb.02.R': (10, 0, 0),
        })
    else:
        pose(arm, {
            'neck': (6, 0, 8),
            'shoulder.R': (78, 0, 0), 'elbow.R': (18, 0, 0), 'forearm_twist.R': (0, -76, 0), 'wrist.R': (14, 0, 0),
            'shoulder.L': (14, 0, 6), 'elbow.L': (62, 0, 0), 'mitt_curl.L': (20, 0, 0),
            'index.01.R': (6, 0, 0), 'index.02.R': (4, 0, 0),
            'middle.01.R': (70, 0, 0), 'middle.02.R': (58, 0, 0),
            'ring.01.R': (74, 0, 0), 'ring.02.R': (62, 0, 0),
            'thumb.01.R': (36, 0, 0), 'thumb.02.R': (28, 0, 0),
        })
    return root, mp, arm


def haze_box(col, name, lo, hi, density=0.0024, color='#7CBCE6', aniso=0.55):
    m = mats.volume(name + '_MAT', density, color, aniso, 0.04)
    b = B(name, 1.0)
    lo, hi = V(lo), V(hi); d = hi - lo
    b.box(d.x, d.y, d.z, m, Mx.Translation((lo + hi) * 0.5))
    o = b.done(col, wn=False); o.display_type = 'WIRE'
    return o


def swap_materials(objs, mapping):
    """Replace named materials across copied mesh objects (creating unique mesh copies cleanly)."""
    for o in objs:
        if o.type != 'MESH' or not o.data.materials:
            continue
        changed = False
        new_mats = list(o.data.materials)
        for i, m in enumerate(new_mats):
            if m and m.name in mapping:
                new_mats[i] = mapping[m.name]
                changed = True
        if changed:
            o.data = o.data.copy()
            for i, m in enumerate(new_mats):
                o.data.materials[i] = m


# ===========================================================================
# SCENE 1: TRACK 2 — CAMERA OBSERVATION ROOM (50% Smaller Rectangular 16-Slot Wall)
# ===========================================================================
def build_t2_observation_room(M):
    sc, sub = stage('T2_ObservationRoom', '#040810', '#010204', 0.012)
    sc.frame_start = 1; sc.frame_end = 240
    res_16x9 = (1920, 1080)
    sc.render.resolution_x, sc.render.resolution_y = res_16x9
    sc.render.resolution_percentage = 100

    build_observation_shell(sub['Set'], 'T2_OBS', 0.0, M, include_trench=True)

    # 50% smaller FLAT RECTANGULAR 16-slot monitoring wall (4.40m W x 2.48m H, 16:9!)
    scr_y = 2.75
    scr_w, scr_h = 4.40, 2.48
    scr_cz = 1.68  # bottom 0.44m, top 2.92m
    build_rectangular_wall_screen(
        sub['Props'], 'T2_OBS_WallScreen',
        center_xyz=(0.0, scr_y, scr_cz), w=scr_w, h=scr_h,
        mat_screen=M['WallScreenT2'], mat_frame=M['DarkSteel'], mat_alum=M['MutedAlum'],
    )

    # Step across the 4 real captured 16-slot monitoring wall frames so reflections update naturally
    nt = M['WallScreenT2'].node_tree
    mix_nodes = [nt.nodes.get(f'ScreenFrameMix_{k}') for k in (1, 2, 3)]
    for fr, vals in [
        (1, (0, 0, 0)), (58, (0, 0, 0)), (62, (1, 0, 0)), (118, (1, 0, 0)),
        (122, (1, 1, 0)), (178, (1, 1, 0)), (182, (1, 1, 1)), (240, (1, 1, 1)),
    ]:
        for nd, val in zip(mix_nodes, vals):
            if nd:
                nd.inputs[0].default_value = float(val)
                nd.inputs[0].keyframe_insert('default_value', frame=fr)

    # Hero Subject: Unit 4417 seated cleanly 1.70m in front of the flat rectangular 16-slot wall
    ry = 1.05
    build_observation_seat(sub['Props'], 'T2_OBS_Seat', (0.0, ry), M)
    rb_pos = V((0.0, ry, SEAT))
    _, rmp, rarm = place_hero_robot(sc, sub, rb_pos, rz_deg=180.0, age=1, cursor={'wide': 0.85, 'soft': 0.25}, heat=1.8)
    for fr, rot in [(1, (-6, 0, -3)), (70, (-8, 0, 5)), (140, (-4, 0, -4)), (210, (-7, 0, 2)), (240, (-6, 0, -3))]:
        pose(rarm, {'neck': rot}, fr)

    # Thick prominent dark dorsal umbilical cables extending out of frame into the larger central system
    port_main = V((-0.065, ry - 0.070, SEAT + 0.078))
    build_heavy_cable(
        'T2_OBS_Umbilical_Main', sub['Props'], [
            port_main,
            port_main + V((0.0, -0.14, -0.015)),
            V((-0.068, ry - 0.42, 0.34)),
            V((-0.062, ry - 0.78, 0.14)),
            V((-0.055, ry - 1.15, 0.025)),
            V((-0.055, -1.0, 0.025)),
            V((-0.080, -3.5, 0.025)),
            V((-0.080, -6.5, 0.025)),
            V((-0.080, -6.8, 0.55)),
        ],
        r=0.024, mat_jacket=M['HeavyCable'], mat_collar=M['DarkSteel'],
        mat_alum=M['MutedAlum'], mat_led=M['PinCyan'], collar_start=True, floor_clamps=True, fillet_r=0.18,
    )
    port_sec = V((0.042, ry - 0.065, SEAT + 0.175))
    build_heavy_cable(
        'T2_OBS_Umbilical_Sec', sub['Props'], [
            port_sec,
            port_sec + V((0.015, -0.12, -0.02)),
            V((0.062, ry - 0.46, 0.39)),
            V((0.065, ry - 0.88, 0.15)),
            V((0.060, ry - 1.25, 0.018)),
            V((0.060, -2.5, 0.018)),
            V((0.085, -6.5, 0.018)),
            V((0.085, -6.8, 0.55)),
        ],
        r=0.015, mat_jacket=M['HeavyCable'], mat_collar=M['DarkSteel'],
        mat_alum=M['MutedAlum'], collar_start=True, floor_clamps=True, fillet_r=0.16,
    )
    for tx_off in (-0.23, 0.23):
        build_heavy_cable(
            f'T2_OBS_FloorTrunk_{"L" if tx_off < 0 else "R"}', sub['Props'],
            [(tx_off, 2.55, 0.022), (tx_off, 0.5, 0.022), (tx_off, -3.0, 0.022), (tx_off, -6.6, 0.022)],
            r=0.022, mat_jacket=M['HeavyCable'], mat_collar=M['DarkSteel'],
            mat_alum=M['MutedAlum'], collar_start=False, floor_clamps=True, fillet_r=0.12,
        )

    # Dynamic screen-bounce lights matched to the smaller 4.40m x 2.48m rectangular screen
    for lname, pos, aim, col_hex, base_e, keys in [
        ('T2_OBS_LGT_ScreenL', (-1.35, scr_y - 0.12, 1.95), (0.0, ry, 0.80), '#3FAEE2', 95,  [(1, 118), (62, 72), (122, 102), (182, 125)]),
        ('T2_OBS_LGT_ScreenC', (0.0,   scr_y - 0.12, 1.72), (0.0, ry, 0.78), '#9ED8F6', 110, [(1, 92),  (62, 132), (122, 98), (182, 120)]),
        ('T2_OBS_LGT_ScreenR', (1.35,  scr_y - 0.12, 1.90), (0.0, ry, 0.80), '#2E7EC8', 90,  [(1, 78),  (62, 95), (122, 132), (182, 85)]),
        ('T2_OBS_LGT_LowGlow', (0.0,   scr_y - 0.12, 0.90), (0.0, ry - 0.2, 0.58), '#52C4E8', 65, [(1, 56), (62, 74), (122, 66), (182, 78)]),
    ]:
        lg = light(lname, sub['Lights'], 'AREA', base_e, look_at(pos, aim), color=hexc(col_hex), size=1.4)
        lg.data.shape = 'RECTANGLE'; lg.data.size_y = 1.1; lg.data.spread = rad(102); lg.visible_camera = False
        for fr, en in keys:
            lg.data.energy = en; lg.data.keyframe_insert('energy', frame=fr)

    light('T2_OBS_LGT_EdgeRim', sub['Lights'], 'SPOT', 180,
          look_at((-0.25, 0.15, 3.45), (-0.02, ry - 0.25, 0.55)), color=hexc('#B8D8F4'), size=0.16, spot=34, blend=0.62)
    cab_rim = light('T2_OBS_LGT_CableRim', sub['Lights'], 'SPOT', 110,
                    look_at((1.25, -0.75, 1.95), (-0.04, -0.15, 0.14)), color=hexc('#5FA8DC'), size=0.20, spot=42, blend=0.72)
    cab_rim.visible_camera = False

    haze_box(sub['FX'], 'T2_OBS_FX_Haze', (-6.5, -5.8, 0.0), (6.5, 3.8, 4.8), density=0.0024, color='#6FB8E4', aniso=0.55)

    # Four Crisp Cinematic Cameras tuned to the 50%-smaller rectangular 16-slot wall
    head_pt = V((0.0, ry, SEAT + 0.435))
    c1 = cam(sc, sub, 'T2_OBS_CAM_01_WideEstablish',
             (3.45, -1.75, 1.38), (-0.12, 2.05, 1.48),
             lens=26, fstop=2.8, res=res_16x9, focus=(0.0, ry, 0.85),
             note='Wide establishing shot: dark observation room, 50% smaller rectangular 16-slot screen, Unit 4417 & floor cable')
    c1.location = (3.45, -1.75, 1.38); c1.keyframe_insert('location', frame=1)
    c1.location = (3.12, -1.42, 1.34); c1.keyframe_insert('location', frame=240)

    c2 = cam(sc, sub, 'T2_OBS_CAM_02_SideProfile',
             (3.05, 0.35, 0.96), (-0.18, 1.88, 1.24),
             lens=36, fstop=2.2, res=res_16x9, focus=(0.0, ry, 0.80),
             note='Hero perpendicular side-profile: Unit 4417 facing rectangular 16-slot monitoring wall, thick dark cable trailing left')
    c2.location = (3.05, 0.35, 0.96); c2.keyframe_insert('location', frame=1)
    c2.location = (2.88, 0.48, 0.96); c2.keyframe_insert('location', frame=240)

    c3 = cam(sc, sub, 'T2_OBS_CAM_03_TightReflections',
             (-0.88, 1.98, 0.88), head_pt + V((0.02, -0.02, -0.05)),
             lens=74, fstop=1.8, res=res_16x9, focus=head_pt,
             note='Tight portrait: shifting cold blue/cyan/white reflections from the 16-slot wall on Unit 4417 head, optic lens & shoulders')
    c3.location = (-0.88, 1.98, 0.88); c3.keyframe_insert('location', frame=1)
    c3.location = (-0.74, 2.04, 0.86); c3.keyframe_insert('location', frame=240)

    cam(sc, sub, 'T2_OBS_CAM_04_CableConnection',
        (0.84, 0.02, 0.70), port_main + V((0.02, 0.14, 0.04)),
        lens=55, fstop=2.0, res=res_16x9, focus=port_main,
        note='Rear close-up: heavy locking bayonet & dark ribbed umbilical integrated into Unit 4417 back, 16-slot rectangular screen ahead')

    film_compositor(sc, 'COMP_T2_Observation', bloom_thresh=1.35, bloom_strength=0.16, bloom_size=0.58,
                    bloom_tint=(0.82, 0.94, 1.0, 1.0), lift=(0.98, 0.99, 1.02, 1.0),
                    gamma=(1.00, 1.00, 1.01, 1.0), gain=(0.98, 1.00, 1.03, 1.0), vignette=0.28)
    sc.camera = c2; sc.frame_set(90)
    print('STAGE T2_ObservationRoom objects:', len(sc.collection.all_objects))
    return sc


# ===========================================================================
# SCENE 2: TRACK 3 — WHOLE COZY ROOM SET AS ONE MODULE + 4-IMAGE PALETTE + EASTER EGGS
# ===========================================================================
def build_t3_simulation_reveal(M):
    sc, sub = stage('T3_SimulationReveal', '#03060B', '#010204', 0.006)
    sc.frame_start = 1; sc.frame_end = 120
    res_16x9 = (1920, 1080)
    sc.render.resolution_x, sc.render.resolution_y = res_16x9
    sc.render.resolution_percentage = 100

    # =====================================================================
    # BAY A (origin 0,0,0): ONE COMPLETE COZY TRACK 3 ROOM SET CONNECTED AS ONE MODULE
    # =====================================================================
    # Endless dark satin testing chamber floor surrounding the glowing cozy room set!
    fb = B('T3_REV_ChamberFloor', 1.0)
    fb.plane(26.0, 26.0, 10, 10, M['BasaltFloor'], T(0.0, 0.0, 0.0))
    fb.done(sub['Set'], wn=False)

    # Room Set Dimensions: 4.60m (W) x 3.80m (D) x 2.60m (H), elevated on a 0.28m module chassis!
    RW, RD, RH = 4.60, 3.80, 2.60
    FZ = 0.28   # interior oak floor surface z
    WT = 0.12   # interior cozy wall thickness

    # 1. STRUCTURAL MODULE BASE + EXPOSED ORCHID-MAGENTA & COBALT PCB SUBFLOOR (Easter Egg #4 — Image 2!)
    sb = B('T3_REV_ModuleBase', 1.0)
    # Dark steel structural cradle plinth + heavy leveling feet
    sb.soap(RW + 0.16, RD + 0.16, 0.11, 0.012, 1, mat=M['DarkSteel'], M=T(0.0, 0.0, 0.055))
    for sx in (-1, 1):
        for sy in (-1, 1):
            sb.cyl(0.075, 0.05, 14, 0.008, M['MutedAlum'], T(sx * (RW * 0.46), sy * (RD * 0.44), 0.0))
    # Matte aluminum flange trims sandwiching the luminous magenta/cobalt PCB subfloor slab!
    sb.box(RW + 0.12, RD + 0.12, 0.018, M['MutedAlum'], T(0.0, 0.0, 0.118))
    sb.box(RW + 0.12, RD + 0.12, 0.018, M['MutedAlum'], T(0.0, 0.0, 0.252))
    # Interior warm blonde-oak plank floor slab on top (flush at FZ = 0.28m)
    sb.box(RW, RD, 0.022, M['T3_BlondeOak'], T(0.0, 0.0, FZ - 0.011))
    sb.done(sub['Set'], wn=False)

    # UV-mapped luminous Magenta & Cobalt PCB Substrate panels wrapping all 4 exposed base edges of the room set!
    pcb_h = 0.118; pcb_z = 0.185
    uv_quad_obj(sub['Set'], 'T3_REV_PCB_Edge_S', RW + 0.08, pcb_h, M['EE_MagentaPCB'], T(0.0, -RD * 0.5 - 0.042, pcb_z))
    uv_quad_obj(sub['Set'], 'T3_REV_PCB_Edge_W', RD + 0.08, pcb_h, M['EE_MagentaPCB'], T(-RW * 0.5 - 0.042, 0.0, pcb_z, rz=-90))
    uv_quad_obj(sub['Set'], 'T3_REV_PCB_Edge_E', RD + 0.08, pcb_h, M['EE_MagentaPCB'], T(+RW * 0.5 + 0.042, 0.0, pcb_z, rz=90))
    uv_quad_obj(sub['Set'], 'T3_REV_PCB_Edge_N', RW + 0.08, pcb_h, M['EE_MagentaPCB'], T(0.0, +RD * 0.5 + 0.042, pcb_z, rz=180))

    # 2. COZY ROOM ARCHITECTURAL WALLS (Sky-Mist Plaster + Emerald-Sage Wainscoting + Raw Steel Studio Shell Outside!)
    #    Open cutaway on South & Front-West edge so Shot 01 & Shot 02 look cleanly into the glowing jewel-box room!
    wb = B('T3_REV_CozyShell', 1.0)
    Wa, Ws, Wg, Tr, Ok = M['T3_SkyPlaster'], M['T3_EmeraldWainscot'], M['T3_EmeraldGroove'], M['T3_IvoryTrim'], M['T3_WarmOak']
    kw = dict(mat_lo=Ws, mat_hi=Wa, zsplit=FZ + 1.02)

    # NORTH WALL (y = +RD/2): 6-pane wooden window, deep honey-oak sill, flowing blush-ivory curtains & golden fairy lights!
    win_x0, win_x1 = -0.75, 0.95
    win_z0, win_z1 = FZ + 0.88, FZ + 2.12
    wxc = 0.5 * (win_x0 + win_x1); wzc = 0.5 * (win_z0 + win_z1)
    ww_ = win_x1 - win_x0; wh_ = win_z1 - win_z0
    yn_in = RD * 0.5 - WT
    wall(wb, 'x', RD * 0.5 - WT * 0.5, -RW * 0.5, RW * 0.5, FZ, FZ + RH, WT, [(win_x0, win_x1, win_z0, win_z1)], **kw)
    # Exterior dark-steel soundstage skin behind North wall (with matching window opening so pastel twilight sky shines through!)
    wall(wb, 'x', RD * 0.5 + 0.02, -RW * 0.5 - 0.04, RW * 0.5 + 0.04, FZ - 0.04, FZ + RH + 0.04, 0.04,
         [(win_x0, win_x1, win_z0, win_z1)], mat_hi=M['DarkSteel'])
    # Wainscot grooves, baseboard, chair rail, crown molding
    wb.soap(RW - WT, 0.024, 0.12, 0.004, 1, mat=Tr, M=T(0.0, yn_in - 0.012, FZ + 0.06))
    for xa, xb in ((-RW * 0.5 + WT, win_x0 - 0.05), (win_x1 + 0.05, RW * 0.5 - WT)):
        wb.soap(xb - xa, 0.030, 0.048, 0.005, 1, mat=Tr, M=T(0.5 * (xa + xb), yn_in - 0.015, FZ + 1.02))
    for bx in range(-210, 215, 22):
        bxm = bx * cm
        if win_x0 - 0.04 <= bxm <= win_x1 + 0.04:
            # Keep beadboard grooves cleanly BELOW the oak windowsill!
            wb.box(0.008, 0.005, 0.70, Wg, T(bxm, yn_in - 0.003, FZ + 0.47))
        else:
            wb.box(0.008, 0.005, 0.84, Wg, T(bxm, yn_in - 0.003, FZ + 0.54))
    wb.soap(RW - WT, 0.06, 0.075, 0.008, 1, mat=Tr, M=T(0.0, yn_in - 0.03, FZ + RH - 0.038))
    # Wooden 6-pane sash window + wide warm oak windowsill + brass rod & flowing blush-ivory linen curtains
    wb.box(ww_, 0.008, wh_, mats.get('Glass'), T(wxc, RD * 0.5 - WT * 0.5, wzc))
    for w_, h_, x_, z_ in ((ww_ + 0.14, 0.068, wxc, win_z1 + 0.034), (0.068, wh_ + 0.07, win_x0 - 0.034, wzc), (0.068, wh_ + 0.07, win_x1 + 0.034, wzc)):
        wb.soap(w_, 0.028, h_, 0.004, 1, mat=Tr, M=T(x_, yn_in - 0.014, z_))
    for w_, h_, x_, z_ in ((ww_, 0.038, wxc, win_z0 + 0.019), (ww_, 0.038, wxc, win_z1 - 0.019),
                           (0.038, wh_, win_x0 + 0.019, wzc), (0.038, wh_, win_x1 - 0.019, wzc),
                           (ww_, 0.024, wxc, wzc + 0.06), (0.022, wh_, win_x0 + ww_ / 3, wzc), (0.022, wh_, win_x0 + 2 * ww_ / 3, wzc)):
        wb.soap(w_, 0.044, h_, 0.003, 1, mat=Tr, M=T(x_, RD * 0.5 - WT * 0.5, z_))
    wb.soap(ww_ + 0.22, 0.28, 0.036, 0.007, 1, mat=Ok, M=T(wxc, yn_in - 0.115, win_z0 - 0.018))
    # Brass curtain rod + blush-ivory sheer curtains flanking OUTSIDE the 5 daisy pots + golden fairy lights!
    rod_z = win_z1 + 0.14; rod_y = yn_in - 0.11
    wb.cyl(0.011, ww_ + 0.72, 10, 0.002, mats.get('Brass'), T(wxc - ww_ * 0.5 - 0.36, rod_y, rod_z, ry=90))
    for sx in (-1, 1):
        wb.sphere(0.022, 10, 6, mats.get('Brass'), T(wxc + sx * (ww_ * 0.5 + 0.36), rod_y, rod_z))
        wb.curtain(0.50, rod_z - FZ - 0.10, folds=6, depth=0.040, nx=24, nz=18, tie_y=0.40,
                   tie_pull=(0.44 * sx), mat=M['T3_BlushCurtain'],
                   M=T(wxc + sx * (ww_ * 0.5 + 0.14), rod_y - 0.01, FZ + 0.10))
    fl_pts = [(wxc - ww_ * 0.5 - 0.14 + (ww_ + 0.28) * i / 12, rod_y - 0.025,
               rod_z - 0.03 - 0.14 * sin(pi * i / 12)) for i in range(13)]
    wb.tube(fl_pts, 0.0018, 4, mat=mats.get('Brass'))
    for p_ in fl_pts[1:-1]:
        wb.sphere(0.011, 8, 5, mats.get('FairyBulb'), T(*p_))

    # Lightbox housing outside window (pastel dusk sky UV-mapped cleanly facing -Y into the room!)
    wb.box(ww_ + 0.70, 0.06, wh_ + 0.50, M['DarkSteel'], T(wxc, RD * 0.5 + 0.38, wzc))
    wb.done(sub['Set'], wn=False)
    uv_quad_obj(sub['Set'], 'T3_REV_PastelSkyBackdrop', ww_ + 0.64, wh_ + 0.44, M['T3_PastelSky'],
                T(wxc, RD * 0.5 + 0.32, wzc))

    wb = B('T3_REV_CozyShell_EW', 1.0)

    # EAST WALL (x = +RW/2, behind the cozy writing desk): full Sky-Mist + Emerald wainscot + steel outer backplate
    xe_in = RW * 0.5 - WT
    wall(wb, 'y', RW * 0.5 - WT * 0.5, -RD * 0.5, RD * 0.5, FZ, FZ + RH, WT, **kw)
    wb.box(0.04, RD + 0.08, RH + 0.08, M['DarkSteel'], T(RW * 0.5 + 0.02, 0.0, FZ + RH * 0.5))
    wb.soap(0.024, RD - WT, 0.12, 0.004, 1, mat=Tr, M=T(xe_in - 0.012, 0.0, FZ + 0.06))
    wb.soap(0.030, RD - WT, 0.048, 0.005, 1, mat=Tr, M=T(xe_in - 0.015, 0.0, FZ + 1.02))
    wb.soap(0.06, RD - WT, 0.075, 0.008, 1, mat=Tr, M=T(xe_in - 0.03, 0.0, FZ + RH - 0.038))
    for by in range(-175, 180, 22):
        wb.box(0.005, 0.008, 0.84, Wg, T(xe_in - 0.003, by * cm, FZ + 0.54))

    # WEST WALL (x = -RW/2): Full cozy interior wall from North corner y = +1.90m down to cutaway front edge y = -0.85m!
    # Includes raw matte-steel exterior studio frame & vertical cutaway edge cap (HERO SUBJECT FOR SHOT 01!)
    xw_in = -RW * 0.5 + WT
    cut_y0 = -0.85
    wall(wb, 'y', -RW * 0.5 + WT * 0.5, cut_y0, RD * 0.5, FZ, FZ + RH, WT, **kw)
    wb.box(0.045, RD * 0.5 - cut_y0 + 0.06, RH + 0.08, M['DarkSteel'], T(-RW * 0.5 - 0.022, 0.5 * (cut_y0 + RD * 0.5), FZ + RH * 0.5))
    # Raw machined aluminum & dark-steel cutaway edge channel sealing the front of West Wall
    wb.soap(WT + 0.06, 0.036, RH + 0.04, 0.005, 1, mat=M['DarkSteel'], M=T(-RW * 0.5 + WT * 0.5, cut_y0 - 0.018, FZ + RH * 0.5))
    wb.box(0.016, 0.040, RH, M['MutedAlum'], T(-RW * 0.5 - 0.018, cut_y0 - 0.018, FZ + RH * 0.5))
    # Wainscot trim on West interior
    wb.soap(0.024, RD * 0.5 - cut_y0 - WT, 0.12, 0.004, 1, mat=Tr, M=T(xw_in + 0.012, 0.5 * (cut_y0 + RD * 0.5 - WT), FZ + 0.06))
    wb.soap(0.030, RD * 0.5 - cut_y0 - WT, 0.048, 0.005, 1, mat=Tr, M=T(xw_in + 0.015, 0.5 * (cut_y0 + RD * 0.5 - WT), FZ + 1.02))
    for by in range(-75, 175, 22):
        wb.box(0.005, 0.008, 0.84, Wg, T(xw_in + 0.003, by * cm, FZ + 0.54))
    # Top steel studio-box perimeter rail framing the open cutaway roof of the room set!
    for x0, y0, w_, d_ in ((0.0, RD * 0.5, RW + 0.12, 0.09), (RW * 0.5, 0.0, 0.09, RD + 0.12),
                           (-RW * 0.5, 0.5 * (cut_y0 + RD * 0.5), 0.09, RD * 0.5 - cut_y0 + 0.10)):
        wb.soap(w_, d_, 0.075, 0.006, 1, mat=M['DarkSteel'], M=T(x0, y0, FZ + RH + 0.038))
    wb.done(sub['Set'], wn=False)

    # 3. COZY DETAILED INTERIOR FURNISHING (ZERO INDIVIDUAL PROP WIRES — 100% WARM, COZY, PURPOSEFUL!)
    # --- 3a. Honey-Oak Cozy Writing Desk + Dovecote Laptop + Unit 4417 Typing + 2 Pastel Mugs + 34 Gold Stars ---
    desk_x, desk_y = 1.62, 0.15
    _, dmp = place('T3_PRP_CozyDesk', sub['Props'], T(desk_x, desk_y, FZ, rz=-90), own_data=True)
    swap_materials(dmp.values(), {
        'T3_MAT_TealCloth': M['T3_EmeraldWainscot'],
        'T3_MAT_GlazeSage': M['T3_GlazeCobalt'],
        'T3_MAT_HoneyOak': M['T3_WarmOak'],
    })
    # Unit 4417 seated tenderly on its school chair typing at Dovecote
    place('T0_PRP_Chair', sub['Props'], T(desk_x - 0.52, desk_y, FZ, rz=90), age=2)
    rb_t3 = V((desk_x - 0.58, desk_y, FZ + SEAT))
    place_hero_robot(sc, sub, rb_t3, rz_deg=90.0, age=2, cursor={'soft': 0.92, 'gaze_R': 0.22}, heat=0.25, mode='type')

    # Vintage clamshell laptop displaying our crisp ee_dovecote_letter.png texture!
    M_lap = T(desk_x + 0.01, desk_y, FZ + 0.656, rz=-90)
    _, lmp = place('T0_PRP_Laptop', sub['Props'], M_lap, own_data=True)
    pose(lmp['Laptop_Rig'], {'lid': (102, 0, 0)})
    lidob = lmp['Laptop_Lid']; lidob['on'] = 1.0
    for si, m_ in enumerate(lidob.data.materials):
        if m_ and 'ScreenBoot' in m_.name:
            lidob.data.materials[si] = mats.get('DovecoteScreen')
    # Crisp UV-mapped Dovecote letter overlay parented flush to inner laptop lid facing Unit 4417!
    dv_ob = uv_quad_obj(sub['UI'], 'T3_REV_DovecoteDisplay', 0.264, 0.192, M['EE_Dovecote'], T())
    dv_ob.parent = lidob
    dv_ob.matrix_basis = T(0.0, -0.116, 0.0024, rx=90)

    # Two cute handmade stoneware mugs in Sakura Pink & Mint Pistachio!
    cup_a = place_obj('Dressing_Cup_A', sub['Props'], T(desk_x - 0.10, desk_y - 0.34, FZ + 0.64, rz=35), age=2)
    swap_materials([cup_a], {'T3_MAT_Ceramic': M['T3_GlazeSakura']})
    cup_b = place_obj('Dressing_Cup_B', sub['Props'], T(desk_x - 0.12, desk_y + 0.36, FZ + 0.64, rz=148), age=2)
    swap_materials([cup_b], {'T3_MAT_GlazeRose': M['T3_GlazeMint']})

    # Fresh white daisy inside glass bud vase on desk + 34 tiny gold foil stars (34% Easter egg!)
    place('T0_PRP_Flower', sub['Props'], T(desk_x + 0.20, desk_y - 0.34, FZ + 0.67, rx=6, ry=-8, rz=40), skip=('broken',))
    rng_s = random.Random(34)
    for i in range(34):
        place('T0_PRP_GoldStar', sub['Props'],
              T(desk_x - 0.32 + rng_s.uniform(-0.005, 0.005), desk_y - 0.56 + i * 0.034, FZ + 0.6408, rz=rng_s.uniform(0, 72)), age=2)

    # EASTER EGG #3 (Image 3): Emerald-green PCB keepsake ('UNIT-4417 EvBoard v2.0') propped proudly on a mini oak stand facing into the room!
    ev_x, ev_y, ev_z = desk_x + 0.12, desk_y - 0.48, FZ + 0.64
    ev_rz = 122  # local -Y faces (-X, -Y) straight toward the cozy room & camera!
    evb = B('T3_REV_EE_EvBoardStand', 1.0)
    evb.soap(0.18, 0.028, 0.018, 0.003, 1, mat=M['T3_WarmOak'], M=T(ev_x, ev_y, ev_z + 0.009, rz=ev_rz))
    evb.soap(0.175, 0.005, 0.122, 0.0015, 1, mat=M['T3_GlazeEmerald'], M=T(ev_x, ev_y, ev_z + 0.078, rx=-14, rz=ev_rz))
    evb.done(sub['Props'], wn=False)
    uv_quad_obj(sub['Props'], 'T3_REV_EE_EvBoardFace', 0.172, 0.119, M['EE_PcbEvBoard'],
                T(ev_x, ev_y, ev_z + 0.078, rx=-14, rz=ev_rz) @ T(0.0, -0.0035, 0.0))

    # Handmade GOOD JOB! pennant hung warmly above desk on East wall
    _, bmp = place('T0_PRP_Banner', sub['Props'], T(xe_in - 0.02, desk_y, FZ + 2.02, rz=-90), own_data=True)
    bmp['Banner'].data.shape_keys.animation_data_clear()
    for k in bmp['Banner'].data.shape_keys.key_blocks[1:]: k.value = 0.0

    # --- 3b. FIVE PASTEL-PALETTE DAISY POTS ON THE WINDOWSILL (ZERO WIRES!) ---
    pot_mats = [M['T3_GlazeSakura'], M['T3_GlazeEmerald'], M['T3_GlazeCobalt'], M['T3_GlazeMint'], M['T3_GlazeOrchid']]
    orig_pot_mats = ['T3_MAT_Terracotta', 'T3_MAT_Ceramic', 'T3_MAT_GlazeSage', 'T3_MAT_GlazeButter', 'T3_MAT_GlazeBlue']
    rng_p = random.Random(1204)
    for i in range(5):
        px_ = -0.52 + i * 0.31
        tin = place_obj(f'Dressing_Tin_{i + 1}', sub['Props'], T(px_, yn_in - 0.11, win_z0, rz=rng_p.uniform(0, 120)), age=2)
        swap_materials([tin], {orig_pot_mats[i]: pot_mats[i]})
        place('T0_PRP_Flower', sub['Props'],
              T(px_, yn_in - 0.11, win_z0 + 0.092, rx=rng_p.uniform(-32, -22), ry=rng_p.uniform(-10, 10), rz=rng_p.uniform(-20, 20)),
              skip=('broken',))

    # --- 3c. COZY SITTING CORNER: Periwinkle Armchair + Blush Throw + Mint Cushion + Cobalt Halftone Floral Rug! ---
    # Custom woven Cobalt-Halftone Floral Rug (Easter Egg #1 woven right into the room center!)
    rb = B('T3_REV_HalftoneRug', 1.0)
    rb.soap(1.96, 1.56, 0.014, 0.006, 1, mat=M['T3_IvoryTrim'], M=T(0.10, -0.35, FZ + 0.007, rz=3))
    for sx in (-1, 1):
        for ty in range(-70, 74, 9):
            rb.soap(0.07, 0.015, 0.005, 0.002, 1, mat=M['T3_BlushKnit'], M=T(0.10 + sx * 1.01, -0.35 + ty * cm, FZ + 0.004, rz=3))
    rb.done(sub['Props'], wn=False)
    uv_quad_obj(sub['Props'], 'T3_REV_HalftoneRugArt', 1.84, 1.44, M['EE_HalftoneRug'],
                T(0.10, -0.35, FZ + 0.015, rx=-90, rz=3))

    # Cozy Mid-Century Armchair restyled in Periwinkle Linen, Blush Knit Throw & Mint Pillow!
    _, amp = place('T3_PRP_AdultChair', sub['Props'], T(-0.18, -0.68, FZ, rz=142), own_data=True)
    swap_materials(amp.values(), {
        'T3_MAT_TealCloth': M['T3_PeriwinkleLinen'],
        'T3_MAT_KnitRose': M['T3_BlushKnit'],
        'T3_MAT_KnitCream': M['T3_MintCushion'],
        'T3_MAT_HoneyOak': M['T3_WarmOak'],
    })
    # Cozy wooden bookcase along North-East / East-South corner brimming with colorful books & fairy lights!
    _, bkmp = place('T3_PRP_Bookcase', sub['Props'], T(1.52, -1.42, FZ, rz=-135), own_data=True)
    swap_materials(bkmp.values(), {
        'T3_MAT_BookNavy': M['T3_GlazeCobalt'],
        'T3_MAT_BookTerra': M['T3_GlazeSakura'],
        'T3_MAT_BookTeal': M['T3_GlazeEmerald'],
        'T3_MAT_BookOchre': M['T3_GlazeOrchid'],
        'T3_MAT_HoneyOak': M['T3_WarmOak'],
    })
    # Side table, warm Akari floor lantern, wicker basket & lush potted plant
    place_obj('Dressing_SideTable', sub['Props'], T(-0.82, -0.88, FZ, rz=22))
    place_obj('Dressing_FloorLantern', sub['Props'], T(0.68, -1.45, FZ, rz=15))
    bask = place_obj('Dressing_Basket', sub['Props'], T(-1.62, 1.32, FZ, rz=-24))
    swap_materials([bask], {'T3_MAT_KnitRose': M['T3_BlushKnit'], 'T3_MAT_KnitCream': M['T3_MintCushion']})
    place_obj('Dressing_CornerPlant', sub['Props'], T(1.78, 1.38, FZ, rz=35))

    # --- 3d. FRAMED PURPOSEFUL EASTER EGG WALL ART (Images 1 & 4 + Clock 4:17 + Track 1 Smiley!) ---
    def hang_framed_art(name, pos_xyz, rot_z, art_w, art_h, mat_art):
        frb = B(name + '_Frame', 1.0)
        fw = 0.026
        for w_, h_, x_, z_ in ((art_w + fw * 2, fw, 0, art_h * 0.5 + fw * 0.5),
                               (art_w + fw * 2, fw, 0, -art_h * 0.5 - fw * 0.5),
                               (fw, art_h, -art_w * 0.5 - fw * 0.5, 0),
                               (fw, art_h, art_w * 0.5 + fw * 0.5, 0)):
            frb.soap(w_, 0.024, h_, 0.004, 1, mat=M['T3_WarmOak'], M=T(x_, 0.0, z_))
        frb.box(art_w, 0.006, art_h, M['T3_IvoryTrim'], T(0.0, 0.006, 0.0))
        ob_fr = frb.done(sub['Props'], wn=False)
        ob_fr.matrix_world = T(*pos_xyz, rz=rot_z)
        uv_quad_obj(sub['Props'], name + '_Art', art_w, art_h, mat_art, T(*pos_xyz, rz=rot_z) @ T(0.0, -0.005, 0.0))

    # Easter Egg #1: Large framed Botanical-Circuit Watercolor Print (Image 1!) on West Wall facing +X cleanly INTO the room!
    hang_framed_art('T3_REV_EE_FloralCircuitPrint', (xw_in + 0.022, 0.35, FZ + 1.58), 90, 0.54, 0.72, M['EE_FloralCircuit'])
    # Easter Egg #2: Framed Cobalt Halftone Flower Bouquet Print (Image 4!) on North Wall left of window!
    hang_framed_art('T3_REV_EE_HalftoneBouquetPrint', (-1.52, yn_in - 0.02, FZ + 1.58), 0, 0.56, 0.56, M['EE_HalftonePrint'])
    # Track 1 Red-Eyed Smiley framed keepsake on East Wall + Clock stopped at 4:17 beside window!
    place_obj('Dressing_Frame', sub['Props'], T(xe_in - 0.02, 1.32, FZ + 1.54, rz=-90))
    place_obj('Dressing_FrameSmiley', sub['Props'], T(xe_in - 0.023, 1.32, FZ + 1.54, rz=-90))
    # Custom Clock permanently stopped at 4:17 (4417 Easter egg!) on North Wall right of window
    ckb = B('T3_REV_EE_Clock417', 1.0)
    ckb.lathe([(0, 0), (0.14, 0), (0.14, 0.032), (0.125, 0.036), (0.125, 0.02), (0, 0.02)], 24, M['T3_WarmOak'], T(0, 0, 0, rx=90))
    ckb.cyl(0.122, 0.004, 24, 0.001, M['T3_IvoryTrim'], T(0, -0.022, 0, rx=90))
    for k in range(12):
        a = 2 * pi * k / 12
        ckb.sphere(0.005 if k % 3 == 0 else 0.003, 6, 4, M['T3_GlazeCobalt'], T(0.098 * sin(a), -0.026, 0.098 * cos(a)))
    # Hour hand at ~4:17 (128.5 deg clockwise), minute hand at 17 min (102 deg clockwise)
    ckb.box(0.008, 0.004, 0.064, M['DarkSteel'], T(0.024, -0.029, -0.020, ry=-128.5))
    ckb.box(0.006, 0.004, 0.092, M['T3_GlazeSakura'], T(0.044, -0.031, -0.010, ry=-102.0))
    ck_ob = ckb.done(sub['Props'], wn=False)
    ck_ob.matrix_world = T(1.54, yn_in - 0.02, FZ + 1.66)

    # 4. WHOLE-ROOM EXTERIOR UMBILICAL BULKHEAD & ONE MASSIVE ROOM CABLE (Hero Anchor for Shot 01 & Shot 02!)
    # Bolted onto the exterior cutaway base-wall corner of the ENTIRE Track 3 cozy room set!
    dock_x = -RW * 0.5 - 0.06   # -2.36m exterior West shell
    dock_y = cut_y0 + 0.14      # -0.71m right near cutaway edge so warm interior & cold shell meet in Shot 01!
    dock_z = 0.24               # straddles the magenta/cobalt PCB subfloor seam & dark-steel wall base!
    db = B('T3_REV_WholeRoomDock', 1.0)
    # Heavy machined dark-steel exterior docking bulkhead bolted straight onto the room-set chassis
    db.soap(0.18, 0.44, 0.34, 0.016, 1, mat=M['DarkSteel'], M=T(dock_x - 0.06, dock_y, dock_z + 0.05))
    db.soap(0.04, 0.40, 0.30, 0.008, 1, mat=M['MutedAlum'], M=T(dock_x - 0.15, dock_y, dock_z + 0.05))
    # 4 heavy corner hex anchor bolts + subtle pinpoint diagnostic status diodes (amber & red)
    for sy in (-0.16, 0.16):
        for sz in (-0.11, 0.11):
            db.cyl(0.012, 0.03, 6, 0.002, M['DarkSteel'], T(dock_x - 0.175, dock_y + sy, dock_z + 0.05 + sz, ry=90))
    db.sphere(0.008, 8, 6, M['PinRed'], T(dock_x - 0.172, dock_y - 0.13, dock_z + 0.15))
    db.sphere(0.008, 8, 6, M['PinAmber'], T(dock_x - 0.172, dock_y - 0.08, dock_z + 0.15))
    db.sphere(0.007, 8, 6, M['PinCyan'], T(dock_x - 0.172, dock_y - 0.03, dock_z + 0.15))
    db.done(sub['Props'], wn=False)

    # ONE MASSIVE HEAVY-GAUGE RIBBED UMBILICAL TRUNK emerging from the ENTIRE ROOM SET -> sweeping into darkness!
    build_heavy_cable(
        'T3_REV_WholeRoom_MainTrunk', sub['Props'], [
            (dock_x - 0.16, dock_y + 0.04, dock_z + 0.02),
            (dock_x - 0.48, dock_y + 0.02, dock_z - 0.01),
            (dock_x - 0.95, dock_y - 0.14, 0.052),
            (dock_x - 1.65, dock_y - 0.65, 0.052),
            (dock_x - 2.65, dock_y - 1.65, 0.052),
            (dock_x - 4.40, dock_y - 3.60, 0.052),
            (dock_x - 6.80, dock_y - 6.20, 0.052),
        ],
        r=0.048, mat_jacket=M['HeavyCable'], mat_collar=M['DarkSteel'],
        mat_alum=M['MutedAlum'], mat_led=M['PinAmber'], collar_start=True, floor_clamps=True, fillet_r=0.28, clamp_step=0.95,
    )
    # Companion strapped signal/power umbilical exiting right beside the main room trunk (same hardware family as Track 2!)
    build_heavy_cable(
        'T3_REV_WholeRoom_AuxTrunk', sub['Props'], [
            (dock_x - 0.16, dock_y - 0.10, dock_z - 0.02),
            (dock_x - 0.46, dock_y - 0.14, dock_z - 0.05),
            (dock_x - 0.92, dock_y - 0.34, 0.026),
            (dock_x - 1.58, dock_y - 0.86, 0.026),
            (dock_x - 2.55, dock_y - 1.85, 0.026),
            (dock_x - 4.25, dock_y - 3.80, 0.026),
            (dock_x - 6.60, dock_y - 6.40, 0.026),
        ],
        r=0.024, mat_jacket=M['HeavyCable'], mat_collar=M['DarkSteel'],
        mat_alum=M['MutedAlum'], collar_start=True, floor_clamps=True, fillet_r=0.24, clamp_step=0.95,
    )

    # 5. OVERHEAD EXPERIMENTAL SOUNDSTAGE GANTRY & SILENT SURVEILLANCE CAMERAS (wide legs clear of Shot 02 sightlines!)
    tb = B('T3_REV_OverheadGantry', 1.0)
    tz = FZ + RH + 0.72  # z = 3.60m cleanly above the glowing cozy room box!
    for sy in (-2.45, 2.45):
        tb.soap(8.4, 0.10, 0.10, 0.008, 1, mat=M['DarkSteel'], M=T(0.0, sy, tz))
        tb.box(8.35, 0.016, 0.020, M['MutedAlum'], T(0.0, sy - 0.052, tz))
    for sx in (-4.15, 4.15):
        tb.soap(0.10, 5.0, 0.10, 0.008, 1, mat=M['DarkSteel'], M=T(sx, 0.0, tz))
        for sy in (-2.45, 2.45):
            tb.soap(0.10, 0.10, tz + 0.8, 0.008, 1, mat=M['DarkSteel'], M=T(sx, sy, 0.5 * (tz + 0.8)))
    for p_cam, p_aim in [
        ((-1.65, -2.45, tz - 0.24), (1.35, 0.15, FZ + 0.90)),
        ((0.40,  -2.45, tz - 0.24), (0.05, 1.65, FZ + 1.05)),
        ((2.20,  -2.45, tz - 0.24), (-0.18, -0.68, FZ + 0.72)),
    ]:
        M_c = look_at(p_cam, p_aim)
        tb.cyl(0.018, 0.24, 8, 0.003, M['MutedAlum'], T(*p_cam))
        tb.soap(0.10, 0.10, 0.24, 0.012, 1, mat=M['DarkSteel'], M=M_c)
        tb.cyl(0.036, 0.045, 14, 0.004, M['DarkGlass'], M_c @ T(0, 0, -0.125))
        tb.sphere(0.009, 8, 4, M['PinRed'], M_c @ T(0.034, 0.034, -0.12))
    tb.done(sub['Props'], wn=False)

    # --- BAY A LIGHTING: WARM COZY JEWEL-BOX INTERIOR vs COLD DARK EXPERIMENTAL EXTERIOR! ---
    # Interior cozy practical warmth (2600K desk lamp, Akari floor lantern, soft lavender-pink twilight window glow!)
    light('T3_REV_LGT_DeskLamp', sub['Lights'], 'POINT', 64, T(desk_x + 0.16, desk_y + 0.46, FZ + 0.96), K=2600, size=0.14)
    light('T3_REV_LGT_FloorLantern', sub['Lights'], 'POINT', 56, T(0.68, -1.45, FZ + 0.44), K=2550, size=0.18)
    light('T3_REV_LGT_CeilingWarm', sub['Lights'], 'AREA', 55, look_at((0.05, 0.10, FZ + 2.45), (0.05, 0.10, FZ)),
          color=hexc('#FFE4BE'), size=1.8)
    # Soft periwinkle-sakura dusk glow streaming gently through the cozy window onto the 5 pastel daisy pots & rug!
    w_lgt = light('T3_REV_LGT_PastelWindow', sub['Lights'], 'AREA', 95,
                  look_at((wxc, RD * 0.5 + 0.18, wzc + 0.15), (wxc, -0.25, FZ + 0.55)), color=hexc('#C6B4FA'), size=1.5)
    w_lgt.data.spread = rad(82); w_lgt.visible_camera = False; w_lgt.visible_glossy = False

    # Exterior cold-blue technical rim lighting carving the room's cutaway steel bulkhead, magenta/cobalt PCB subfloor,
    # massive dark umbilical trunk, and overhead camera truss out of obsidian darkness!
    light('T3_REV_LGT_DockRim', sub['Lights'], 'SPOT', 340,
          look_at((dock_x - 1.55, dock_y - 1.95, 1.35), (dock_x - 0.25, dock_y - 0.12, dock_z + 0.02)),
          color=hexc('#6AC0F2'), size=0.26, spot=48, blend=0.72)
    light('T3_REV_LGT_TrunkGraze', sub['Lights'], 'SPOT', 520,
          look_at((-1.9, -4.9, 2.15), (-4.1, -2.2, 0.08)), color=hexc('#5AB0E8'), size=0.40, spot=60, blend=0.78)
    light('T3_REV_LGT_GantryRim', sub['Lights'], 'AREA', 190,
          look_at((-2.5, -5.2, 4.1), (0.0, 0.0, 3.45)), color=hexc('#6EB0E4'), size=2.4)

    haze_box(sub['FX'], 'T3_REV_FX_HazeBayA', (-7.5, -7.5, 0.0), (5.5, 4.5, 4.8), density=0.0020, color='#78B2DC', aniso=0.55)

    # =====================================================================
    # BAY B (x = +35.0m): CONTROL ROOM REALIZATION (SAME 50% SMALLER 16-SLOT RECTANGULAR WALL!)
    # =====================================================================
    BX = 35.0
    build_observation_shell(sub['Set'], 'T3_REV_Ctrl', BX, M, include_trench=True)

    scr_y = 2.75
    scr_w, scr_h, scr_cz = 4.40, 2.48, 1.68
    build_rectangular_wall_screen(
        sub['Props'], 'T3_REV_WallScreen',
        center_xyz=(BX, scr_y, scr_cz), w=scr_w, h=scr_h,
        mat_screen=M['WallScreenT3'], mat_frame=M['DarkSteel'], mat_alum=M['MutedAlum'],
    )

    # Minimalist dark control console desk & two silent silhouette chairs facing the 16-slot rectangular display wall
    cb = B('T3_REV_CtrlConsole', 1.0)
    cb.soap(2.45, 0.56, 0.042, 0.008, 1, mat=M['DarkSteel'], M=T(BX, -0.62, 0.72))
    cb.box(2.40, 0.014, 0.014, M['MutedAlum'], T(BX, -0.90, 0.72))
    for sx in (-1.08, 1.08):
        cb.soap(0.075, 0.50, 0.70, 0.010, 1, mat=M['DarkSteel'], M=T(BX + sx, -0.62, 0.35))
    for sx in (-0.64, 0.64):
        cb.soap(0.60, 0.32, 0.016, 0.004, 1, mat=M['DarkGlass'], M=T(BX + sx, -0.60, 0.746, rx=-6))
        cb.sphere(0.006, 8, 4, M['PinRed'], T(BX + sx + 0.24, -0.48, 0.754))
    for sx in (-0.66, 0.66):
        cb.cyl(0.22, 0.024, 18, 0.005, M['DarkSteel'], T(BX + sx, -1.24, 0.0))
        cb.cyl(0.030, 0.42, 12, 0.004, M['MutedAlum'], T(BX + sx, -1.24, 0.02))
        cb.soap(0.44, 0.42, 0.048, 0.016, 2, mat=M['DarkSteel'], M=T(BX + sx, -1.24, 0.44))
        cb.soap(0.44, 0.052, 0.50, 0.018, 2, mat=M['DarkSteel'], M=T(BX + sx, -1.42, 0.72, rx=-8))
    cb.done(sub['Props'], wn=False)

    # Massive whole-room incoming trunk cable sweeping straight down the control room trench into the wall bulkhead!
    build_heavy_cable(
        'T3_REV_CtrlMainTrunk', sub['Props'],
        [(BX - 0.04, -5.8, 0.046), (BX - 0.04, -2.5, 0.046), (BX - 0.04, 0.4, 0.046), (BX - 0.04, 2.55, 0.046), (BX - 0.04, 2.70, 0.36)],
        r=0.046, mat_jacket=M['HeavyCable'], mat_collar=M['DarkSteel'],
        mat_alum=M['MutedAlum'], collar_start=False, floor_clamps=True, fillet_r=0.18, clamp_step=0.90,
    )
    build_heavy_cable(
        'T3_REV_CtrlAuxTrunk', sub['Props'],
        [(BX + 0.14, -5.8, 0.024), (BX + 0.14, -2.5, 0.024), (BX + 0.14, 0.4, 0.024), (BX + 0.14, 2.55, 0.024), (BX + 0.14, 2.70, 0.34)],
        r=0.024, mat_jacket=M['HeavyCable'], mat_collar=M['DarkSteel'],
        mat_alum=M['MutedAlum'], collar_start=False, floor_clamps=True, fillet_r=0.16, clamp_step=0.90,
    )

    for lname, pos, aim, col_hex, en in (
        ('T3_REV_LGT_WallL', (BX - 1.35, scr_y - 0.12, 1.90), (BX, -0.5, 0.65), '#D8A264', 95),
        ('T3_REV_LGT_WallC', (BX,        scr_y - 0.12, 1.75), (BX, -0.7, 0.60), '#62B8E8', 135),
        ('T3_REV_LGT_WallR', (BX + 1.35, scr_y - 0.12, 1.85), (BX, -0.5, 0.65), '#508EC8', 100),
    ):
        lg = light(lname, sub['Lights'], 'AREA', en, look_at(pos, aim), color=hexc(col_hex), size=1.5)
        lg.data.shape = 'RECTANGLE'; lg.data.size_y = 1.1; lg.data.spread = rad(108); lg.visible_camera = False

    light('T3_REV_LGT_CtrlCableRim', sub['Lights'], 'SPOT', 150,
          look_at((BX + 2.2, -3.1, 2.1), (BX, -1.1, 0.18)), color=hexc('#6EB2E0'), size=0.22, spot=52, blend=0.75)
    haze_box(sub['FX'], 'T3_REV_FX_HazeBayB', (BX - 6.5, -5.8, 0.0), (BX + 6.5, 3.8, 4.8), density=0.0022, color='#66A8D4', aniso=0.55)

    # =====================================================================
    # CAMERAS: EXACT 3 FINAL REVEAL SHOTS + COZY INTERIOR & CCTV SOURCE CAMS
    # =====================================================================
    # 1. SHOT 01 — THE CONNECTION: Isolated close-up on the cutaway exterior seam & bulkhead of the WHOLE Track 3 cozy room set!
    #    Warm pastel cozy room glimpsed right -> raw steel shell & orchid-magenta/cobalt PCB subfloor -> ONE massive dark umbilical cable into blackness!
    s1_start = (-3.65, -2.25, 0.72)
    s1_end   = (-4.05, -2.55, 0.64)
    s1_aim   = (-2.28, -0.72, 0.42)
    c_s1 = cam(sc, sub, 'T3_REV_SHOT_01_Connection', s1_end, s1_aim,
               lens=58, fstop=2.0, res=res_16x9, focus=(dock_x - 0.15, dock_y, dock_z + 0.04),
               note='Shot 01 — The Connection: close-up of Track 3 cozy room cutaway edge, magenta/cobalt PCB subfloor & massive room umbilical into darkness')
    c_s1.matrix_world = look_at(s1_start, (-2.12, -0.60, 0.56))
    c_s1.keyframe_insert('location', frame=1); c_s1.keyframe_insert('rotation_euler', frame=1)
    c_s1.matrix_world = look_at(s1_end, s1_aim)
    c_s1.keyframe_insert('location', frame=96); c_s1.keyframe_insert('rotation_euler', frame=96)
    c_s1.keyframe_insert('location', frame=120); c_s1.keyframe_insert('rotation_euler', frame=120)

    # 2. SHOT 02 — THE BIGGER PICTURE: Wide reveal of the ENTIRE glowing colorful cozy Track 3 room set as ONE module
    #    connected via its massive exterior umbilical cable to the pitch-black testing bay under overhead surveillance trusses!
    s2_start = (-4.85, -5.65, 2.05)
    s2_end   = (-5.55, -6.35, 2.25)
    s2_aim   = (-0.35, -0.15, 1.15)
    c_s2 = cam(sc, sub, 'T3_REV_SHOT_02_BiggerPicture', s2_end, s2_aim,
               lens=28, fstop=2.8, res=res_16x9, focus=(-1.6, -0.6, 0.95),
               note='Shot 02 — The Bigger Picture: entire glowing colorful Track 3 cozy room set wired as ONE module into a vast dark experimental chamber')
    c_s2.matrix_world = look_at(s2_start, s2_aim)
    c_s2.keyframe_insert('location', frame=1); c_s2.keyframe_insert('rotation_euler', frame=1)
    c_s2.matrix_world = look_at(s2_end, s2_aim)
    c_s2.keyframe_insert('location', frame=96); c_s2.keyframe_insert('rotation_euler', frame=96)
    c_s2.keyframe_insert('location', frame=120); c_s2.keyframe_insert('rotation_euler', frame=120)

    # 3. SHOT 03 — THE REALIZATION: Track 2's 50%-smaller rectangular 16-slot control room wall live-monitoring the entire Track 3 cozy room set!
    s3_start = (BX - 1.55, -2.55, 1.38)
    s3_end   = (BX - 1.85, -3.05, 1.42)
    s3_aim   = (BX + 0.08, scr_y, 1.54)
    c_s3 = cam(sc, sub, 'T3_REV_SHOT_03_Realization', s3_end, s3_aim,
               lens=28, fstop=2.8, res=res_16x9, focus=(BX, scr_y, 1.65),
               note='Shot 03 — The Realization: rectangular 16-slot observation wall live-monitoring the whole Track 3 cozy room set')
    c_s3.matrix_world = look_at(s3_start, s3_aim)
    c_s3.keyframe_insert('location', frame=1); c_s3.keyframe_insert('rotation_euler', frame=1)
    c_s3.matrix_world = look_at(s3_end, s3_aim)
    c_s3.keyframe_insert('location', frame=96); c_s3.keyframe_insert('rotation_euler', frame=96)
    c_s3.keyframe_insert('location', frame=120); c_s3.keyframe_insert('rotation_euler', frame=120)

    # Bonus Cozy Interior Showcase & Surveillance Feed Source Cameras (named with CCTV_ prefix so main 3 reveal shots stay cleanly distinguishable!)
    cam(sc, sub, 'CCTV_01_CozyInterior', (-1.82, -1.55, FZ + 1.32), (0.68, 0.35, FZ + 0.88),
        lens=24, fstop=3.2, res=res_16x9,
        note='Interior cozy room showcase & surveillance feed: 4-image pastel/emerald/cobalt/blush palette & hidden Easter eggs')
    cam(sc, sub, 'CCTV_02_DeskUnit4417', (1.88, -0.58, FZ + 0.94), (1.10, 0.22, FZ + 0.78),
        lens=46, fstop=2.2, res=res_16x9,
        note='Surveillance feed CAM-01: Unit 4417 typing at desk with EvBoard PCB keepsake, pastel mugs & Dovecote letter')
    cam(sc, sub, 'CCTV_03_SillDaisies', (-0.82, 0.55, FZ + 1.18), (0.12, yn_in - 0.10, win_z0 + 0.14),
        lens=44, fstop=2.4, res=res_16x9,
        note='Surveillance feed CAM-02: 5 pastel-palette daisy pots on honey-oak sill framed by blush curtains & lavender-pink dusk')
    cam(sc, sub, 'CCTV_04_ArmchairArt', (0.72, -1.58, FZ + 1.24), (-1.20, 0.25, FZ + 1.05),
        lens=28, fstop=2.8, res=res_16x9,
        note='Surveillance feed CAM-05: Periwinkle armchair, blush throw, cobalt halftone rug & framed botanical-circuit prints')

    film_compositor(sc, 'COMP_T3_Reveal', bloom_thresh=1.22, bloom_strength=0.18, bloom_size=0.62,
                    bloom_tint=(0.94, 0.94, 1.0, 1.0), lift=(0.99, 0.99, 1.01, 1.0),
                    gamma=(1.01, 1.00, 1.00, 1.0), gain=(1.02, 1.00, 1.00, 1.0), vignette=0.26)
    sc.camera = c_s1; sc.frame_set(96)
    print('STAGE T3_SimulationReveal objects:', len(sc.collection.all_objects))
    return sc


def render_list(sc, cam_frames, out_dir, res_w=960, spp=56):
    os.makedirs(out_dir, exist_ok=True)
    bpy.context.window.scene = sc
    for cam_name, fr in cam_frames:
        c = bpy.data.objects[cam_name]
        sc.camera = c; sc.frame_set(fr)
        bpy.context.view_layer.update()
        rx, ry = c.get('res', (16, 9))
        sc.render.resolution_x = res_w
        sc.render.resolution_y = int(res_w * ry / rx)
        sc.render.resolution_percentage = 100
        sc.cycles.samples = spp
        out_png = os.path.join(out_dir, f'{cam_name}.png')
        sc.render.filepath = out_png
        bpy.ops.render.render(write_still=True, scene=sc.name)
        print('RENDERED', out_png)


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    do_cctv = '--cctv-feeds' in argv
    do_render = '--render' in argv
    res_w = int(argv[argv.index('--res') + 1]) if '--res' in argv else 960
    spp = int(argv[argv.index('--spp') + 1]) if '--spp' in argv else 56

    load_source_assets()
    M = build_materials()
    sc_t2 = build_t2_observation_room(M)
    sc_t3 = build_t3_simulation_reveal(M)

    if do_cctv:
        # Render fast 640px surveillance feeds of our NEW colorful cozy Track 3 room set
        # to composite into the 16-slot obs_wall_t3_reveal.png before final Shot 03 render!
        render_list(sc_t3, [
            ('CCTV_02_DeskUnit4417', 96),
            ('CCTV_03_SillDaisies', 96),
            ('CCTV_01_CozyInterior', 96),
            ('T3_REV_SHOT_02_BiggerPicture', 96),
            ('CCTV_04_ArmchairArt', 96),
            ('T3_REV_SHOT_01_Connection', 96),
        ], CCTV_TMP, res_w=640, spp=32)
        return

    bpy.context.window.scene = sc_t2
    try:
        bpy.ops.file.pack_all()
    except Exception as ex:
        print('WARN pack_all:', ex)

    # Assert-based self-check
    assert {'T2_ObservationRoom', 'T3_SimulationReveal'}.issubset(set(bpy.data.scenes.keys()))
    t2_cams = sorted(o.name for o in sc_t2.collection.all_objects if o.type == 'CAMERA')
    t3_rev_cams = sorted(o.name for o in sc_t3.collection.all_objects if o.type == 'CAMERA' and o.name.startswith('T3_REV_SHOT_'))
    assert len(t2_cams) == 4, f'Expected 4 T2 cams, got {t2_cams}'
    assert t3_rev_cams == [
        'T3_REV_SHOT_01_Connection',
        'T3_REV_SHOT_02_BiggerPicture',
        'T3_REV_SHOT_03_Realization',
    ], f'Unexpected T3 reveal cams: {t3_rev_cams}'
    # Verify flat rectangular 50%-smaller screen dimensions (~4.40m x 2.48m)
    scr = bpy.data.objects['T2_OBS_WallScreen_Display']
    xs = [v.co.x for v in scr.data.vertices]; zs = [v.co.z for v in scr.data.vertices]
    assert abs((max(xs) - min(xs)) - 4.40) < 0.05 and abs((max(zs) - min(zs)) - 2.48) < 0.05, 'Screen dims mismatch'
    for req_ob in ('T2_OBS_Umbilical_Main', 'T3_REV_WholeRoomDock', 'T3_REV_WholeRoom_MainTrunk',
                   'T3_REV_PCB_Edge_W', 'T3_REV_EE_EvBoardFace', 'T3_REV_EE_FloralCircuitPrint_Art',
                   'T3_REV_EE_HalftoneBouquetPrint_Art', 'T3_REV_WallScreen_Display'):
        assert req_ob in bpy.data.objects and len(bpy.data.objects[req_ob].data.polygons) > 0, f'Missing mesh {req_ob}'
    packed = [im.name for im in bpy.data.images if im.packed_file is not None]
    assert len(packed) >= 10, f'Expected >=10 packed textures (wall + Easter eggs), got {len(packed)}'
    print(f'SELF-CHECK OK: 2 scenes, 4.40x2.48m rectangular 16-slot screen, whole-room tether, {len(packed)} packed textures')

    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=True)
    print('SAVED', OUT_BLEND)

    if do_render:
        render_list(sc_t2, [
            ('T2_OBS_CAM_01_WideEstablish', 30),
            ('T2_OBS_CAM_02_SideProfile', 90),
            ('T2_OBS_CAM_03_TightReflections', 150),
            ('T2_OBS_CAM_04_CableConnection', 210),
        ], PREV_DIR, res_w=res_w, spp=spp)
        render_list(sc_t3, [
            ('CCTV_01_CozyInterior', 96),
            ('T3_REV_SHOT_01_Connection', 96),
            ('T3_REV_SHOT_02_BiggerPicture', 96),
            ('T3_REV_SHOT_03_Realization', 96),
        ], PREV_DIR, res_w=res_w, spp=spp)


if __name__ == '__main__':
    main()
