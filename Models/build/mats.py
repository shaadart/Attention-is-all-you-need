"""Procedural Principled materials. Hex / roughness / metallic come from _spec.json (Bible Tab 3/4).
Age variants: one material, object custom prop 'age' (0 = I, 1 = II, 2 = III) switches the mask states."""
import bpy
from lib import hexc, MS, PAL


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
            mask=None, var=0.10, bump=0.12, bump_scale=140.0, dirt=0.35, dust=0.8, extra=None):
    """wear = (hex, metal, rough, amount) at bevelled edges. mask: 'scorch' (age >= 1, soot) or 'scuff' (always)."""
    m, nt, p = new(name)
    Po = nt.n('ShaderNodeTexCoord').outputs['Object']
    rnd = nt.n('ShaderNodeObjectInfo').outputs['Random']   # every instance wears differently
    P = nt.n('ShaderNodeVectorMath', {0: Po, 1: nt.n('ShaderNodeCombineXYZ', {0: nt.math('MULTIPLY', rnd, 31.0), 1: nt.math('MULTIPLY', rnd, 17.0), 2: 0.0})}, operation='ADD').outputs[0]
    geo = nt.n('ShaderNodeNewGeometry')
    age = nt.attr('age'); a1 = nt.math('GREATER_THAN', age, 0.5); a2 = nt.math('GREATER_THAN', age, 1.5)
    nbig = nt.noise(P, 4.0, 4, 0.55); nmid = nt.noise(P, 38.0, 4, 0.65); nfine = nt.noise(P, bump_scale, 2, 0.5)
    col = hexc(base); c = nt.mix(nt.math('MULTIPLY', nbig, var * 2), col, [x * 0.7 for x in col[:3]])
    h = nfine
    if grain:
        ga = nt.attr('grain')  # 0: grain runs along Z, 1: along X
        sv = nt.n('ShaderNodeMix', data_type='VECTOR'); nt.set(sv.inputs[0], ga)
        sv.inputs[4].default_value = (1, 1, 0.07); sv.inputs[5].default_value = (0.07, 1, 1)
        gp = nt.n('ShaderNodeVectorMath', operation='MULTIPLY'); nt.set(gp.inputs[0], P); nt.set(gp.inputs[1], sv.outputs[1])
        g = nt.noise(gp.outputs[0], 26.0, 6, 0.62, 1.4); fib = nt.noise(gp.outputs[0], 420.0, 2, 0.5)
        c = nt.mix(nt.ramp(g, [(0.3, 0.0), (0.7, 1.0)]), nt.mix(0.5, c, [x * 0.62 for x in col[:3]]), nt.mix(0.25, c, (1, 0.93, 0.8)))
        h = nt.math('ADD', nt.math('MULTIPLY', fib, 0.7), nt.math('MULTIPLY', g, 0.5))
    if amber:
        c = nt.mix(nt.mul(a2, nt.ramp(nbig, [(0.2, 0.6), (0.8, 1.0)])), c, hexc(amber))
    rs = nt.math('ADD', rough, nt.math('MULTIPLY', nt.math('SUBTRACT', nmid, 0.5), 0.14)); ms = metal; em = 0.0
    if wear:
        whex, wmetal, wrough, amt = wear
        bev = nt.n('ShaderNodeBevel', {'Radius': 0.004}, samples=4)
        dot = nt.n('ShaderNodeVectorMath', operation='DOT_PRODUCT'); nt.set(dot.inputs[0], bev.outputs[0]); nt.set(dot.inputs[1], geo.outputs['Normal'])
        e = nt.ramp(nt.math('SUBTRACT', 1.0, dot.outputs['Value']), [(0.004, 0.0), (0.08, 1.0)])
        lo = 0.64 - 0.3 * amt
        brk = nt.ramp(nt.math('ADD', nmid, nt.math('MULTIPLY', age, 0.07)), [(lo, 0.0), (lo + 0.12, 1.0)])
        em = nt.mul(e, brk)
        if chips:
            ch = nt.math('GREATER_THAN', nt.noise(P, 21.0, 5, 0.7), nt.math('SUBTRACT', 0.80 - 0.1 * chips, nt.math('MULTIPLY', age, 0.035)))
            em = nt.math('MAXIMUM', em, ch)
        c = nt.mix(em, c, hexc(whex)); ms = nt.mixf(em, metal, wmetal); rs = nt.mixf(em, rs, wrough)
    cw = nt.math('MULTIPLY', coat, nt.math('SUBTRACT', 1.0, em)) if coat else 0.0
    if dirt:
        ao = nt.n('ShaderNodeAmbientOcclusion', {'Distance': 0.035}, samples=4, only_local=True)
        cav = nt.math('MULTIPLY', nt.math('SUBTRACT', 1.0, ao.outputs['AO']), dirt, True)
        c = nt.mix(cav, c, [x * 0.25 for x in col[:3]])
    if mask:
        vc = nt.n('ShaderNodeVertexColor', layer_name='Mask'); r = nt.n('ShaderNodeSeparateColor', {'Color': vc.outputs['Color']}).outputs['Red']
        sc = nt.math('MULTIPLY', r, nt.ramp(nmid, [(0.25, 0.35), (0.7, 1.3)]), True)
        if mask == 'scorch':
            sc = nt.mul(sc, a1); c = nt.mix(sc, c, (0.012, 0.009, 0.007)); rs = nt.mixf(sc, rs, 0.95)
        else:
            c = nt.mix(sc, c, hexc(wear[0] if wear else '#55575C')); rs = nt.mixf(sc, rs, 0.8)
        if coat: cw = nt.math('MULTIPLY', cw, nt.math('SUBTRACT', 1.0, sc))
    if dust:
        nz = nt.n('ShaderNodeSeparateXYZ', {'Vector': geo.outputs['Normal']}).outputs['Z']
        du = nt.mul(nt.ramp(nz, [(0.35, 0.0), (0.9, 1.0)]), nt.ramp(nt.noise(P, 9.0, 3), [(0.25, 0.5), (0.75, 1.0)]), a2, dust)
        c = nt.mix(du, c, hexc('#B5AE9F')); rs = nt.mixf(du, rs, 0.96)
        if coat: cw = nt.math('MULTIPLY', cw, nt.math('SUBTRACT', 1.0, du))
    if coat:
        cw = nt.math('MULTIPLY', cw, nt.math('SUBTRACT', 1.0, nt.math('MULTIPLY', a2, 0.35)))
        nt.set(p.inputs['Coat Weight'], cw); nt.set(p.inputs['Coat Roughness'], nt.mixf(a2, coat_rough, coat_rough + 0.2))
    bn = nt.n('ShaderNodeBump', {'Strength': bump, 'Distance': 0.0006, 'Height': h})
    nt.set(p.inputs['Base Color'], c); nt.set(p.inputs['Roughness'], rs); nt.set(p.inputs['Metallic'], ms)
    nt.set(p.inputs['Normal'], bn.outputs[0])
    for k, v in (extra or {}).items(): nt.set(p.inputs[k], v)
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
    """Emission; strength multiplied by object prop `attr`, colour from object prop `tint` if given."""
    m, nt, p = new(name)
    nt.set(p.inputs['Base Color'], hexc(base)); nt.set(p.inputs['Roughness'], rough)
    nt.set(p.inputs['Emission Color'], nt.attr(tint, 'Color') if tint else hexc(hx))
    nt.set(p.inputs['Emission Strength'], nt.math('MULTIPLY', nt.attr(attr), strength) if attr else strength)
    return m


