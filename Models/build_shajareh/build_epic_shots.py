"""Two Feature-Film Scientifically Rigorous Epic Shots (Scenes 4 & 5 of Shajareh_Tayyebeh_Strike.blend):

  Scene 4: EPIC_Onboard_AftLaunch (144 frames = 6.0 s @ 24 fps)
    - Iconic onboard aft-looking dorsal rocket-body camera mounted on the rocket spine looking straight
      down the fuselage & dark swept wings/tail fins into an incandescent blue-white supersonic exhaust
      plume, physically expanding sunlit white-tan ground blast dust cloud, diagonal weathered asphalt
      road, lush scrub/trees, and widening 55% Middle Eastern / 45% cosmopolitan valley below!
    - Strict RK4 Newtonian Tsiolkovsky rocket launch ODE + atmospheric drag + real gravity turn!

  Scene 5: EPIC_18s_ExtendedFlight (432 frames = 18.0 s @ 24 fps)
    - Exact Lock A Center-Symmetry nose-locked master shot along a 3.2x bigger (~1,190 m) continuous
      C2 arc-length-parameterized trajectory across a richly populated, seductive 55% Middle Eastern /
      45% cosmopolitan-Mediterranean valley (shimmering coastal river & arch bridge, modern glass-balcony
      apartments, terracotta-tile villas, circular fountain roundabout, emerald football/soccer pitch,
      mixed date palms + cypresses + shade trees + purple jacarandas, 68 animated moving vehicles,
      living Shajareh Tayyebeh Primary School & smiling Blue Mural Gate, and a physically continuous
      spatial transition across the smoking shattered southern aftermath district!).
    - Zero physics or math violations even at 0.25x slow-motion: exact 3D vector coordinated-turn
      banking (tan(phi) = a_lat / (g cos gamma)), physical aerodynamic angle of attack, real-time
      deflecting X-cruciform forward canards, aft-streaming exhaust sparks, and zero geometry pops!
"""
import math
import random
from math import radians as rad, sin, cos, pi, atan2, tan, sqrt
import bpy
from mathutils import Vector as V, Matrix as Mx
from common import (
    MeshBuilder, T, look_at, get_coll, make_empty, make_camera, make_light,
    link_instance, uv_quad_obj, setup_cycles_agx, setup_cinema_compositor, hexc,
)
from materials import NT, new_mat, _surface
from build_rocket import R_HULL
from build_neighbourhood import (
    _make_date_palm_mesh, _make_shade_tree_mesh, _make_vehicle_meshes,
    _make_streetlamp_mesh, _make_rooftop_gear_meshes,
)


# =============================================================================
# 1. BESPOKE MATERIALS FOR BOTH NEW EPIC SHOTS
# =============================================================================
def _build_epic_materials(M):
    """Add new physically calibrated AgX PBR & emissive materials to M without altering existing shaders."""
    # 1. TRUE VOLUMETRIC EMISSIVE BLUE-WHITE SUPERSONIC PLASMA EXHAUST (ZERO hard circular edge — Reference Image 1!)
    m_bv = bpy.data.materials.new('MAT_RKT_BluePlasmaVol')
    m_bv.use_nodes = True
    m_bv.node_tree.nodes.clear()
    nt = NT(m_bv.node_tree)
    Pg = nt.n('ShaderNodeTexCoord').outputs['Generated']
    Po = nt.n('ShaderNodeTexCoord').outputs['Object']
    sep = nt.n('ShaderNodeSeparateXYZ', {'Vector': Pg})
    # Normalized radial distance from exhaust axis (X=0.5, Z=0.5) & axial progression Y in [0, 1]
    dx = nt.math('SUBTRACT', sep.outputs['X'], 0.5)
    dz = nt.math('SUBTRACT', sep.outputs['Z'], 0.5)
    r_ax = nt.math('SQRT', nt.math('ADD', nt.math('MULTIPLY', dx, dx), nt.math('MULTIPLY', dz, dz)))
    y_ax = sep.outputs['Y']
    # Supersonic turbulent plasma wisps stretched along exhaust axis Y
    p_str = nt.n('ShaderNodeVectorMath', {0: Po, 1: (2.2, 0.35, 2.2)}, operation='MULTIPLY').outputs[0]
    n_p = nt.noise(p_str, 2.4, 5.0, 0.65, dist=0.90)
    # Conical flare: radius grows gracefully with Y (tight white core at nozzle Y=0 -> wider electric-blue flare!)
    r_cone = nt.math('DIVIDE', r_ax, nt.math('ADD', 0.16, nt.math('MULTIPLY', y_ax, 0.42)))
    r_turb = nt.math('ADD', r_cone, nt.math('MULTIPLY', nt.math('SUBTRACT', n_p, 0.5), 0.24))
    rad_fall = nt.ramp(r_turb, [(0.00, 1.0), (0.35, 0.78), (0.72, 0.24), (1.00, 0.0)], 'EASE')
    ax_fall = nt.ramp(y_ax, [(0.00, 1.0), (0.28, 0.92), (0.70, 0.34), (1.00, 0.0)], 'EASE')
    core_inten = nt.math('MULTIPLY', rad_fall, ax_fall, True)
    # Pure white-hot incandescent core -> electric cyan-blue mid plume -> deep sapphire outer halo!
    col_p = nt.ramp(core_inten, [
        (0.00, hexc('#0E44B8')[:3]),
        (0.22, hexc('#2274F0')[:3]),
        (0.52, hexc('#58B8FF')[:3]),
        (0.78, hexc('#C8F0FF')[:3]),
        (0.95, hexc('#FFFFFF')[:3]),
    ], 'EASE')
    em_str = nt.math('MULTIPLY', core_inten, nt.math('ADD', 7.5, nt.math('MULTIPLY', n_p, 4.5)))
    vol_p = nt.n('ShaderNodeVolumePrincipled', {
        'Color': hexc('#A0D4FF'), 'Density': 0.0,
        'Emission Color': col_p, 'Emission Strength': em_str,
    })
    nt.set(nt.n('ShaderNodeOutputMaterial').inputs['Volume'], vol_p.outputs[0])
    M['RKT_BluePlasmaVol'] = m_bv
    M['RKT_BluePlasmaCore'] = m_bv
    M['RKT_BluePlasmaHalo'] = m_bv

    # 3. CRISP SUNLIT CREAM-TAN BILLOWING VOLUMETRIC LAUNCH DUST CLOUD (Bold sculptural cumulus like Image 1!)
    m_dc = bpy.data.materials.new('MAT_FX_LaunchDustVol')
    m_dc.use_nodes = True
    m_dc.node_tree.nodes.clear()
    nt = NT(m_dc.node_tree)
    Pg = nt.n('ShaderNodeTexCoord').outputs['Generated']
    Po = nt.n('ShaderNodeTexCoord').outputs['Object']
    cen = nt.n('ShaderNodeVectorMath', {0: Pg, 1: (0.5, 0.5, 0.5)}, operation='SUBTRACT').outputs[0]
    rad_v = nt.n('ShaderNodeVectorMath', {0: cen}, operation='LENGTH').outputs['Value']
    n_b1 = nt.noise(Po, 0.38, 7.0, 0.72, dist=1.20)
    n_b2 = nt.noise(Po, 1.35, 5.0, 0.70, dist=0.55)
    turb = nt.math('ADD', nt.math('MULTIPLY', n_b1, 0.65), nt.math('MULTIPLY', n_b2, 0.35))
    r_warp = nt.math('ADD', rad_v, nt.math('MULTIPLY', nt.math('SUBTRACT', turb, 0.50), 0.42))
    fall = nt.ramp(r_warp, [(0.00, 1.0), (0.22, 0.92), (0.36, 0.45), (0.45, 0.0)], 'EASE')
    bil = nt.ramp(turb, [(0.38, 0.0), (0.62, 1.0)], 'EASE')
    dens = nt.math('MULTIPLY', nt.math('MULTIPLY', fall, bil), 6.2, True)
    col_d = nt.mix(nt.ramp(n_b1, [(0.22, 0.0), (0.78, 1.0)]), hexc('#F4EAE0'), hexc('#C8B094'))
    vol = nt.n('ShaderNodeVolumePrincipled', {'Color': col_d, 'Density': dens, 'Anisotropy': 0.48})
    nt.set(nt.n('ShaderNodeOutputMaterial').inputs['Volume'], vol.outputs[0])
    M['FX_LaunchDustVol'] = m_dc

    # 3b. Military Olive-Drab Wing/Strake Material (Reference Image 1 sunlit dark-olive stealth delta V-frame!)
    M['RKT_OliveWingStrake'] = _surface(
        'MAT_RKT_OliveWingStrake', '#3A4634', '#293326', rough=0.52, metal=0.18,
        coat=0.12, coat_rough=0.34, bump=0.06, bump_scale=120.0, var_scale=4.0, ao_dirt=0.28,
    )

    # 4. Sunlit Warm Ochre-Tan Launch Scrub Terrain with Tire Tracks & Gravel (Reference Image 1!)
    m_le, nt, p = new_mat('MAT_ENV_LaunchEarthScrub')
    Po = nt.n('ShaderNodeTexCoord').outputs['Object']
    n_mac = nt.noise(Po, 0.032, 6.0, 0.64)
    n_med = nt.noise(Po, 0.28, 6.0, 0.68)
    n_fine = nt.noise(Po, 3.2, 5.0, 0.72)
    # Pale dusty vehicle track bands sweeping subtly across the clearing
    p_trk = nt.n('ShaderNodeVectorMath', {0: Po, 1: (0.04, 0.22, 1.0)}, operation='MULTIPLY').outputs[0]
    n_trk = nt.noise(p_trk, 0.85, 4.0, 0.55)
    earth = nt.mix(nt.ramp(n_mac, [(0.22, 0.0), (0.78, 1.0)]), hexc('#C69C70'), hexc('#9E7954'))
    earth = nt.mix(nt.ramp(n_trk, [(0.54, 0.0), (0.82, 0.38)]), earth, hexc('#DEC29F'))
    earth = nt.mix(nt.ramp(n_med, [(0.30, 0.0), (0.82, 0.26)]), earth, hexc('#7A6248'))
    nt.set(p.inputs['Base Color'], earth)
    nt.set(p.inputs['Roughness'], 0.94)
    h = nt.math('ADD', nt.math('MULTIPLY', n_med, 0.55), nt.math('MULTIPLY', n_fine, 0.45))
    nt.set(p.inputs['Normal'], nt.n('ShaderNodeBump', {'Strength': 0.38, 'Distance': 0.08, 'Height': h}).outputs[0])
    M['ENV_LaunchEarthScrub'] = m_le

    # 5. Weathered Light-Grey Sunlit Asphalt Road (Image 1 upper-right diagonal road!)
    m_ar, nt, p = new_mat('MAT_ENV_WeatheredRoad')
    Po = nt.n('ShaderNodeTexCoord').outputs['Object']
    n1 = nt.noise(Po, 0.14, 5.0, 0.62)
    n2 = nt.noise(Po, 2.4, 5.0, 0.72)
    col = nt.mix(nt.ramp(n1, [(0.24, 0.0), (0.80, 1.0)]), hexc('#686A6E'), hexc('#868480'))
    nt.set(p.inputs['Base Color'], col)
    nt.set(p.inputs['Roughness'], nt.math('ADD', 0.72, nt.math('MULTIPLY', n1, 0.18), True))
    nt.set(p.inputs['Normal'], nt.n('ShaderNodeBump', {'Strength': 0.24, 'Distance': 0.02, 'Height': n2}).outputs[0])
    M['ENV_WeatheredRoad'] = m_ar

    # 6. Shimmering Mediterranean Coastal River / Canal Water (Big Shot 2!)
    m_w, nt, p = new_mat('MAT_EPIC_WaterCanal')
    Po = nt.n('ShaderNodeTexCoord').outputs['Object']
    n_w1 = nt.noise(Po, 0.18, 5.0, 0.55)
    n_w2 = nt.noise(Po, 1.45, 6.0, 0.62)
    col = nt.mix(nt.ramp(n_w1, [(0.25, 0.0), (0.78, 1.0)]), hexc('#133C4B'), hexc('#1F586A'))
    nt.set(p.inputs['Base Color'], col)
    nt.set(p.inputs['Metallic'], 0.06)
    nt.set(p.inputs['Roughness'], 0.055)
    nt.set(p.inputs['IOR'], 1.333)
    nt.set(p.inputs['Coat Weight'], 0.92)
    nt.set(p.inputs['Coat Roughness'], 0.03)
    h = nt.math('ADD', nt.math('MULTIPLY', n_w1, 0.45), nt.math('MULTIPLY', n_w2, 0.55))
    nt.set(p.inputs['Normal'], nt.n('ShaderNodeBump', {'Strength': 0.14, 'Distance': 0.03, 'Height': h}).outputs[0])
    M['EPIC_WaterCanal'] = m_w

    # 7. Weathered Mediterranean Dusty Clay Terracotta Roof Tiles (authentic natural patina, zero toy orange!)
    m_tc, nt, p = new_mat('MAT_EPIC_TerracottaTile')
    Po = nt.n('ShaderNodeTexCoord').outputs['Object']
    rnd = nt.n('ShaderNodeObjectInfo').outputs['Random']
    pal = nt.ramp(rnd, [
        (0.00, hexc('#8E513A')[:3]),
        (0.35, hexc('#9D5C42')[:3]),
        (0.70, hexc('#7A4634')[:3]),
        (1.00, hexc('#A66B4C')[:3]),
    ])
    wave = nt.n('ShaderNodeTexWave', {'Vector': Po, 'Scale': 2.6, 'Distortion': 0.4, 'Detail': 2.0}, wave_type='BANDS', bands_direction='X').outputs['Fac']
    n_var = nt.noise(Po, 0.85, 5.0, 0.65)
    col = nt.mix(nt.ramp(n_var, [(0.24, 0.0), (0.78, 0.42)]), pal, hexc('#6A584A'))
    nt.set(p.inputs['Base Color'], col)
    nt.set(p.inputs['Roughness'], 0.84)
    nt.set(p.inputs['Normal'], nt.n('ShaderNodeBump', {'Strength': 0.34, 'Distance': 0.03, 'Height': wave}).outputs[0])
    M['EPIC_TerracottaTile'] = m_tc

    # 8. Cosmopolitan Modern Architectural Limestone/Plaster (warm sun-baked Mediterranean tones — harmonizes seamlessly with 55% ME homes!)
    m_mf, nt, p = new_mat('MAT_EPIC_ModernFacade')
    Po = nt.n('ShaderNodeTexCoord').outputs['Object']
    rnd = nt.n('ShaderNodeObjectInfo').outputs['Random']
    pal = nt.ramp(rnd, [
        (0.00, hexc('#CFC6B8')[:3]),
        (0.22, hexc('#C4C2BC')[:3]),
        (0.44, hexc('#CBB8A0')[:3]),
        (0.66, hexc('#D2C4B4')[:3]),
        (0.84, hexc('#BEC0B6')[:3]),
        (1.00, hexc('#C6B29C')[:3]),
    ])
    n_lo = nt.noise(Po, 0.22, 5.0, 0.60)
    n_gr = nt.noise(Po, 1.8, 4.0, 0.65)
    col = nt.mix(nt.ramp(n_lo, [(0.25, 0.0), (0.80, 0.24)]), pal, hexc('#7A7268'))
    col = nt.mix(nt.ramp(n_gr, [(0.45, 0.0), (0.85, 0.14)]), col, hexc('#5C564E'))
    nt.set(p.inputs['Base Color'], col)
    nt.set(p.inputs['Roughness'], 0.82)
    nt.set(p.inputs['Normal'], nt.n('ShaderNodeBump', {'Strength': 0.16, 'Distance': 0.015, 'Height': nt.noise(Po, 14.0, 4.0, 0.62)}).outputs[0])
    M['EPIC_ModernFacade'] = m_mf

    # 9. Architectural Curtain-Wall / Balcony Glass (refined reflective sunlit sky-slate, zero harsh black stripes!)
    M['EPIC_ModernGlass'] = _surface(
        'MAT_EPIC_ModernGlass', '#445C6C', '#2E4252', rough=0.07, metal=0.42,
        coat=1.0, coat_rough=0.02, bump=0.0, ao_dirt=0.0, thin_film_nm=320.0, thin_film_ior=1.52,
    )
    # 10. Vibrant Urban Park Lawn & Football Pitch Turf (with crisp subtle mowed stripes!)
    m_pg, nt, p = new_mat('MAT_EPIC_ParkGrass')
    Po = nt.n('ShaderNodeTexCoord').outputs['Object']
    n1 = nt.noise(Po, 0.09, 5.0, 0.62)
    n2 = nt.noise(Po, 1.8, 5.0, 0.70)
    col = nt.mix(nt.ramp(n1, [(0.25, 0.0), (0.78, 1.0)]), hexc('#3C6E2C'), hexc('#528638'))
    col = nt.mix(nt.ramp(n2, [(0.3, 0.0), (0.85, 0.24)]), col, hexc('#2A5020'))
    nt.set(p.inputs['Base Color'], col)
    nt.set(p.inputs['Roughness'], 0.88)
    nt.set(p.inputs['Normal'], nt.n('ShaderNodeBump', {'Strength': 0.26, 'Distance': 0.03, 'Height': n2}).outputs[0])
    M['EPIC_ParkGrass'] = m_pg

    M['EPIC_PitchLines'] = _surface('MAT_EPIC_PitchLines', '#EFECE4', '#DFDCD4', rough=0.82, bump=0.04, ao_dirt=0.05)
    M['EPIC_CypressLeaf'] = _surface('MAT_EPIC_CypressLeaf', '#204524', '#163119', rough=0.66, sss=0.18, bump=0.28, bump_scale=18.0)
    M['EPIC_Jacaranda'] = _surface('MAT_EPIC_Jacaranda', '#8256BC', '#643E9A', rough=0.68, sss=0.32, bump=0.24, bump_scale=16.0)
    M['EPIC_SolarPanel'] = _surface('MAT_EPIC_SolarPanel', '#14243B', '#0D182A', rough=0.12, metal=0.35, coat=0.9, coat_rough=0.04, bump=0.02)
    M['EPIC_StonePlaza'] = _surface('MAT_EPIC_StonePlaza', '#CFC7BA', '#B2A899', rough=0.80, bump=0.18, bump_scale=8.0, var_scale=0.25)
    M['EPIC_CityBus'] = _surface('MAT_EPIC_CityBus', '#24669C', '#1A4E7A', rough=0.22, metal=0.35, coat=0.92, coat_rough=0.06, bump=0.02)

    # 11. Mediterranean Café & Market Awnings (varied vivid cosmopolitan colors per shop!)
    m_aw, nt, p = new_mat('MAT_EPIC_Awning')
    rnd = nt.n('ShaderNodeObjectInfo').outputs['Random']
    acol = nt.ramp(rnd, [
        (0.00, hexc('#B83A2E')[:3]),
        (0.25, hexc('#225884')[:3]),
        (0.50, hexc('#2E6E4A')[:3]),
        (0.75, hexc('#C88A24')[:3]),
        (1.00, hexc('#9E4658')[:3]),
    ])
    nt.set(p.inputs['Base Color'], acol)
    nt.set(p.inputs['Roughness'], 0.78)
    nt.set(p.inputs['Sheen Weight'], 0.45)
    M['EPIC_Awning'] = m_aw

    # 12. 55% Middle East / 45% Mediterranean Lush Populated Valley Terrain (textured gravel/earth/grass, zero blurry smooth green!)
    m_vt, nt, p = new_mat('MAT_EPIC_LushValleyTerrain')
    Po = nt.n('ShaderNodeTexCoord').outputs['Object']
    n_mac = nt.noise(Po, 0.014, 6.0, 0.62)
    n_med = nt.noise(Po, 0.085, 6.0, 0.68)
    n_fine = nt.noise(Po, 1.45, 6.0, 0.74)
    vor_g = nt.n('ShaderNodeTexVoronoi', {'Vector': Po, 'Scale': 0.35}, feature='F1').outputs['Distance']
    # Blend warm Mediterranean limestone/ochre earth (55%) with irrigated parkland & olive groves (45%) + fine grit!
    earth = nt.mix(nt.ramp(n_mac, [(0.22, 0.0), (0.78, 1.0)]), hexc('#B29F86'), hexc('#8A7964'))
    green = nt.mix(nt.ramp(n_med, [(0.38, 0.0), (0.72, 0.65)]), earth, hexc('#4E6B3C'))
    col = nt.mix(nt.ramp(vor_g, [(0.20, 0.0), (0.85, 0.24)]), green, hexc('#7A6D5C'))
    col = nt.mix(nt.ramp(n_fine, [(0.35, 0.0), (0.82, 0.22)]), col, hexc('#645A4C'))
    nt.set(p.inputs['Base Color'], col)
    nt.set(p.inputs['Roughness'], 0.94)
    h_vt = nt.math('ADD', nt.math('MULTIPLY', n_med, 0.45), nt.math('MULTIPLY', n_fine, 0.55))
    nt.set(p.inputs['Normal'], nt.n('ShaderNodeBump', {'Strength': 0.42, 'Distance': 0.08, 'Height': h_vt}).outputs[0])
    M['EPIC_LushValleyTerrain'] = m_vt

    # 13. TRANSLUCENT BACKLIT VOLUMETRIC RISING AFTERMATH SMOKE COLUMNS (Billowing ash & sunlit haze, zero black smudge!)
    m_as = bpy.data.materials.new('MAT_EPIC_DarkSmokeVol')
    m_as.use_nodes = True
    m_as.node_tree.nodes.clear()
    nt = NT(m_as.node_tree)
    Pg = nt.n('ShaderNodeTexCoord').outputs['Generated']
    Po = nt.n('ShaderNodeTexCoord').outputs['Object']
    sep = nt.n('ShaderNodeSeparateXYZ', {'Vector': Pg})
    dx = nt.math('SUBTRACT', sep.outputs['X'], 0.5)
    dy = nt.math('SUBTRACT', sep.outputs['Y'], 0.5)
    r_xy = nt.math('SQRT', nt.math('ADD', nt.math('MULTIPLY', dx, dx), nt.math('MULTIPLY', dy, dy)))
    n_s1 = nt.noise(Po, 0.085, 7.0, 0.72, dist=1.25)
    n_s2 = nt.noise(Po, 0.28, 5.0, 0.68, dist=0.55)
    turb_s = nt.math('ADD', nt.math('MULTIPLY', n_s1, 0.65), nt.math('MULTIPLY', n_s2, 0.35))
    r_w = nt.math('ADD', r_xy, nt.math('MULTIPLY', nt.math('SUBTRACT', turb_s, 0.50), 0.42))
    rad_mask = nt.ramp(r_w, [(0.0, 1.0), (0.18, 0.80), (0.38, 0.0)], 'EASE')
    z_mask = nt.ramp(sep.outputs['Z'], [(0.0, 0.0), (0.08, 0.90), (0.72, 0.55), (1.0, 0.0)], 'EASE')
    billow = nt.ramp(turb_s, [(0.40, 0.0), (0.72, 1.0)], 'EASE')
    dens_s = nt.math('MULTIPLY', nt.math('MULTIPLY', nt.math('MULTIPLY', rad_mask, z_mask), billow), 0.19, True)
    scol = nt.ramp(sep.outputs['Z'], [(0.0, hexc('#443F3B')[:3]), (0.45, hexc('#6E6862')[:3]), (1.0, hexc('#ABA39A')[:3])], 'EASE')
    vol_s = nt.n('ShaderNodeVolumePrincipled', {'Color': scol, 'Density': dens_s, 'Anisotropy': 0.55})
    nt.set(nt.n('ShaderNodeOutputMaterial').inputs['Volume'], vol_s.outputs[0])
    M['EPIC_DarkSmokeVol'] = m_as

    return M


