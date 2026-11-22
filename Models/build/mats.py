"""Unified tactile 35mm Principled materials across the Attention trilogy.
Real physical surfaces: subtle limewash plaster (zero blotchy mildew), warm oak floorboards,
luxurious crimson/oxblood velvet with sheen, smoked bronze mirrors, hand-thrown stoneware ceramics,
sheer cream linen, and warm backlit silk."""
import os
import bpy
from lib import hexc, MS, PAL, ROOT

TEX_DIR = os.path.join(ROOT, 'textures')


def tex_image(name, fname, rough=0.68, metal=0.0, coat=0.0, coat_rough=0.14, emit_strength=0.0,
              bump=0.03, bump_scale=280.0, sheen=0.0):
    """Packed sRGB image material with subtle physical micro-bump and optional controlled emission."""
    m, nt, p = new(name)
    uv = nt.n('ShaderNodeTexCoord').outputs['UV']
    tex = nt.n('ShaderNodeTexImage', {'Vector': uv})
    path = os.path.join(TEX_DIR, fname)
    img = bpy.data.images.load(path, check_existing=True)
    img.colorspace_settings.name = 'sRGB'
    try: img.pack()
    except Exception: pass
    tex.image = img
    nt.set(p.inputs['Base Color'], tex.outputs['Color'])
    nt.set(p.inputs['Roughness'], rough)
    nt.set(p.inputs['Metallic'], metal)
    if coat > 0:
        nt.set(p.inputs['Coat Weight'], coat); nt.set(p.inputs['Coat Roughness'], coat_rough)
    if sheen > 0:
        nt.set(p.inputs['Sheen Weight'], sheen); nt.set(p.inputs['Sheen Roughness'], 0.45)
    if emit_strength > 0:
        nt.set(p.inputs['Emission Color'], tex.outputs['Color'])
        nt.set(p.inputs['Emission Strength'], emit_strength)
    if bump > 0:
        P = nt.n('ShaderNodeTexCoord').outputs['Object']
        nt.set(p.inputs['Normal'], nt.n('ShaderNodeBump', {'Strength': bump, 'Distance': 0.0005, 'Height': nt.noise(P, bump_scale, 3, 0.55)}).outputs[0])
    return m


class NT:
    def __init__(s, tree): s.t = tree

    def set(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, sock)
        elif isinstance(v, bpy.types.Node): s.t.links.new(v.outputs[0], sock)
        else:
            num = isinstance(v, (int, float))
            if sock.type == 'RGBA': v = (v, v, v, 1) if num else (tuple(v) + (1,))[:4]
            elif sock.type == 'VECTOR' and num: v = (v, v, v)
            sock.default_value = v

    def n(s, typ, inp=None, **props):
        nd = s.t.nodes.new(typ)
        for k, v in props.items(): setattr(nd, k, v)
        for k, v in (inp or {}).items(): s.set(nd.inputs[k], v)
        return nd

    def math(s, op, a, b=None, clamp=False):
        nd = s.n('ShaderNodeMath', operation=op, use_clamp=clamp); s.set(nd.inputs[0], a)
        if b is not None: s.set(nd.inputs[1], b)
        return nd.outputs[0]

    def mul(s, *a):
        r = a[0]
        for x in a[1:]: r = s.math('MULTIPLY', r, x, True)
        return r

    def mix(s, f, a, b):
        nd = s.n('ShaderNodeMix', data_type='RGBA'); s.set(nd.inputs[0], f); s.set(nd.inputs[6], a); s.set(nd.inputs[7], b)
        return nd.outputs[2]

    def mixf(s, f, a, b):
        nd = s.n('ShaderNodeMix', data_type='FLOAT'); s.set(nd.inputs[0], f); s.set(nd.inputs[2], a); s.set(nd.inputs[3], b)
        return nd.outputs[0]

    def ramp(s, fac, stops, interp='LINEAR'):
        nd = s.n('ShaderNodeValToRGB'); cr = nd.color_ramp; cr.interpolation = interp
        while len(cr.elements) < len(stops): cr.elements.new(0.5)
        for e, (p, c) in zip(cr.elements, stops):
            e.position = p; e.color = (c, c, c, 1) if isinstance(c, (int, float)) else (tuple(c) + (1,))[:4]
        s.set(nd.inputs[0], fac)
        return nd.outputs[0]

    def noise(s, vec, scale, detail=2.0, rough=0.5, dist=0.0):
        return s.n('ShaderNodeTexNoise', {'Vector': vec, 'Scale': scale, 'Detail': detail, 'Roughness': rough, 'Distortion': dist}).outputs['Factor']

    def attr(s, name, out='Factor'):
        return s.n('ShaderNodeAttribute', attribute_type='OBJECT', attribute_name=name).outputs[out]