def emit_heat(name, hx, idle, heat_mul, base='#080A0E', rough=0.22):
    """Standby emission plus compute-heat flare driven by object custom prop `heat`."""
    m, nt, p = new(name)
    nt.set(p.inputs['Base Color'], hexc(base)); nt.set(p.inputs['Roughness'], rough); nt.set(p.inputs['Metallic'], 0.2)
    nt.set(p.inputs['Emission Color'], hexc(hx))
    nt.set(p.inputs['Emission Strength'], nt.math('ADD', idle, nt.math('MULTIPLY', nt.attr('heat'), heat_mul)))
    return m


def volume(name, density, hx='#FFFFFF', aniso=0.6, noise=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = NT(m.node_tree); m.node_tree.nodes.clear()
    P = nt.n('ShaderNodeTexCoord').outputs['Object']
    d = nt.math('MULTIPLY', nt.ramp(nt.noise(P, 2.5, 4, 0.6), [(0.2, 1 - noise), (0.8, 1.0)]), density)
    v = nt.n('ShaderNodeVolumePrincipled', {'Color': hexc(hx), 'Density': d, 'Anisotropy': aniso})
    o = nt.n('ShaderNodeOutputMaterial'); nt.set(o.inputs['Volume'], v.outputs[0])
    return m


def bay_floor():
    """Dark floor that falls off to black with distance from the bay centre, so no backdrop edge shows."""
    m, nt, p = new('Bay_Floor')
    P = nt.n('ShaderNodeTexCoord').outputs['Object']
    d = nt.n('ShaderNodeVectorMath', {0: P}, operation='LENGTH').outputs['Value']
    f = nt.ramp(nt.math('DIVIDE', d, nt.attr('fade')), [(0.25, 1.0), (1.0, 0.0)], 'EASE')
    nt.set(p.inputs['Base Color'], nt.mix(f, (0, 0, 0), hexc('#202126'))); nt.set(p.inputs['Roughness'], 0.42)
    nt.set(p.inputs['Specular IOR Level'], nt.math('MULTIPLY', f, 0.5))
    return m


def _m(k): return MS[k]


DEFS = {
    'PlyDesk': lambda: surface('T0_MAT_PlyDesk', _m('ply')['hex'], _m('ply')['rough'], wear=(_m('ply')['wear_hex'], 0, 0.7, 0.6), coat=0.8,
                               grain=True, amber=_m('ply')['III_hex'], mask='scuff', bump=0.10),
    'Ply': lambda: surface('T0_MAT_Ply', _m('ply')['hex'], _m('ply')['rough'], wear=(_m('ply')['wear_hex'], 0, 0.7, 0.55), coat=1.0,
                           grain=True, amber=_m('ply')['III_hex'], mask='scorch', bump=0.10),
    'Enamel': lambda: surface('T0_MAT_Enamel', _m('enamel')['hex'], _m('enamel')['rough'], wear=(_m('enamel')['chip_hex'], 1.0, 0.35, 0.5),
                              chips=0.5, coat=0.35, bump=0.04),
    'EnamelDoor': lambda: surface('T0_MAT_EnamelDoor', _m('door')['hex'], _m('door')['rough'], wear=('#4B524D', 0.0, 0.7, 0.6), chips=0.3,
                                  mask='scuff', bump=0.08, bump_scale=60, coat=0.15, coat_rough=0.3),
    'Rubber': lambda: surface('T0_MAT_Rubber', _m('rubber')['hex'], _m('rubber')['rough'], wear=(_m('rubber')['scuff_hex'], 0, 0.8, 0.6), bump=0.2),
    'RubberIndex': lambda: surface('T0_MAT_RubberIndex', _m('rubber')['hex'], _m('rubber')['rough'], wear=(_m('rubber')['scuff_hex'], 0, 0.8, 0.6),
                                   bump=0.2, amber='#8A8C90', extra={}),
    'Palm': lambda: surface('T0_MAT_GumPalm', _m('palm')['hex'], _m('palm')['rough'], amber=_m('palm')['III_hex'], bump=0.25, bump_scale=300,
                            extra={'Subsurface Weight': 0.15, 'Subsurface Scale': 0.004}),
    'Beads': lambda: surface('T0_MAT_Beads', _m('beads')['hex'], _m('beads')['rough'], amber=_m('beads')['III_hex'], coat=0.6, bump=0.03, var=0.04,
                             dirt=0.2, extra={'Subsurface Weight': 0.25, 'Subsurface Scale': 0.003}),
    'Badge': lambda: surface('T0_MAT_Badge', _m('badge')['hex'], _m('badge')['rough'], _m('badge')['metal'], coat=1.0, bump=0.02, dust=0.3,
                             wear=('#C9B27A', 1.0, 0.3, 0.3)),
    'BadgeText': lambda: flat('T0_MAT_BadgeText', '#F4F7F7', 0.3, Coat_Weight=1.0),
    'Cursor': lambda: emit('T0_MAT_CursorSlot', _m('cursor')['hex'], _m('cursor')['emission'], attr='on'),
    'Seams': lambda: emit('T0_MAT_ChestSeams', _m('seams')['hex'], 1.0, attr='heat'),
    'Steel': lambda: surface('T0_MAT_Steel', _m('steel')['hex'], _m('steel')['rough'], _m('steel')['metal'], bump=0.05, var=0.2),
    'Pressed': lambda: surface('T0_MAT_PressedSteel', '#6F7C83', 0.42, 0.0, wear=(_m('steel')['hex'], 1.0, 0.35, 0.6), chips=0.4, coat=0.25, bump=0.05),
    'Brass': lambda: surface('T0_MAT_Brass', '#B08D4C', 0.3, 1.0, bump=0.05, var=0.25),
    'JunctionBox': lambda: surface('T0_MAT_JunctionBox', '#B8BEC2', 0.40, 0.32, wear=('#52575C', 1.0, 0.30, 0.45), chips=0.25, coat=0.18,
                                   amber='#A4A8A2', mask='scorch', bump=0.07, bump_scale=220, dirt=0.38),
    'MilOlive': lambda: surface('T0_MAT_MilOlive', '#728476', 0.44, 0.22, wear=('#4F5652', 1.0, 0.32, 0.50), chips=0.35, coat=0.24,
                                amber='#626D62', mask='scorch', bump=0.07, bump_scale=180, dirt=0.40),
    'ActOchre': lambda: surface('T0_MAT_ActOchre', '#C2823A', 0.36, 0.45, wear=('#D8BC90', 1.0, 0.25, 0.45), chips=0.22, coat=0.30, bump=0.04, dirt=0.35),
    'MachAlum': lambda: surface('T0_MAT_MachAlum', '#C2C8CD', 0.28, 0.90, wear=('#E2E6EA', 1.0, 0.20, 0.45), bump=0.03, bump_scale=320, var=0.14, dirt=0.38),
    'LockRed': lambda: surface('T0_MAT_LockRed', '#C92822', 0.26, 0.35, wear=('#584A48', 1.0, 0.34, 0.42), chips=0.28, coat=0.72, bump=0.025, dirt=0.28),
    'CautionYellow': lambda: surface('T0_MAT_CautionYellow', '#C99D28', 0.50, 0.0, wear=('#3E3C39', 0.8, 0.5, 0.5), chips=0.35, bump=0.05, dirt=0.35),
    'OpticGlass': lambda: flat('T0_MAT_OpticGlass', '#03060B', 0.012, 0.08, Transmission_Weight=0.45, IOR=1.58, Coat_Weight=1.0, Coat_Roughness=0.01),
    'SmokyPoly': lambda: flat('T0_MAT_SmokyPoly', '#465866', 0.07, 0.0, Transmission_Weight=0.88, IOR=1.56, Coat_Weight=0.95, Coat_Roughness=0.03),
    'PCB': lambda: surface('T0_MAT_PCB', '#182C26', 0.40, 0.18, coat=0.42, bump=0.12, bump_scale=340, var=0.08, dirt=0.3),
    'CoreAmber': lambda: emit_heat('T0_MAT_CoreAmber', '#FFB236', 3.4, 2.2),
    'CoreCyan': lambda: emit_heat('T0_MAT_CoreCyan', '#34E4F5', 2.8, 1.9),
    'Foil': lambda: flat('T0_MAT_GoldFoil', _m('foil')['hex'], _m('foil')['rough'], _m('foil')['metal'], bump=0.6, bump_scale=90),
    'Petal': lambda: flat('T0_MAT_Petal', _m('petal')['hex'], _m('petal')['rough'], Transmission_Weight=_m('petal')['transmission'],
                          Subsurface_Weight=0.4, Subsurface_Scale=0.005, bump=0.15, bump_scale=500),
    'PetalBruised': lambda: flat('T0_MAT_PetalBruised', '#D9D4C4', 0.6, Transmission_Weight=0.2, bump=0.4, bump_scale=300),
    'Stem': lambda: flat('T0_MAT_Stem', '#6C8A5B', 0.55, bump=0.2, Subsurface_Weight=0.2, Subsurface_Scale=0.003),
    'Pollen': lambda: flat('T0_MAT_Pollen', '#D8B24A', 0.8, bump=0.5),
    'WarmGrey': lambda: surface('T0_MAT_WarmGrey', _m('warmgrey')['hex'], _m('warmgrey')['rough'], _m('warmgrey')['metal'],
                                wear=('#B9B4AA', 1.0, 0.3, 0.4), bump=0.08, bump_scale=400),
    'Paper': lambda: flat('T0_MAT_Paper', _m('paper')['hex'], _m('paper')['rough'], bump=0.2, bump_scale=600),
    'PaperShade': lambda: flat('T0_MAT_PaperShade', _m('paper')['hex'], 0.8, Transmission_Weight=0.55, bump=0.2, bump_scale=500),
    'PaperRed': lambda: flat('T0_MAT_PaperRed', PAL['I']['red'], 0.8),
    'Black': lambda: flat('T0_MAT_Cavity', '#040405', 1.0),
    'Glass': lambda: flat('T0_MAT_Glass', '#FFFFFF', 0.03, Transmission_Weight=1.0, IOR=1.45),
    'WireGlass': lambda: flat('T0_MAT_WiredGlass', '#DCE6E4', 0.04, Transmission_Weight=1.0, IOR=1.45, bump=0.05, bump_scale=35),
    'Lens': lambda: flat('T0_MAT_Lens', '#101418', 0.02, Transmission_Weight=0.6, Coat_Weight=1.0),
    'Chrome': lambda: flat('T0_MAT_Chrome', '#E8E8EA', 0.04, 1.0),
    'Screen': lambda: emit('T0_MAT_ScreenBoot', PAL['boot']['blue'], 2.2, attr='on'),
    'ScreenText': lambda: emit('T0_MAT_ScreenText', PAL['boot']['text'], 6.0, attr='on'),
    'ScreenOff': lambda: flat('T0_MAT_ScreenOff', '#0B0C0E', 0.25),
    'Key': lambda: surface('T0_MAT_Keycap', '#C9C5B8', 0.5, bump=0.1, dust=0.6, var=0.05),
    'KeyWorn': lambda: flat('T0_MAT_KeycapWorn', '#E4E0D2', 0.14, Coat_Weight=0.6),
    'LaptopShell': lambda: surface('T0_MAT_LaptopShell', '#5B5E60', 0.5, wear=('#9A9C9C', 0.3, 0.4, 0.4), bump=0.15, bump_scale=500),
    'Tile': lambda: emit('T0_MAT_FloorTile', '#FFFFFF', 1.0, attr='glow', tint='tint', base='#16181C', rough=0.25),
    'TileFrame': lambda: flat('T0_MAT_TileFrame', '#2A2D31', 0.5, 0.8),
    'Skin': lambda: flat('T0_MAT_Skin', '#C08F74', 0.48, bump=0.25, bump_scale=700, Subsurface_Weight=0.6, Subsurface_Scale=0.006,
                         Subsurface_Radius=(1.0, 0.35, 0.2)),
    'Nail': lambda: flat('T0_MAT_Nail', '#D9B5A4', 0.25, Coat_Weight=0.5),
    'Uniform': lambda: flat('T0_MAT_UniformCloth', '#1B222B', 0.9, bump=0.5, bump_scale=900, Sheen_Weight=0.25),
    'Braid': lambda: flat('T0_MAT_CuffBraid', '#B79A4E', 0.38, 0.9, bump=0.8, bump_scale=600),
    'Shirt': lambda: flat('T0_MAT_ShirtCuff', '#E9E7DF', 0.8, bump=0.3, bump_scale=900, Sheen_Weight=0.3),
    'PlasterI': lambda: surface('T1_MAT_Plaster', PAL['I']['white'], 0.9, bump=0.25, bump_scale=30, var=0.08, dirt=0.5, dust=0),
    'DadoI': lambda: surface('T1_MAT_Dado', PAL['I']['ice'], 0.6, bump=0.15, bump_scale=30, var=0.1, dirt=0.5, dust=0, coat=0.2, coat_rough=0.3),
    'Lino': lambda: surface('T1_MAT_Lino', '#7C8A86', 0.45, bump=0.1, bump_scale=15, var=0.22, dirt=0.5, dust=0, coat=0.3, coat_rough=0.25),
    'Night': lambda: emit('T1_MAT_NightSky', PAL['I']['night'], 0.25),
    'Blind': lambda: flat('T1_MAT_Blind', '#DDE3E1', 0.6, Transmission_Weight=0.1),
    'Chalk': lambda: flat('T1_MAT_ScreenWhite', '#F4F7F7', 0.95),
    'Cork': lambda: flat('T1_MAT_Cork', '#A57E55', 0.95, bump=0.8, bump_scale=120),
    'Tube': lambda: emit('T1_MAT_FluoroTube', '#EAF2FF', 1.0, attr='on', base='#E8ECEE'),
    'WhitePlastic': lambda: flat('T0_MAT_WhitePlastic', '#E6E4DC', 0.45, bump=0.05),
    'Tin': lambda: surface('T1_MAT_Tin', '#7FA6B4', 0.35, 0.6, wear=('#B8BCBC', 1.0, 0.3, 0.6), chips=0.6, coat=0.4, bump=0.05),
    'RedPlastic': lambda: flat('T1_MAT_RedPlastic', PAL['I']['red'], 0.35, Coat_Weight=0.4),
    'WallII': lambda: surface('T2_MAT_Wall', PAL['III']['grey'], 0.8, bump=0.15, bump_scale=25, var=0.08, dirt=0.5),
    'CeilII': lambda: flat('T2_MAT_CeilingTile', '#B8BBB9', 0.95, bump=0.9, bump_scale=160),
    'FloorII': lambda: flat('T2_MAT_Subfloor', '#17181B', 0.6),
    'Table': lambda: surface('T2_MAT_TableLaminate', '#9A9C99', 0.4, wear=('#6A6A66', 0, 0.6, 0.4), bump=0.04, coat=0.2, coat_rough=0.2),
    'RackSteel': lambda: surface('T2_MAT_RackSteel', '#1C1E22', 0.45, 0.9, wear=('#7C7F84', 1.0, 0.3, 0.4), bump=0.04),
    'Her': lambda: emit('T2_MAT_Her', PAL['II']['magenta'], 9.0),
    'Smoke': lambda: volume('T2_MAT_VentSmoke', 6.0, PAL['II']['ash'], 0.2, 0.9),
    'Haze': lambda: volume('T0_MAT_Haze', 0.014, '#FFFFFF', 0.55, 0.25),
    'Mote': lambda: emit('T0_MAT_DustMote', '#FFF4DC', 0.0, base='#EDE6D6', rough=0.9),
    'Teal': lambda: flat('T3_MAT_TealCloth', PAL['III']['teal'], 0.9, bump=0.6, bump_scale=700, Sheen_Weight=0.5),
    'Rug': lambda: flat('T3_MAT_Rug', '#6F8F8A', 0.95, bump=1.0, bump_scale=350, Sheen_Weight=0.8),
    'RugPaper': lambda: flat('T3_MAT_RugBorder', PAL['III']['paper'], 0.95, bump=1.0, bump_scale=350, Sheen_Weight=0.8),
    'DarkWood': lambda: surface('T3_MAT_ChairWood', '#6B4A32', 0.5, wear=('#8E6A4B', 0, 0.6, 0.5), coat=0.6, grain=True, bump=0.1, mask=None),
    'Ceramic': lambda: flat('T3_MAT_Ceramic', PAL['III']['paper'], 0.25, Coat_Weight=0.8),
    'TinTeal': lambda: surface('T3_MAT_TinTeal', PAL['III']['teal'], 0.4, 0.5, wear=('#B8BCBC', 1.0, 0.3, 0.6), chips=0.7, bump=0.05),
    'Soil': lambda: flat('T3_MAT_Soil', '#2B2019', 1.0, bump=1.0, bump_scale=200),
    'BookTeal': lambda: flat('T3_MAT_BookTeal', PAL['III']['teal'], 0.75, bump=0.3, bump_scale=400),
    'BookPaper': lambda: flat('T3_MAT_BookPaper', PAL['III']['paper'], 0.8, bump=0.3, bump_scale=400),
    'BookGrey': lambda: flat('T3_MAT_BookGrey', PAL['III']['grey'], 0.75, bump=0.3, bump_scale=400),
    'Cable': lambda: flat('T3_MAT_Cable', '#141518', 0.45, bump=0.1),
    'CableGrey': lambda: flat('T3_MAT_CableGrey', '#6E7478', 0.5),
    'CableTeal': lambda: flat('T3_MAT_CableTeal', '#3F6E6A', 0.5),
    'LedRed': lambda: emit('T0_MAT_LedRed', '#FF2A1E', 14.0), 'LedGreen': lambda: emit('T0_MAT_LedGreen', '#3CFF8A', 6.0),
    'LedAmber': lambda: emit('T0_MAT_LedAmber', PAL['II']['amber'], 6.0), 'LedCyan': lambda: emit('T0_MAT_LedCyan', PAL['II']['cyan'], 6.0),
    'LedMagenta': lambda: emit('T0_MAT_LedMagenta', PAL['II']['magenta'], 6.0),
    'Strip': lambda: emit('T2_MAT_RackStrip', '#FFFFFF', 1.0, attr='glow', tint='tint'),
    'Feed': lambda: emit('T3_MAT_MonitorFeed', '#9FB8B4', 1.6),
    'FeedText': lambda: emit('T3_MAT_MonitorText', '#F2EFE4', 5.0),
    'Lamp': lambda: emit('T3_MAT_LampGlow', PAL['III']['lamp'], 60.0),
    'Crayon': lambda: flat('T1_MAT_CrayonRed', PAL['I']['red'], 0.9, bump=0.8, bump_scale=900),
    'CrayonBlue': lambda: flat('T1_MAT_CrayonBlue', '#5E88A6', 0.9, bump=0.8, bump_scale=900),
    'CrayonDark': lambda: flat('T1_MAT_CrayonDark', '#2B3138', 0.9, bump=0.8, bump_scale=900),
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