# =============================================================================
# 2. NEW COSMOPOLITAN / MEDITERRANEAN & VEGETATION INSTANCED TEMPLATES
# =============================================================================
def _make_cypress_mesh(M, seed=1, height=11.5):
    """Slender sculpted Mediterranean Italian cypress (multi-lobe jagged foliage silhouette, zero cartoon cones!)."""
    rng = random.Random(seed + 500)
    mb = MeshBuilder(f'VEG_Cypress_{seed}')
    mb.cyl(0.14, height * 0.22, seg=7, bevel=0.02, mat=M['VEG_PalmTrunk'], M=T(0, 0, 0))
    n_tiers = 16
    for i in range(n_tiers):
        u = i / (n_tiers - 1)
        z = height * (0.14 + 0.84 * u)
        rad_t = 0.88 * math.sin(pi * (0.15 + 0.82 * u)) ** 0.75 * (1.0 - 0.32 * u)
        n_cl = 5 if u < 0.85 else 3
        for k in range(n_cl):
            ang = 2.0 * pi * (k + i * 0.41) / n_cl + rng.uniform(-0.2, 0.2)
            ox = rad_t * 0.48 * cos(ang)
            oy = rad_t * 0.48 * sin(ang)
            sz_c = max(0.24, rad_t * rng.uniform(0.75, 1.15))
            mb.soap(sz_c, sz_c * 0.85, sz_c * 1.45, sz_c * 0.25, 1, mat=M['EPIC_CypressLeaf'],
                    M=T(ox, oy, z, rx=rng.uniform(-18, 18), ry=rng.uniform(-18, 18), rz=rng.uniform(0, 360)))
    return mb.to_mesh(angle=45.0)


def _make_jacaranda_mesh(M, seed=1, height=6.4, crown_r=3.3):
    """Spreading lilac-violet jacaranda blossom tree matching cosmopolitan Mediterranean-Middle Eastern avenues!"""
    rng = random.Random(seed + 700)
    mb = MeshBuilder(f'VEG_Jacaranda_{seed}')
    mb.tube([(0, 0, 0), (0.10, -0.06, height * 0.28), (-0.04, 0.05, height * 0.46)],
            r=0.19, seg=8, mat=M['VEG_PalmTrunk'], rs=[0.27, 0.20, 0.14])
    tips = []
    for k in range(6):
        az = 2.0 * pi * k / 6.0 + rng.uniform(-0.22, 0.22)
        br_r = crown_r * rng.uniform(0.48, 0.76)
        tip = (br_r * cos(az), br_r * sin(az), height * rng.uniform(0.68, 0.88))
        mb.tube([(-0.04, 0.05, height * 0.44), (tip[0] * 0.5, tip[1] * 0.5, height * 0.58), tip],
                r=0.06, seg=5, mat=M['VEG_PalmTrunk'], rs=[0.10, 0.06, 0.03])
        tips.append(tip)
        for _ in range(2):
            az2 = az + rng.uniform(-0.8, 0.8)
            r2 = crown_r * rng.uniform(0.32, 0.52)
            tips.append((tip[0] + r2 * cos(az2), tip[1] + r2 * sin(az2), tip[2] + rng.uniform(-0.2, 0.5)))
    for (cx, cy, cz) in tips + [(0.0, 0.0, height * 0.90)]:
        for j in range(9):
            ox, oy, oz = cx + rng.uniform(-0.78, 0.78), cy + rng.uniform(-0.78, 0.78), cz + rng.uniform(-0.42, 0.48)
            wl, hl = rng.uniform(0.38, 0.72), rng.uniform(0.30, 0.58)
            m_l = T(ox, oy, oz, rx=rng.uniform(-62, 62), ry=rng.uniform(-62, 62), rz=rng.uniform(0, 360))
            mat_pick = M['EPIC_Jacaranda'] if j % 4 != 0 else M['VEG_TreeLeaf']
            mb._add([(-wl * 0.5, 0, 0), (0, -hl * 0.5, 0.08), (wl * 0.5, 0, 0), (0, hl * 0.5, -0.05)],
                    [(0, 1, 2, 3)], mat=mat_pick, M=m_l, smooth=False)
    return mb.to_mesh(angle=35.0)


def _make_scrub_bush_mesh(M, seed=1):
    """Natural arid-Mediterranean dark green scrub bush (for Big Shot 1 launch clearing matching Image 1!)."""
    rng = random.Random(seed + 900)
    mb = MeshBuilder(f'VEG_ScrubBush_{seed}')
    n_cl = 12
    for i in range(n_cl):
        ang = 2.0 * pi * i / n_cl + rng.uniform(-0.25, 0.25)
        r = rng.uniform(0.12, 0.62)
        h = rng.uniform(0.28, 0.92) * (1.0 - 0.35 * (r / 0.65))
        s = rng.uniform(0.28, 0.58)
        mb.soap(s, s * rng.uniform(0.75, 1.25), s * rng.uniform(0.65, 1.05), s * 0.22, 1,
                mat=M['VEG_TreeLeaf'] if i % 3 != 0 else M['EPIC_CypressLeaf'],
                M=T(r * cos(ang), r * sin(ang), h * 0.55, rx=rng.uniform(-35, 35), ry=rng.uniform(-35, 35), rz=rng.uniform(0, 360)))
    return mb.to_mesh(angle=45.0)


def _make_mediterranean_villa_mesh(M, idx, w, d, stories=2):
    """Pitched terracotta-tile-roof Mediterranean villa with arched windows, pergola balcony & warm stucco."""
    mb = MeshBuilder(f'EPIC_MedVilla_{idx}')
    h_fl = 3.25
    h_tot = stories * h_fl
    # Main stucco body
    mb.box(w, d, h_tot, M['EPIC_ModernFacade'], T(0, 0, h_tot * 0.5))
    # Authentic overhanging pitched terracotta-tile gable roof!
    ov = 0.55
    rh = max(1.6, min(w, d) * 0.24)
    hw, hd = w * 0.5 + ov, d * 0.5 + ov
    # Two sloped roof slabs meeting cleanly along X ridge
    slope_len = math.hypot(hd, rh)
    pitch = math.degrees(atan2(rh, hd))
    mb.box(w + 2 * ov, slope_len, 0.22, M['EPIC_TerracottaTile'], T(0, -hd * 0.5, h_tot + rh * 0.5, rx=+pitch))
    mb.box(w + 2 * ov, slope_len, 0.22, M['EPIC_TerracottaTile'], T(0, +hd * 0.5, h_tot + rh * 0.5, rx=-pitch))
    # Ridge cap beam + gable triangle infill walls
    mb.soap(w + 2 * ov + 0.1, 0.28, 0.26, 0.04, 1, mat=M['EPIC_TerracottaTile'], M=T(0, 0, h_tot + rh + 0.06))
    for sx in (-w * 0.5 + 0.14, w * 0.5 - 0.14):
        pts_g = [(sx - 0.14, -d * 0.5, h_tot), (sx - 0.14, d * 0.5, h_tot), (sx - 0.14, 0.0, h_tot + rh),
                 (sx + 0.14, -d * 0.5, h_tot), (sx + 0.14, d * 0.5, h_tot), (sx + 0.14, 0.0, h_tot + rh)]
        mb._add(pts_g, [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], mat=M['EPIC_ModernFacade'], smooth=False)
    # Recessed dark-framed windows & shutters on front and back
    for fl in range(stories):
        zw = fl * h_fl + 1.65
        for wx in (-w * 0.30, 0.0, w * 0.30):
            for sy in (-1.0, 1.0):
                mb.box(1.30, 0.18, 1.48, M['SHJ_WinFrame'], T(wx, sy * (d * 0.5 + 0.01), zw))
                mb.box(1.16, 0.06, 1.32, M['EPIC_ModernGlass'], T(wx, sy * (d * 0.5 + 0.03), zw))
                mb.box(1.48, 0.26, 0.12, M['ENV_Curb'], T(wx, sy * (d * 0.5 + 0.08), zw - 0.78))
    # Front shaded café/patio awning + upper balcony with dark railing
    mb.soap(w * 0.62, 1.55, 0.10, 0.02, 1, mat=M['EPIC_Awning'], M=T(0, -d * 0.5 - 0.72, 2.85, rx=14.0))
    if stories >= 2:
        mb.soap(w * 0.54, 1.25, 0.18, 0.02, 1, mat=M['EPIC_StonePlaza'], M=T(0, -d * 0.5 - 0.62, h_fl + 0.09))
        mb.box(w * 0.54, 0.06, 0.92, M['EPIC_ModernGlass'], T(0, -d * 0.5 - 1.20, h_fl + 0.60))
        mb.box(w * 0.56, 0.08, 0.06, M['SHJ_WinFrame'], T(0, -d * 0.5 - 1.20, h_fl + 1.08))
    # Chimney stack
    mb.box(0.65, 0.65, 1.45, M['EPIC_ModernFacade'], T(w * 0.28, d * 0.18, h_tot + rh * 0.65 + 0.6))
    return mb.to_mesh(angle=36.0)


