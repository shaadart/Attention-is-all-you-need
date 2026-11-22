"""Feature-film physical PBR shader library for Shajareh Tayyebeh & Hero Rocket.
Looks up Principled BSDF strictly by node type (never localized name) and packs all textures.
"""
import os
import bpy
from common import hexc, TEX_DIR


class NT:
    def __init__(self, tree):
        self.t = tree

    def set(self, sock, v):
        if isinstance(v, bpy.types.NodeSocket):
            self.t.links.new(v, sock)
        elif isinstance(v, bpy.types.Node):
            self.t.links.new(v.outputs[0], sock)
        else:
            num = isinstance(v, (int, float))
            if sock.type == 'RGBA':
                v = (v, v, v, 1.0) if num else (tuple(v) + (1.0,))[:4]
            elif sock.type == 'VECTOR' and num:
                v = (v, v, v)
            sock.default_value = v

    def n(self, typ, inp=None, **props):
        nd = self.t.nodes.new(typ)
        for k, v in props.items():
            setattr(nd, k, v)
        for k, v in (inp or {}).items():
            self.set(nd.inputs[k], v)
        return nd

    def math(self, op, a, b=None, clamp=False):
        nd = self.n('ShaderNodeMath', operation=op, use_clamp=clamp)
        self.set(nd.inputs[0], a)
        if b is not None:
            self.set(nd.inputs[1], b)
        return nd.outputs[0]

    def mix(self, f, a, b):
        nd = self.n('ShaderNodeMix', data_type='RGBA')
        self.set(nd.inputs[0], f)
        self.set(nd.inputs[6], a)
        self.set(nd.inputs[7], b)
        return nd.outputs[2]

    def mixf(self, f, a, b):
        nd = self.n('ShaderNodeMix', data_type='FLOAT')
        self.set(nd.inputs[0], f)
        self.set(nd.inputs[2], a)
        self.set(nd.inputs[3], b)
        return nd.outputs[0]

    def ramp(self, fac, stops, interp='LINEAR'):
        nd = self.n('ShaderNodeValToRGB')
        cr = nd.color_ramp
        cr.interpolation = interp
        while len(cr.elements) < len(stops):
            cr.elements.new(0.5)
        for e, (pos, c) in zip(cr.elements, stops):
            e.position = pos
            e.color = (c, c, c, 1.0) if isinstance(c, (int, float)) else (tuple(c) + (1.0,))[:4]
        self.set(nd.inputs[0], fac)
        return nd.outputs[0]

    def noise(self, vec, scale, detail=4.0, rough=0.55, dist=0.0):
        return self.n('ShaderNodeTexNoise', {
            'Vector': vec, 'Scale': scale, 'Detail': detail, 'Roughness': rough, 'Distortion': dist
        }).outputs['Factor']

    def img(self, fname, vec, colorspace='sRGB'):
        p = os.path.join(TEX_DIR, fname)
        im = bpy.data.images.load(p, check_existing=True)
        try:
            im.colorspace_settings.name = colorspace
        except Exception:
            pass
        try:
            im.pack()
        except Exception:
            pass
        nd = self.n('ShaderNodeTexImage', {'Vector': vec})
        nd.image = im
        return nd


def new_mat(name):
    m = bpy.data.materials.get(name)
    if m is not None:
        m.node_tree.nodes.clear()
        p = m.node_tree.nodes.new('ShaderNodeBsdfPrincipled')
        out = m.node_tree.nodes.new('ShaderNodeOutputMaterial')
        m.node_tree.links.new(p.outputs[0], out.inputs[0])
    else:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    return m, NT(m.node_tree), p


def _surface(name, hex_a, hex_b=None, rough=0.65, metal=0.0, coat=0.0, coat_rough=0.15,
             bump=0.08, bump_scale=35.0, var_scale=2.0, ao_dirt=0.22, ao_dist=0.18,
             thin_film_nm=0.0, thin_film_ior=1.5, sheen=0.0, sss=0.0):
    m, nt, p = new_mat(name)
    P = nt.n('ShaderNodeTexCoord').outputs['Object']
    n_lo = nt.noise(P, var_scale, 3.0, 0.52)
    n_hi = nt.noise(P, bump_scale, 5.0, 0.62)
    ca = hexc(hex_a)
    cb = hexc(hex_b) if hex_b else tuple(x * 0.82 for x in ca[:3]) + (1.0,)
    col = nt.mix(nt.ramp(n_lo, [(0.25, 0.0), (0.78, 1.0)]), ca, cb)
    if ao_dirt > 0.001:
        ao = nt.n('ShaderNodeAmbientOcclusion', {'Distance': ao_dist}, samples=6, only_local=False)
        cav = nt.math('MULTIPLY', nt.math('SUBTRACT', 1.0, ao.outputs['AO']), ao_dirt, True)
        col = nt.mix(cav, col, tuple(x * 0.36 for x in ca[:3]) + (1.0,))
    rs = nt.math('ADD', rough, nt.math('MULTIPLY', nt.math('SUBTRACT', n_lo, 0.5), 0.14), True)
    nt.set(p.inputs['Base Color'], col)
    nt.set(p.inputs['Metallic'], metal)
    nt.set(p.inputs['Roughness'], rs)
    if coat > 0:
        nt.set(p.inputs['Coat Weight'], coat)
        nt.set(p.inputs['Coat Roughness'], coat_rough)
    if thin_film_nm > 0:
        nt.set(p.inputs['Thin Film Thickness'], thin_film_nm)
        nt.set(p.inputs['Thin Film IOR'], thin_film_ior)
    if sheen > 0:
        nt.set(p.inputs['Sheen Weight'], sheen)
        nt.set(p.inputs['Sheen Roughness'], 0.5)
    if sss > 0:
        nt.set(p.inputs['Subsurface Weight'], sss)
        nt.set(p.inputs['Subsurface Scale'], 0.015)
    if bump > 0:
        bn = nt.n('ShaderNodeBump', {'Strength': bump, 'Distance': 0.003, 'Height': n_hi})
        nt.set(p.inputs['Normal'], bn.outputs[0])
    return m