def new(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = NT(m.node_tree)
    p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    return m, nt, p


def surface(name, base, rough, metal=0.0, wear=None, chips=0.0, coat=0.0, coat_rough=0.06, grain=False, amber=None,
            mask=None, var=0.07, bump=0.08, bump_scale=140.0, dirt=0.22, dust=0.75, extra=None, var_scale=1.1):
    """Tactile organic surface with gentle low-frequency tonal variation (never blotchy digital mildew)."""
    m, nt, p = new(name)
    Po = nt.n('ShaderNodeTexCoord').outputs['Object']
    rnd = nt.n('ShaderNodeObjectInfo').outputs['Random']
    P = nt.n('ShaderNodeVectorMath', {0: Po, 1: nt.n('ShaderNodeCombineXYZ', {0: nt.math('MULTIPLY', rnd, 31.0), 1: nt.math('MULTIPLY', rnd, 17.0), 2: 0.0})}, operation='ADD').outputs[0]
    geo = nt.n('ShaderNodeNewGeometry')
    age = nt.attr('age'); a1 = nt.math('GREATER_THAN', age, 0.5); a2 = nt.math('GREATER_THAN', age, 1.5)
    nbig = nt.noise(P, var_scale, 3, 0.5); nmid = nt.noise(P, 26.0, 3, 0.55); nfine = nt.noise(P, bump_scale, 2, 0.5)
    col = hexc(base)
    vf = nt.math('MULTIPLY', nt.ramp(nbig, [(0.22, 0.0), (0.80, 1.0)]), min(var * 1.4, 0.45), True)
    c = nt.mix(vf, col, [x * 0.84 for x in col[:3]])
    h = nfine
    if grain:
        ga = nt.attr('grain')
        sv = nt.n('ShaderNodeMix', data_type='VECTOR'); nt.set(sv.inputs[0], ga)
        sv.inputs[4].default_value = (1, 1, 0.07); sv.inputs[5].default_value = (0.07, 1, 1)
        gp = nt.n('ShaderNodeVectorMath', operation='MULTIPLY'); nt.set(gp.inputs[0], P); nt.set(gp.inputs[1], sv.outputs[1])
        g = nt.noise(gp.outputs[0], 22.0, 5, 0.58, 1.2); fib = nt.noise(gp.outputs[0], 380.0, 2, 0.5)
        hi_wood = [min(1.0, x * 1.28 + 0.015) for x in col[:3]]
        c = nt.mix(nt.ramp(g, [(0.28, 0.0), (0.72, 1.0)]), nt.mix(0.42, c, [x * 0.65 for x in col[:3]]), nt.mix(0.32, c, hi_wood))
        h = nt.math('ADD', nt.math('MULTIPLY', fib, 0.65), nt.math('MULTIPLY', g, 0.45))
    if amber:
        c = nt.mix(nt.mul(a2, nt.ramp(nbig, [(0.2, 0.55), (0.8, 0.95)])), c, hexc(amber))
    rs = nt.math('ADD', rough, nt.math('MULTIPLY', nt.math('SUBTRACT', nmid, 0.5), 0.11)); ms = metal; em = 0.0
    if wear:
        whex, wmetal, wrough, amt = wear
        bev = nt.n('ShaderNodeBevel', {'Radius': 0.004}, samples=4)
        dot = nt.n('ShaderNodeVectorMath', operation='DOT_PRODUCT'); nt.set(dot.inputs[0], bev.outputs[0]); nt.set(dot.inputs[1], geo.outputs['Normal'])
        e = nt.ramp(nt.math('SUBTRACT', 1.0, dot.outputs['Value']), [(0.004, 0.0), (0.08, 1.0)])
        lo = 0.64 - 0.3 * amt
        brk = nt.ramp(nt.math('ADD', nmid, nt.math('MULTIPLY', age, 0.07)), [(lo, 0.0), (lo + 0.12, 1.0)])
        em = nt.mul(e, brk)
        if chips:
            ch = nt.math('GREATER_THAN', nt.noise(P, 21.0, 5, 0.7), nt.math('SUBTRACT', 0.82 - 0.1 * chips, nt.math('MULTIPLY', age, 0.035)))
            em = nt.math('MAXIMUM', em, ch)
        c = nt.mix(em, c, hexc(whex)); ms = nt.mixf(em, metal, wmetal); rs = nt.mixf(em, rs, wrough)
    cw = nt.math('MULTIPLY', coat, nt.math('SUBTRACT', 1.0, em)) if coat else 0.0
    if dirt:
        ao = nt.n('ShaderNodeAmbientOcclusion', {'Distance': 0.05}, samples=4, only_local=True)
        cav = nt.math('MULTIPLY', nt.math('SUBTRACT', 1.0, ao.outputs['AO']), dirt, True)
        c = nt.mix(cav, c, [x * 0.42 for x in col[:3]])
    if mask:
        vc = nt.n('ShaderNodeVertexColor', layer_name='Mask'); r = nt.n('ShaderNodeSeparateColor', {'Color': vc.outputs['Color']}).outputs['Red']
        sc = nt.math('MULTIPLY', r, nt.ramp(nmid, [(0.25, 0.35), (0.7, 1.2)]), True)
        if mask == 'scorch':
            sc = nt.mul(sc, a1); c = nt.mix(sc, c, (0.014, 0.011, 0.009)); rs = nt.mixf(sc, rs, 0.94)
        else:
            c = nt.mix(sc, c, hexc(wear[0] if wear else '#55575C')); rs = nt.mixf(sc, rs, 0.78)
        if coat: cw = nt.math('MULTIPLY', cw, nt.math('SUBTRACT', 1.0, sc))
    if dust:
        nz = nt.n('ShaderNodeSeparateXYZ', {'Vector': geo.outputs['Normal']}).outputs['Z']
        du = nt.mul(nt.ramp(nz, [(0.45, 0.0), (0.92, 1.0)]), nt.ramp(nt.noise(P, 6.0, 3), [(0.25, 0.45), (0.75, 0.95)]), a2, dust * 0.72)
        c = nt.mix(du, c, hexc('#C8C0B0')); rs = nt.mixf(du, rs, 0.94)
        if coat: cw = nt.math('MULTIPLY', cw, nt.math('SUBTRACT', 1.0, du))
    if coat:
        cw = nt.math('MULTIPLY', cw, nt.math('SUBTRACT', 1.0, nt.math('MULTIPLY', a2, 0.3)))
        nt.set(p.inputs['Coat Weight'], cw); nt.set(p.inputs['Coat Roughness'], nt.mixf(a2, coat_rough, coat_rough + 0.16))
    bn = nt.n('ShaderNodeBump', {'Strength': bump, 'Distance': 0.0006, 'Height': h})
    nt.set(p.inputs['Base Color'], c); nt.set(p.inputs['Roughness'], rs); nt.set(p.inputs['Metallic'], ms)
    nt.set(p.inputs['Normal'], bn.outputs[0])
    for k, v in (extra or {}).items(): nt.set(p.inputs[k], v)
    return m


def wood_floor(name, hex_a, hex_b, mortar='#1C130B', rough=0.34, scale=1.45, coat=0.42):
    """Authentic planked timber floor (warm school oak or cozy honey-oak floorboards)."""
    m, nt, p = new(name)
    P = nt.n('ShaderNodeTexCoord').outputs['Object']
    br = nt.n('ShaderNodeTexBrick', {
        'Vector': P, 'Color1': hexc(hex_a), 'Color2': hexc(hex_b), 'Mortar': hexc(mortar),
        'Scale': scale, 'Mortar Size': 0.006, 'Mortar Smooth': 0.15,
        'Brick Width': 1.25, 'Row Height': 0.16, 'Bias': 0.0
    }, offset=0.5, offset_frequency=2, squash=1.0)
    gp = nt.n('ShaderNodeVectorMath', {0: P, 1: (0.14, 1.6, 1.0)}, operation='MULTIPLY').outputs[0]
    gr = nt.noise(gp, 18.0, 5, 0.62, 1.1)
    c = nt.mix(nt.ramp(gr, [(0.25, 0.0), (0.78, 1.0)]), nt.mix(0.28, br.outputs['Color'], hexc(mortar)), br.outputs['Color'])
    rs = nt.math('ADD', rough, nt.math('MULTIPLY', nt.math('SUBTRACT', gr, 0.5), 0.14))
    h = nt.math('SUBTRACT', nt.math('MULTIPLY', gr, 0.35), nt.math('MULTIPLY', br.outputs['Fac'], 0.85))
    bn = nt.n('ShaderNodeBump', {'Strength': 0.14, 'Distance': 0.0018, 'Height': h})
    nt.set(p.inputs['Base Color'], c); nt.set(p.inputs['Roughness'], rs)
    nt.set(p.inputs['Coat Weight'], coat); nt.set(p.inputs['Coat Roughness'], 0.18)
    nt.set(p.inputs['Normal'], bn.outputs[0])
    return m


def velvet(name, base_hex, sheen_hex, rough=0.78, bump=0.14, scale=280.0):
    """Rich tactile velvet with Fresnel sheen for seductive drapes, booths, and plush cushions."""
    m, nt, p = new(name)
    P = nt.n('ShaderNodeTexCoord').outputs['Object']
    lw = nt.n('ShaderNodeLayerWeight', {'Blend': 0.38})
    n1 = nt.noise(P, 2.2, 3, 0.5); n2 = nt.noise(P, scale, 3, 0.65)
    base_c = hexc(base_hex); sheen_c = hexc(sheen_hex)
    c = nt.mix(nt.math('MULTIPLY', lw.outputs['Facing'], 0.55), nt.mix(nt.math('MULTIPLY', n1, 0.25), base_c, [x * 0.72 for x in base_c[:3]]), sheen_c)
    nt.set(p.inputs['Base Color'], c); nt.set(p.inputs['Roughness'], rough)
    nt.set(p.inputs['Sheen Weight'], 1.0); nt.set(p.inputs['Sheen Roughness'], 0.42); nt.set(p.inputs['Sheen Tint'], sheen_c)
    nt.set(p.inputs['Normal'], nt.n('ShaderNodeBump', {'Strength': bump, 'Distance': 0.0006, 'Height': n2}))
    return m


def her_silk():
    """Backlit nocturnal haute-couture silk silhouette: deep shadowy oxblood-velvet body
    with ONLY a delicate incandescent rose-gold & champagne Fresnel rim kiss (never flat hot-pink plastic)."""
    m, nt, p = new('T2_MAT_Her')
    lw = nt.n('ShaderNodeLayerWeight', {'Blend': 0.34})
    P = nt.n('ShaderNodeTexCoord').outputs['Object']
    weave = nt.noise(P, 260.0, 3, 0.6)
    shimmer = nt.ramp(nt.noise(P, 9.0, 3, 0.5), [(0.25, 0.8), (0.85, 1.2)])
    # Keep core dark velvety plum-crimson; light blooms gracefully ONLY along silhouette curves & pleats!
    rim = nt.ramp(lw.outputs['Facing'], [(0.42, 0.0), (0.74, 0.28), (0.95, 1.0)], 'EASE')
    core_col = hexc('#1A030B')
    mid_col = hexc('#9E1842')
    edge_col = hexc('#FFC98A')
    base_c = nt.mix(nt.ramp(lw.outputs['Facing'], [(0.3, 0.0), (0.88, 1.0)]), core_col, hexc('#4C091E'))
    em_col = nt.mix(nt.ramp(lw.outputs['Facing'], [(0.55, 0.0), (0.94, 1.0)]), mid_col, edge_col)
    em_str = nt.math('MULTIPLY', nt.math('ADD', 0.06, nt.math('MULTIPLY', rim, 3.6)), shimmer)
    nt.set(p.inputs['Base Color'], base_c)
    nt.set(p.inputs['Roughness'], 0.34)
    nt.set(p.inputs['Sheen Weight'], 1.0); nt.set(p.inputs['Sheen Roughness'], 0.35); nt.set(p.inputs['Sheen Tint'], edge_col)
    nt.set(p.inputs['Coat Weight'], 0.45); nt.set(p.inputs['Coat Roughness'], 0.18)
    nt.set(p.inputs['Normal'], nt.n('ShaderNodeBump', {'Strength': 0.06, 'Distance': 0.0004, 'Height': weave}))
    nt.set(p.inputs['Emission Color'], em_col)
    nt.set(p.inputs['Emission Strength'], em_str)
    return m


def smoked_tile():
    """Smoked-glass inlaid floor tile: dark glossy reflection when dim, rich warm underlit glow when active."""
    m, nt, p = new('T0_MAT_FloorTile')
    P = nt.n('ShaderNodeTexCoord').outputs['Object']
    # subtle inner vignette so tile edges frame the soft underglow cleanly
    ax = nt.n('ShaderNodeSeparateXYZ', {'Vector': P})
    dx = nt.math('ABSOLUTE', ax.outputs['X']); dy = nt.math('ABSOLUTE', ax.outputs['Y'])
    edge = nt.ramp(nt.math('MAXIMUM', dx, dy), [(0.20, 1.0), (0.285, 0.12)], 'EASE')
    nt.set(p.inputs['Base Color'], hexc('#0E0B10'))
    nt.set(p.inputs['Roughness'], 0.09)
    nt.set(p.inputs['Metallic'], 0.08)
    nt.set(p.inputs['Coat Weight'], 1.0); nt.set(p.inputs['Coat Roughness'], 0.04)
    nt.set(p.inputs['Emission Color'], nt.attr('tint', 'Color'))
    nt.set(p.inputs['Emission Strength'], nt.mul(nt.attr('glow'), edge))
    return m


def dusk_sky():
    """Dreamy evening twilight sky outside Track 3's window: warm peach horizon fading to deep slate-indigo."""
    m, nt, p = new('T3_MAT_DuskSky')
    tc = nt.n('ShaderNodeTexCoord').outputs['Generated']
    z = nt.n('ShaderNodeSeparateXYZ', {'Vector': tc}).outputs['Z']
    grad = nt.ramp(z, [(0.0, hexc('#E09468')[:3]), (0.24, hexc('#7A6282')[:3]), (0.56, hexc('#2C446B')[:3]), (1.0, hexc('#111F38')[:3])], 'EASE')
    nt.set(p.inputs['Base Color'], (0, 0, 0, 1))
    nt.set(p.inputs['Emission Color'], grad)
    nt.set(p.inputs['Emission Strength'], 1.75)
    return m


def flat(name, hx, rough, metal=0.0, bump=0.0, bump_scale=200.0, **inp):
    m, nt, p = new(name)
    nt.set(p.inputs['Base Color'], hexc(hx)); nt.set(p.inputs['Roughness'], rough); nt.set(p.inputs['Metallic'], metal)
    if bump:
        P = nt.n('ShaderNodeTexCoord').outputs['Object']
        nt.set(p.inputs['Normal'], nt.n('ShaderNodeBump', {'Strength': bump, 'Distance': 0.0008, 'Height': nt.noise(P, bump_scale, 3, 0.6)}))
    for k, v in inp.items(): nt.set(p.inputs[k.replace('_', ' ')], v)
    return m


def emit(name, hx, strength, attr=None, tint=None, base='#050506', rough=0.4):
    m, nt, p = new(name)
    nt.set(p.inputs['Base Color'], hexc(base)); nt.set(p.inputs['Roughness'], rough)
    nt.set(p.inputs['Emission Color'], nt.attr(tint, 'Color') if tint else hexc(hx))
    nt.set(p.inputs['Emission Strength'], nt.math('MULTIPLY', nt.attr(attr), strength) if attr else strength)
    return m


def emit_heat(name, hx, idle, heat_mul, base='#080A0E', rough=0.22):
    m, nt, p = new(name)
    nt.set(p.inputs['Base Color'], hexc(base)); nt.set(p.inputs['Roughness'], rough); nt.set(p.inputs['Metallic'], 0.2)
    nt.set(p.inputs['Emission Color'], hexc(hx))
    nt.set(p.inputs['Emission Strength'], nt.math('ADD', idle, nt.math('MULTIPLY', nt.attr('heat'), heat_mul)))
    return m


def volume(name, density, hx='#FFFFFF', aniso=0.62, noise=0.35):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = NT(m.node_tree); m.node_tree.nodes.clear()
    if noise <= 0.12:
        # Homogeneous analytical volume avoids Cycles 5.2 heterogeneous-box ray-marching artifacts & renders 2x faster
        d = nt.math('MULTIPLY', 1.0, density)
    else:
        P = nt.n('ShaderNodeTexCoord').outputs['Object']
        d = nt.math('MULTIPLY', nt.ramp(nt.noise(P, 1.8, 3, 0.55), [(0.2, 1 - noise), (0.8, 1.0)]), density)
    v = nt.n('ShaderNodeVolumePrincipled', {'Color': hexc(hx), 'Density': d, 'Anisotropy': aniso})
    o = nt.n('ShaderNodeOutputMaterial'); nt.set(o.inputs['Volume'], v.outputs[0])
    return m


def arch_glass(name, hx='#FFFFFF', rough=0.025, ior=1.48):
    """Architectural glass: glossy reflections & clean refraction for camera, transparent to shadow rays (no black caustic noise)."""
    m, nt, p = new(name)
    nt.set(p.inputs['Base Color'], hexc(hx)); nt.set(p.inputs['Roughness'], rough)
    nt.set(p.inputs['Transmission Weight'], 0.96); nt.set(p.inputs['IOR'], ior)
    out = next(n for n in m.node_tree.nodes if n.type == 'OUTPUT_MATERIAL')
    lp = nt.n('ShaderNodeLightPath'); tr = nt.n('ShaderNodeBsdfTransparent')
    mx = nt.n('ShaderNodeMixShader', {'Fac': lp.outputs['Is Shadow Ray']})
    nt.set(mx.inputs[1], p.outputs[0]); nt.set(mx.inputs[2], tr.outputs[0])
    nt.set(out.inputs['Surface'], mx.outputs[0])
    return m


def bay_floor():
    m, nt, p = new('Bay_Floor')
    P = nt.n('ShaderNodeTexCoord').outputs['Object']
    d = nt.n('ShaderNodeVectorMath', {0: P}, operation='LENGTH').outputs['Value']
    f = nt.ramp(nt.math('DIVIDE', d, nt.attr('fade')), [(0.25, 1.0), (1.0, 0.0)], 'EASE')
    nt.set(p.inputs['Base Color'], nt.mix(f, (0, 0, 0), hexc('#211E22'))); nt.set(p.inputs['Roughness'], 0.40)
    nt.set(p.inputs['Specular IOR Level'], nt.math('MULTIPLY', f, 0.45))
    return m


def mote_mat():
    """Soft translucent glowing dust mote (never renders dark black backlit specks that cause denoiser blotches)."""
    m = bpy.data.materials.new('T0_MAT_DustMote'); m.use_nodes = True; nt = NT(m.node_tree); m.node_tree.nodes.clear()
    tr = nt.n('ShaderNodeBsdfTransparent')
    em = nt.n('ShaderNodeEmission', {'Color': hexc('#FFF0D4'), 'Strength': 1.2})
    add = nt.n('ShaderNodeMixShader', {'Fac': 0.22})
    nt.set(add.inputs[1], tr.outputs[0]); nt.set(add.inputs[2], em.outputs[0])
    out = nt.n('ShaderNodeOutputMaterial'); nt.set(out.inputs['Surface'], add.outputs[0])
    return m


def _m(k): return MS[k]


DEFS = {
    # --- Shared T0 materials (tactile, slightly aged cinema craft) ---
    'PlyDesk': lambda: surface('T0_MAT_PlyDesk', _m('ply')['hex'], _m('ply')['rough'], wear=(_m('ply')['wear_hex'], 0, 0.65, 0.5), coat=0.72,
                               grain=True, amber=_m('ply')['III_hex'], mask='scuff', bump=0.08, dirt=0.25),
    'Ply': lambda: surface('T0_MAT_Ply', _m('ply')['hex'], _m('ply')['rough'], wear=(_m('ply')['wear_hex'], 0, 0.65, 0.5), coat=0.85,
                           grain=True, amber=_m('ply')['III_hex'], mask='scorch', bump=0.08, dirt=0.25),
    'Enamel': lambda: surface('T0_MAT_Enamel', _m('enamel')['hex'], _m('enamel')['rough'], wear=(_m('enamel')['chip_hex'], 1.0, 0.35, 0.45),
                              chips=0.35, coat=0.35, bump=0.03),
    'EnamelDoor': lambda: surface('T0_MAT_EnamelDoor', _m('door')['hex'], _m('door')['rough'], wear=('#4F5852', 0.0, 0.65, 0.45), chips=0.18,
                                  mask='scuff', bump=0.05, bump_scale=80, coat=0.22, coat_rough=0.26, var=0.05),
    'Rubber': lambda: surface('T0_MAT_Rubber', _m('rubber')['hex'], _m('rubber')['rough'], wear=(_m('rubber')['scuff_hex'], 0, 0.8, 0.5), bump=0.16),
    'RubberIndex': lambda: surface('T0_MAT_RubberIndex', _m('rubber')['hex'], _m('rubber')['rough'], wear=(_m('rubber')['scuff_hex'], 0, 0.8, 0.5),
                                   bump=0.16, amber='#8A8C90'),
    'Palm': lambda: surface('T0_MAT_GumPalm', _m('palm')['hex'], _m('palm')['rough'], amber=_m('palm')['III_hex'], bump=0.20, bump_scale=300,
                            extra={'Subsurface Weight': 0.15, 'Subsurface Scale': 0.004}),
    'Beads': lambda: surface('T0_MAT_Beads', _m('beads')['hex'], _m('beads')['rough'], amber=_m('beads')['III_hex'], coat=0.6, bump=0.025, var=0.04,
                             dirt=0.18, extra={'Subsurface Weight': 0.25, 'Subsurface Scale': 0.003}),
    'Badge': lambda: surface('T0_MAT_Badge', _m('badge')['hex'], _m('badge')['rough'], _m('badge')['metal'], coat=0.95, bump=0.02, dust=0.3,
                             wear=('#C9B27A', 1.0, 0.3, 0.3)),
    'BadgeText': lambda: flat('T0_MAT_BadgeText', '#F5EFE2', 0.3, Coat_Weight=0.8),
    'Cursor': lambda: emit('T0_MAT_CursorSlot', _m('cursor')['hex'], _m('cursor')['emission'], attr='on'),
    'Seams': lambda: emit('T0_MAT_ChestSeams', _m('seams')['hex'], 1.0, attr='heat'),
    'Steel': lambda: surface('T0_MAT_Steel', _m('steel')['hex'], _m('steel')['rough'], _m('steel')['metal'], bump=0.04, var=0.14),
    'Pressed': lambda: surface('T0_MAT_PressedSteel', '#6E7A80', 0.42, 0.0, wear=(_m('steel')['hex'], 1.0, 0.35, 0.5), chips=0.3, coat=0.22, bump=0.04),
    'Brass': lambda: surface('T0_MAT_Brass', '#BA924C', 0.25, 0.96, bump=0.035, var=0.14, coat=0.25),
    'JunctionBox': lambda: surface('T0_MAT_JunctionBox', '#B8BEC2', 0.40, 0.30, wear=('#52575C', 1.0, 0.30, 0.4), chips=0.2, coat=0.18,
                                   amber='#A4A8A2', mask='scorch', bump=0.06, bump_scale=220, dirt=0.32),
    'MilOlive': lambda: surface('T0_MAT_MilOlive', '#728476', 0.44, 0.22, wear=('#4F5652', 1.0, 0.32, 0.45), chips=0.28, coat=0.24,
                                amber='#626D62', mask='scorch', bump=0.06, bump_scale=180, dirt=0.32),
    'ActOchre': lambda: surface('T0_MAT_ActOchre', '#C2823A', 0.36, 0.45, wear=('#D8BC90', 1.0, 0.25, 0.4), chips=0.2, coat=0.30, bump=0.035, dirt=0.28),
    'MachAlum': lambda: surface('T0_MAT_MachAlum', '#C2C8CD', 0.28, 0.90, wear=('#E2E6EA', 1.0, 0.20, 0.4), bump=0.025, bump_scale=320, var=0.12, dirt=0.30),
    'LockRed': lambda: surface('T0_MAT_LockRed', '#C42B25', 0.28, 0.32, wear=('#584A48', 1.0, 0.34, 0.38), chips=0.22, coat=0.68, bump=0.02, dirt=0.25),
    'CautionYellow': lambda: surface('T0_MAT_CautionYellow', '#C99D28', 0.48, 0.0, wear=('#3E3C39', 0.8, 0.5, 0.4), chips=0.3, bump=0.04, dirt=0.3),
    'OpticGlass': lambda: flat('T0_MAT_OpticGlass', '#03060B', 0.012, 0.08, Transmission_Weight=0.45, IOR=1.58, Coat_Weight=1.0, Coat_Roughness=0.01),
    'SmokyPoly': lambda: flat('T0_MAT_SmokyPoly', '#465866', 0.07, 0.0, Transmission_Weight=0.88, IOR=1.56, Coat_Weight=0.95, Coat_Roughness=0.03),
    'PCB': lambda: surface('T0_MAT_PCB', '#182C26', 0.40, 0.18, coat=0.42, bump=0.10, bump_scale=340, var=0.08, dirt=0.25),
    'CoreAmber': lambda: emit_heat('T0_MAT_CoreAmber', '#FFB236', 2.6, 2.2),
    'CoreCyan': lambda: emit_heat('T0_MAT_CoreCyan', '#34DDF0', 2.2, 1.8),
    'Foil': lambda: flat('T0_MAT_GoldFoil', _m('foil')['hex'], _m('foil')['rough'], _m('foil')['metal'], bump=0.35, bump_scale=110),
    'Petal': lambda: flat('T0_MAT_Petal', _m('petal')['hex'], _m('petal')['rough'], Transmission_Weight=_m('petal')['transmission'],
                          Subsurface_Weight=0.5, Subsurface_Scale=0.005, bump=0.08, bump_scale=500),
    'PetalBruised': lambda: flat('T0_MAT_PetalBruised', '#DDD5C5', 0.58, Transmission_Weight=0.18, bump=0.3, bump_scale=300),
    'Stem': lambda: flat('T0_MAT_Stem', '#5C7B4E', 0.52, bump=0.14, Subsurface_Weight=0.25, Subsurface_Scale=0.003),
    'Pollen': lambda: flat('T0_MAT_Pollen', '#E4B83E', 0.78, bump=0.45),
    'WarmGrey': lambda: surface('T0_MAT_WarmGrey', _m('warmgrey')['hex'], _m('warmgrey')['rough'], _m('warmgrey')['metal'],
                                wear=('#BFB8AC', 0.8, 0.32, 0.35), bump=0.06, bump_scale=360),
    'Paper': lambda: flat('T0_MAT_Paper', _m('paper')['hex'], _m('paper')['rough'], bump=0.14, bump_scale=550),
    'PaperShade': lambda: flat('T0_MAT_PaperShade', '#FAF0DC', 0.72, Transmission_Weight=0.42, Subsurface_Weight=0.45,
                               Subsurface_Scale=0.01, Emission_Color=hexc('#FFCA82'), Emission_Strength=0.45, bump=0.12, bump_scale=380),
    'PaperRed': lambda: flat('T0_MAT_PaperRed', PAL['I']['red'], 0.78),
    'Black': lambda: flat('T0_MAT_Cavity', '#050506', 0.95),
    'Glass': lambda: arch_glass('T0_MAT_Glass', '#FFFFFF', 0.025, 1.48),
    'WireGlass': lambda: flat('T0_MAT_WiredGlass', '#DCE4E2', 0.05, Transmission_Weight=0.92, IOR=1.45, bump=0.04, bump_scale=40),
    'Lens': lambda: flat('T0_MAT_Lens', '#101418', 0.02, Transmission_Weight=0.6, Coat_Weight=1.0),
    'Chrome': lambda: flat('T0_MAT_Chrome', '#EAEAE8', 0.04, 1.0),
    'Screen': lambda: emit('T0_MAT_ScreenBoot', PAL['boot']['blue'], 1.8, attr='on'),
    'ScreenText': lambda: emit('T0_MAT_ScreenText', PAL['boot']['text'], 5.0, attr='on'),
    'ScreenOff': lambda: flat('T0_MAT_ScreenOff', '#0B0C0E', 0.22),
    'Key': lambda: surface('T0_MAT_Keycap', '#DDD6C8', 0.46, bump=0.06, dust=0.5, var=0.04),
    'KeyWorn': lambda: flat('T0_MAT_KeycapWorn', '#EDE7D8', 0.14, Coat_Weight=0.65),
    'LaptopShell': lambda: surface('T0_MAT_LaptopShell', '#CBC3B5', 0.40, wear=('#DFD9CE', 0.12, 0.35, 0.25), bump=0.03, bump_scale=460, var=0.02, dirt=0.08, dust=0.10),
    'Tile': lambda: smoked_tile(),
    'TileFrame': lambda: surface('T0_MAT_TileFrame', '#8A6C3B', 0.28, 0.92, bump=0.03, var=0.1),
    'Skin': lambda: surface('T0_MAT_Skin', '#C8967B', 0.44, bump=0.14, bump_scale=650, var=0.04, dirt=0.12, dust=0,
                            extra={'Subsurface Weight': 0.55, 'Subsurface Scale': 0.008, 'Subsurface Radius': (1.0, 0.38, 0.22)}),
    'Nail': lambda: flat('T0_MAT_Nail', '#DEBAA9', 0.24, Coat_Weight=0.45),
    'Uniform': lambda: velvet('T0_MAT_UniformCloth', '#1D222B', '#303846', rough=0.88, bump=0.22, scale=480),
    'Braid': lambda: surface('T0_MAT_CuffBraid', '#A68846', 0.38, 0.85, bump=0.35, bump_scale=600, var=0.08, dust=0),
    'Shirt': lambda: flat('T0_MAT_ShirtCuff', '#EDE9DF', 0.78, bump=0.18, bump_scale=800, Sheen_Weight=0.35),
    'Haze': lambda: volume('T0_MAT_Haze', 0.0048, '#F6EFE6', 0.55, 0.06),
    'HazeClub': lambda: volume('T2_MAT_HazeClub', 0.010, '#F5C4CE', 0.68, 0.08),
    'HazeCozy': lambda: volume('T3_MAT_HazeCozy', 0.0045, '#FFE8C8', 0.55, 0.05),
    'Mote': lambda: mote_mat(),

    # --- Track I: Cozy 3-image pastel botanical/PCB classroom (sky-mist, celadon mint, lotus pink, cobalt, orchid, honey oak) ---
    'PlasterI': lambda: surface('T1_MAT_Plaster', '#EAF4FF', 0.86, bump=0.09, bump_scale=58, var=0.035, var_scale=0.65, dirt=0.10, dust=0),
    'DadoI': lambda: surface('T1_MAT_Dado', '#A4CBB8', 0.50, bump=0.06, bump_scale=65, var=0.04, var_scale=0.75, dirt=0.12, dust=0, coat=0.18, coat_rough=0.28),
    'DadoGrooveI': lambda: surface('T1_MAT_DadoGroove', '#7CA694', 0.60, bump=0.05, var=0.03, dirt=0.15, dust=0),
    'CreamTrimI': lambda: surface('T1_MAT_CreamTrim', '#FAF3F2', 0.44, coat=0.24, coat_rough=0.26, bump=0.03, var=0.025, dirt=0.08, dust=0),
    'Lino': lambda: wood_floor('T1_MAT_Lino', '#CCA072', '#B5885B', '#583D2A', rough=0.35, scale=1.45, coat=0.45),
    'TrimWood': lambda: surface('T1_MAT_TrimWood', '#BD8F60', 0.40, grain=True, coat=0.56, coat_rough=0.18, bump=0.05, dirt=0.12, dust=0),
    'CastIron': lambda: surface('T1_MAT_CastIron', '#6B85CA', 0.42, 0.25, wear=('#9DB2E6', 0.4, 0.35, 0.25), coat=0.32, bump=0.10, bump_scale=180, var=0.06, dirt=0.18, dust=0),
    'Night': lambda: emit('T1_MAT_NightSky', '#131F44', 0.42),
    'Blind': lambda: flat('T1_MAT_Blind', '#DEDAD0', 0.56, Transmission_Weight=0.08),
    # Opaque blush-ivory blinds for Track 1 so cobalt moonlight slices razor-sharp interrogation bars!
    'BlindI': lambda: flat('T1_MAT_BlindI', '#F6ECF2', 0.52, Transmission_Weight=0.0, Coat_Weight=0.12),
    'Chalk': lambda: flat('T1_MAT_ScreenWhite', '#F4F4F0', 0.94),
    'Cork': lambda: surface('T1_MAT_Cork', '#BA9064', 0.90, bump=0.45, bump_scale=160, var=0.06, dirt=0.12, dust=0),
    'Tube': lambda: emit('T1_MAT_FluoroTube', '#F2F5FA', 1.0, attr='on', base='#EAECEB'),
    'WhitePlastic': lambda: flat('T0_MAT_WhitePlastic', '#F3ECEE', 0.38, bump=0.03),
    'Tin': lambda: surface('T1_MAT_Tin', '#668CE0', 0.30, 0.45, wear=('#C8D4EA', 1.0, 0.28, 0.32), chips=0.28, coat=0.48, bump=0.035),
    'RedPlastic': lambda: flat('T1_MAT_RedPlastic', '#CE4C7A', 0.26, Coat_Weight=0.58),
    'Crayon': lambda: flat('T1_MAT_CrayonRed', PAL['I']['red'], 0.88, bump=0.4, bump_scale=700),
    'CrayonBlue': lambda: flat('T1_MAT_CrayonBlue', '#5E88A6', 0.88, bump=0.4, bump_scale=700),
    'CrayonDark': lambda: flat('T1_MAT_CrayonDark', '#1E2744', 0.90, bump=0.4, bump_scale=700),
    # Track 1 dedicated classroom furniture swaps (never alters T0/T2/T3!)
    'T1_DeskEnamel': lambda: surface('T1_MAT_DeskEnamel', '#5E82D6', 0.36, 0.15, wear=('#8BA8EC', 0.6, 0.3, 0.25), coat=0.42, bump=0.03, dirt=0.14, dust=0),
    'T1_DeskPly': lambda: surface('T1_MAT_DeskPly', '#D6AC7C', 0.42, wear=('#BC905E', 0, 0.58, 0.35), coat=0.68, grain=True, bump=0.06, dirt=0.16, dust=0),
    'T1_DoorEnamel': lambda: surface('T1_MAT_DoorEnamel', '#8DBBA8', 0.44, wear=('#6B9684', 0.0, 0.6, 0.3), coat=0.28, bump=0.04, var=0.04, dirt=0.12, dust=0),
    'T1_CartEnamel': lambda: surface('T1_MAT_CartEnamel', '#728FD2', 0.38, 0.18, wear=('#A0B5E6', 0.7, 0.32, 0.25), coat=0.34, bump=0.035, dirt=0.14, dust=0),
    # Track 1 storybook 3-image palette accents (lotus pink, berry, mint, periwinkle, cobalt, orchid, pollen gold)
    'T1_LotusPink': lambda: flat('T1_MAT_LotusPink', '#F4A6C4', 0.58, Subsurface_Weight=0.25, Subsurface_Scale=0.004, bump=0.06),
    'T1_LotusDeep': lambda: flat('T1_MAT_LotusDeep', '#E27EA6', 0.54, Subsurface_Weight=0.22, Subsurface_Scale=0.004, bump=0.06),
    'T1_BerryPlum': lambda: flat('T1_MAT_BerryPlum', '#9C4464', 0.62, bump=0.08),
    'T1_MintLeaf': lambda: flat('T1_MAT_MintLeaf', '#B8E0C6', 0.56, Subsurface_Weight=0.24, Subsurface_Scale=0.004, bump=0.06),
    'T1_SkyMist': lambda: flat('T1_MAT_SkyMist', '#C8E4FE', 0.58, bump=0.05),
    'T1_Periwinkle': lambda: flat('T1_MAT_Periwinkle', '#849EE8', 0.56, bump=0.06),
    'T1_PollenGold': lambda: flat('T1_MAT_PollenGold', '#F3DA94', 0.52, bump=0.08),
    'T1_CobaltGlaze': lambda: flat('T1_MAT_CobaltGlaze', '#2458DC', 0.18, Coat_Weight=0.92, Coat_Roughness=0.06, bump=0.03, bump_scale=300),
    'T1_SakuraGlaze': lambda: flat('T1_MAT_SakuraGlaze', '#F4A8C6', 0.18, Coat_Weight=0.90, Coat_Roughness=0.06, bump=0.03, bump_scale=300),
    'T1_MintGlaze': lambda: flat('T1_MAT_MintGlaze', '#B4E2C4', 0.20, Coat_Weight=0.88, Coat_Roughness=0.07, bump=0.03, bump_scale=300),
    'T1_OrchidGlaze': lambda: flat('T1_MAT_OrchidGlaze', '#DF74D0', 0.20, Coat_Weight=0.88, Coat_Roughness=0.07, bump=0.03, bump_scale=300),
    'T1_CreamGlaze': lambda: flat('T1_MAT_CreamGlaze', '#FAF2F4', 0.20, Coat_Weight=0.88, Coat_Roughness=0.07, bump=0.03, bump_scale=300),
    'T1_VelvetBlush': lambda: velvet('T1_MAT_VelvetBlush', '#F09EC0', '#FFD2E6', rough=0.86, bump=0.28, scale=240),
    'T1_VelvetMint': lambda: velvet('T1_MAT_VelvetMint', '#A4D4BA', '#D2F2E0', rough=0.86, bump=0.28, scale=240),
    'T1_VelvetPeri': lambda: velvet('T1_MAT_VelvetPeri', '#7E98E0', '#B4C8FA', rough=0.86, bump=0.26, scale=240),
    # Stark industrial hanging interrogation pendant shade & blinding clinical bulb
    'T1_InterrogShade': lambda: surface('T1_MAT_InterrogShade', '#141926', 0.34, 0.42, wear=('#3A455A', 0.8, 0.3, 0.22), coat=0.28, bump=0.03, dust=0),
    'T1_InterrogInner': lambda: flat('T1_MAT_InterrogInner', '#EEF5FF', 0.26, Coat_Weight=0.5),
    'T1_InterrogBulb': lambda: emit('T1_MAT_InterrogBulb', '#EDF5FF', 46.0, attr='on', base='#DCE8FA', rough=0.18),
    # Packed Track 1 bespoke artwork & Easter egg materials
    'T1_BlackboardArt': lambda: tex_image('T1_MAT_BlackboardArt', 't1_blackboard_chalk.png', rough=0.88, bump=0.08, bump_scale=180),
    'T1_KoiLotusPoster': lambda: tex_image('T1_MAT_KoiLotusPoster', 't1_koi_lotus_poster.png', rough=0.68, coat=0.18, bump=0.025),
    'T1_FloralCircuitChart': lambda: tex_image('T1_MAT_FloralCircuitChart', 't1_floral_circuit_chart.png', rough=0.68, coat=0.18, bump=0.025),
    'T1_MagentaPCB': lambda: tex_image('T1_MAT_MagentaPCB', 't1_magenta_pcb_subfloor.png', rough=0.22, metal=0.20, coat=0.78, coat_rough=0.08, emit_strength=0.24, bump=0.06),
    'T1_FloorGlass': lambda: arch_glass('T1_MAT_FloorGlass', '#F8F2FC', 0.04, 1.12),
    'T1_NotebookSpread': lambda: tex_image('T1_MAT_NotebookSpread', 't1_open_notebook.png', rough=0.82, bump=0.04, bump_scale=320),
    'T1_LunchboxDecal': lambda: tex_image('T1_MAT_LunchboxDecal', 't1_lunchbox_sticker.png', rough=0.26, coat=0.65, bump=0.015),
    'T1_WovenRug': lambda: tex_image('T1_MAT_WovenRug', 't1_woven_rug.png', rough=0.94, bump=0.26, bump_scale=420, sheen=0.45),

    # --- Track II: Seductive velvet mirror hall (In the Mood for Love / nocturnal supper-club) ---
    'WallII': lambda: velvet('T2_MAT_Wall', '#230A15', '#5C1830', rough=0.80, bump=0.10, scale=220),
    'Walnut': lambda: surface('T2_MAT_Walnut', '#3B2217', 0.32, grain=True, coat=0.72, coat_rough=0.12, bump=0.06, var=0.08, dirt=0.22, dust=0),
    'VelvetCurtain': lambda: velvet('T2_MAT_VelvetCurtain', '#420918', '#8A1A38', rough=0.84, bump=0.14, scale=260),
    'VelvetBooth': lambda: velvet('T2_MAT_VelvetBooth', '#340714', '#72142E', rough=0.82, bump=0.15, scale=280),
    'SmokedMirror': lambda: flat('T2_MAT_SmokedMirror', '#1D151B', 0.045, 0.90, Coat_Weight=1.0, Coat_Roughness=0.02),
    'AntiqueBrass': lambda: surface('T2_MAT_AntiqueBrass', '#C0964E', 0.22, 0.96, bump=0.025, var=0.10, coat=0.2, dirt=0.2, dust=0),
    'ObsidianFloor': lambda: surface('T2_MAT_ObsidianFloor', '#0D090E', 0.11, 0.06, coat=0.92, coat_rough=0.06, bump=0.02, var=0.05, dirt=0.1, dust=0),
    'CeilII': lambda: surface('T2_MAT_CeilingTile', '#160D14', 0.78, bump=0.08, bump_scale=80, var=0.05, dirt=0.2, dust=0),
    'FloorII': lambda: flat('T2_MAT_Subfloor', '#09070B', 0.45),
    'Table': lambda: surface('T2_MAT_TableLaminate', '#3C2318', 0.28, grain=True, coat=0.82, coat_rough=0.10, bump=0.04, var=0.08, dirt=0.18, dust=0),
    'RackSteel': lambda: surface('T2_MAT_RackSteel', '#2E1B13', 0.34, 0.15, grain=True, coat=0.6, bump=0.05, var=0.08, dust=0),
    'Her': lambda: her_silk(),
    'HerRibbon': lambda: emit('T2_MAT_HerRibbon', '#FFB86C', 2.4, base='#240812', rough=0.25),
    'HerSpark': lambda: emit('T2_MAT_HerSpark', '#FFD6A0', 6.5, base='#200810', rough=0.2),
    'ClubScreen': lambda: emit('T2_MAT_ClubScreen', '#38131A', 0.55, attr='on', base='#120609', rough=0.16),
    'ClubInk': lambda: emit('T2_MAT_ClubInk', '#FFC47A', 3.4, attr='on'),
    'SconceGlow': lambda: emit('T2_MAT_SconceGlow', '#FFAE52', 6.5, attr='on', base='#3E2818', rough=0.3),
    'CandleGlow': lambda: emit('T2_MAT_CandleGlow', '#FF9F3E', 10.0, attr='on', base='#422410', rough=0.25),
    'Smoke': lambda: volume('T2_MAT_VentSmoke', 2.4, '#C8B8C0', 0.45, 0.65),
    'Strip': lambda: emit('T2_MAT_RackStrip', '#FFBA64', 1.0, attr='glow', tint='tint', base='#24160E', rough=0.25),

    # --- Track III: Cozy, cute, warm real human room (zero technical / surveillance look) ---
    'CozyWall': lambda: surface('T3_MAT_CozyWall', PAL['III']['cream'], 0.88, bump=0.09, bump_scale=65, var=0.035, var_scale=0.6, dirt=0.12, dust=0),
    'CozyWainscot': lambda: surface('T3_MAT_CozyWainscot', PAL['III']['teal'], 0.62, bump=0.06, bump_scale=85, var=0.04, var_scale=0.8, dirt=0.14, dust=0, coat=0.12, coat_rough=0.35),
    'WainscotGroove': lambda: surface('T3_MAT_WainscotGroove', '#6A887E', 0.68, bump=0.05, var=0.03, dirt=0.18, dust=0),
    'CreamTrim': lambda: surface('T3_MAT_CreamTrim', '#F5EFE2', 0.46, coat=0.24, coat_rough=0.28, bump=0.03, var=0.03, dirt=0.10, dust=0),
    'CozyOakFloor': lambda: wood_floor('T3_MAT_OakFloor', '#C49562', '#AC7E4D', '#4A311A', rough=0.34, scale=1.5, coat=0.45),
    'HoneyOak': lambda: surface('T3_MAT_HoneyOak', '#C5945E', 0.40, grain=True, coat=0.58, coat_rough=0.18, bump=0.06, var=0.06, dirt=0.14, dust=0),
    'DarkWood': lambda: surface('T3_MAT_ChairWood', '#A67546', 0.40, grain=True, coat=0.55, coat_rough=0.20, bump=0.06, var=0.06, dirt=0.14, dust=0),
    'LinenCurtain': lambda: flat('T3_MAT_LinenCurtain', '#F8F2E6', 0.84, Transmission_Weight=0.26, Subsurface_Weight=0.48,
                                 Subsurface_Scale=0.015, Sheen_Weight=0.65, bump=0.16, bump_scale=420),
    'Teal': lambda: velvet('T3_MAT_TealCloth', '#6A9287', '#94B8AE', rough=0.84, bump=0.14, scale=320),
    'KnitCream': lambda: velvet('T3_MAT_KnitCream', '#EFE4D2', '#FFF9EE', rough=0.92, bump=0.35, scale=220),
    'KnitRose': lambda: velvet('T3_MAT_KnitRose', '#CC8A72', '#E8B4A0', rough=0.90, bump=0.32, scale=220),
    'Rug': lambda: velvet('T3_MAT_Rug', '#E4D8C2', '#F5ECDC', rough=0.95, bump=0.55, scale=260),
    'RugBorder': lambda: velvet('T3_MAT_RugSage', '#73948B', '#96B5AC', rough=0.95, bump=0.50, scale=260),
    'RugTerra': lambda: velvet('T3_MAT_RugTerra', '#BC7154', '#D6947A', rough=0.95, bump=0.50, scale=260),
    'Ceramic': lambda: flat('T3_MAT_Ceramic', '#F4ECE0', 0.22, Coat_Weight=0.85, Coat_Roughness=0.08, bump=0.04, bump_scale=300),
    'Terracotta': lambda: surface('T3_MAT_Terracotta', '#BE6E4F', 0.78, bump=0.16, bump_scale=280, var=0.07, dirt=0.16, dust=0),
    'GlazeSage': lambda: flat('T3_MAT_GlazeSage', '#84A69A', 0.22, Coat_Weight=0.85, Coat_Roughness=0.08, bump=0.04, bump_scale=300),
    'GlazeButter': lambda: flat('T3_MAT_GlazeButter', '#E8CE8E', 0.24, Coat_Weight=0.82, Coat_Roughness=0.10, bump=0.04, bump_scale=300),
    'GlazeBlue': lambda: flat('T3_MAT_GlazeBlue', '#869EB2', 0.24, Coat_Weight=0.82, Coat_Roughness=0.10, bump=0.04, bump_scale=300),
    'GlazeRose': lambda: flat('T3_MAT_GlazeRose', '#D49A89', 0.24, Coat_Weight=0.82, Coat_Roughness=0.10, bump=0.04, bump_scale=300),
    'Wicker': lambda: surface('T3_MAT_Wicker', '#B99262', 0.78, bump=0.45, bump_scale=180, var=0.09, dirt=0.22, dust=0),
    'PlantLeaf': lambda: flat('T3_MAT_PlantLeaf', '#547855', 0.48, Subsurface_Weight=0.35, Subsurface_Scale=0.006, bump=0.08, bump_scale=400),
    'Soil': lambda: flat('T3_MAT_Soil', '#34261C', 0.98, bump=0.75, bump_scale=240),
    'BookTeal': lambda: flat('T3_MAT_BookTeal', '#628B82', 0.76, bump=0.22, bump_scale=400),
    'BookPaper': lambda: flat('T3_MAT_BookPaper', '#EBDDC6', 0.80, bump=0.22, bump_scale=400),
    'BookGrey': lambda: flat('T3_MAT_BookGrey', '#6E7B85', 0.76, bump=0.22, bump_scale=400),
    'BookTerra': lambda: flat('T3_MAT_BookTerra', '#B8664B', 0.76, bump=0.22, bump_scale=400),
    'BookOchre': lambda: flat('T3_MAT_BookOchre', '#C99B4E', 0.76, bump=0.22, bump_scale=400),
    'BookNavy': lambda: flat('T3_MAT_BookNavy', '#3E526B', 0.76, bump=0.22, bump_scale=400),
    'PleatedShade': lambda: flat('T3_MAT_PleatedShade', '#FBF0DC', 0.72, Transmission_Weight=0.35, Subsurface_Weight=0.55,
                                 Subsurface_Scale=0.015, Emission_Color=hexc('#FFD08A'), Emission_Strength=2.2, bump=0.12, bump_scale=420),
    'AkariPaper': lambda: flat('T3_MAT_AkariPaper', '#FDF3DF', 0.78, Subsurface_Weight=0.5, Emission_Color=hexc('#FFC778'),
                               Emission_Strength=2.8, bump=0.14, bump_scale=350),
    'FairyBulb': lambda: emit('T3_MAT_FairyBulb', '#FFD182', 14.0, base='#5A3A18', rough=0.2),
    'DovecoteScreen': lambda: emit('T3_MAT_DovecoteScreen', '#EFE3CA', 0.58, attr='on', base='#E8DCC4', rough=0.45),
    'DovecoteInk': lambda: flat('T3_MAT_DovecoteInk', '#050404', 1.0, Specular_IOR_Level=0.0),
    'DuskSky': lambda: dusk_sky(),
    'Cable': lambda: flat('T3_MAT_Cable', '#2C2824', 0.65, bump=0.25, bump_scale=600),
    'Lamp': lambda: emit('T3_MAT_LampGlow', PAL['III']['lamp'], 35.0),
    'LedRed': lambda: emit('T0_MAT_LedRed', '#E8382E', 10.0), 'LedGreen': lambda: emit('T0_MAT_LedGreen', '#4AD48A', 5.0),
    'LedAmber': lambda: emit('T0_MAT_LedAmber', PAL['II']['amber'], 5.5), 'LedCyan': lambda: emit('T0_MAT_LedCyan', PAL['II']['cyan'], 5.0),
    'LedMagenta': lambda: emit('T0_MAT_LedMagenta', PAL['II']['magenta'], 5.5),
    'Bay_Cyc': lambda: bay_floor(),
    'Bay_Label': lambda: emit('Bay_Label', '#F2EFE4', 1.5),
}
ALIAS = {}


def get(key):
    name = ALIAS.get(key)
    if name and name in bpy.data.materials: return bpy.data.materials[name]
    for m in bpy.data.materials:
        if m.get('key') == key: ALIAS[key] = m.name; return m
    m = DEFS[key](); m['key'] = key; ALIAS[key] = m.name
    return m