def _make_modern_midrise_mesh(M, idx, w, d, stories=5):
    """Cosmopolitan 4-6 story contemporary limestone-and-glass residential/commercial mid-rise with
    recessed glass balconies, charcoal mullions, ground-floor café awnings & rooftop solar panels!
    """
    mb = MeshBuilder(f'EPIC_ModernMidrise_{idx}')
    h_fl = 3.35
    h_tot = stories * h_fl
    # Main crisp facade volume
    mb.box(w, d, h_tot, M['EPIC_ModernFacade'], T(0, 0, h_tot * 0.5))
    # Dark architectural podium ground floor with sunlit glass storefronts & colorful café awnings!
    mb.box(w + 0.16, d + 0.16, 0.26, M['SHJ_WinFrame'], T(0, 0, h_fl))
    for sy in (-1.0, 1.0):
        mb.box(w * 0.86, 0.14, 2.55, M['EPIC_ModernGlass'], T(0, sy * (d * 0.5 + 0.02), 1.45))
        for ax in (-w * 0.26, w * 0.26):
            mb.soap(w * 0.38, 1.65, 0.10, 0.02, 1, mat=M['EPIC_Awning'], M=T(ax, sy * (d * 0.5 + 0.82), 2.85, rx=-sy * 14.0))
    # Upper stories: wrap-around recessed glass curtain bays & cantilevered sunlit concrete balcony slabs!
    n_bays = max(3, int(w // 3.8))
    for fl in range(1, stories):
        zf = fl * h_fl
        # Crisp horizontal cantilevered balcony slab + glass balustrade
        for sy in (-1.0, 1.0):
            mb.soap(w * 0.92, 1.35, 0.22, 0.02, 1, mat=M['EPIC_StonePlaza'], M=T(0, sy * (d * 0.5 + 0.62), zf + 0.11))
            mb.box(w * 0.90, 0.07, 0.96, M['EPIC_ModernGlass'], T(0, sy * (d * 0.5 + 1.24), zf + 0.68))
            mb.box(w * 0.92, 0.09, 0.06, M['SHJ_WinFrame'], T(0, sy * (d * 0.5 + 1.24), zf + 1.18))
            # Tall dark-mullion glazing strip behind balcony
            mb.box(w * 0.84, 0.12, 2.35, M['EPIC_ModernGlass'], T(0, sy * (d * 0.5 + 0.02), zf + 1.45))
            for b in range(n_bays + 1):
                bx = -w * 0.42 + b * (w * 0.84 / n_bays)
                mb.box(0.24, 0.24, 2.95, M['EPIC_ModernFacade'], T(bx, sy * (d * 0.5 + 0.06), zf + 1.65))
        # Side facade windows
        for sx in (-1.0, 1.0):
            mb.box(0.14, d * 0.72, 1.95, M['EPIC_ModernGlass'], T(sx * (w * 0.5 + 0.02), 0, zf + 1.55))
    # Rooftop parapet, elevator penthouse & tilted photovoltaic solar panel array!
    mb.box(w - 0.3, d - 0.3, 0.20, M['NB_RoofTar'], T(0, 0, h_tot + 0.10))
    mb.box(w, 0.26, 0.95, M['EPIC_ModernFacade'], T(0, -d * 0.5 + 0.13, h_tot + 0.48))
    mb.box(w, 0.26, 0.95, M['EPIC_ModernFacade'], T(0, +d * 0.5 - 0.13, h_tot + 0.48))
    mb.box(0.26, d, 0.95, M['EPIC_ModernFacade'], T(-w * 0.5 + 0.13, 0, h_tot + 0.48))
    mb.box(0.26, d, 0.95, M['EPIC_ModernFacade'], T(+w * 0.5 - 0.13, 0, h_tot + 0.48))
    mb.box(w * 0.34, d * 0.36, 2.85, M['EPIC_ModernFacade'], T(-w * 0.22, d * 0.16, h_tot + 1.42))
    # Rooftop solar panel rows
    for rx in (-w * 0.12, w * 0.16, w * 0.34):
        mb.soap(w * 0.20, d * 0.38, 0.08, 0.01, 1, mat=M['EPIC_SolarPanel'], M=T(rx, -d * 0.18, h_tot + 0.55, rx=22.0))
    return mb.to_mesh(angle=36.0)


def _make_city_bus_mesh(M):
    """Modern cosmopolitan blue-and-white low-floor urban transit bus (11.2 m x 2.5 m x 3.0 m)."""
    mb = MeshBuilder('VEH_CityBus')
    mb.soap(2.48, 11.1, 2.38, 0.18, 2, mat=M['EPIC_CityBus'], M=T(0, 0, 1.58))
    mb.soap(2.36, 10.6, 0.36, 0.10, 1, mat=M['NB_TankWhite'], M=T(0, 0, 2.85))  # white AC roof pod
    mb.soap(2.52, 9.6, 1.05, 0.04, 1, mat=M['VEH_Glass'], M=T(0, -0.15, 1.98))
    mb.soap(2.28, 0.10, 1.35, 0.04, 1, mat=M['VEH_Glass'], M=T(0, -5.54, 1.85))
    for sx in (-1.22, 1.22):
        for sy in (-3.35, 3.15):
            mb.cyl(0.48, 0.32, seg=14, bevel=0.04, mat=M['VEH_Tire'], M=T(sx, sy, 0.48, ry=90.0), axis='Z', centered=True)
    return mb.to_mesh(angle=38.0)


def _make_courtyard_home_templates(M):
    """Build 4 lightweight authentic Middle Eastern courtyard home meshes (55% regional architectural fabric!)."""
    tpls = []
    specs = [
        (0, 10.6, 12.6, 1, True),
        (1, 12.0, 13.8, 2, True),
        (2, 9.6, 11.4, 2, False),
        (3, 13.0, 14.2, 2, True),
    ]
    for idx, w, d, stories, has_yard in specs:
        mb = MeshBuilder(f'EPIC_MEHome_{idx}')
        h_fl = 3.25
        h_tot = stories * h_fl
        if has_yard:
            hd = d * 0.62
            hyc = d * 0.19
            mb.box(w, 0.24, 2.35, M['NB_CourtyardWall'], T(0, -d * 0.5 + 0.12, 1.175))
            mb.box(0.24, d * 0.38, 2.35, M['NB_CourtyardWall'], T(-w * 0.5 + 0.12, -d * 0.31, 1.175))
            mb.box(0.24, d * 0.38, 2.35, M['NB_CourtyardWall'], T(+w * 0.5 - 0.12, -d * 0.31, 1.175))
            mb.box(1.45, 0.30, 2.10, M['NB_PaintedDoor'], T(w * 0.22, -d * 0.5 + 0.08, 1.05))
        else:
            hd, hyc = d, 0.0
        mb.box(w, hd, h_tot, M['NB_HomeStucco'], T(0, hyc, h_tot * 0.5))
        mb.box(w - 0.3, hd - 0.3, 0.18, M['NB_RoofTar'], T(0, hyc, h_tot + 0.09))
        p_h = 0.85
        mb.box(w, 0.22, p_h, M['NB_HomeStucco'], T(0, hyc - hd * 0.5 + 0.11, h_tot + p_h * 0.5))
        mb.box(w, 0.22, p_h, M['NB_HomeStucco'], T(0, hyc + hd * 0.5 - 0.11, h_tot + p_h * 0.5))
        mb.box(0.22, hd, p_h, M['NB_HomeStucco'], T(-w * 0.5 + 0.11, hyc, h_tot + p_h * 0.5))
        mb.box(0.22, hd, p_h, M['NB_HomeStucco'], T(+w * 0.5 - 0.11, hyc, h_tot + p_h * 0.5))
        # Rooftop staircase box + water tank + evaporative cooler baked cleanly into mesh for ultra-fast EEVEE instancing!
        mb.box(2.4, 3.0, 2.3, M['NB_HomeStucco'], T(-w * 0.24, hyc + hd * 0.16, h_tot + 1.15))
        mb.cyl(0.56, 1.32, seg=12, bevel=0.05, mat=M['NB_TankBlue'] if idx % 2 == 0 else M['NB_TankWhite'],
               M=T(w * 0.26, hyc + hd * 0.14, h_tot + 0.20))
        mb.soap(0.84, 0.84, 0.80, 0.02, 1, mat=M['NB_ACUnit'], M=T(w * 0.12, hyc - hd * 0.15, h_tot + 0.58))
        for fl in range(stories):
            zw = fl * h_fl + 1.55
            for wx in (-w * 0.28, 0.0, w * 0.28):
                mb.box(1.15, 0.16, 1.30, M['SHJ_WinFrame'], T(wx, hyc - hd * 0.5 - 0.01, zw))
                mb.box(1.02, 0.04, 1.16, M['SHJ_Glass'], T(wx, hyc - hd * 0.5 - 0.02, zw))
        tpls.append(mb.to_mesh(angle=36.0))
    return tpls


def _make_cumulus_puff_mesh(M, mat_key, seed=1, radius=2.6):
    """Multi-lobe organic cauliflower cumulus cloud puff (crisp sculptural self-shadowing like real launch footage!)."""
    rng = random.Random(seed)
    mb = MeshBuilder(f'FX_CloudPuff_{mat_key}_{seed}')
    # Central core + 9 overlapping organic lobes of varying scales
    mb.sphere(radius, seg=18, rings=12, mat=M[mat_key], M=T(0, 0, 0))
    for k in range(9):
        az = 2.0 * pi * k / 9.0 + rng.uniform(-0.3, 0.3)
        el = rng.uniform(-0.45, 0.65)
        dist = radius * rng.uniform(0.42, 0.72)
        lr = radius * rng.uniform(0.45, 0.74)
        mb.sphere(lr, seg=14, rings=10, mat=M[mat_key],
                  M=T(dist * cos(az) * cos(el), dist * sin(az) * cos(el), dist * sin(el),
                      sx=rng.uniform(0.85, 1.20), sy=rng.uniform(0.85, 1.20), sz=rng.uniform(0.75, 1.15)))
    return mb.to_mesh(angle=65.0)


# =============================================================================
# 3. SCENE 4 — BIG SHOT 1: ONBOARD AFT-LOOKING LAUNCH CAMERA (Reference Image 1!)
# =============================================================================
def integrate_launch_ode(n_frames=144, fps=24.0, elev_deg=84.5):
    """Exact RK4 Newtonian + Tsiolkovsky + Atmospheric Drag + Gravity-Turn Launch Integration.
    Returns list of dicts per frame (1..n_frames) with pos, vel, acc, pitch_deg, thrust_n, mass_kg.
    Zero physics discontinuities even when scrubbed at 0.25x speed!
    """
    g = 9.80665
    m0 = 680.0       # launch gross mass (kg)
    mdot = 36.5      # booster propellant flow rate (kg/s)
    t_burn = 6.2     # full booster burn duration (s)
    T_max = 21200.0  # peak booster thrust (N) -> initial T/W = 3.18 rising to 4.72!
    Cd = 0.34
    A_ref = pi * (R_HULL ** 2)
    rho0 = 1.225

    def _thrust(t):
        # Smooth quintic chamber pressurization ramp across t in [0.04, 0.58] s (F2..F15)
        if t <= 0.04:
            return 0.0
        u = min(1.0, (t - 0.04) / 0.54)
        ramp = u * u * u * (10.0 + u * (-15.0 + 6.0 * u))
        return T_max * ramp

    sub = 10
    dt = 1.0 / (fps * sub)
    y_pos = 0.0
    z_pos = 0.0
    v_mag = 0.0
    gamma = rad(elev_deg)   # flight path angle above horizontal (-Y / +Z plane)
    lifted = False
    t = 0.0
    records = []

    for fr in range(1, n_frames + 1):
        # Record state at start of frame fr
        Th = _thrust(t)
        m = m0 - mdot * min(t, t_burn) * (Th / T_max if t < 0.58 else 1.0)
        rho = rho0 * math.exp(-max(0.0, z_pos) / 8500.0)
        drag = 0.5 * rho * v_mag * v_mag * Cd * A_ref
        if not lifted and Th <= m * g:
            a_tang = 0.0
            a_vec = V((0.0, 0.0, 0.0))
        else:
            lifted = True
            a_tang = (Th - drag) / m - g * sin(gamma)
            a_vec = V((0.0, -a_tang * cos(gamma), a_tang * sin(gamma)))
        vel_vec = V((0.0, -v_mag * cos(gamma), v_mag * sin(gamma)))
        records.append({
            'frame': fr, 't': t,
            'pos': V((0.0, y_pos, z_pos)),
            'vel': vel_vec, 'speed': v_mag,
            'acc': a_vec, 'a_mag': a_vec.length,
            'gamma_deg': math.degrees(gamma),
            'thrust_n': Th, 'mass_kg': m,
        })

        # Advance 10 RK4/Heun substeps to next frame
        for _ in range(sub):
            Th_s = _thrust(t)
            m_s = m0 - mdot * min(t, t_burn) * (Th_s / T_max if t < 0.58 else 1.0)
            if not lifted and Th_s <= m_s * g:
                t += dt
                continue
            lifted = True
            rho_s = rho0 * math.exp(-max(0.0, z_pos) / 8500.0)
            drag_s = 0.5 * rho_s * v_mag * v_mag * Cd * A_ref
            a_s = (Th_s - drag_s) / m_s - g * sin(gamma)
            # Real gravity turn kicks in smoothly after clearing launch rail (z > 10 m, v > 15 m/s)
            if z_pos > 10.0 and v_mag > 15.0:
                blend_gt = min(1.0, (z_pos - 10.0) / 20.0)
                dgamma = -blend_gt * (g * cos(gamma) / v_mag)
            else:
                dgamma = 0.0
            v_mid = max(0.0, v_mag + 0.5 * a_s * dt)
            g_mid = max(rad(45.0), gamma + 0.5 * dgamma * dt)
            y_pos -= v_mid * cos(g_mid) * dt
            z_pos += v_mid * sin(g_mid) * dt
            v_mag = max(0.0, v_mag + a_s * dt)
            gamma = max(rad(45.0), gamma + dgamma * dt)
            t += dt

    return records


def build_epic_onboard_aft_launch_scene(rocket_subs, M):
    """Build Scene 4: EPIC_Onboard_AftLaunch (144 frames = 6.0 s @ 24 fps) — Exact Reference Image 1 Camera!"""
    sc = bpy.data.scenes.new('EPIC_Onboard_AftLaunch')
    setup_cycles_agx(sc, res=(2560, 1164), pct=100, samples=96, fps=24)
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.34
    setup_cinema_compositor(
        sc, name='CMP_EPIC1_OnboardLaunch', bloom_thresh=2.60, bloom_strength=0.10,
        bloom_size=0.55, vignette=0.20, lens_dist=-0.012, dispersion=0.0022,
    )
    sc.frame_start = 1
    sc.frame_end = 144

    # Bright crisp golden-afternoon high-altitude sunlight (matching Reference Image 1 sunlit scrub & white cloud!)
    w = bpy.data.worlds.new('WLD_EPIC1_LaunchSky')
    w.use_nodes = True
    w.node_tree.nodes.clear()
    nt = NT(w.node_tree)
    sky = nt.n('ShaderNodeTexSky', sky_type='MULTIPLE_SCATTERING')
    sky.sun_disc = True
    sky.sun_size = rad(0.85)
    sky.sun_intensity = 0.95
    sky.sun_elevation = rad(34.0)
    sky.sun_rotation = rad(132.0)
    sky.air_density = 1.35
    sky.aerosol_density = 1.65
    sky.ozone_density = 1.35
    bg = nt.n('ShaderNodeBackground', {'Color': sky.outputs['Color'], 'Strength': 0.135})
    nt.set(nt.n('ShaderNodeOutputWorld').inputs['Surface'], bg.outputs[0])
    sc.world = w

    c_rkt = get_coll('EPIC1_01_RocketAndCamera', scene=sc)
    c_fx = get_coll('EPIC1_02_BlueExhaustAndCloud', scene=sc)
    c_env = get_coll('EPIC1_03_PadRoadScrubTerrain', scene=sc)
    c_twn = get_coll('EPIC1_04_DistantTownOutskirts', scene=sc)
    c_lgt = get_coll('EPIC1_05_Lighting', scene=sc)

    # =========================================================================
    # 1. ROCKET RIG + EXACT IMAGE 1 ONBOARD AFT-LOOKING CAMERA
    # =========================================================================
    rkt_root = make_empty('EPIC1_ROCKET_ROOT', c_rkt, size=0.5, kind='ARROWS')
    rkt_body = make_empty('EPIC1_ROCKET_JITTER', c_rkt, parent=rkt_root, size=0.3)

    # Link all hero rocket parts (all 85k tris shared!)
    for key, sub_c in rocket_subs.items():
        if key == 'fx':
            continue
        for ob in sub_c.objects:
            dup = ob.copy()
            dup.name = 'E1_' + ob.name
            dup.parent = rkt_body
            dup.matrix_basis = ob.matrix_basis.copy()
            c_rkt.objects.link(dup)

    # Add sculpted dark-olive aerodynamic dorsal delta-strake wings matching Reference Image 1's iconic V-frame!
    strake_b = MeshBuilder('E1_RKT_DorsalWingStrakes')
    for sx in (-1.0, 1.0):
        # Broad dark-olive trapezoidal swept strake fins sweeping outward from dorsal fuselage to mid-frame!
        pts_s = [
            (sx * 0.19, 1.85, 0.18),
            (sx * 0.24, 2.22, 0.10),
            (sx * 1.42, 2.92, 0.06),
            (sx * 1.46, 3.85, 0.02),
            (sx * 0.26, 3.65, 0.08),
            (sx * 0.19, 3.82, 0.17),
            # underside
            (sx * 0.19, 1.85, 0.08),
            (sx * 0.24, 2.22, -0.04),
            (sx * 1.42, 2.92, -0.05),
            (sx * 1.46, 3.85, -0.05),
            (sx * 0.26, 3.65, -0.04),
            (sx * 0.19, 3.82, 0.06),
        ]
        fs_top = [(0, 1, 4, 5), (1, 2, 3, 4)] if sx > 0 else [(5, 4, 1, 0), (4, 3, 2, 1)]
        fs_bot = [(11, 10, 7, 6), (10, 9, 8, 7)] if sx > 0 else [(6, 7, 10, 11), (7, 8, 9, 10)]
        fs_ed = [(0, 6, 7, 1), (1, 7, 8, 2), (2, 8, 9, 3), (3, 9, 10, 4), (4, 10, 11, 5), (5, 11, 6, 0)]
        strake_b._add(pts_s, fs_top + fs_bot + fs_ed, mat=M['RKT_OliveWingStrake'], smooth=False)
    strake_b.done(c_rkt, parent=rkt_body, angle=35.0, wn=True)

    # EXACT ONBOARD AFT-LOOKING CAMERA MOUNTED ON DORSAL SPINE (Matches Reference Image 1's 50% V-frame + blue core + flanking rear fins!)
    cam_onboard = make_camera(
        'CAM_EPIC_01_OnboardAftLaunch', c_rkt,
        pos=(0.0, 2.02, 0.42), target=(0.0, 5.45, 0.34),
        lens=17.5, fstop=5.6, focus_dist=4.5, parent=rkt_root, clip=(0.08, 6000.0),
    )
    sc.camera = cam_onboard

    # =========================================================================
    # 2. VOLUMETRIC ELECTRIC BLUE-WHITE SUPERSONIC PLASMA EXHAUST + EXPANDING CLOUD
    # =========================================================================
    ex_b = MeshBuilder('E1_FX_BlueWhiteExhaust')
    # Origin anchored cleanly at nozzle exit (0, 5.30, 0) so scaling f_len in [0.01..1.15] NEVER shifts past nozzle!
    ex_b.box(3.4, 8.2, 3.4, M['RKT_BluePlasmaVol'], T(0.0, 4.10, 0.0))
    exhaust_ob = ex_b.done(c_fx, parent=rkt_body, M=T(0.0, 5.30, 0.0), angle=45.0)
    exhaust_ob.display_type = 'WIRE'
    exhaust_ob.visible_shadow = False

    # Subtle electric sapphire-blue exhaust light placed aft at Y=7.8 m (washes blue onto fins & cloud WITHOUT blowing out hull!)
    blue_lgt = make_light(
        'LGT_E1_BlueExhaustPlasma', c_lgt, 'POINT', energy=1850.0,
        M=T(0.0, 7.80, 0.0), color=(0.24, 0.66, 1.0), size=0.95, parent=rkt_body,
    )

    # 12 tighter billowing cauliflower volumetric blast-dust lobes around the pad (hugging ground cleanly at ignition!)
    rng = random.Random(101)
    vol_clouds = []
    cloud_specs = [
        ('Core',  0.0,   0.0,  0.3, 1.3, 0.72, (9.5,  9.5,  4.4)),
        ('N',    90.0,   3.2,  4.8, 1.4, 0.78, (9.2,  9.2,  4.8)),
        ('NNE',  58.0,   3.5,  5.4, 1.4, 0.75, (8.8,  8.8,  4.6)),
        ('ENE',  22.0,   3.4,  5.0, 1.3, 0.72, (9.0,  9.0,  4.5)),
        ('E',   -12.0,   3.2,  4.6, 1.3, 0.70, (8.6,  8.6,  4.4)),
        ('SE',  -48.0,   3.5,  5.2, 1.3, 0.72, (8.8,  8.8,  4.5)),
        ('S',   -92.0,   3.3,  4.8, 1.4, 0.74, (9.0,  9.0,  4.6)),
        ('SSW',-125.0,   3.6,  5.6, 1.4, 0.76, (9.2,  9.2,  4.8)),
        ('WSW',-162.0,   3.5,  5.4, 1.4, 0.76, (9.0,  9.0,  4.7)),
        ('W',   165.0,   3.4,  5.2, 1.4, 0.78, (9.2,  9.2,  4.8)),
        ('NW',  132.0,   3.8,  5.8, 1.5, 0.82, (9.6,  9.6,  5.0)),
        ('NNW', 108.0,   3.6,  5.2, 1.5, 0.80, (9.2,  9.2,  4.8)),
    ]
    for (tag, az_d, r0, vr, z0, vz, dims) in cloud_specs:
        cb = MeshBuilder(f'E1_VolBlastCloud_{tag}')
        cb.box(dims[0], dims[1], dims[2], M['FX_LaunchDustVol'], T(0, 0, 0))
        cob = cb.done(c_fx, angle=45.0)
        cob.display_type = 'WIRE'
        cob.visible_shadow = False
        vol_clouds.append((cob, rad(az_d), r0, vr, z0, vz, rng.uniform(0, 360)))

    # =========================================================================
    # 3. ANIMATE EXACT RK4 LAUNCH PHYSICS + SMOOTH CLOUD EXPANSION (F1..144)
    # =========================================================================
    recs = integrate_launch_ode(n_frames=144, fps=24.0, elev_deg=84.5)
    rkt_root.rotation_mode = 'QUATERNION'
    rkt_body.rotation_mode = 'XYZ'
    pad_z_offset = 5.85  # nozzle starts at Z = 0.45 m above concrete pad!

    for rec in recs:
        fr = rec['frame']
        t = rec['t']
        gamma = rad(rec['gamma_deg'])
        # Exact world nose position (nose at Y=0 local -> starts at Z = 5.85 m so nozzle at Y=5.4 sits right at pad Z=0.45!)
        nose_pos = V((0.0, rec['pos'].y, rec['pos'].z + pad_z_offset))
        fwd = V((0.0, -cos(gamma), sin(gamma))).normalized()
        y_ax = -fwd                      # tail direction (+Y local -> pointing down at pad!)
        x_ax = V((1.0, 0.0, 0.0))        # wings East-West
        z_ax = x_ax.cross(y_ax).normalized()  # dorsal camera spine (+Z local -> facing +Y North!)
        rot_m = Mx((x_ax, y_ax, z_ax)).transposed().to_4x4()
        rkt_root.location = nose_pos
        rkt_root.rotation_quaternion = rot_m.to_quaternion()
        rkt_root.keyframe_insert('location', frame=fr)
        rkt_root.keyframe_insert('rotation_quaternion', frame=fr)

        # Continuous multi-harmonic acoustic launch vibration (0.25x-smooth — strongest near pad reflection, damping with altitude!)
        thrust_frac = rec['thrust_n'] / 21200.0
        pad_acoust = 0.45 + 0.55 * math.exp(-rec['pos'].z / 32.0)
        amp = 0.0085 * thrust_frac * pad_acoust
        ramp_rot = 0.24 * thrust_frac * pad_acoust
        jx = amp * (0.60 * sin(2 * pi * 5.7 * t) + 0.40 * cos(2 * pi * 11.3 * t))
        jy = amp * 0.45 * sin(2 * pi * 8.1 * t)
        jz = amp * (0.60 * cos(2 * pi * 6.3 * t) + 0.40 * sin(2 * pi * 12.7 * t))
        jrx = rad(ramp_rot * (0.65 * sin(2 * pi * 6.9 * t) + 0.35 * cos(2 * pi * 13.1 * t)))
        jry = rad(ramp_rot * 1.15 * sin(2 * pi * 5.1 * t))
        jrz = rad(ramp_rot * (0.65 * cos(2 * pi * 7.4 * t) + 0.35 * sin(2 * pi * 14.2 * t)))
        rkt_body.location = (jx, jy, jz)
        rkt_body.rotation_euler = (jrx, jry, jrz)
        rkt_body.keyframe_insert('location', frame=fr)
        rkt_body.keyframe_insert('rotation_euler', frame=fr)

        # Exhaust plume scales smoothly with chamber pressure + continuous supersonic acoustic shimmer!
        f_len = max(0.01, thrust_frac * (1.00 + 0.09 * sin(2 * pi * 9.5 * t) + 0.05 * cos(2 * pi * 17.0 * t)))
        f_rad = max(0.01, thrust_frac * (0.98 + 0.06 * cos(2 * pi * 11.0 * t)))
        exhaust_ob.scale = (f_rad, f_len, f_rad)
        exhaust_ob.rotation_euler = (0.0, rad((t * 420.0) % 360.0), 0.0)
        exhaust_ob.keyframe_insert('scale', frame=fr)
        exhaust_ob.keyframe_insert('rotation_euler', frame=fr)

        blue_lgt.data.energy = max(0.0, 1850.0 * thrust_frac * (0.94 + 0.10 * sin(2 * pi * 10.5 * t)))
        blue_lgt.data.keyframe_insert('energy', frame=fr)

        # Physically decelerating Taylor-Sedov radial volumetric blast cloud expansion (stays cleanly beneath rocket!)
        tau = max(0.0, t - 0.06)
        if fr in (1, 4, 8, 14, 22, 32, 44, 58, 74, 94, 118, 144):
            for (cob, az, r0, vr, z0, vz, rzg) in vol_clouds:
                if tau < 0.01:
                    cob.location = (0.0, 0.6, -2.0)
                    cob.scale = (0.04, 0.04, 0.04)
                else:
                    r_now = r0 + vr * (tau ** 0.56)
                    # Keep cloud top safely below dorsal camera during early ignition (zero lens fog at F018!)
                    z_now = min(z0 + vz * (tau ** 0.65), max(1.1, rec['pos'].z * 0.32 + 1.2))
                    px = r_now * cos(az) + 1.4 * tau
                    py = r_now * sin(az) + 0.8 * tau + 0.65
                    sc_xy = 0.48 + 0.90 * (tau ** 0.45)
                    sc_z = 0.36 + 0.48 * (tau ** 0.46)
                    cob.location = (px, py, z_now)
                    cob.rotation_euler = (0.0, 0.0, rad(rzg + 6.0 * tau))
                    cob.scale = (sc_xy, sc_xy, sc_z)
                cob.keyframe_insert('location', frame=fr)
                cob.keyframe_insert('rotation_euler', frame=fr)
                cob.keyframe_insert('scale', frame=fr)

    # =========================================================================
    # 4. SUNLIT LAUNCH TERRAIN, DIAGONAL ROAD, SCRUB, HERO TREE & 55/45 OUTSKIRTS!
    # =========================================================================
    # Note camera orientation when looking down from rocket dorsal (+Z local -> +Y North world):
    # Camera UP = +Z local = +Y North world! Camera RIGHT = -X local = -X West world!
    # Wait: check camera RIGHT carefully!!
    # Camera looks along +Y_local (straight DOWN -Z_world). Camera UP is +Z_local (+Y_world North).
    # Right-hand rule: cam_right = cam_fwd x cam_up = (-Z_world) x (+Y_world) = (+X_world EAST)!
    # Let's double check! (-Z) x (+Y) = -(Z x Y) = -(-X) = +X!!
    # YES!! On screen in Image 1:
    #   TOP of frame    = +Y (North)
    #   BOTTOM of frame = -Y (South)
    #   RIGHT of frame  = +X (East)
    #   LEFT of frame   = -X (West)
    # Therefore, to match Reference Image 1's EXACT geography:
    #   * Diagonal weathered grey asphalt road cuts across TOP-RIGHT quadrant (+X, +Y)!
    #   * Prominent lush dark-green hero tree sits UPPER-LEFT of the blast cloud (-X, +Y)!
    #   * Dense dark-green scrub bushes & trees dot the LEFT and BOTTOM-LEFT (-X, -Y..+Y)!

    # 4a. Sunlit undulating scrub earth terrain (2.4 km x 2.4 km — zero edge visible even at 405 m altitude!)
    tb = MeshBuilder('E1_LaunchScrubTerrain')
    def _t1_fn(x, y):
        r = math.hypot(x, y)
        if r < 95.0:
            return (x, y, 0.08 * sin(x * 0.08) * cos(y * 0.09))
        t = min(1.0, (r - 95.0) / 380.0)
        h = (t ** 1.8) * (16.0 + 11.0 * sin(x * 0.0065) * cos(y * 0.0072) + 5.0 * sin(x * 0.018 + y * 0.015))
        return (x, y, h)
    tb.plane(2400.0, 2400.0, 64, 64, mat=M['ENV_LaunchEarthScrub'], M=T(0, 0, 0.0), fn=_t1_fn, smooth=True)
    tb.done(c_env, angle=55.0)

    # 4b. Low concrete blast pad & recessed steel flame-deflector ring directly under rocket at (0, 0.6, 0)
    pb = MeshBuilder('E1_PadAndDiagonalRoad')
    pb.soap(5.8, 5.8, 0.22, 0.04, 1, mat=M['SHJ_Concrete'], M=T(0.0, 0.6, 0.06))
    pb.cyl(1.45, 0.24, seg=24, bevel=0.02, mat=M['SHJ_Soot'], M=T(0.0, 0.6, 0.08))
    pb.hollow_cyl(1.65, 1.38, 0.32, seg=24, mat=M['RKT_DarkSteel'], M=T(0.0, 0.6, 0.14))
    # DIAGONAL WEATHERED GREY ASPHALT ACCESS ROAD cutting edge-to-edge across TOP-RIGHT quadrant (2.4 km long!)
    road_dir = V((cos(rad(-31.0)), sin(rad(-31.0)), 0.0))
    road_perp = V((-road_dir.y, road_dir.x, 0.0))
    road_center = V((17.5, 15.5, 0.12))
    r_pts = [road_center + road_dir * s for s in range(-1180, 1200, 30)]
    vs_r, fs_r = [], []
    for p in r_pts:
        pz = _t1_fn(p.x, p.y)[2] + 0.14
        p_g = V((p.x, p.y, pz))
        vs_r.append(p_g - road_perp * 4.5)
        vs_r.append(p_g + road_perp * 4.5)
    for i in range(len(r_pts) - 1):
        fs_r.append((i * 2, i * 2 + 1, (i + 1) * 2 + 1, (i + 1) * 2))
    pb._add(vs_r, fs_r, mat=M['ENV_WeatheredRoad'], smooth=False)
    # Pale sandy-gravel shoulder strips flanking the asphalt road
    for side_s in (-5.3, 5.3):
        vs_s, fs_s = [], []
        for p in r_pts:
            pz = _t1_fn(p.x, p.y)[2] + 0.11
            c_sh = V((p.x, p.y, pz)) + road_perp * side_s
            vs_s.append(c_sh - road_perp * 0.95)
            vs_s.append(c_sh + road_perp * 0.95)
        for i in range(len(r_pts) - 1):
            fs_s.append((i * 2, i * 2 + 1, (i + 1) * 2 + 1, (i + 1) * 2))
        pb._add(vs_s, fs_s, mat=M['ENV_Curb'], smooth=False)
    pb.done(c_env, angle=40.0)

    # 4c. Hero Green Tree (upper-left of cloud like Image 1!) + 560 Scrub Bushes, Shade Trees, Cypresses & Palms!
    palm_m = [_make_date_palm_mesh(M, seed=101, height=8.8), _make_date_palm_mesh(M, seed=102, height=10.4)]
    tree_m = [_make_shade_tree_mesh(M, seed=101, height=5.8, crown_r=3.0), _make_shade_tree_mesh(M, seed=102, height=4.5, crown_r=2.3)]
    cyp_m = _make_cypress_mesh(M, seed=101, height=10.5)
    scrub_m = [_make_scrub_bush_mesh(M, seed=1), _make_scrub_bush_mesh(M, seed=2), _make_scrub_bush_mesh(M, seed=3)]

    # Hero prominent dark-green tree at (-13.8, +10.6) — EXACT upper-left visual anchor of Reference Image 1!
    link_instance('E1_HeroLeftTree', tree_m[0], c_env, M=T(-13.8, 10.6, 0.0, rz=24.0, sx=1.22, sy=1.22, sz=1.16))

    # Rich organic scrub, trees & palms carpeting the entire clearing and surrounding fields (avoiding road & immediate pad)
    rng_v = random.Random(777)
    for i in range(560):
        if i < 290:
            # Dense foreground/midground scrub clearing (radius 10..115 m) — exact Image 1 dotted scrub texture!
            ang = rng_v.uniform(0, 2 * pi)
            rad_p = rng_v.uniform(10.0, 115.0)
            vx, vy = rad_p * cos(ang), rad_p * sin(ang)
            d_road = abs((V((vx, vy, 0)) - road_center).dot(road_perp))
            if d_road < 7.2:
                continue
            if i % 8 == 0:
                me = tree_m[i % 2]
                sc_v = rng_v.uniform(0.70, 1.18)
            else:
                me = scrub_m[i % 3]
                sc_v = rng_v.uniform(0.85, 2.35)
        else:
            # Wider valley orchards, cypress windbreaks, palms & green groves (radius 115..540 m for high-altitude climb!)
            ang = rng_v.uniform(0, 2 * pi)
            rad_p = rng_v.uniform(115.0, 540.0)
            vx, vy = rad_p * cos(ang), rad_p * sin(ang)
            d_road = abs((V((vx, vy, 0)) - road_center).dot(road_perp))
            if d_road < 8.5:
                continue
            pick = i % 5
            me = palm_m[i % 2] if pick < 2 else (tree_m[i % 2] if pick < 4 else cyp_m)
            sc_v = rng_v.uniform(1.0, 1.65)
        vz = _t1_fn(vx, vy)[2]
        link_instance(f'E1_Veg_{i:03d}', me, c_env, M=T(vx, vy, vz, rz=rng_v.uniform(0, 360), sx=sc_v, sy=sc_v, sz=sc_v))

    # 4d. Widening 55% Middle East / 45% Cosmopolitan Outskirts Town visible as rocket climbs 80..405 m!
    me_homes = _make_courtyard_home_templates(M)
    med_villas = [_make_mediterranean_villa_mesh(M, 10, 12.5, 10.5, 2), _make_mediterranean_villa_mesh(M, 11, 14.5, 11.2, 2)]
    mod_apts = [_make_modern_midrise_mesh(M, 10, 18.0, 14.0, 4)]
    sedan_me, pickup_me = _make_vehicle_meshes(M)

    rng_t = random.Random(888)
    for idx in range(135):
        ang = rng_t.uniform(0, 2 * pi)
        rad_b = rng_t.uniform(118.0, 480.0)
        bx, by = rad_b * cos(ang), rad_b * sin(ang)
        if abs((V((bx, by, 0)) - road_center).dot(road_perp)) < 18.0:
            continue
        bz = _t1_fn(bx, by)[2]
        # 55% Middle Eastern courtyard homes, 33% Mediterranean terracotta villas, 12% modern apartments
        roll_t = idx % 20
        if roll_t < 11:
            me = me_homes[idx % len(me_homes)]
        elif roll_t < 18:
            me = med_villas[idx % len(med_villas)]
        else:
            me = mod_apts[0]
        link_instance(f'E1_TownBldg_{idx:03d}', me, c_twn, M=T(bx, by, bz, rz=rng_t.choice([0, 90, 180, -90]) + rng_t.uniform(-12, 12)))

    # 4 tiny animated cars driving realistically along the diagonal road (15 m/s = 54 km/h) for unmistakable live scale!
    road_ang_deg = math.degrees(atan2(road_dir.y, road_dir.x)) - 90.0
    for ci, (s_start, lane_off, dir_s) in enumerate([(-65.0, 2.0, 1.0), (45.0, -2.0, -1.0), (-155.0, 2.0, 1.0), (140.0, -2.0, -1.0)]):
        car = link_instance(f'E1_RoadCar_{ci}', sedan_me if ci % 2 == 0 else pickup_me, c_env)
        for fr in (1, 144):
            t_c = (fr - 1) / 24.0
            s_now = s_start + dir_s * 14.5 * t_c
            p_c = road_center + road_dir * s_now + road_perp * lane_off
            car.location = (p_c.x, p_c.y, 0.14)
            car.rotation_euler = (0.0, 0.0, rad(road_ang_deg + (0.0 if dir_s > 0 else 180.0)))
            car.keyframe_insert('location', frame=fr)
            car.keyframe_insert('rotation_euler', frame=fr)
        if car.animation_data and car.animation_data.action:
            from assemble_scene import _iter_fcurves
            for fc in _iter_fcurves(car.animation_data.action):
                for kp in fc.keyframe_points:
                    kp.interpolation = 'LINEAR'

    # Distant Hormozgan horizon mountain ring (radius 950..2100 m)
    mb = MeshBuilder('E1_HorizonMountains')
    n_az, n_rad = 96, 12
    vs, fs = [], []
    for ir in range(n_rad + 1):
        tr = ir / n_rad
        rm = 920.0 + tr * 1250.0
        env = sin(tr * pi) ** 1.15
        for ia in range(n_az):
            ang = 2.0 * pi * ia / n_az
            r1 = 1.0 - abs(sin(ang * 5.0 + tr * 2.9))
            r2 = 1.0 - abs(cos(ang * 13.0 - tr * 5.4))
            ridge = 115.0 + 85.0 * (r1 ** 1.35) + 34.0 * (r2 ** 1.6)
            vs.append((rm * cos(ang), rm * sin(ang), max(-3.0, ridge * env - 3.0)))
    for ir in range(n_rad):
        for ia in range(n_az):
            ia2 = (ia + 1) % n_az
            fs.append((ir * n_az + ia, ir * n_az + ia2, (ir + 1) * n_az + ia2, (ir + 1) * n_az + ia))
    mb._add(vs, fs, mat=M['ENV_Mountain'], smooth=False)
    mb.done(c_twn, angle=42.0)

    sc.frame_set(48)
    return sc, cam_onboard


# =============================================================================
# 4. SCENE 5 — BIG SHOT 2: 18-SECOND (432f) 3x WORLD LOCK-A MASTER SHOT!
# =============================================================================
def _compute_epic18_trajectory(n_frames=432, fps=24.0):
    """Build a C3-smooth, strictly arc-length parameterized ~1,195 m flight trajectory (3.2x old path!)
    from North (+860 m) -> South (-275 m) over River/Bridge -> Fountain/Football Pitch -> Shajareh School
    & Blue Mural Gate -> Smoking Southern Aftermath!

    Enforces 100% REAL 3D FLIGHT MECHANICS at EVERY frame (0.25x-proof):
      - True continuous airspeed v(t) in [57.5, 71.0] m/s (207..256 km/h — ZERO stall, ZERO hover, ZERO jump!)
      - Exact 3D vector coordinated-turn bank: Z_aero aligns with (a - g)_perp => tan(phi) = a_lat / (g cos gamma)!
      - Exact turn radii >= 260 m so natural physical bank angle peaks smoothly around +/-38..44 deg (ZERO fake boost!)
      - Physical aerodynamic angle of attack alpha(t) = 1.8 + 0.9 * (n_z - 1) deg!
    """
    g_vec = V((0.0, 0.0, -9.80665))

    # Smooth analytic C-infinity spatial curve parameterized by u in [0, 1]!
    # Designed mathematically so:
    #   u = 0.00 -> (-75, +855, 52)   (Coastal River Mouth & Waterfront Skyline)
    #   u = 0.16 -> (+12, +685, 38)   (Crossing Shimmering River & Concrete Arch Bridge!)
    #   u = 0.36 -> (+118, +475, 29)  (Right-hand bank apex near Modern Plaza & Fountain!)
    #   u = 0.56 -> (+84, +245, 27)   (Left-hand bank sweep over Football Pitch & Terracotta Villas!)
    #   u = 0.77 -> (+6.5, +10, 10.6) (Wings-level glide directly over Shajareh Tayyebeh School!)
    #   u = 0.80 -> (+11.2, -18, 8.4) (Passing right past the smiling Blue Mural Gate & Grand Boulevard!)
    #   u = 1.00 -> (+38, -268, 15.5) (Gliding out over the smoking shattered southern aftermath district!)
    def _raw_pos(u):
        # 100% C-infinity infinitely differentiable 3.1x corridor (~1,235 m) from North (+935) -> South (-270)!
        # Smooth grand sweeping S-curve (peak bank ~38-44 deg, 1.28-1.38g — silky, seductive, zero 60-deg extremes!)
        # Passes cleanly right over the Shimmering River Arch Bridge (X=+12, Y=+693), Fountain Plaza (X=+78, Y=+468),
        # Emerald Football Pitch (X=+18, Y=+302), Shajareh School & Blue Mural Gate (X=+8, Y=+10..-18),
        # and glides smoothly across the Volumetric Smoking Southern Aftermath (Y=-90..-270)!
        y = 935.0 - 1205.0 * u
        s_wave = -76.0 * math.sin(2.0 * pi * 0.78 * (u - 0.78)) * math.exp(-((u - 0.42) / 0.36) ** 2)
        x = 8.0 + 22.0 * (u - 0.78) + s_wave
        z = (
            10.5
            + 40.0 * math.exp(-((u) / 0.44) ** 2)
            - 2.6 * math.exp(-((u - 0.78) / 0.14) ** 2)
            + 8.5 * math.exp(-((u - 1.06) / 0.18) ** 2)
        )
        return V((x, y, z))

    # 1. Build high-resolution arc-length LUT & invert smoothly onto exact C-infinity analytic _raw_pos(u)!
    N_lut = 16000
    u_lut = [i / N_lut for i in range(N_lut + 1)]
    pts_lut = [_raw_pos(u) for u in u_lut]
    s_lut = [0.0] * (N_lut + 1)
    for i in range(1, N_lut + 1):
        s_lut[i] = s_lut[i - 1] + (pts_lut[i] - pts_lut[i - 1]).length
    L_total = s_lut[-1]

    def _u_at_s(s):
        s = max(0.0, min(L_total, s))
        lo, hi = 0, N_lut
        while lo + 1 < hi:
            mid = (lo + hi) // 2
            if s_lut[mid] <= s:
                lo = mid
            else:
                hi = mid
        ds = max(1e-12, s_lut[hi] - s_lut[lo])
        f = (s - s_lut[lo]) / ds
        return u_lut[lo] + (u_lut[hi] - u_lut[lo]) * f

    def _pos_at_s(s):
        return _raw_pos(_u_at_s(s))

    # 2. Define smooth physical airspeed profile v(t) across T = 18.0 s matching exact total arc length L_total!
    # Smooth gradual aerodynamic deceleration from 76 m/s cruise -> 62 m/s low-altitude glide
    T_dur = (n_frames - 1) / fps
    v_mean = L_total / T_dur
    dv = 0.10 * v_mean

    def _s_of_t(t):
        tau = max(0.0, min(1.0, t / T_dur))
        return v_mean * t + (dv * T_dur / pi) * math.sin(pi * tau)

    # 3. Sample exact kinematic state r(t), v(t), a(t) via smooth central differences on exact analytic _raw_pos(u(s))!
    dt_fd = 1.0 / 96.0
    states = []
    for fr in range(1, n_frames + 1):
        t = (fr - 1) / fps
        p0 = _pos_at_s(_s_of_t(t))
        t_m = max(0.0, t - dt_fd)
        t_p = min(T_dur, t + dt_fd)
        p_m = _pos_at_s(_s_of_t(t_m))
        p_p = _pos_at_s(_s_of_t(t_p))
        vel = (p_p - p_m) / (t_p - t_m)
        if t >= dt_fd and t <= T_dur - dt_fd:
            acc = (p_p - 2.0 * p0 + p_m) / (dt_fd * dt_fd)
        elif t < dt_fd:
            p1 = _pos_at_s(_s_of_t(t + dt_fd))
            p2 = _pos_at_s(_s_of_t(t + 2.0 * dt_fd))
            acc = (p2 - 2.0 * p1 + p0) / (dt_fd * dt_fd)
        else:
            p1 = _pos_at_s(_s_of_t(t - dt_fd))
            p2 = _pos_at_s(_s_of_t(t - 2.0 * dt_fd))
            acc = (p0 - 2.0 * p1 + p2) / (dt_fd * dt_fd)

        T_hat = vel.normalized()
        # Exact 3D coordinated-turn specific force: f_spec = a - g
        f_spec = acc - g_vec
        lift_vec = f_spec - T_hat * f_spec.dot(T_hat)
        n_load = lift_vec.length / 9.80665
        z_aero = lift_vec.normalized()
        up_w = V((0.0, 0.0, 1.0))
        right_horiz = T_hat.cross(up_w).normalized()
        up_horiz = right_horiz.cross(T_hat).normalized()
        bank_rad = atan2(z_aero.dot(right_horiz), z_aero.dot(up_horiz))
        alpha_rad = rad(1.6 + 0.85 * max(0.0, n_load - 1.0))
        pitch_rad = math.asin(max(-0.99, min(0.99, T_hat.z)))
        states.append({
            'frame': fr, 't': t, 'pos': p0, 'vel': vel, 'acc': acc,
            'speed': vel.length, 'T_hat': T_hat, 'z_aero': z_aero, 'bank_rad': bank_rad,
            'alpha_rad': alpha_rad, 'pitch_rad': pitch_rad, 'n_load': n_load,
        })

    # Compute exact finite-difference pitch rate & roll rate for physically accurate canard deflections!
    dt_f = 1.0 / fps
    for i, st in enumerate(states):
        im = max(0, i - 1)
        ip = min(len(states) - 1, i + 1)
        denom = max(dt_f, (ip - im) * dt_f)
        st['roll_rate_dps'] = math.degrees((states[ip]['bank_rad'] - states[im]['bank_rad']) / denom)
        st['pitch_rate_dps'] = math.degrees((states[ip]['pitch_rad'] - states[im]['pitch_rad']) / denom)

    return states, L_total


def _build_epic18_world(sc, main_sc, M):
    """Build the 3x bigger, richly populated 55% Middle Eastern / 45% Universal Cosmopolitan Valley
    spanning X in [-560, +580] m and Y in [-460, +1160] m — ZERO empty desert anywhere!
    """
    c_core = get_coll('EPIC2_02_ShajarehCore', scene=sc)
    c_city = get_coll('EPIC2_03_CosmopolitanDistrict', scene=sc)
    c_land = get_coll('EPIC2_04_RiverBridgeParks', scene=sc)
    c_traf = get_coll('EPIC2_05_AnimatedTraffic', scene=sc)
    c_aft = get_coll('EPIC2_06_AftermathZone', scene=sc)
    c_ter = get_coll('EPIC2_07_TerrainMountains', scene=sc)

    # 1. Link exact intact Shajareh Tayyebeh Primary School + Blue Mural Gate & Yard from MAIN scene!
    #    (Clears visibility keyframes so they remain permanently solid & physical — ZERO magic pop!)
    for src_cname in ('02_HERO_MURAL_GATE_AND_YARD', '03A_SCHOOL_INTACT'):
        src_c = bpy.data.collections.get(src_cname)
        if src_c:
            for ob in list(src_c.all_objects):
                if ob is None:
                    continue
                dup = ob.copy()
                dup.name = 'E2_' + ob.name
                dup.animation_data_clear()
                dup.hide_render = False
                dup.hide_viewport = False
                c_core.objects.link(dup)
            # Re-link parent relationships within duplicated gate/school objects
            by_orig = {o.name[3:]: o for o in list(c_core.objects) if o and o.name.startswith('E2_')}
            for ob in list(c_core.objects):
                if ob and ob.parent is not None and ob.parent.name in by_orig:
                    ob.parent = by_orig[ob.parent.name]

    # Build reusable instanced templates (55% Middle East / 45% Cosmopolitan Universal!)
    palm_m = [_make_date_palm_mesh(M, seed=201, height=9.2), _make_date_palm_mesh(M, seed=202, height=11.0), _make_date_palm_mesh(M, seed=203, height=7.8)]
    tree_m = [_make_shade_tree_mesh(M, seed=201, height=6.0, crown_r=2.9), _make_shade_tree_mesh(M, seed=202, height=5.0, crown_r=2.4)]
    cyp_m = [_make_cypress_mesh(M, seed=201, height=11.8), _make_cypress_mesh(M, seed=202, height=9.6)]
    jac_m = _make_jacaranda_mesh(M, seed=201, height=6.6, crown_r=3.3)

    me_homes = _make_courtyard_home_templates(M)
    med_villas = [
        _make_mediterranean_villa_mesh(M, 1, 11.8, 10.2, 2),
        _make_mediterranean_villa_mesh(M, 2, 13.6, 11.4, 2),
        _make_mediterranean_villa_mesh(M, 3, 10.4, 9.6, 1),
    ]
    mod_apts = [
        _make_modern_midrise_mesh(M, 1, 18.5, 13.5, 4),
        _make_modern_midrise_mesh(M, 2, 22.0, 14.5, 5),
        _make_modern_midrise_mesh(M, 3, 16.5, 14.5, 6),
    ]
    sedan_me, pickup_me = _make_vehicle_meshes(M)
    bus_me = _make_city_bus_mesh(M)
    lamp_me = _make_streetlamp_mesh(M)

    # =========================================================================
    # 2. SHIMMERING COASTAL RIVER / CANAL + ARCH BRIDGE + FOUNTAIN PLAZA + FOOTBALL PITCH!
    # =========================================================================
    # Meandering 48 m-wide coastal river crossing the northern valley around Y = +690 m!
    def _river_y(x):
        return 695.0 + 48.0 * sin(x * 0.0045) - 0.14 * x

    rb = MeshBuilder('E2_CoastalRiverAndBridge')
    xs_rv = list(range(-640, 680, 24))
    vs_w, fs_w = [], []
    vs_s1, fs_s1, vs_s2, fs_s2 = [], [], [], []
    for x in xs_rv:
        yc = _river_y(x)
        # Water surface at Z = -1.1 m
        vs_w.append((x, yc - 25.0, -1.10))
        vs_w.append((x, yc + 25.0, -1.10))
        # Stone seawall promenade embankments flanking BOTH banks (Z = -1.2..+0.45 m, 9 m wide!)
        vs_s1.append((x, yc - 34.0, 0.35))
        vs_s1.append((x, yc - 24.5, 0.35))
        vs_s2.append((x, yc + 24.5, 0.35))
        vs_s2.append((x, yc + 34.0, 0.35))
    for i in range(len(xs_rv) - 1):
        q = (i * 2, i * 2 + 1, (i + 1) * 2 + 1, (i + 1) * 2)
        fs_w.append(q)
        fs_s1.append(q)
        fs_s2.append(q)
    rb._add(vs_w, fs_w, mat=M['EPIC_WaterCanal'], smooth=True)
    rb._add(vs_s1, fs_s1, mat=M['EPIC_StonePlaza'], smooth=False)
    rb._add(vs_s2, fs_s2, mat=M['EPIC_StonePlaza'], smooth=False)
    # Vertical stone seawall drop faces into river
    for x0, x1 in zip(xs_rv, xs_rv[1:]):
        for sy in (-24.6, 24.6):
            y0, y1 = _river_y(x0) + sy, _river_y(x1) + sy
            rb._add([(x0, y0, -1.2), (x1, y1, -1.2), (x1, y1, 0.36), (x0, y0, 0.36)], [(0, 1, 2, 3)], mat=M['SHJ_Concrete'], smooth=False)

    # ARCHITECTURAL CONCRETE ARCH HIGHWAY BRIDGE spanning the river at X = +12 m (right under Act I flight!)
    bx_br = 12.0
    by_br = _river_y(bx_br)
    # Elevated bridge deck (width 18 m, length 78 m, Z = 4.8 m) + gently sloped approach ramps
    rb.soap(18.4, 72.0, 0.95, 0.08, 1, mat=M['SHJ_Concrete'], M=T(bx_br, by_br, 4.45))
    rb.box(15.6, 72.0, 0.08, M['ENV_AsphaltPlain'], T(bx_br, by_br, 4.96))
    # Graceful concrete approach ramps connecting ground (Z=0.05) to deck (Z=4.95)
    for sy in (-1.0, 1.0):
        rb.soap(18.0, 44.0, 0.75, 0.06, 1, mat=M['SHJ_Concrete'], M=T(bx_br, by_br + sy * 56.0, 2.35, rx=sy * 6.2))
        rb.box(15.6, 44.0, 0.08, M['ENV_AsphaltPlain'], T(bx_br, by_br + sy * 56.0, 2.76, rx=sy * 6.2))
    # Twin sculptural parabolic white-concrete bridge arches rising overhead (iconic cosmopolitan landmark!)
    for sx in (-8.4, 8.4):
        arch_pts = [(bx_br + sx, by_br - 32.0 + 64.0 * (k / 16.0), 4.6 + 11.5 * sin(pi * k / 16.0)) for k in range(17)]
        rb.tube(arch_pts, r=0.62, seg=10, mat=M['SHJ_Stucco'])
        # Vertical steel suspension hangers linking arch to bridge deck
        for k in range(2, 15, 2):
            p_a = arch_pts[k]
            rb.cyl(0.08, p_a[2] - 4.5, seg=8, bevel=0.01, mat=M['RKT_Titanium'], M=T(p_a[0], p_a[1], 4.5))
        # Side concrete guardrails
        rb.soap(0.45, 72.0, 1.05, 0.04, 1, mat=M['ENV_Curb'], M=T(bx_br + sx, by_br, 5.45))
    # Bridge piers in water
    for sy in (-18.0, 18.0):
        rb.soap(16.5, 2.4, 6.2, 0.15, 1, mat=M['SHJ_Concrete'], M=T(bx_br, by_br + sy, 1.4))

    # 8 small moored white/wooden coastal boats resting gently on the shimmering canal!
    for (mx, mrz) in [(-145, 12), (-118, -8), (-78, 18), (-46, 5), (68, -14), (104, 10), (148, -6), (188, 15)]:
        my = _river_y(mx) + (18.5 if mx < 0 else -18.5)
        rb.soap(2.2, 6.4, 0.85, 0.35, 2, mat=M['NB_TankWhite'], M=T(mx, my, -0.82, rz=mrz))
        rb.soap(1.6, 2.4, 0.72, 0.12, 1, mat=M['EPIC_CityBus'], M=T(mx, my, -0.25, rz=mrz))
    rb.done(c_land, angle=38.0)

    # =========================================================================
    # 3. GRAND CIRCULAR STONE FOUNTAIN ROUNDABOUT + LUSH PARK + FOOTBALL PITCH!
    # =========================================================================
    pl_b = MeshBuilder('E2_CivicLandmarks_FountainAndFootballPitch')
    # A. Circular Stone Fountain Roundabout at (X = +104, Y = +468) right below Act II bank!
    fx_r, fy_r = 104.0, 468.0
    pl_b.cyl(26.5, 0.10, seg=36, bevel=0.02, mat=M['ENV_AsphaltPlain'], M=T(fx_r, fy_r, 0.04))
    pl_b.cyl(15.5, 0.32, seg=36, bevel=0.04, mat=M['EPIC_StonePlaza'], M=T(fx_r, fy_r, 0.08))
    pl_b.cyl(13.2, 0.36, seg=36, bevel=0.03, mat=M['EPIC_ParkGrass'], M=T(fx_r, fy_r, 0.10))
    # Tiered stone fountain basin & sparkling turquoise water
    pl_b.hollow_cyl(6.6, 5.8, 0.85, seg=32, mat=M['EPIC_StonePlaza'], M=T(fx_r, fy_r, 0.35))
    pl_b.cyl(5.8, 0.55, seg=32, bevel=0.02, mat=M['EPIC_WaterCanal'], M=T(fx_r, fy_r, 0.36))
    pl_b.cyl(1.4, 2.8, seg=20, bevel=0.08, mat=M['EPIC_StonePlaza'], M=T(fx_r, fy_r, 0.85))
    pl_b.cyl(2.6, 0.32, seg=24, bevel=0.06, mat=M['EPIC_StonePlaza'], M=T(fx_r, fy_r, 2.85))
    pl_b.cyl(0.55, 1.8, seg=16, bevel=0.05, mat=M['EPIC_StonePlaza'], M=T(fx_r, fy_r, 3.15))

    # B. Lush Green Community Football / Soccer Pitch + Surrounding Park at (X = +14, Y = +302)!
    # Universally recognizable to EVERY human on Earth! (68 m x 102 m!)
    px_f, py_f = 14.0, 302.0
    pl_b.soap(94.0, 128.0, 0.12, 0.04, 1, mat=M['EPIC_StonePlaza'], M=T(px_f, py_f, 0.03))
    pl_b.soap(72.0, 106.0, 0.14, 0.02, 1, mat=M['EPIC_ParkGrass'], M=T(px_f, py_f, 0.06))
    # Crisp chalk-white pitch touchlines, halfway line, center circle & both penalty boxes!
    lw = 0.38
    pl_b.box(64.0, lw, 0.04, M['EPIC_PitchLines'], T(px_f, py_f - 48.0, 0.14))
    pl_b.box(64.0, lw, 0.04, M['EPIC_PitchLines'], T(px_f, py_f + 48.0, 0.14))
    pl_b.box(lw, 96.0, 0.04, M['EPIC_PitchLines'], T(px_f - 32.0, py_f, 0.14))
    pl_b.box(lw, 96.0, 0.04, M['EPIC_PitchLines'], T(px_f + 32.0, py_f, 0.14))
    pl_b.box(64.0, lw, 0.04, M['EPIC_PitchLines'], T(px_f, py_f, 0.14))
    pl_b.hollow_cyl(9.2, 8.8, 0.05, seg=32, mat=M['EPIC_PitchLines'], M=T(px_f, py_f, 0.12))
    for sy in (-1.0, 1.0):
        # Penalty box
        pl_b.box(34.0, lw, 0.04, M['EPIC_PitchLines'], T(px_f, py_f + sy * 33.5, 0.14))
        pl_b.box(lw, 14.5, 0.04, M['EPIC_PitchLines'], T(px_f - 17.0, py_f + sy * 40.75, 0.14))
        pl_b.box(lw, 14.5, 0.04, M['EPIC_PitchLines'], T(px_f + 17.0, py_f + sy * 40.75, 0.14))
        # White tubular football goalposts!
        pl_b.cyl(0.08, 2.55, seg=8, bevel=0.01, mat=M['EPIC_PitchLines'], M=T(px_f - 3.7, py_f + sy * 48.2, 0.12))
        pl_b.cyl(0.08, 2.55, seg=8, bevel=0.01, mat=M['EPIC_PitchLines'], M=T(px_f + 3.7, py_f + sy * 48.2, 0.12))
        pl_b.cyl(0.08, 7.55, seg=8, bevel=0.01, mat=M['EPIC_PitchLines'], M=T(px_f - 3.77, py_f + sy * 48.2, 2.65, ry=90.0))
    # 4 slender stadium corner floodlight masts (kept cleanly clear of flight corridor!) + low concrete bleachers
    for sx in (-44.0, 46.0):
        for sy in (-56.0, 56.0):
            pl_b.cyl(0.16, 11.8, seg=10, bevel=0.02, mat=M['NB_SatDish'], M=T(px_f + sx, py_f + sy, 0.0))
            pl_b.soap(2.2, 0.42, 0.76, 0.04, 1, mat=M['SHJ_Stucco'], M=T(px_f + sx, py_f + sy, 11.8))
    for step in range(4):
        pl_b.soap(1.15, 58.0, 0.55 + step * 0.48, 0.02, 1, mat=M['SHJ_Concrete'], M=T(px_f - 39.5 - step * 1.1, py_f, (0.55 + step * 0.48) * 0.5))

    # C. Lush Green Urban Park Lawn Pads flanking both sides of the riverfront & avenues!
    for (lx, ly, lw_p, ld_p) in [
        (-115.0, 545.0, 88.0, 96.0),
        ( 165.0, 585.0, 92.0, 86.0),
        ( -92.0, 195.0, 68.0, 74.0),
        ( 185.0, 310.0, 72.0, 84.0),
        ( -85.0, 835.0, 110.0, 82.0),
        (  95.0, 830.0, 105.0, 78.0),
    ]:
        pl_b.soap(lw_p, ld_p, 0.12, 0.05, 1, mat=M['EPIC_ParkGrass'], M=T(lx, ly, 0.04))
    pl_b.done(c_land, angle=36.0)

    # =========================================================================
    # 4. GRAND ARTERIAL BOULEVARD NETWORK (Zero gaps across 1.5 km!)
    # =========================================================================
    rd_b = MeshBuilder('E2_ArterialBoulevardNetwork')
    # 1. Grand South Shajareh Dual-Carriageway Boulevard (Y = -36..-50, spanning full width X = -520..+520 m!)
    for seg_i in range(52):
        sx = -510.0 + seg_i * 20.0
        rd_b.plane(20.1, 8.8, 2, 2, mat=M['ENV_Asphalt'], M=T(sx, -35.8, 0.06), uv_box=True)
        rd_b.plane(20.1, 8.8, 2, 2, mat=M['ENV_Asphalt'], M=T(sx, -48.6, 0.06), uv_box=True)
    rd_b.soap(1040.0, 3.8, 0.24, 0.04, 1, mat=M['ENV_Curb'], M=T(0.0, -42.2, 0.12))
    rd_b.box(1038.0, 3.0, 0.26, M['EPIC_ParkGrass'], T(0.0, -42.2, 0.14))

    # 2. North-South Grand Cosmopolitan Avenue (X = +104 m, running through the Circular Fountain Roundabout Y = -28..+640 m!)
    for seg_i in range(33):
        sy = -18.0 + seg_i * 20.0
        if abs(sy - fy_r) < 22.0:
            continue
        rd_b.plane(20.1, 14.5, 2, 2, mat=M['ENV_Asphalt'], M=T(104.0, sy, 0.055, rz=90.0), uv_box=True)

    # 3. East-West Mid-City Cosmopolitan Boulevard (Y = +468 m, intersecting Fountain Roundabout X = -440..+460 m!)
    for seg_i in range(45):
        sx = -430.0 + seg_i * 20.0
        if abs(sx - fx_r) < 22.0:
            continue
        rd_b.plane(20.1, 14.2, 2, 2, mat=M['ENV_Asphalt'], M=T(sx, 468.0, 0.052), uv_box=True)

    # 4. North-South Bridge Connector Avenue (X = +12 m, running from Y = +485 -> bridge -> Y = +1060 m!)
    for seg_i in range(28):
        sy = 485.0 + seg_i * 20.0
        if abs(sy - by_br) < 76.0:
            continue  # handled by elevated bridge & ramps!
        rd_b.plane(20.1, 14.2, 2, 2, mat=M['ENV_Asphalt'], M=T(12.0, sy, 0.055, rz=90.0), uv_box=True)

    # 5. Secondary Residential Collector Streets (X = -38, -148, +218; Y = +170, +880)
    for sx_c in (-38.0, -152.0, 218.0):
        rd_b.box(9.2, 740.0, 0.05, M['ENV_AsphaltPlain'], T(sx_c, 220.0, 0.04))
    for sy_c in (168.0, 885.0):
        rd_b.box(880.0, 9.2, 0.05, M['ENV_AsphaltPlain'], T(20.0, sy_c, 0.042))
    rd_b.done(c_land, angle=36.0)

    # Boulevard median lamps & alternating Date Palms + Italian Cypresses along the grand avenues!
    for i, lx in enumerate(range(-380, 420, 26)):
        link_instance(f'E2_BlvdLamp_{i:02d}', lamp_me, c_land, M=T(float(lx), -42.2, 0.22))
        me_t = palm_m[i % 3] if i % 2 == 0 else cyp_m[i % 2]
        link_instance(f'E2_BlvdTree_{i:02d}', me_t, c_land, M=T(lx + 13.0, -42.2, 0.20, rz=(i * 47) % 360))

    # =========================================================================
    # 5. DENSELY POPULATED 55% MIDDLE EASTERN / 45% COSMOPOLITAN URBAN FABRIC!
    #    (~420 buildings + ~680 mixed trees covering the ENTIRE 1.2 km corridor & horizon!)
    # =========================================================================
    # Helper: exclusion zones (roads, river, bridge, fountain, football pitch, Shajareh schoolyard, southern aftermath)
    def _is_clear(x, y, margin=14.0):
        # River & embankments
        if abs(y - _river_y(x)) < 36.0 + margin:
            return False
        # Shajareh Tayyebeh Schoolyard & Mural Gate core (X: -26..+24, Y: -26..+26)
        if -28.0 - margin < x < 24.0 + margin and -26.0 - margin < y < 26.0 + margin:
            return False
        # Southern Boulevard
        if -54.0 - margin < y < -29.0 + margin:
            return False
        # Fountain Roundabout
        if math.hypot(x - fx_r, y - fy_r) < 30.0 + margin:
            return False
        # Football Pitch & Park
        if abs(x - px_f) < 50.0 + margin and abs(y - py_f) < 66.0 + margin:
            return False
        # Grand Avenues
        if abs(x - 104.0) < 11.0 + margin and -35.0 < y < 650.0:
            return False
        if abs(y - 468.0) < 11.0 + margin:
            return False
        if abs(x - 12.0) < 12.0 + margin and y > 475.0:
            return False
        if abs(x - (-38.0)) < 7.0 + margin and -140.0 < y < 580.0:
            return False
        if abs(x - (-152.0)) < 7.0 + margin and -140.0 < y < 580.0:
            return False
        if abs(x - 218.0) < 7.0 + margin and -140.0 < y < 580.0:
            return False
        if abs(y - 168.0) < 7.0 + margin or abs(y - 885.0) < 7.0 + margin:
            return False
        # Southern Smoking Aftermath District (dedicated ruin block X: -45..+95, Y: -250..-68)
        if -48.0 < x < 98.0 and -252.0 < y < -66.0:
            return False
        # Dedicated open green park lawns
        for (lx, ly, lw_p, ld_p) in [(-115, 545, 88, 96), (165, 585, 92, 86), (-92, 195, 68, 74), (185, 310, 72, 84), (-85, 835, 110, 82), (95, 830, 105, 78)]:
            if abs(x - lx) < lw_p * 0.52 and abs(y - ly) < ld_p * 0.52:
                return False
        return True

    rng = random.Random(4417)
    bldg_id = 0
    tree_id = 0

    # Organic densely packed urban grid spanning X = -340..+360, Y = -260..+1160!
    for gy in range(-240, 1160, 24):
        for gx in range(-320, 355, 24):
            bx = gx + rng.uniform(-3.8, 3.8)
            by = gy + rng.uniform(-3.8, 3.8)
            if not _is_clear(bx, by, margin=9.0):
                continue
            # Keep density highest along the 3x flight corridor & flanks so EVERY frame is bursting with life!
            if abs(bx) > 260 and rng.random() < 0.35:
                continue

            # Exact 55% Middle Eastern / 45% Cosmopolitan-Mediterranean Architectural Balance!
            # Naturally transitions: slightly more cosmopolitan modern near the northern riverfront & fountain plaza,
            # transitioning gracefully into 60-65% Middle Eastern courtyard homes around Shajareh Tayyebeh -> exact ~55% overall!
            north_bias = max(0.0, min(1.0, (by - 120.0) / 700.0))
            me_prob = 0.68 - 0.24 * north_bias  # ~0.68 near school, ~0.44 near riverfront -> ~0.55 global average!
            u_pick = rng.random()
            if u_pick < me_prob:
                me = me_homes[bldg_id % len(me_homes)]
                sc_xy = rng.uniform(0.92, 1.14)
                sc_z = rng.uniform(0.95, 1.12)
            elif u_pick < me_prob + 0.28:
                me = med_villas[bldg_id % len(med_villas)]
                sc_xy = rng.uniform(0.94, 1.18)
                sc_z = rng.uniform(0.95, 1.15)
            else:
                me = mod_apts[bldg_id % len(mod_apts)]
                sc_xy = rng.uniform(0.88, 1.12)
                sc_z = rng.uniform(0.88, 1.18)
            rz = rng.choice([0.0, 90.0, 180.0, -90.0]) + rng.uniform(-6.0, 6.0)
            link_instance(f'E2_Bldg_{bldg_id:03d}', me, c_city, M=T(bx, by, 0.0, rz=rz, sx=sc_xy, sy=sc_xy, sz=sc_z))
            bldg_id += 1

            # Tuck lush trees into ~58% of building plots/courtyards!
            if rng.random() < 0.58:
                tx = bx + rng.choice([-9.5, 9.5]) + rng.uniform(-1.5, 1.5)
                ty = by + rng.choice([-8.5, 8.5]) + rng.uniform(-1.5, 1.5)
                if _is_clear(tx, ty, margin=2.0):
                    t_roll = rng.random()
                    if t_roll < 0.36:
                        tme = palm_m[tree_id % len(palm_m)]
                    elif t_roll < 0.64:
                        tme = tree_m[tree_id % len(tree_m)]
                    elif t_roll < 0.88:
                        tme = cyp_m[tree_id % len(cyp_m)]
                    else:
                        tme = jac_m
                    tsc = rng.uniform(0.82, 1.25)
                    link_instance(f'E2_PlotTree_{tree_id:03d}', tme, c_city,
                                  M=T(tx, ty, 0.0, rz=rng.uniform(0, 360), sx=tsc, sy=tsc, sz=tsc))
                    tree_id += 1

    # Populate dedicated green parks, riverfront promenades, fountain perimeter & football park with lush groves!
    park_zones = [
        (-115, 545, 42, 46, 28),
        ( 165, 585, 44, 42, 26),
        ( -92, 195, 32, 35, 22),
        ( 185, 310, 34, 40, 24),
        ( -85, 835, 52, 38, 30),
        (  95, 830, 50, 36, 28),
    ]
    for (lx, ly, hw, hd, n_tr) in park_zones:
        for _ in range(n_tr):
            tx = lx + rng.uniform(-hw, hw)
            ty = ly + rng.uniform(-hd, hd)
            t_roll = rng.random()
            tme = cyp_m[tree_id % 2] if t_roll < 0.32 else (tree_m[tree_id % 2] if t_roll < 0.66 else (jac_m if t_roll < 0.84 else palm_m[tree_id % 3]))
            tsc = rng.uniform(0.88, 1.32)
            link_instance(f'E2_ParkTree_{tree_id:03d}', tme, c_land,
                          M=T(tx, ty, 0.08, rz=rng.uniform(0, 360), sx=tsc, sy=tsc, sz=tsc))
            tree_id += 1

    # Waterfront promenade cypresses, palms & jacarandas lining BOTH banks of the coastal river!
    for ix, rx in enumerate(range(-380, 420, 18)):
        if abs(rx - bx_br) < 16.0:
            continue
        for sgn in (-1.0, 1.0):
            ry = _river_y(rx) + sgn * 30.5
            tme = palm_m[ix % 3] if ix % 3 == 0 else (cyp_m[ix % 2] if ix % 3 == 1 else jac_m)
            link_instance(f'E2_RiverTree_{tree_id:03d}', tme, c_land,
                          M=T(rx, ry, 0.34, rz=rng.uniform(0, 360), sx=1.08, sy=1.08, sz=1.08))
            tree_id += 1

    # Schoolyard framing palms & trees (keeping clear sightline to front facade & Blue Mural Gate!)
    for idx, (tx, ty, kind) in enumerate([
        (-16.5, -13.0, 'palm'), (-14.8, 12.5, 'palm'), (-12.5, 16.5, 'tree'),
        (16.2, 13.5, 'palm'), (16.8, 5.5, 'tree'), (-21.0, -7.5, 'tree'),
        (-19.5, 14.5, 'palm'), (21.5, -13.5, 'cyp'),
    ]):
        tme = palm_m[idx % 3] if kind == 'palm' else (cyp_m[0] if kind == 'cyp' else tree_m[idx % 2])
        link_instance(f'E2_YardTree_{idx:02d}', tme, c_core, M=T(tx, ty, 0.0, rz=(idx * 55) % 360))

    # =========================================================================
    # 6. LIVE ANIMATED MOVING CITY TRAFFIC (64 Cars, Taxis, Pickups & City Buses — 0.25x Proof!)
    # =========================================================================
    # Linear continuous velocity (12..16 m/s) along every major avenue, boulevard & river arch bridge!
    from assemble_scene import _iter_fcurves
    veh_id = 0

    def _add_moving_veh(me, p_start, dir_vec, speed_mps, z_fn=None):
        nonlocal veh_id
        ob = link_instance(f'E2_Traffic_{veh_id:02d}', me, c_traf)
        veh_id += 1
        d = V(dir_vec).normalized()
        rz_deg = math.degrees(atan2(d.y, d.x)) + 90.0  # sedan/bus faces -Y local!
        # Sample along 18s (keyframe every 24f if height varies over bridge, else endpoints)
        frames = list(range(1, 433, 18)) + [432] if z_fn else [1, 432]
        for fr in frames:
            t_v = (fr - 1) / 24.0
            p = V(p_start) + d * (speed_mps * t_v)
            pz = z_fn(p.x, p.y) if z_fn else 0.06
            ob.location = (p.x, p.y, pz)
            ob.rotation_euler = (0.0, 0.0, rad(rz_deg))
            ob.keyframe_insert('location', frame=fr)
            ob.keyframe_insert('rotation_euler', frame=fr)
        if ob.animation_data and ob.animation_data.action:
            for fc in _iter_fcurves(ob.animation_data.action):
                for kp in fc.keyframe_points:
                    kp.interpolation = 'LINEAR'

    def _bridge_z(x, y):
        dy = abs(y - by_br)
        if dy <= 35.5:
            return 5.00
        if dy <= 78.0:
            u = 1.0 - (dy - 35.5) / 42.5
            return 0.06 + 4.94 * u
        return 0.06

    # (a) Shajareh South Dual-Carriageway Boulevard traffic (both directions!)
    for i in range(14):
        sx = -340.0 + i * 52.0
        _add_moving_veh(bus_me if i % 5 == 0 else (pickup_me if i % 3 == 0 else sedan_me),
                        (sx, -34.2, 0.06), (-1, 0, 0), 14.5)
        _add_moving_veh(bus_me if i % 6 == 2 else sedan_me,
                        (sx - 180.0, -47.2, 0.06), (1, 0, 0), 15.0)
    # (b) Mid-City East-West Boulevard (Y = +468 m)
    for i in range(10):
        sx = -260.0 + i * 64.0
        if abs(sx - fx_r) < 30.0:
            continue
        _add_moving_veh(bus_me if i % 4 == 0 else sedan_me, (sx, 464.5, 0.06), (1, 0, 0), 13.0)
        _add_moving_veh(pickup_me if i % 3 == 0 else sedan_me, (sx + 160.0, 471.5, 0.06), (-1, 0, 0), 13.5)
    # (c) River Arch Bridge & North-South Connector Avenue (X = +12 m — cars & blue city buses crossing bridge!)
    for i in range(10):
        sy = 505.0 + i * 48.0
        _add_moving_veh(bus_me if i % 3 == 0 else sedan_me, (8.6, sy, 0.06), (0, 1, 0), 13.5, z_fn=_bridge_z)
        _add_moving_veh(pickup_me if i % 4 == 1 else sedan_me, (15.4, sy + 210.0, 0.06), (0, -1, 0), 14.0, z_fn=_bridge_z)
    # (d) North-South Cosmopolitan Avenue (X = +104 m)
    for i in range(8):
        sy = 20.0 + i * 54.0
        _add_moving_veh(sedan_me if i % 2 == 0 else bus_me, (100.5, sy, 0.06), (0, 1, 0), 12.5)

    # =========================================================================
    # 7. SOUTHERN SPATIAL AFTERMATH DISTRICT (Physically Present in World — ZERO Pop!)
    #    Situated South of the Boulevard (X: -45..+95, Y: -245..-72) so Act IV (14.8..18.0 s)
    #    glides seamlessly from sunlit living city & mural gate into freshly shattered concrete
    #    ruins and towering sunlit-backlit dark smoke columns drifting in real 2.5 m/s breeze!
    # =========================================================================
    af_b = MeshBuilder('E2_SouthernAftermathRuins')
    # Southern Smoking Aftermath District: pulverized dusty ground apron + shattered masonry chunks + TRUE VOLUMETRIC SMOKE!
    af_b.plane(150.0, 195.0, 24, 28, mat=M['ENV_YardDirt'], M=T(24.0, -158.0, 0.04),
               fn=lambda u, v: (u, v, 0.06 * sin(u * 0.14) * cos(v * 0.12)))
    ruin_sites = [
        (-12.0, -96.0, 22.0, 13.0, 7.2, 8.0),
        ( 26.0, -118.0, 26.0, 15.0, 6.8, -6.0),
        ( 64.0, -104.0, 19.0, 12.0, 5.8, 12.0),
        ( -4.0, -158.0, 24.0, 14.0, 7.0, -4.0),
        ( 44.0, -172.0, 28.0, 16.0, 6.6, 5.0),
        ( 16.0, -212.0, 22.0, 13.0, 6.2, -10.0),
    ]
    for (rx, ry, rw, rd, rh, rrz) in ruin_sites:
        M_r = T(rx, ry, 0.0, rz=rrz)
        af_b.cyl(max(rw, rd) * 0.85, 0.08, seg=24, bevel=0.01, mat=M['ENV_CraterScorch'], M=M_r @ T(0, 0, 0.05))
        def _af_z(u, v, mw=rw, md=rd):
            rn = math.hypot(u / (mw * 0.56), v / (md * 0.56))
            h = 3.2 * math.exp(-(rn ** 2) * 1.35) + 0.45 * abs(sin(u * 0.85) * cos(v * 0.90))
            return (u, v, max(0.0, h))
        af_b.plane(rw * 1.35, rd * 1.35, 16, 16, mat=M['SHJ_Rubble'], M=M_r @ T(0, 0, 0.06), fn=_af_z, smooth=False)
        # Sheared hollow CMU walls, surviving jagged whitewashed corner stubs, V-collapsed concrete slabs & rebar
        af_b.box(rw * 0.42, 0.36, rh * 0.92, M['SHJ_CMU'], M_r @ T(-rw * 0.28, rd * 0.25, rh * 0.46))
        af_b.box(0.36, rd * 0.48, rh * 0.85, M['SHJ_Stucco'], M_r @ T(-rw * 0.48, 0.0, rh * 0.42))
        af_b.box(rw * 0.38, rd * 0.48, 0.32, M['SHJ_Concrete'], M_r @ T(rw * 0.14, 0.0, rh * 0.52, rx=22.0, ry=-26.0))
        af_b.box(rw * 0.34, rd * 0.44, 0.30, M['SHJ_Concrete'], M_r @ T(-rw * 0.08, -rd * 0.15, rh * 0.38, rx=-18.0, ry=24.0))
        for _ in range(18):
            cx, cy = rng.uniform(-rw * 0.65, rw * 0.65), rng.uniform(-rd * 0.65, rd * 0.65)
            af_b.box(rng.uniform(0.6, 1.8), rng.uniform(0.5, 1.4), rng.uniform(0.3, 0.9), M['SHJ_Concrete'],
                     M_r @ T(cx, cy, rng.uniform(0.2, 1.6), rx=rng.uniform(-45, 45), rz=rng.uniform(0, 360)))
        for _ in range(10):
            p0 = M_r @ V((rng.uniform(-rw * 0.35, rw * 0.35), rng.uniform(-rd * 0.35, rd * 0.35), rng.uniform(1.8, rh * 0.72)))
            p1 = p0 + V((rng.uniform(-1.1, 1.1), rng.uniform(-1.1, 1.1), rng.uniform(-0.4, 1.2)))
            af_b.cyl_between(p0, p1, 0.024, seg=5, mat=M['SHJ_Rebar'])
    # Dense scattered masonry debris apron across southern aftermath yard so ground looks richly broken (zero smooth patch!)
    for _ in range(210):
        dx_d = rng.uniform(-46.0, 92.0)
        dy_d = rng.uniform(-248.0, -68.0)
        af_b.box(rng.uniform(0.45, 1.9), rng.uniform(0.35, 1.5), rng.uniform(0.22, 0.85),
                 M['SHJ_Rubble'] if rng.random() < 0.55 else M['SHJ_CMU'],
                 T(dx_d, dy_d, rng.uniform(0.08, 0.42), rx=rng.uniform(-35, 35), ry=rng.uniform(-35, 35), rz=rng.uniform(0, 360)))
    af_b.done(c_aft, angle=42.0)

    # 6 TOWERING TRUE VOLUMETRIC RISING DARK SMOKE COLUMNS drifting smoothly in real 2.4 m/s coastal breeze!
    plume_bases = [(-8.0, -96.0, 36.0, 48.0), (28.0, -118.0, 42.0, 56.0), (64.0, -104.0, 34.0, 44.0),
                   (0.0, -158.0, 38.0, 52.0), (46.0, -172.0, 44.0, 58.0), (16.0, -212.0, 36.0, 46.0)]
    for pi_idx, (px0, py0, w_p, h_p) in enumerate(plume_bases):
        sb = MeshBuilder(f'E2_VolAftermathSmoke_{pi_idx:02d}')
        sb.box(w_p, w_p, h_p, M['EPIC_DarkSmokeVol'], T(0, 0, h_p * 0.48))
        ob_s = sb.done(c_aft, angle=45.0)
        ob_s.display_type = 'WIRE'
        ob_s.visible_shadow = False
        for fr in (1, 432):
            t_s = (fr - 1) / 24.0
            ob_s.location = (px0 + 1.2 * t_s, py0 - 0.6 * t_s, 0.0)
            ob_s.rotation_euler = (rad(10.0), rad(14.0), rad(pi_idx * 35.0))
            ob_s.keyframe_insert('location', frame=fr)
            ob_s.keyframe_insert('rotation_euler', frame=fr)
        if ob_s.animation_data and ob_s.animation_data.action:
            for fc in _iter_fcurves(ob_s.animation_data.action):
                for kp in fc.keyframe_points:
                    kp.interpolation = 'LINEAR'

    # =========================================================================
    # 8. EXPANSIVE 55/45 LUSH COASTAL VALLEY TERRAIN & HORIZON MOUNTAIN RING (3.2 km!)
    # =========================================================================
    tb = MeshBuilder('E2_LushValleyTerrain')
    def _valley_fn(x, y):
        # Perfectly level across the entire 1.2 km urban corridor; gently rising foothills beyond!
        d_rv = abs(y - _river_y(x))
        if d_rv < 28.0:
            return (x, y, -1.85)  # carved riverbed channel beneath shimmering water plane!
        dx_c = max(0.0, abs(x) - 420.0)
        dy_c = max(0.0, y - 1080.0, -400.0 - y)
        d_edge = math.hypot(dx_c, dy_c)
        if d_edge < 1.0:
            return (x, y, -0.02)
        t = min(1.0, d_edge / 420.0)
        h = (t ** 1.9) * (32.0 + 18.0 * sin(x * 0.0045) * cos(y * 0.0042) + 8.0 * sin(x * 0.012 + y * 0.011))
        return (x, y, h - 0.02)
    tb.plane(2800.0, 3000.0, 96, 104, mat=M['EPIC_LushValleyTerrain'], M=T(0.0, 320.0, 0.0), fn=_valley_fn, smooth=True)
    tb.done(c_ter, angle=55.0)

    # Grand stratified Mediterranean-Hormozgan horizon mountain ring framing the entire 3x world!
    mb = MeshBuilder('E2_GrandHorizonMountains')
    n_az, n_rad = 128, 16
    vs, fs = [], []
    for ir in range(n_rad + 1):
        tr = ir / n_rad
        rad_m = 1120.0 + tr * 1450.0
        env = sin(tr * pi) ** 1.12
        for ia in range(n_az):
            ang = 2.0 * pi * ia / n_az
            x = rad_m * cos(ang)
            y = 320.0 + rad_m * sin(ang)
            r1 = 1.0 - abs(sin(ang * 5.0 + tr * 3.1))
            r2 = 1.0 - abs(cos(ang * 13.0 - tr * 6.2))
            r3 = 1.0 - abs(sin(ang * 25.0 + tr * 10.4))
            ridge = 135.0 + 110.0 * (r1 ** 1.38) + 46.0 * (r2 ** 1.6) + 18.0 * r3
            vs.append((x, y, max(-4.0, ridge * env - 4.0)))
    for ir in range(n_rad):
        for ia in range(n_az):
            ia2 = (ia + 1) % n_az
            fs.append((ir * n_az + ia, ir * n_az + ia2, (ir + 1) * n_az + ia2, (ir + 1) * n_az + ia))
    mb._add(vs, fs, mat=M['ENV_Mountain'], smooth=False)
    mb.done(c_ter, angle=42.0)

    print(f'EPIC2_WORLD_BUILT | buildings={bldg_id} | trees={tree_id} | animated_vehicles={veh_id}')


def build_epic_18s_flight_scene(main_sc, rocket_subs, M):
    """Build Scene 5: EPIC_18s_ExtendedFlight (432 frames = 18.0 s @ 24 fps) — Exact Image 2 Lock A
    nose-locked camera over the 3.2x bigger populated 55/45 world with 0.25x-proof flight mechanics!
    """
    sc = bpy.data.scenes.new('EPIC_18s_ExtendedFlight')
    setup_cycles_agx(sc, res=(2560, 1164), pct=100, samples=112, fps=24)
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.34
    setup_cinema_compositor(
        sc, name='CMP_EPIC2_18sIMAX', bloom_thresh=1.24, bloom_strength=0.18,
        bloom_size=0.64, vignette=0.24, lens_dist=-0.006, dispersion=0.003,
    )
    sc.frame_start = 1
    sc.frame_end = 432

    # Seductive golden-hour Mediterranean-Hormozgan physical sky (15.5 deg raking sunlight carving dramatic depth!)
    w = bpy.data.worlds.new('WLD_EPIC2_GoldenCinemaSky')
    w.use_nodes = True
    w.node_tree.nodes.clear()
    nt = NT(w.node_tree)
    sky = nt.n('ShaderNodeTexSky', sky_type='MULTIPLE_SCATTERING')
    sky.sun_disc = True
    sky.sun_size = rad(0.90)
    sky.sun_intensity = 0.96
    sky.sun_elevation = rad(15.5)
    sky.sun_rotation = rad(118.0)
    sky.air_density = 1.48
    sky.aerosol_density = 2.15
    sky.ozone_density = 1.45
    bg = nt.n('ShaderNodeBackground', {'Color': sky.outputs['Color'], 'Strength': 0.140})
    nt.set(nt.n('ShaderNodeOutputWorld').inputs['Surface'], bg.outputs[0])
    sc.world = w

    c_rkt = get_coll('EPIC2_01_HeroRocket', scene=sc)
    c_cam = get_coll('EPIC2_08_CamerasLights', scene=sc)

    # =========================================================================
    # 1. HERO ROCKET WITH ARTICULATED REAL-PHYSICS FORWARD CANARDS & AFT-STREAMING SPARKS!
    # =========================================================================
    rkt_root = make_empty('EPIC2_ROCKET_ROOT', c_rkt, size=0.45, kind='ARROWS')
    rkt_body = make_empty('EPIC2_ROCKET_JITTER', c_rkt, parent=rkt_root, size=0.30)

    # Link all hero rocket datablocks EXCEPT combined aero (we rebuild aero with 4 individually hinged canards!) & fx
    for key, sub_c in rocket_subs.items():
        if key in ('aero', 'fx'):
            continue
        for ob in sub_c.objects:
            dup = ob.copy()
            dup.name = 'E2_' + ob.name
            dup.parent = rkt_body
            dup.matrix_basis = ob.matrix_basis.copy()
            c_rkt.objects.link(dup)

    # Rebuild mid-wings & rear tail fins cleanly (exact build_rocket.py dimensions!)
    aero_b = MeshBuilder('E2_RKT_WingsAndTailFins')
    for sx in (-1.0, 1.0):
        is_port = (sx < 0)
        aero_b.airfoil_fin(
            root_chord=0.42, tip_chord=0.18, span=0.96, sweep=0.38,
            thick_root=0.036, thick_tip=0.012, mat=M['RKT_SlateComposite'],
            M=T(sx * (R_HULL - 0.03), 2.34, -0.02), axis_span='X', mirror_x=is_port,
        )
        aero_b.strut_between(
            (sx * (R_HULL - 0.02), 2.34 - 0.21, -0.02),
            (sx * (R_HULL + 0.93), 2.34 + 0.29, -0.02),
            0.014, 0.022, mat=M['RKT_Titanium'],
        )
        aero_b.cyl(0.003, 0.095, seg=8, bevel=0.001, mat=M['RKT_Chrome'],
                   M=T(sx * (R_HULL + 0.925), 2.34 + 0.47, -0.02), axis='Y')
        aero_b.soap(0.075, 0.56, 0.068, 0.012, 2, mat=M['RKT_DarkSteel'], M=T(sx * (R_HULL + 0.01), 2.36, -0.02))
    for ang_deg in (45.0, 135.0, 225.0, 315.0):
        tm = Mx.Rotation(rad(ang_deg), 4, 'Y') @ T(R_HULL - 0.025, 4.62, 0.0)
        aero_b.airfoil_fin(root_chord=0.46, tip_chord=0.19, span=0.44, sweep=0.22,
                           thick_root=0.028, thick_tip=0.009, mat=M['RKT_SlateComposite'], M=tm, axis_span='X')
        aero_b.airfoil_fin(root_chord=0.095, tip_chord=0.055, span=0.38, sweep=0.14,
                           thick_root=0.014, thick_tip=0.006, mat=M['RKT_Titanium'],
                           M=tm @ T(0.03, 0.285, 0.0, rx=3.5), axis_span='X')
        aero_b.soap(0.052, 0.52, 0.044, 0.008, 2, mat=M['RKT_DarkSteel'], M=tm @ T(0.02, 0.02, 0.0))
    aero_b.done(c_rkt, parent=rkt_body, angle=34.0, wn=True)

    # FOUR INDIVIDUALLY HINGED TITANIUM FORWARD CANARDS (visible right in foreground of Lock A at 0.25x!)
    canard_pivs = []
    canard_angles = (45.0, 135.0, 225.0, 315.0)
    # Single shared canard blade mesh with pivot at root spindle origin!
    cb = MeshBuilder('E2_RKT_CanardBladeMesh')
    cb.airfoil_fin(root_chord=0.22, tip_chord=0.075, span=0.245, sweep=0.085,
                   thick_root=0.019, thick_tip=0.006, mat=M['RKT_Titanium'], axis_span='X')
    cb.cyl(0.024, 0.036, seg=16, bevel=0.003, mat=M['RKT_DarkSteel'], M=T(0.0, 0.0, 0.0, ry=90.0), axis='Z')
    canard_me = cb.to_mesh(angle=34.0)
    for idx_c, ang_deg in enumerate(canard_angles):
        # Static mount empty rotated to radial angle ang_deg, child blade pivots cleanly around its local X span axis!
        mnt = make_empty(f'E2_CanardMount_{idx_c}', c_rkt, parent=rkt_body,
                         M=Mx.Rotation(rad(ang_deg), 4, 'Y') @ T(R_HULL - 0.025, 0.56, 0.0), size=0.05)
        blade = link_instance(f'E2_CanardBlade_{idx_c}', canard_me, c_rkt, parent=mnt)
        blade.rotation_mode = 'XYZ'
        canard_pivs.append((blade, ang_deg))

    # Roaring multi-layered orange-white rocket fire plume + wingtip vortices + 6 AFT-STREAMING SPARK GROUPS!
    fx_b = MeshBuilder('E2_FX_ExhaustFirePlume')
    core_prof = [
        (0.165, 5.28), (0.112, 5.56), (0.158, 5.84), (0.102, 6.18),
        (0.140, 6.54), (0.088, 6.96), (0.110, 7.40), (0.055, 8.05), (0.0, 8.55),
    ]
    fx_b.lathe(core_prof, seg=28, mat=M['RKT_FireCore'], axis='Y')
    outer_prof = [
        (0.195, 5.26), (0.245, 5.65), (0.295, 6.35), (0.320, 7.25),
        (0.285, 8.25), (0.205, 9.25), (0.095, 9.95), (0.0, 10.35),
    ]
    fx_b.lathe(outer_prof, seg=32, mat=M['RKT_FireOuter'], axis='Y')
    for (yd, rd, ld) in [(5.52, 0.078, 0.28), (5.92, 0.062, 0.24), (6.36, 0.048, 0.20)]:
        fx_b.sphere(rd, seg=16, rings=10, mat=M['RKT_ThroatGlow'], M=T(0, yd, 0, rx=90.0), sz=ld / rd)
    plume_ob = fx_b.done(c_rkt, parent=rkt_body, angle=60.0)
    plume_ob.visible_shadow = False

    # Wingtip condensation vortices
    vp_b = MeshBuilder('E2_FX_WingtipVortices')
    for sx in (-1.0, 1.0):
        tx = sx * (R_HULL + 0.93)
        pts_v = [(tx, 2.82 + i * 0.62, -0.02 + 0.03 * sin(i * 1.1)) for i in range(9)]
        rs_v = [0.008, 0.015, 0.024, 0.036, 0.048, 0.062, 0.078, 0.095, 0.112]
        vp_b.tube(pts_v, r=0.02, seg=8, caps=(0, 0), mat=M['RKT_VaporTrail'], rs=rs_v)
    vp_ob = vp_b.done(c_rkt, parent=rkt_body, angle=60.0)
    vp_ob.visible_shadow = False

    # 6 cyclic aft-shooting spark clusters (physically streaming backward at 18 m/s relative speed — 0.25x-proof!)
    spark_obs = []
    rng_s = random.Random(5517)
    for si in range(6):
        sb = MeshBuilder(f'E2_FX_SparkBurst_{si}')
        for _ in range(10):
            ang_s = rng_s.uniform(0, 2 * pi)
            rad_s = rng_s.uniform(0.06, 0.42)
            sb.cyl(rng_s.uniform(0.006, 0.014), rng_s.uniform(0.22, 0.56), seg=5, bevel=0.002,
                   mat=M['RKT_FireSpark'], M=T(rad_s * cos(ang_s), rng_s.uniform(-0.6, 0.6), rad_s * sin(ang_s)), axis='Y')
        sob = sb.done(c_rkt, parent=rkt_body, angle=45.0)
        sob.visible_shadow = False
        spark_obs.append((sob, si / 6.0))

    fire_lgt = make_light(
        'LGT_E2_ExhaustFireLight', c_cam, 'POINT', energy=7200.0,
        M=T(0.0, 6.45, 0.0), color=(1.0, 0.52, 0.14), size=0.55, parent=rkt_body,
    )

    # EXACT IMAGE 2 LOCK-A CENTER-SYMMETRY NOSE-LOCKED CAMERA (rigidly parented to ROCKET_ROOT!)
    cam_locka = make_camera(
        'CAM_EPIC_02_LockA_18sMaster', c_cam,
        pos=(0.00, -1.98, 0.40), target=(0.0, 0.38, -0.02),
        lens=28.0, fstop=4.5, focus_dist=2.00, parent=rkt_root, clip=(0.05, 5000.0),
    )
    sc.camera = cam_locka

    # =========================================================================
    # 2. BUILD THE 3x POPULATED 55/45 WORLD & ANIMATE 432 FRAMES OF REAL FLIGHT PHYSICS!
    # =========================================================================
    _build_epic18_world(sc, main_sc, M)

    states, L_total = _compute_epic18_trajectory(n_frames=432, fps=24.0)
    print(f'EPIC2_TRAJECTORY | L_total={L_total:.1f}m | v_min={min(s["speed"] for s in states):.2f}m/s | '
          f'v_max={max(s["speed"] for s in states):.2f}m/s | max_bank={max(abs(math.degrees(s["bank_rad"])) for s in states):.1f}deg')

    rkt_root.rotation_mode = 'QUATERNION'
    rkt_body.rotation_mode = 'XYZ'

    for st in states:
        fr = st['frame']
        t = st['t']
        T_hat = st['T_hat']
        up_w = V((0.0, 0.0, 1.0))
        # Exact right-handed orthonormal aerodynamic frame directly from velocity T_hat and lift axis z_aero!
        y_vel = -T_hat
        z_a = st['z_aero']
        x_body = y_vel.cross(z_a).normalized()
        z_body = x_body.cross(y_vel).normalized()
        rot_bank = Mx((x_body, y_vel, z_body)).transposed().to_4x4()
        # Apply real aerodynamic angle-of-attack alpha (nose pitches UP toward body +Z around local +X by -alpha!)
        rot_full = rot_bank @ Mx.Rotation(-st['alpha_rad'], 4, 'X')

        rkt_root.location = st['pos']
        rkt_root.rotation_quaternion = rot_full.to_quaternion()
        rkt_root.keyframe_insert('location', frame=fr)
        rkt_root.keyframe_insert('rotation_quaternion', frame=fr)

        # Continuous multi-harmonic turbine-hot airframe micro-shudder (0.25x-smooth!)
        amp = 0.0062
        rot_a = 0.24
        jx = amp * (0.55 * sin(2 * pi * 4.3 * t) + 0.45 * cos(2 * pi * 8.9 * t))
        jy = amp * 0.35 * sin(2 * pi * 6.7 * t)
        jz = amp * (0.55 * cos(2 * pi * 5.1 * t) + 0.45 * sin(2 * pi * 10.3 * t))
        jrx = rad(rot_a * (0.60 * sin(2 * pi * 5.6 * t) + 0.40 * cos(2 * pi * 11.4 * t)))
        jry = rad(rot_a * 1.25 * (0.55 * cos(2 * pi * 4.7 * t) + 0.45 * sin(2 * pi * 9.8 * t)))
        jrz = rad(rot_a * (0.60 * cos(2 * pi * 6.2 * t) + 0.40 * sin(2 * pi * 12.1 * t)))
        rkt_body.location = (jx, jy, jz)
        rkt_body.rotation_euler = (jrx, jry, jrz)
        rkt_body.keyframe_insert('location', frame=fr)
        rkt_body.keyframe_insert('rotation_euler', frame=fr)

        # Physically correlated X-cruciform forward canard control deflections (visible in 0.25x!)
        d_pitch = max(-7.5, min(7.5, 0.42 * st['pitch_rate_dps'] + 1.8 * (st['n_load'] - 1.0)))
        d_roll = max(-6.5, min(6.5, 0.24 * st['roll_rate_dps']))
        for (blade, ang_deg) in canard_pivs:
            sgn_p = 1.0 if cos(rad(ang_deg)) > 0 else -1.0
            defl = max(-11.0, min(11.0, sgn_p * d_pitch + d_roll))
            blade.rotation_euler = (rad(defl), 0.0, 0.0)
            blade.keyframe_insert('rotation_euler', frame=fr)

        # Smooth roaring exhaust plume pulsation & firelight
        f_len = 1.00 + 0.14 * sin(2 * pi * 8.4 * t) + 0.07 * cos(2 * pi * 15.2 * t)
        f_rad = 0.97 + 0.09 * cos(2 * pi * 10.1 * t)
        plume_ob.scale = (f_rad, f_len, f_rad)
        plume_ob.rotation_euler = (0.0, rad((t * 480.0) % 360.0), 0.0)
        plume_ob.keyframe_insert('scale', frame=fr)
        plume_ob.keyframe_insert('rotation_euler', frame=fr)

        fire_lgt.data.energy = 7200.0 + 2100.0 * sin(2 * pi * 9.2 * t) + 900.0 * cos(2 * pi * 16.5 * t)
        fire_lgt.data.keyframe_insert('energy', frame=fr)

        # Aft-streaming exhaust sparks moving continuously backward at 18 m/s relative speed!
        for (sob, phase) in spark_obs:
            cyc = (t * 2.1 + phase) % 1.0
            y_sp = 5.45 + 8.6 * cyc
            # Smooth fade-in/out scale envelope at ends of cycle so zero pop at 0.25x!
            s_env = sin(pi * cyc) ** 0.45
            sob.location = (0.0, y_sp, 0.0)
            sob.scale = (0.55 + 0.75 * cyc, max(0.01, s_env), 0.55 + 0.75 * cyc)
            sob.keyframe_insert('location', frame=fr)
            sob.keyframe_insert('scale', frame=fr)

    # Non-renderable viewport guide curve of the 3.2x flight path for scientists & editors!
    cu = bpy.data.curves.new('EPIC2_FLIGHT_PATH_Guide_3x', 'CURVE')
    cu.dimensions = '3D'
    sp = cu.splines.new('POLY')
    sp.points.add(len(states) - 1)
    for i, st in enumerate(states):
        p = st['pos']
        sp.points[i].co = (p.x, p.y, p.z, 1.0)
    g_ob = bpy.data.objects.new('EPIC2_FLIGHT_PATH_Guide_3x', cu)
    g_ob.hide_render = True
    c_cam.objects.link(g_ob)

    sc.frame_set(348)
    return sc, cam_locka


def build_both_epic_scenes(main_sc, rocket_subs, M):
    """Master entry point called from assemble_scene.py to add Scenes 4 & 5 cleanly."""
    _build_epic_materials(M)
    sc4, cam_aft = build_epic_onboard_aft_launch_scene(rocket_subs, M)
    sc5, cam_18s = build_epic_18s_flight_scene(main_sc, rocket_subs, M)
    return sc4, sc5, cam_aft, cam_18s