def build_all_materials():
    M = {}

    # =========================================================================
    # A. HERO ROCKET AEROSPACE SHADERS
    # =========================================================================
    # 1. Stenciled 4K Fuselage Hull — Darker lethal tactical gunmetal-slate with oil streaks, bevel edge chips & rivet bump
    m, nt, p = new_mat('MAT_RKT_HullStenciled')
    uv = nt.n('ShaderNodeTexCoord').outputs['UV']
    Po = nt.n('ShaderNodeTexCoord').outputs['Object']
    geo = nt.n('ShaderNodeNewGeometry')
    tex_a = nt.img('shj_rocket_hull_albedo.png', uv, 'sRGB')
    tex_r = nt.img('shj_rocket_hull_rough.png', uv, 'Non-Color')
    tex_b = nt.img('shj_rocket_hull_bump.png', uv, 'Non-Color')
    # Deepen tactical slate tone for feature-film Marvel/DC metallic contrast against bright sunlit desert!
    hsv = nt.n('ShaderNodeHueSaturation', {'Color': tex_a.outputs['Color'], 'Saturation': 1.12, 'Value': 0.66})
    bev = nt.n('ShaderNodeBevel', {'Radius': 0.005}, samples=4)
    dot = nt.n('ShaderNodeVectorMath', operation='DOT_PRODUCT')
    nt.set(dot.inputs[0], bev.outputs[0])
    nt.set(dot.inputs[1], geo.outputs['Normal'])
    edge = nt.ramp(nt.math('SUBTRACT', 1.0, dot.outputs['Value']), [(0.006, 0.0), (0.08, 0.72)])
    n_wear = nt.noise(Po, 26.0, 5.0, 0.68)
    wear_m = nt.math('MULTIPLY', edge, nt.ramp(n_wear, [(0.38, 0.0), (0.64, 1.0)]), True)
    col = nt.mix(wear_m, hsv.outputs['Color'], hexc('#A6AEB6'))
    ao = nt.n('ShaderNodeAmbientOcclusion', {'Distance': 0.09}, samples=6, only_local=True)
    col = nt.mix(nt.math('MULTIPLY', nt.math('SUBTRACT', 1.0, ao.outputs['AO']), 0.38, True), col, hexc('#121518'))
    rgh = nt.mixf(wear_m, nt.math('ADD', 0.14, nt.math('MULTIPLY', tex_r.outputs['Color'], 0.36), True), 0.20)
    nt.set(p.inputs['Base Color'], col)
    nt.set(p.inputs['Metallic'], nt.mixf(wear_m, 0.56, 0.96))
    nt.set(p.inputs['Roughness'], rgh)
    nt.set(p.inputs['Coat Weight'], 0.18)
    nt.set(p.inputs['Coat Roughness'], 0.22)
    bn = nt.n('ShaderNodeBump', {'Strength': 0.28, 'Distance': 0.0014, 'Height': tex_b.outputs['Color']})
    nt.set(p.inputs['Normal'], bn.outputs[0])
    M['RKT_Hull'] = m

    # 2. Machined Aerospace Titanium Ti-6Al-4V (authentic brushed gunmetal-titanium with subtle thermal straw/bronze sheen!)
    M['RKT_Titanium'] = _surface(
        'MAT_RKT_Titanium', '#7E848C', '#565C64', rough=0.22, metal=0.97,
        bump=0.05, bump_scale=220.0, var_scale=10.0, ao_dirt=0.32, ao_dist=0.06,
        thin_film_nm=115.0, thin_film_ior=1.62,
    )
    # 3. Matte Tactical Slate Wing/Fin Composite
    M['RKT_SlateComposite'] = _surface(
        'MAT_RKT_SlateComposite', '#383E40', '#292E30', rough=0.36, metal=0.42,
        coat=0.18, coat_rough=0.24, bump=0.06, bump_scale=140.0, var_scale=5.0, ao_dirt=0.34, ao_dist=0.08,
    )
    # 4. Sapphire / Germanium Electro-Optical Seeker Dome — razor-clear dark-tinted AR glass so internal gold
    #    Cassegrain optics & crimson laser eye read with chilling IMAX clarity (zero milky haze!)
    m, nt, p = new_mat('MAT_RKT_SapphireDome')
    nt.set(p.inputs['Base Color'], hexc('#B8CBE0'))
    nt.set(p.inputs['Roughness'], 0.006)
    nt.set(p.inputs['IOR'], 1.78)
    nt.set(p.inputs['Transmission Weight'], 0.96)
    nt.set(p.inputs['Specular IOR Level'], 0.55)
    nt.set(p.inputs['Coat Weight'], 0.45)
    nt.set(p.inputs['Coat Roughness'], 0.008)
    nt.set(p.inputs['Thin Film Thickness'], 475.0)
    nt.set(p.inputs['Thin Film IOR'], 1.72)
    out = next(n for n in m.node_tree.nodes if n.type == 'OUTPUT_MATERIAL')
    lp = nt.n('ShaderNodeLightPath')
    tr = nt.n('ShaderNodeBsdfTransparent')
    mx = nt.n('ShaderNodeMixShader', {'Fac': lp.outputs['Is Shadow Ray']})
    nt.set(mx.inputs[1], p.outputs[0])
    nt.set(mx.inputs[2], tr.outputs[0])
    nt.set(out.inputs['Surface'], mx.outputs[0])
    M['RKT_SapphireDome'] = m

    # Subtle glowing crimson-amber seeker tracking diode deep inside lens barrel!
    m_led, nt_l, p_l = new_mat('MAT_RKT_SeekerLaserEye')
    nt_l.set(p_l.inputs['Base Color'], hexc('#2A0606'))
    nt_l.set(p_l.inputs['Emission Color'], hexc('#FF2818'))
    nt_l.set(p_l.inputs['Emission Strength'], 18.0)
    M['RKT_SeekerLaserEye'] = m_led

    # Translucent wispy transonic wingtip/canard vapor vortex & contrail smoke ribbon!
    m_vp, nt_v, _ = new_mat('MAT_RKT_VaporTrail')
    m_vp.node_tree.nodes.clear()
    tc_v = nt_v.n('ShaderNodeTexCoord')
    lw_v = nt_v.n('ShaderNodeLayerWeight', {'Blend': 0.52})
    sep_v = nt_v.n('ShaderNodeSeparateXYZ', {'Vector': tc_v.outputs['Generated']})
    n_vp = nt_v.noise(tc_v.outputs['Object'], 1.4, 5.0, 0.65)
    fade_v = nt_v.ramp(lw_v.outputs['Facing'], [(0.0, 0.85), (0.62, 0.20), (0.95, 0.0)], 'EASE')
    fac_v = nt_v.math('MULTIPLY', nt_v.math('MULTIPLY', fade_v, nt_v.ramp(n_vp, [(0.28, 0.0), (0.76, 1.0)])), 0.26, True)
    bsdf_v = nt_v.n('ShaderNodeBsdfPrincipled', {'Base Color': hexc('#D8D4CC'), 'Roughness': 0.95})
    tr_v = nt_v.n('ShaderNodeBsdfTransparent')
    mx_v = nt_v.n('ShaderNodeMixShader', {'Fac': fac_v})
    nt_v.set(mx_v.inputs[1], tr_v.outputs[0])
    nt_v.set(mx_v.inputs[2], bsdf_v.outputs[0])
    out_v = nt_v.n('ShaderNodeOutputMaterial')
    nt_v.set(out_v.inputs['Surface'], mx_v.outputs[0])
    M['RKT_VaporTrail'] = m_vp

    # 5. Sensor Ring Dark Optical Windows
    M['RKT_SensorGlass'] = _surface(
        'MAT_RKT_SensorGlass', '#0A101C', '#050810', rough=0.04, metal=0.15,
        coat=1.0, coat_rough=0.02, bump=0.0, ao_dirt=0.0, thin_film_nm=510.0, thin_film_ior=1.72,
    )

    # 6. HOT Incandescent Heat-Tinted Inconel / Titanium Exhaust Nozzle Petals (glowing cherry-orange thermal stress!)
    m, nt, p = new_mat('MAT_RKT_NozzleHeatTi')
    Po = nt.n('ShaderNodeTexCoord').outputs['Object']
    sep = nt.n('ShaderNodeSeparateXYZ', {'Vector': Po})
    n_sc = nt.noise(Po, 18.0, 4.0, 0.6)
    col = nt.mix(nt.ramp(n_sc, [(0.3, 0.0), (0.75, 1.0)]), hexc('#524E56'), hexc('#242126'))
    # Axial thermal glow: hottest molten cherry-orange toward the exhaust exit lip (Y > 5.05)!
    heat_ax = nt.ramp(nt.math('SUBTRACT', sep.outputs['Y'], 4.95, True), [(0.0, 0.0), (0.18, 0.35), (0.42, 1.0)], 'EASE')
    heat_mod = nt.math('MULTIPLY', heat_ax, nt.ramp(n_sc, [(0.2, 0.45), (0.85, 1.0)]), True)
    nt.set(p.inputs['Base Color'], col)
    nt.set(p.inputs['Metallic'], 0.94)
    nt.set(p.inputs['Roughness'], nt.math('ADD', 0.22, nt.math('MULTIPLY', n_sc, 0.18), True))
    nt.set(p.inputs['Thin Film Thickness'], nt.math('ADD', 260.0, nt.math('MULTIPLY', n_sc, 290.0)))
    nt.set(p.inputs['Thin Film IOR'], 1.82)
    nt.set(p.inputs['Emission Color'], hexc('#FF3E0A'))
    nt.set(p.inputs['Emission Strength'], nt.math('MULTIPLY', heat_mod, 6.5))
    bn = nt.n('ShaderNodeBump', {'Strength': 0.08, 'Distance': 0.001, 'Height': nt.noise(Po, 160.0, 3.0, 0.6)})
    nt.set(p.inputs['Normal'], bn.outputs[0])
    M['RKT_NozzleHeatTi'] = m

    # 7. Internal Aerospace Metals & Engineering Materials
    M['RKT_MachAlum'] = _surface('MAT_RKT_MachAlum', '#AEB6BE', '#929AA3', rough=0.25, metal=0.95, bump=0.03, bump_scale=220, ao_dirt=0.20, ao_dist=0.05)
    M['RKT_DarkSteel'] = _surface('MAT_RKT_DarkSteel', '#2D3238', '#1F2328', rough=0.34, metal=0.92, bump=0.05, bump_scale=180, ao_dirt=0.25, ao_dist=0.06)
    M['RKT_Chrome'] = _surface('MAT_RKT_Chrome', '#DDE2E6', '#C8CFD4', rough=0.08, metal=1.0, bump=0.01, bump_scale=300, ao_dirt=0.08)
    M['RKT_GoldMirror'] = _surface('MAT_RKT_GoldMirror', '#DFB64E', '#C49836', rough=0.06, metal=1.0, bump=0.0, ao_dirt=0.05)
    M['RKT_Copper'] = _surface('MAT_RKT_Copper', '#C67442', '#9E542A', rough=0.24, metal=0.96, bump=0.04, bump_scale=180, ao_dirt=0.18)
    M['RKT_AnodRed'] = _surface('MAT_RKT_AnodRed', '#A82622', '#7E1A18', rough=0.26, metal=0.82, coat=0.3, bump=0.02, ao_dirt=0.15)
    M['RKT_AnodBlue'] = _surface('MAT_RKT_AnodBlue', '#22529A', '#183C74', rough=0.28, metal=0.82, coat=0.25, bump=0.02, ao_dirt=0.15)
    M['RKT_OlivePayload'] = _surface('MAT_RKT_OlivePayload', '#3E4637', '#2E3428', rough=0.52, metal=0.30, bump=0.07, bump_scale=110, ao_dirt=0.30)
    M['RKT_CarbonCOPV'] = _surface('MAT_RKT_CarbonCOPV', '#1A1C1F', '#292C31', rough=0.24, metal=0.12, coat=0.72, coat_rough=0.14, bump=0.10, bump_scale=320)
    M['RKT_WireOrange'] = _surface('MAT_RKT_WireOrange', '#D45A1A', '#A84210', rough=0.45, metal=0.0, coat=0.2, bump=0.04, bump_scale=240)
    M['RKT_WireBlack'] = _surface('MAT_RKT_WireBlack', '#181A1E', '#0F1114', rough=0.55, metal=0.05, bump=0.09, bump_scale=260)
    M['RKT_Rubber'] = _surface('MAT_RKT_Rubber', '#1D1E22', '#131417', rough=0.84, metal=0.0, bump=0.06, bump_scale=220)
    M['RKT_YellowHazard'] = _surface('MAT_RKT_YellowHazard', '#CC9A24', '#A47818', rough=0.40, metal=0.10, bump=0.04, ao_dirt=0.20)

    # Internal Avionics PCB (packed texture!)
    m, nt, p = new_mat('MAT_RKT_PCB')
    uv = nt.n('ShaderNodeTexCoord').outputs['UV']
    tx = nt.img('shj_rocket_pcb.png', uv, 'sRGB')
    nt.set(p.inputs['Base Color'], tx.outputs['Color'])
    nt.set(p.inputs['Metallic'], 0.24)
    nt.set(p.inputs['Roughness'], 0.28)
    nt.set(p.inputs['Coat Weight'], 0.65)
    nt.set(p.inputs['Coat Roughness'], 0.12)
    M['RKT_PCB'] = m

    # Exhaust throat incandescent core glow + MULTI-LAYERED ROARING ROCKET FIRE SHADERS!
    m, nt, p = new_mat('MAT_RKT_ThroatGlow')
    nt.set(p.inputs['Base Color'], hexc('#2A0E04'))
    nt.set(p.inputs['Emission Color'], hexc('#FFB85C'))
    nt.set(p.inputs['Emission Strength'], 48.0)
    M['RKT_ThroatGlow'] = m

    # Blinding white-yellow-orange supersonic core fire (Mach-diamond shock plasma!)
    m_fc, nt_fc, _ = new_mat('MAT_RKT_FireCore')
    m_fc.node_tree.nodes.clear()
    tc_c = nt_fc.n('ShaderNodeTexCoord')
    lw_c = nt_fc.n('ShaderNodeLayerWeight', {'Blend': 0.35})
    sep_c = nt_fc.n('ShaderNodeSeparateXYZ', {'Vector': tc_c.outputs['Generated']})
    n_c = nt_fc.noise(tc_c.outputs['Object'], 3.2, 5.0, 0.65, dist=1.2)
    ax_c = nt_fc.ramp(sep_c.outputs['Y'], [(0.0, 1.0), (0.45, 0.85), (0.85, 0.25), (1.0, 0.0)], 'EASE')
    ed_c = nt_fc.ramp(lw_c.outputs['Facing'], [(0.0, 1.0), (0.72, 0.45), (0.98, 0.0)], 'EASE')
    col_c = nt_fc.ramp(sep_c.outputs['Y'], [
        (0.00, hexc('#FFFDF2')[:3]),
        (0.28, hexc('#FFE28A')[:3]),
        (0.62, hexc('#FF8A18')[:3]),
        (1.00, hexc('#E63408')[:3]),
    ], 'EASE')
    em_c = nt_fc.n('ShaderNodeEmission', {'Color': col_c, 'Strength': nt_fc.math('ADD', 32.0, nt_fc.math('MULTIPLY', n_c, 38.0))})
    tr_c = nt_fc.n('ShaderNodeBsdfTransparent')
    fac_c = nt_fc.math('MULTIPLY', nt_fc.math('MULTIPLY', ax_c, ed_c), 0.92, True)
    mx_c = nt_fc.n('ShaderNodeMixShader', {'Fac': fac_c})
    nt_fc.set(mx_c.inputs[1], tr_c.outputs[0])
    nt_fc.set(mx_c.inputs[2], em_c.outputs[0])
    nt_fc.set(nt_fc.n('ShaderNodeOutputMaterial').inputs['Surface'], mx_c.outputs[0])
    M['RKT_FireCore'] = m_fc

    # Turbulent roaring orange-crimson outer licking flame tongues!
    m_fo, nt_fo, _ = new_mat('MAT_RKT_FireOuter')
    m_fo.node_tree.nodes.clear()
    tc_o = nt_fo.n('ShaderNodeTexCoord')
    lw_o = nt_fo.n('ShaderNodeLayerWeight', {'Blend': 0.48})
    sep_o = nt_fo.n('ShaderNodeSeparateXYZ', {'Vector': tc_o.outputs['Generated']})
    # Stretch turbulent fire noise along rocket exhaust axis Y for roaring supersonic flame streaks!
    p_str = nt_fo.n('ShaderNodeVectorMath', {0: tc_o.outputs['Object'], 1: (2.8, 0.55, 2.8)}, operation='MULTIPLY').outputs[0]
    n_f1 = nt_fo.noise(p_str, 2.4, 6.0, 0.72, dist=1.85)
    n_f2 = nt_fo.noise(p_str, 6.5, 4.0, 0.65, dist=0.95)
    turb = nt_fo.math('ADD', nt_fo.math('MULTIPLY', n_f1, 0.68), nt_fo.math('MULTIPLY', n_f2, 0.32))
    ax_o = nt_fo.ramp(sep_o.outputs['Y'], [(0.0, 1.0), (0.35, 0.88), (0.78, 0.35), (1.0, 0.0)], 'EASE')
    ed_o = nt_fo.ramp(lw_o.outputs['Facing'], [(0.0, 1.0), (0.68, 0.32), (0.96, 0.0)], 'EASE')
    lick = nt_fo.ramp(nt_fo.math('MULTIPLY', ax_o, turb), [(0.14, 0.0), (0.34, 0.85), (0.72, 1.0)], 'EASE')
    col_o = nt_fo.ramp(nt_fo.math('MULTIPLY', ax_o, nt_fo.math('ADD', 0.35, turb)), [
        (0.00, hexc('#7A1204')[:3]),
        (0.28, hexc('#E03408')[:3]),
        (0.58, hexc('#FF7812')[:3]),
        (0.84, hexc('#FFCC48')[:3]),
        (1.00, hexc('#FFF6D4')[:3]),
    ], 'EASE')
    em_o = nt_fo.n('ShaderNodeEmission', {'Color': col_o, 'Strength': 26.0})
    tr_o = nt_fo.n('ShaderNodeBsdfTransparent')
    mx_o = nt_fo.n('ShaderNodeMixShader', {'Fac': nt_fo.math('MULTIPLY', lick, ed_o, True)})
    nt_fo.set(mx_o.inputs[1], tr_o.outputs[0])
    nt_fo.set(mx_o.inputs[2], em_o.outputs[0])
    nt_fo.set(nt_fo.n('ShaderNodeOutputMaterial').inputs['Surface'], mx_o.outputs[0])
    M['RKT_FireOuter'] = m_fo
    M['RKT_PlumeFX'] = m_fo

    # Blazing incandescent rocket exhaust sparks & embers
    m_sp, nt_sp, p_sp = new_mat('MAT_RKT_FireSpark')
    nt_sp.set(p_sp.inputs['Base Color'], hexc('#FFE8A0'))
    nt_sp.set(p_sp.inputs['Emission Color'], hexc('#FFB840'))
    nt_sp.set(p_sp.inputs['Emission Strength'], 65.0)
    M['RKT_FireSpark'] = m_sp

    # Dense Illuminated Launch Ignition Smoke Volume (rich desert dust/exhaust billows catching internal booster firelight!)
    m_ls = bpy.data.materials.new('MAT_FX_LaunchSmoke')
    m_ls.use_nodes = True
    m_ls.node_tree.nodes.clear()
    nt_ls = NT(m_ls.node_tree)
    Po_l = nt_ls.n('ShaderNodeTexCoord').outputs['Generated']
    cen_l = nt_ls.n('ShaderNodeVectorMath', {0: Po_l, 1: (0.5, 0.5, 0.5)}, operation='SUBTRACT').outputs[0]
    rad_l = nt_ls.n('ShaderNodeVectorMath', {0: cen_l}, operation='LENGTH').outputs[0]
    fall_l = nt_ls.ramp(rad_l, [(0.0, 1.0), (0.28, 0.82), (0.48, 0.0)], 'EASE')
    bil_l = nt_ls.ramp(nt_ls.noise(Po_l, 3.0, 6.0, 0.68, dist=0.82), [(0.24, 0.0), (0.68, 1.0)])
    dens_l = nt_ls.math('MULTIPLY', nt_ls.math('MULTIPLY', fall_l, bil_l), 0.78, True)
    # Subtle warm internal orange scatter near the core of the blast smoke
    em_l = nt_ls.math('MULTIPLY', nt_ls.ramp(rad_l, [(0.0, 1.0), (0.26, 0.0)], 'EASE'), bil_l, True)
    vol_l = nt_ls.n('ShaderNodeVolumePrincipled', {
        'Color': hexc('#D4C8B8'), 'Density': dens_l, 'Anisotropy': 0.45,
        'Emission Color': hexc('#FF6A18'), 'Emission Strength': nt_ls.math('MULTIPLY', em_l, 0.45),
    })
    nt_ls.set(nt_ls.n('ShaderNodeOutputMaterial').inputs['Volume'], vol_l.outputs[0])
    M['FX_LaunchSmoke'] = m_ls

    # =========================================================================
    # B. SHAJAREH TAYYEBEH PRIMARY SCHOOL HERO SHADERS (Reference Image 2!)
    # =========================================================================
    # 1. Weathered Whitewashed School Stucco (vertical rain streaks + bottom dust)
    m, nt, p = new_mat('MAT_SHJ_StuccoWhite')
    Po = nt.n('ShaderNodeTexCoord').outputs['Object']
    sep = nt.n('ShaderNodeSeparateXYZ', {'Vector': Po})
    n_lo = nt.noise(Po, 0.65, 4.0, 0.58)
    n_hi = nt.noise(Po, 38.0, 5.0, 0.65)
    # Vertical rain streaking stretched along Z
    p_str = nt.n('ShaderNodeVectorMath', {0: Po, 1: (3.2, 3.2, 0.35)}, operation='MULTIPLY').outputs[0]
    n_str = nt.noise(p_str, 1.6, 4.0, 0.6)
    col = nt.mix(nt.ramp(n_lo, [(0.25, 0.0), (0.78, 1.0)]), hexc('#D8D5CD'), hexc('#C2BDB3'))
    col = nt.mix(nt.ramp(n_str, [(0.55, 0.0), (0.85, 0.28)]), col, hexc('#8E8A82'))
    ao = nt.n('ShaderNodeAmbientOcclusion', {'Distance': 0.55}, samples=6)
    col = nt.mix(nt.math('MULTIPLY', nt.math('SUBTRACT', 1.0, ao.outputs['AO']), 0.36, True), col, hexc('#68645E'))
    nt.set(p.inputs['Base Color'], col)
    nt.set(p.inputs['Roughness'], nt.math('ADD', 0.78, nt.math('MULTIPLY', n_lo, 0.14), True))
    nt.set(p.inputs['Normal'], nt.n('ShaderNodeBump', {'Strength': 0.14, 'Distance': 0.008, 'Height': n_hi}).outputs[0])
    M['SHJ_Stucco'] = m

    # 2. Exposed Raw Hollow Concrete Block (CMU) Sheared Party Wall (Image 2 iconic center wall!)
    m, nt, p = new_mat('MAT_SHJ_CMU_Block')
    Po = nt.n('ShaderNodeTexCoord').outputs['Object']
    # Rotate/project brick pattern cleanly across X/Y/Z
    br = nt.n('ShaderNodeTexBrick', {
        'Vector': Po,
        'Color1': hexc('#8D8B86'), 'Color2': hexc('#7A7873'), 'Mortar': hexc('#5C5A55'),
        'Scale': 2.2, 'Mortar Size': 0.025, 'Mortar Smooth': 0.25,
        'Brick Width': 0.90, 'Row Height': 0.42, 'Bias': 0.0,
    }, offset=0.5)
    n_grit = nt.noise(Po, 24.0, 6.0, 0.72)
    n_dust = nt.noise(Po, 1.2, 4.0, 0.55)
    col = nt.mix(nt.ramp(n_dust, [(0.3, 0.0), (0.8, 0.48)]), br.outputs['Color'], hexc('#B4AFA5'))
    ao = nt.n('ShaderNodeAmbientOcclusion', {'Distance': 0.45}, samples=6)
    col = nt.mix(nt.math('MULTIPLY', nt.math('SUBTRACT', 1.0, ao.outputs['AO']), 0.45, True), col, hexc('#3C3B38'))
    h = nt.math('ADD', nt.math('MULTIPLY', n_grit, 0.45), nt.math('MULTIPLY', br.outputs['Fac'], -0.65))
    nt.set(p.inputs['Base Color'], col)
    nt.set(p.inputs['Roughness'], 0.90)
    nt.set(p.inputs['Normal'], nt.n('ShaderNodeBump', {'Strength': 0.34, 'Distance': 0.015, 'Height': h}).outputs[0])
    M['SHJ_CMU'] = m

    # 3. Fractured Poured Reinforced Concrete Slabs & Staircase Scar
    M['SHJ_Concrete'] = _surface('MAT_SHJ_Concrete', '#9A968E', '#75716A', rough=0.88, bump=0.28, bump_scale=18.0, var_scale=1.5, ao_dirt=0.38, ao_dist=0.45)
    # 4. Soot-Scorched Plaster around blown-out upper windows
    M['SHJ_Soot'] = _surface('MAT_SHJ_Soot', '#262422', '#171615', rough=0.95, bump=0.22, bump_scale=24.0, ao_dirt=0.40)
    # 5. Exposed Lavender/Purple Classroom Interior Wall (exact detail visible in Image 2 ruined second floor!)
    M['SHJ_InteriorPurple'] = _surface('MAT_SHJ_InteriorPurple', '#8C7BA0', '#726386', rough=0.82, bump=0.08, bump_scale=42.0, ao_dirt=0.32, ao_dist=0.40)
    # 6. Soft Mint-Cream Lower Classroom Interior Wall
    M['SHJ_InteriorCream'] = _surface('MAT_SHJ_InteriorCream', '#DFDBD0', '#CBC5B8', rough=0.84, bump=0.07, bump_scale=42.0, ao_dirt=0.28)
    # 7. Dark Forest-Green Veranda Steel Columns & Canopy Rim (Image 2!)
    M['SHJ_VerandaGreen'] = _surface('MAT_SHJ_VerandaGreen', '#244A34', '#183424', rough=0.48, metal=0.65, bump=0.06, bump_scale=95.0, ao_dirt=0.28)
    # 8. Corrugated Galvanized Veranda Canopy Roof
    M['SHJ_CorrMetal'] = _surface('MAT_SHJ_CorrMetal', '#666E70', '#4A5052', rough=0.42, metal=0.85, bump=0.10, bump_scale=85.0, ao_dirt=0.26)
    # 9. Iconic Cerulean-Blue Steel Gate Frame (Image 2 right foreground!)
    M['SHJ_GateBlueSteel'] = _surface('MAT_SHJ_GateBlueSteel', '#3A6B96', '#2A5174', rough=0.44, metal=0.55, coat=0.18, coat_rough=0.28, bump=0.06, bump_scale=110.0, ao_dirt=0.26, ao_dist=0.12)
    # 10. Pale Sky-Blue Perimeter Compound Wall & Metal Fence (Image 2 far right!)
    M['SHJ_FencePaleBlue'] = _surface('MAT_SHJ_FencePaleBlue', '#89B2CC', '#729BB6', rough=0.66, metal=0.18, bump=0.09, bump_scale=55.0, ao_dirt=0.24)
    # 11. Rusty Twisted Rebar Rods
    M['SHJ_Rebar'] = _surface('MAT_SHJ_Rebar', '#683E28', '#42281C', rough=0.76, metal=0.72, bump=0.24, bump_scale=160.0, ao_dirt=0.35)
    # 12. Dark Aluminum Window Frames
    M['SHJ_WinFrame'] = _surface('MAT_SHJ_WinFrame', '#32363A', '#222528', rough=0.36, metal=0.85, bump=0.03)
    # 13. Architectural Window Glass (clean reflection + shadow transparent)
    m, nt, p = new_mat('MAT_SHJ_Glass')
    nt.set(p.inputs['Base Color'], hexc('#C8D8E4'))
    nt.set(p.inputs['Roughness'], 0.05)
    nt.set(p.inputs['IOR'], 1.50)
    nt.set(p.inputs['Transmission Weight'], 0.88)
    out = next(n for n in m.node_tree.nodes if n.type == 'OUTPUT_MATERIAL')
    lp = nt.n('ShaderNodeLightPath')
    tr = nt.n('ShaderNodeBsdfTransparent')
    mx = nt.n('ShaderNodeMixShader', {'Fac': lp.outputs['Is Shadow Ray']})
    nt.set(mx.inputs[1], p.outputs[0])
    nt.set(mx.inputs[2], tr.outputs[0])
    nt.set(out.inputs['Surface'], mx.outputs[0])
    M['SHJ_Glass'] = m

    # 14. Packed Hand-Painted Children's Gate Mural (2048x2048!)
    m, nt, p = new_mat('MAT_SHJ_GateMural')
    uv = nt.n('ShaderNodeTexCoord').outputs['UV']
    Po = nt.n('ShaderNodeTexCoord').outputs['Object']
    tx = nt.img('shj_mural_gate.png', uv, 'sRGB')
    nt.set(p.inputs['Base Color'], tx.outputs['Color'])
    nt.set(p.inputs['Metallic'], 0.14)
    nt.set(p.inputs['Roughness'], nt.math('ADD', 0.42, nt.math('MULTIPLY', nt.noise(Po, 14.0, 3.0, 0.55), 0.18), True))
    nt.set(p.inputs['Coat Weight'], 0.22)
    nt.set(p.inputs['Coat Roughness'], 0.30)
    nt.set(p.inputs['Normal'], nt.n('ShaderNodeBump', {'Strength': 0.05, 'Distance': 0.002, 'Height': nt.noise(Po, 95.0, 4.0, 0.6)}).outputs[0])
    M['SHJ_GateMural'] = m

    # 15. Packed Porch Children's Mural & Persian School Signboard & Chalkboard & Draped Flag
    for key, mname, fname, rgh, sheen in [
        ('SHJ_PorchMural', 'MAT_SHJ_PorchMural', 'shj_porch_mural.png', 0.72, 0.0),
        ('SHJ_SchoolSign', 'MAT_SHJ_SchoolSign', 'shj_school_sign.png', 0.38, 0.0),
        ('SHJ_Chalkboard', 'MAT_SHJ_Chalkboard', 'shj_chalkboard.png', 0.78, 0.0),
        ('SHJ_IranFlag', 'MAT_SHJ_IranFlag', 'shj_iran_flag.png', 0.88, 0.65),
    ]:
        m, nt, p = new_mat(mname)
        uv = nt.n('ShaderNodeTexCoord').outputs['UV']
        Po = nt.n('ShaderNodeTexCoord').outputs['Object']
        tx = nt.img(fname, uv, 'sRGB')
        nt.set(p.inputs['Base Color'], tx.outputs['Color'])
        nt.set(p.inputs['Roughness'], rgh)
        if sheen > 0:
            nt.set(p.inputs['Sheen Weight'], sheen)
        nt.set(p.inputs['Normal'], nt.n('ShaderNodeBump', {'Strength': 0.06, 'Distance': 0.002, 'Height': nt.noise(Po, 120.0, 3.0, 0.6)}).outputs[0])
        M[key] = m

    # 16. Multi-Scale Pulverized Concrete Rubble & Ash Mound Shader (Image 2!)
    m, nt, p = new_mat('MAT_SHJ_RubblePile')
    Po = nt.n('ShaderNodeTexCoord').outputs['Object']
    vor = nt.n('ShaderNodeTexVoronoi', {'Vector': Po, 'Scale': 9.5}, feature='F1')
    n_med = nt.noise(Po, 4.5, 6.0, 0.72)
    n_fine = nt.noise(Po, 38.0, 6.0, 0.75)
    col = nt.mix(nt.ramp(n_med, [(0.22, 0.0), (0.78, 1.0)]), hexc('#8E877D'), hexc('#ABA59B'))
    col = nt.mix(nt.ramp(vor.outputs['Distance'], [(0.15, 0.0), (0.72, 0.45)]), col, hexc('#6A655E'))
    ao = nt.n('ShaderNodeAmbientOcclusion', {'Distance': 0.6}, samples=6)
    col = nt.mix(nt.math('MULTIPLY', nt.math('SUBTRACT', 1.0, ao.outputs['AO']), 0.52, True), col, hexc('#35322E'))
    h = nt.math('ADD', nt.math('MULTIPLY', vor.outputs['Distance'], 0.62), nt.math('MULTIPLY', n_fine, 0.38))
    nt.set(p.inputs['Base Color'], col)
    nt.set(p.inputs['Roughness'], 0.94)
    nt.set(p.inputs['Normal'], nt.n('ShaderNodeBump', {'Strength': 0.62, 'Distance': 0.04, 'Height': h}).outputs[0])
    M['SHJ_Rubble'] = m

    # 17. Classroom Furniture & Environmental Storytelling Props
    M['SHJ_DeskWood'] = _surface('MAT_SHJ_DeskWood', '#BA8D58', '#986F3E', rough=0.46, coat=0.22, bump=0.06, bump_scale=65.0)
    M['SHJ_ChairBlue'] = _surface('MAT_SHJ_ChairBlue', '#3A6E9E', '#2B547A', rough=0.42, metal=0.65, bump=0.04)
    M['SHJ_BackpackPink'] = _surface('MAT_SHJ_BackpackPink', '#D46A84', '#B2526B', rough=0.82, sheen=0.45, bump=0.14, bump_scale=180.0)
    M['SHJ_PaperWhite'] = _surface('MAT_SHJ_PaperWhite', '#E8E3D5', '#CFC8B8', rough=0.88, bump=0.04)
    M['SHJ_DaisyPetal'] = _surface('MAT_SHJ_DaisyPetal', '#F4EFE4', '#DFD8C8', rough=0.48, sss=0.40, bump=0.02)
    M['SHJ_DaisyCore'] = _surface('MAT_SHJ_DaisyCore', '#E4B238', '#C49222', rough=0.62, bump=0.10, bump_scale=140.0)

    # =========================================================================
    # C. SURROUNDING NEIGHBOURHOOD, STREETS, HOMES & VEGETATION SHADERS
    # =========================================================================
    # Regional Courtyard Home Stucco — varies naturally per house via ObjectInfo -> Random!
    m, nt, p = new_mat('MAT_NB_HomeStucco')
    Po = nt.n('ShaderNodeTexCoord').outputs['Object']
    rnd = nt.n('ShaderNodeObjectInfo').outputs['Random']
    pal = nt.ramp(rnd, [
        (0.00, hexc('#D9CBB6')[:3]),  # Warm limestone cream
        (0.22, hexc('#D2B48C')[:3]),  # Sun-baked Hormozgan sand-ochre
        (0.45, hexc('#E0DBD0')[:3]),  # Chalk whitewash
        (0.68, hexc('#CCA284')[:3]),  # Pale desert terracotta-rose
        (0.86, hexc('#C8BFA8')[:3]),  # Dusty sandstone
        (1.00, hexc('#C4C9BC')[:3]),  # Pale weathered sage-lime
    ], 'LINEAR')
    n_lo = nt.noise(Po, 0.32, 4.0, 0.58)
    n_hi = nt.noise(Po, 14.0, 5.0, 0.64)
    col = nt.mix(nt.ramp(n_lo, [(0.25, 0.0), (0.80, 0.24)]), pal, hexc('#7A7064'))
    ao = nt.n('ShaderNodeAmbientOcclusion', {'Distance': 0.85}, samples=6)
    col = nt.mix(nt.math('MULTIPLY', nt.math('SUBTRACT', 1.0, ao.outputs['AO']), 0.34, True), col, hexc('#584E44'))
    nt.set(p.inputs['Base Color'], col)
    nt.set(p.inputs['Roughness'], 0.86)
    nt.set(p.inputs['Normal'], nt.n('ShaderNodeBump', {'Strength': 0.16, 'Distance': 0.015, 'Height': n_hi}).outputs[0])
    M['NB_HomeStucco'] = m

    # Varied Painted Courtyard Doors & Shop Awnings (turquoise, cerulean, sage, ochre, terracotta)
    m, nt, p = new_mat('MAT_NB_PaintedDoor')
    rnd = nt.n('ShaderNodeObjectInfo').outputs['Random']
    dcol = nt.ramp(rnd, [
        (0.0, hexc('#2B6E84')[:3]),
        (0.28, hexc('#3A7B64')[:3]),
        (0.55, hexc('#7A563C')[:3]),
        (0.80, hexc('#486888')[:3]),
        (1.0, hexc('#8E4A3E')[:3]),
    ])
    nt.set(p.inputs['Base Color'], dcol)
    nt.set(p.inputs['Metallic'], 0.35)
    nt.set(p.inputs['Roughness'], 0.48)
    M['NB_PaintedDoor'] = m

    # Colorful Courtyard Laundry Lines
    m, nt, p = new_mat('MAT_NB_Laundry')
    rnd = nt.n('ShaderNodeObjectInfo').outputs['Random']
    lcol = nt.ramp(rnd, [
        (0.0, hexc('#E2DCD0')[:3]),
        (0.25, hexc('#D6687A')[:3]),
        (0.50, hexc('#4A86B8')[:3]),
        (0.75, hexc('#E2B448')[:3]),
        (1.0, hexc('#5AA072')[:3]),
    ])
    nt.set(p.inputs['Base Color'], lcol)
    nt.set(p.inputs['Roughness'], 0.88)
    nt.set(p.inputs['Sheen Weight'], 0.65)
    M['NB_Laundry'] = m

    M['NB_RoofTar'] = _surface('MAT_NB_RoofTar', '#A69D90', '#847B70', rough=0.90, bump=0.20, bump_scale=6.0, var_scale=0.35, ao_dirt=0.32, ao_dist=0.8)
    M['NB_CourtyardWall'] = _surface('MAT_NB_CourtyardWall', '#CFC2AD', '#B4A48E', rough=0.88, bump=0.18, bump_scale=12.0, var_scale=0.45, ao_dirt=0.34, ao_dist=0.65)
    M['NB_TankBlue'] = _surface('MAT_NB_TankBlue', '#2E72B2', '#22588C', rough=0.36, coat=0.35, bump=0.03)
    M['NB_TankWhite'] = _surface('MAT_NB_TankWhite', '#DCDAD2', '#C4C0B6', rough=0.42, coat=0.22, bump=0.04)
    M['NB_ACUnit'] = _surface('MAT_NB_ACUnit', '#CFCBC2', '#B2ADA4', rough=0.46, metal=0.28, bump=0.05, ao_dirt=0.28)
    M['NB_SatDish'] = _surface('MAT_NB_SatDish', '#C6C8CA', '#A2A6AA', rough=0.38, metal=0.55, bump=0.02)
    M['NB_SportsCourt'] = _surface('MAT_NB_SportsCourt', '#2A3034', '#1F2428', rough=0.82, bump=0.16, bump_scale=14.0, var_scale=0.25)

    # Boulevard Asphalt (UV packed texture!)
    m, nt, p = new_mat('MAT_ENV_Asphalt')
    uv = nt.n('ShaderNodeTexCoord').outputs['UV']
    Po = nt.n('ShaderNodeTexCoord').outputs['Object']
    tx = nt.img('shj_asphalt_road.png', uv, 'sRGB')
    nt.set(p.inputs['Base Color'], tx.outputs['Color'])
    nt.set(p.inputs['Roughness'], nt.math('ADD', 0.62, nt.math('MULTIPLY', nt.noise(Po, 0.35, 3.0, 0.55), 0.24), True))
    nt.set(p.inputs['Normal'], nt.n('ShaderNodeBump', {'Strength': 0.18, 'Distance': 0.008, 'Height': nt.noise(Po, 18.0, 5.0, 0.7)}).outputs[0])
    M['ENV_Asphalt'] = m

    M['ENV_AsphaltPlain'] = _surface('MAT_ENV_AsphaltPlain', '#4A4946', '#3A3937', rough=0.78, bump=0.20, bump_scale=16.0, var_scale=0.25)
    M['ENV_Curb'] = _surface('MAT_ENV_Curb', '#BEB6A8', '#9A9284', rough=0.86, bump=0.14, bump_scale=18.0)

    # Schoolyard Compacted Earth, Tire Ruts, Cracked Gravel & Dust Stains (Image 2 realism!)
    m, nt, p = new_mat('MAT_ENV_YardDirt')
    Po = nt.n('ShaderNodeTexCoord').outputs['Object']
    n1 = nt.noise(Po, 0.16, 6.0, 0.65)
    n2 = nt.noise(Po, 1.8, 6.0, 0.70)
    n3 = nt.noise(Po, 14.0, 6.0, 0.75)
    vor = nt.n('ShaderNodeTexVoronoi', {'Vector': Po, 'Scale': 18.0}, feature='F1')
    # Tire-track & footpath wear streaks stretched along Y
    p_rut = nt.n('ShaderNodeVectorMath', {0: Po, 1: (1.8, 0.22, 1.0)}, operation='MULTIPLY').outputs[0]
    n_rut = nt.noise(p_rut, 0.9, 4.0, 0.62)
    col = nt.mix(nt.ramp(n1, [(0.22, 0.0), (0.80, 1.0)]), hexc('#6E6458'), hexc('#968978'))
    col = nt.mix(nt.ramp(n_rut, [(0.52, 0.0), (0.82, 0.42)]), col, hexc('#4C453D'))
    col = nt.mix(nt.ramp(n2, [(0.35, 0.0), (0.82, 0.30)]), col, hexc('#AEA494'))
    ao = nt.n('ShaderNodeAmbientOcclusion', {'Distance': 0.85}, samples=6)
    col = nt.mix(nt.math('MULTIPLY', nt.math('SUBTRACT', 1.0, ao.outputs['AO']), 0.42, True), col, hexc('#35302A'))
    h = nt.math('ADD', nt.math('MULTIPLY', n3, 0.65), nt.math('MULTIPLY', vor.outputs['Distance'], 0.35))
    nt.set(p.inputs['Base Color'], col)
    nt.set(p.inputs['Roughness'], nt.math('ADD', 0.78, nt.math('MULTIPLY', n2, 0.18), True))
    nt.set(p.inputs['Normal'], nt.n('ShaderNodeBump', {'Strength': 0.44, 'Distance': 0.025, 'Height': h}).outputs[0])
    M['ENV_YardDirt'] = m

    # Blast Crater & Pulverized Ejecta Ground (Satellite Aftermath Image 1 bottom — soft feathered radial alpha!)
    m, nt, p = new_mat('MAT_ENV_CraterScorch')
    Po = nt.n('ShaderNodeTexCoord').outputs['Generated']
    cen = nt.n('ShaderNodeVectorMath', {0: Po, 1: (0.5, 0.5, 0.5)}, operation='SUBTRACT').outputs[0]
    dist = nt.n('ShaderNodeVectorMath', {0: cen}, operation='LENGTH').outputs['Value']
    n1 = nt.noise(Po, 6.5, 5.0, 0.68)
    rad_noisy = nt.math('ADD', dist, nt.math('MULTIPLY', nt.math('SUBTRACT', n1, 0.5), 0.16))
    col = nt.ramp(rad_noisy, [
        (0.00, hexc('#2B2927')[:3]),
        (0.18, hexc('#5C5852')[:3]),
        (0.32, hexc('#ABA59B')[:3]),
        (0.48, hexc('#948978')[:3]),
    ])
    alpha_mask = nt.ramp(rad_noisy, [(0.0, 1.0), (0.30, 0.85), (0.46, 0.0)], 'EASE')
    nt.set(p.inputs['Base Color'], col)
    nt.set(p.inputs['Roughness'], 0.96)
    nt.set(p.inputs['Alpha'], alpha_mask)
    nt.set(p.inputs['Normal'], nt.n('ShaderNodeBump', {'Strength': 0.42, 'Distance': 0.03, 'Height': nt.noise(Po, 22.0, 6.0, 0.72)}).outputs[0])
    M['ENV_CraterScorch'] = m

    # Hormozgan Coastal Plain Terrain (warm sandy earth blended with irrigated spring green scrub!)
    m, nt, p = new_mat('MAT_ENV_TerrainPlain')
    Po = nt.n('ShaderNodeTexCoord').outputs['Object']
    n_mac = nt.noise(Po, 0.018, 5.0, 0.58)
    n_med = nt.noise(Po, 0.14, 5.0, 0.62)
    n_grn = nt.noise(Po, 0.045, 4.0, 0.55)
    earth = nt.mix(nt.ramp(n_mac, [(0.25, 0.0), (0.78, 1.0)]), hexc('#B8A386'), hexc('#948066'))
    scrub = nt.mix(nt.ramp(n_grn, [(0.44, 0.0), (0.72, 0.68)]), earth, hexc('#4E6B42'))
    col = nt.mix(nt.ramp(n_med, [(0.3, 0.0), (0.8, 0.22)]), scrub, hexc('#7A6C58'))
    nt.set(p.inputs['Base Color'], col)
    nt.set(p.inputs['Roughness'], 0.92)
    nt.set(p.inputs['Normal'], nt.n('ShaderNodeBump', {'Strength': 0.25, 'Distance': 0.05, 'Height': nt.noise(Po, 1.8, 5.0, 0.68)}).outputs[0])
    M['ENV_TerrainPlain'] = m

    # Distant Hormozgan Stratified Arid Mountain Ridge + Physical Aerial Perspective Haze (Dune / Sicario depth!)
    m, nt, p = new_mat('MAT_ENV_Mountain')
    Po = nt.n('ShaderNodeTexCoord').outputs['Object']
    cam_d = nt.n('ShaderNodeCameraData').outputs['View Z Depth']
    strata = nt.noise(nt.n('ShaderNodeVectorMath', {0: Po, 1: (0.012, 0.012, 0.12)}, operation='MULTIPLY').outputs[0], 1.6, 8.0, 0.68)
    crag = nt.noise(Po, 0.045, 7.0, 0.72)
    rock = nt.mix(nt.ramp(strata, [(0.22, 0.0), (0.80, 1.0)]), hexc('#8E7B69'), hexc('#5E5348'))
    rock = nt.mix(nt.ramp(crag, [(0.35, 0.0), (0.82, 0.38)]), rock, hexc('#B29F8A'))
    # Atmospheric desert perspective fade beyond 350 m -> 1400 m!
    haze_f = nt.ramp(nt.math('DIVIDE', cam_d, 1500.0, True), [(0.18, 0.0), (0.95, 0.58)], 'EASE')
    col = nt.mix(haze_f, rock, hexc('#C8BFB4'))
    nt.set(p.inputs['Base Color'], col)
    nt.set(p.inputs['Roughness'], 0.95)
    h_m = nt.math('ADD', nt.math('MULTIPLY', strata, 0.55), nt.math('MULTIPLY', crag, 0.45))
    nt.set(p.inputs['Normal'], nt.n('ShaderNodeBump', {'Strength': 0.62, 'Distance': 0.8, 'Height': h_m}).outputs[0])
    M['ENV_Mountain'] = m

    # Vegetation Shaders (with realistic Subsurface Scattering for sunlit foliage!)
    M['VEG_PalmTrunk'] = _surface('MAT_VEG_PalmTrunk', '#685440', '#4A3B2C', rough=0.90, bump=0.38, bump_scale=24.0, var_scale=2.0)
    M['VEG_PalmFrond'] = _surface('MAT_VEG_PalmFrond', '#3D6432', '#2B4C24', rough=0.56, bump=0.14, bump_scale=42.0, var_scale=1.5, sss=0.22)
    # Courtyard Shade Tree Canopy — varies organically per tree!
    m, nt, p = new_mat('MAT_VEG_TreeLeaf')
    Po = nt.n('ShaderNodeTexCoord').outputs['Object']
    rnd = nt.n('ShaderNodeObjectInfo').outputs['Random']
    gpal = nt.ramp(rnd, [(0.0, hexc('#2E5628')[:3]), (0.5, hexc('#426E34')[:3]), (1.0, hexc('#52783C')[:3])])
    col = nt.mix(nt.ramp(nt.noise(Po, 1.8, 4.0, 0.6), [(0.2, 0.0), (0.8, 0.35)]), gpal, hexc('#1E3B1A'))
    nt.set(p.inputs['Base Color'], col)
    nt.set(p.inputs['Roughness'], 0.62)
    nt.set(p.inputs['Subsurface Weight'], 0.25)
    nt.set(p.inputs['Subsurface Scale'], 0.025)
    nt.set(p.inputs['Normal'], nt.n('ShaderNodeBump', {'Strength': 0.24, 'Distance': 0.02, 'Height': nt.noise(Po, 14.0, 4.0, 0.65)}).outputs[0])
    M['VEG_TreeLeaf'] = m
    M['VEG_Bougainvillea'] = _surface('MAT_VEG_Bougainvillea', '#B82E62', '#8C1E4A', rough=0.68, sss=0.30, bump=0.18, bump_scale=22.0)

    # Vehicle Shaders (randomized regional car colors: white, silver, navy, maroon, taxi-yellow)
    m, nt, p = new_mat('MAT_VEH_Paint')
    rnd = nt.n('ShaderNodeObjectInfo').outputs['Random']
    cpal = nt.ramp(rnd, [
        (0.00, hexc('#E4E2DC')[:3]),
        (0.38, hexc('#D8D6D0')[:3]),
        (0.58, hexc('#9CA2A8')[:3]),
        (0.76, hexc('#3A4654')[:3]),
        (0.88, hexc('#D6A628')[:3]),  # Iranian yellow taxi!
        (1.00, hexc('#6E2C2E')[:3]),
    ])
    nt.set(p.inputs['Base Color'], cpal)
    nt.set(p.inputs['Metallic'], 0.45)
    nt.set(p.inputs['Roughness'], 0.22)
    nt.set(p.inputs['Coat Weight'], 0.90)
    nt.set(p.inputs['Coat Roughness'], 0.06)
    M['VEH_Paint'] = m
    M['VEH_Glass'] = _surface('MAT_VEH_Glass', '#1A242C', '#101820', rough=0.05, metal=0.15, coat=1.0, coat_rough=0.03)
    M['VEH_Tire'] = _surface('MAT_VEH_Tire', '#1A1B1D', '#121315', rough=0.85, bump=0.12, bump_scale=40.0)

    # Localized Dust / Smoke Plume Volume Material for Post-Strike Aftermath
    m = bpy.data.materials.new('MAT_FX_AftermathDust')
    m.use_nodes = True
    m.node_tree.nodes.clear()
    nt = NT(m.node_tree)
    Po = nt.n('ShaderNodeTexCoord').outputs['Generated']
    # Soft radial falloff inside volume cube + billowing noise
    cen = nt.n('ShaderNodeVectorMath', {0: Po, 1: (0.5, 0.5, 0.5)}, operation='SUBTRACT').outputs[0]
    rad_d = nt.n('ShaderNodeVectorMath', {0: cen}, operation='LENGTH').outputs['Value']
    sep = nt.n('ShaderNodeSeparateXYZ', {'Vector': Po})
    fall = nt.ramp(rad_d, [(0.0, 1.0), (0.28, 0.72), (0.48, 0.0)], 'EASE')
    billow = nt.ramp(nt.noise(Po, 3.8, 6.0, 0.68, dist=0.62), [(0.30, 0.0), (0.74, 1.0)])
    dens = nt.math('MULTIPLY', nt.math('MULTIPLY', fall, billow), 0.36, True)
    smoke_col = nt.ramp(sep.outputs['Z'], [(0.0, hexc('#141312')[:3]), (0.42, hexc('#3A3735')[:3]), (1.0, hexc('#7A7672')[:3])], 'EASE')
    vol = nt.n('ShaderNodeVolumePrincipled', {
        'Color': smoke_col, 'Density': dens, 'Anisotropy': 0.38
    })
    out = nt.n('ShaderNodeOutputMaterial')
    nt.set(out.inputs['Volume'], vol.outputs[0])
    M['FX_AftermathDust'] = m

    return M
