"""Stage-ready scenes: T1_Classroom, T2_OpsRoom, T3_Aftermath.
Unified 35mm Nocturnal Diorama artstyle: tactile human architecture, layered foreground/midground/background depth,
soft optical halation/bloom, film color balance, and emotional storytelling matched to every song."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import mats
G = mats.get
random.seed(128)
bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
II, III = PAL['II'], PAL['III']
SEAT = 0.372   # seat contact on T0_PRP_Chair


def put_robot(sc, sub, M, age, skip=(), cursor=None, heat=0.0):
    root, mp = place('T0_CHR_Robot', sub['Chars'], M, age=age, skip=skip)
    arm = mp['Robot_Rig']; cur = mp['Robot_Cursor']; cur.data = cur.data.copy()
    if cur.data.shape_keys.animation_data: cur.data.shape_keys.animation_data_clear()
    for kb in cur.data.shape_keys.key_blocks[1:]: kb.value = (cursor or {}).get(kb.name, 0.0)
    for o in mp.values():
        if o.type == 'MESH': o['heat'] = heat
    pose(arm, {b.name: (0, 0, 0) for b in arm.pose.bones})
    return root, mp, arm


def put_hand(sub, tip_world, tip_local_cm, fwd, yhint, curls, wrist=(0, 0, 0)):
    R = frame(fwd, yhint)
    M = Mx.Translation(V(tip_world) - R.to_3x3() @ (V(tip_local_cm) * cm)) @ R
    root, mp = place('T0_CHR_HumanHand', sub['Chars'], M); arm = mp['Hand_Rig']
    for n in ('thumb', 'index', 'middle', 'ring', 'pinky'): arm['curl_' + n] = float(curls.get(n, 0.0))
    pose(arm, {'wrist': wrist})
    return root, arm


def fingers(arm, **kw):
    for n, (a, b_) in kw.items(): pose(arm, {n + '.01.R': (a, 0, 0), n + '.02.R': (b_, 0, 0)})


def haze(sub, name, lo, hi, mat_key='Haze'):
    b = B(name, 1.0); lo, hi = V(lo), V(hi); d = hi - lo
    b.box(d.x, d.y, d.z, G(mat_key), Mx.Translation((lo + hi) / 2)); o = b.done(sub['FX'], wn=False)
    o.visible_camera = True; o.display_type = 'WIRE'
    return o


def corridor(sub, name, x0, x1, ylen, wall_mat='PlasterI', floor_mat='Lino', h=2.85):
    b = B(name, 1.0); xc = (x0 + x1) / 2; w = x1 - x0
    b.plane(w, ylen, 1, 1, G(floor_mat), T(xc, 0, 0)); b.plane(w, ylen, 1, 1, G(wall_mat), T(xc, 0, h, rx=180))
    b.box(0.08, ylen, h, G(wall_mat), T(x0 - 0.04, 0, h / 2))
    for sy in (-1, 1): b.box(w, 0.08, h, G(wall_mat), T(xc, sy * ylen / 2, h / 2))
    return b.done(sub['Set'], wn=False)


def lines(sub, name, rows, size, M, mat='ScreenText', font='vt', lead=1.25, align='LEFT', parent=None):
    out = []
    for i, r in enumerate(rows):
        if not r: continue
        t = text('%s_%02d' % (name, i), r, size, sub['UI'], G(mat), font=font, align=align, on=1.0, res=1)
        t.matrix_basis = M @ Mx.Translation((0, -i * size * lead, 0))
        if parent: t.parent = parent
        out.append(t)
    return out


# =============================================================== TRACK I — TRAINING DATA
def track1():
    """Cozy pastel 3-image botanical/PCB classroom trapped under stark interrogatory lighting.
    Preserves 100% object/rig compatibility with _video/track1/build_track1_blend.py."""
    import g3_t1
    L = LAY['class']
    sc, sub = stage('T1_Classroom', '#101A3B', '#040712', 0.015)
    place('T1_SET_Classroom', sub['Set'])
    for o in sub['Set'].objects:
        if o.name.startswith('Classroom_Tubes'): o['on_state'] = 'fluoro'; o['on'] = 0.0
        if o.name.startswith('Classroom_NightSky'): o.visible_shadow = False
    corridor(sub, 'T1_SET_Corridor', -5.0, -3.0, 7.5, 'PlasterI', 'Lino', 3.0)
    dmp = place('T0_PRP_Door', sub['Set'], T(-2.96, L['door_y'][1], 0, rz=-90), own_data=True)[1]

    def _swap(objs, mp_):
        for ob in objs:
            if ob.type != 'MESH' or not ob.data.materials: continue
            ms = list(ob.data.materials); ch = False
            for idx, m_ in enumerate(ms):
                if m_ and m_.name in mp_: ms[idx] = mp_[m_.name]; ch = True
            if ch:
                ob.data = ob.data.copy()
                for idx, m_ in enumerate(ms): ob.data.materials[idx] = m_

    _swap(dmp.values(), {'T0_MAT_EnamelDoor': G('T1_DoorEnamel')})
    t1_desk_swap = {'T0_MAT_Enamel': G('T1_DeskEnamel'), 'T0_MAT_PlyDesk': G('T1_DeskPly'), 'T0_MAT_Ply': G('T1_DeskPly')}

    rx_, ry_ = 0.0, L['rows'][3]
    for x in L['cols']:
        for y in L['rows']:
            r, mp = place('T0_PRP_Desk', sub['Props'], T(x, y, 0, rz=random.uniform(-3, 3)))
            _swap(mp.values(), t1_desk_swap)
            # Prop open left-back desk (-1.5, -1.65) to reveal hidden PCB inside; keep front-left desk (-1.5, 0.45) flat for clean CAM_05 sightline!
            if abs(x - L['cols'][0]) < 0.05 and abs(y - L['rows'][1]) < 0.05:
                pose(mp['Desk_Rig'], {'lid': (26, 0, 0)})
            elif abs(x - L['cols'][0]) < 0.05 and abs(y - L['rows'][3]) < 0.05:
                pose(mp['Desk_Rig'], {'lid': (0, 0, 0)})
            elif random.random() < 0.25 and not (x == rx_ and y == ry_):
                pose(mp['Desk_Rig'], {'lid': (random.uniform(4, 18), 0, 0)})
            _, cmp_ = place('T0_PRP_Chair', sub['Props'],
                            T(x + random.uniform(-.04, .04), y - 0.47, 0, rz=180 + random.uniform(-9, 9)) if not (x == rx_ and y == ry_)
                            else T(rx_, ry_ - 0.47, 0, rz=180))
            _swap(cmp_.values(), t1_desk_swap)
    _, fdmp = place('T0_PRP_Desk', sub['Props'], T(*L['front_desk'], 0) @ Mx.Scale(1.2, 4))
    _swap(fdmp.values(), t1_desk_swap)
    _, fcmp = place('T0_PRP_Chair', sub['Props'], T(L['front_desk'][0] + 0.1, L['front_desk'][1] + 0.62, 0, rz=14))
    _swap(fcmp.values(), t1_desk_swap)

    # The machine, seated at the front-center child's desk
    rb = V((rx_, ry_ - 0.47 - 0.06, SEAT))
    root, mp, arm = put_robot(sc, sub, T(*rb, rz=180), 0, cursor={'point': 1.0, 'gaze_R': 0.75, 'soft': 0.35})
    pose(arm, {'neck': (7, 0, 15), 'shoulder.R': (40, 0, -4), 'elbow.R': (95, 0, 0), 'forearm_twist.R': (0, 80, 0), 'wrist.R': (-6, 0, 0),
               'shoulder.L': (12, 0, 4), 'elbow.L': (58, 0, 0), 'mitt_curl.L': (12, 0, 0)})
    fingers(arm, index=(12, 8), middle=(10, 8), ring=(12, 10), thumb=(8, 6))
    palm = V((rb.x + 0.125, rb.y + 0.39, 0.775))
    reach(sc, arm, 'wrist.R', palm, [('shoulder.R', 0, -20, 95), ('elbow.R', 0, 0, 110)], aim=(0, 0.92, 0.38))
    tip, _ = bone_tip(sc, arm, 'wrist.R')
    fl = tip + V((-0.005, -0.03, 0.035))
    place('T0_PRP_Flower', sub['Props'], T(*fl, rx=-8, ry=10), skip=('broken',))
    put_hand(sub, fl + V((0.004, 0.0, 0.07)), (-2.9, -2.6, -12.2), (0.93, 0.12, 0.34), (0, 0, 1),
             {'thumb': 0.78, 'index': 0.55, 'middle': 0.3, 'ring': 0.26, 'pinky': 0.22}, wrist=(8, 0, 0))

    place_obj('Drawing_9_Smiley', sub['Props'], T(rx_ + 0.145, ry_ + 0.115, 0.6412, rx=-90, rz=174), 'T1_Smiley')
    place('T1_PRP_RedPen', sub['Props'], T(rx_ + 0.235, ry_ + 0.035, 0.6455, rx=90, rz=112))
    # 34 shiny foil gold stars (34% Easter egg!): 5 front-left cluster + 29 tidy row along back pencil ledge!
    for i in range(5):
        place('T0_PRP_GoldStar', sub['Props'], T(rx_ - 0.25 + i * 0.042, ry_ - 0.18 + random.uniform(-.006, .006), 0.6403, rz=random.uniform(0, 72)))
    for i in range(29):
        place('T0_PRP_GoldStar', sub['Props'], T(rx_ - 0.275 + i * 0.0195, ry_ + 0.202 + random.uniform(-.003, .003), 0.6403, rz=random.uniform(0, 72)))
    place('T1_PRP_Lunchbox', sub['Props'], T(L['cols'][0] + 0.02, L['rows'][2] + 0.02, 0.64, rz=14))
    for i in range(8):
        place_obj(sorted(o.name for o in bpy.data.collections['T1_PRP_Drawings'].objects if o.name.startswith('Drawing_'))[i], sub['Props'],
                  T(-2.89, -1.56 + (i % 4) * 0.52 + random.uniform(-.03, .03), 1.72 - (i // 4) * 0.42, rz=90, ry=random.uniform(-4, 4)), 'T1_Pinned_%d' % (i + 1))
    place('T1_PRP_Screen', sub['Props'], T(0, 3.55, 2.47))
    r, bmp = place('T0_PRP_Banner', sub['Props'], T(0, 3.60, 2.93), own_data=True)
    bn = bmp['Banner']; bn.data.shape_keys.animation_data_clear(); bn.data.shape_keys.key_blocks['rolled'].value = 1.0

    # Projector on periwinkle AV cart, silvery-clinical 5000K beam through crisp haze
    cx, cy = L['cart']
    _, avmp = place('T0_PRP_AVCart', sub['Props'], T(cx, cy, 0))
    _swap(avmp.values(), {'T0_MAT_PressedSteel': G('T1_CartEnamel')})
    aim = V((0, 3.54, 1.80)); PM = T(cx, cy, 1.057, rx=-5.6, rz=186.6)
    place('T0_PRP_SlideProjector', sub['Props'], PM, skip=('shade',))
    lens = PM @ V((0, -0.145, 0.056))
    beam = light('T0_LGT_ProjectorBeam', sub['Lights'], 'SPOT', 6800, look_at(lens, aim), K=4900, size=0.032, spot=18, blend=0.08)
    beam['spec'] = '4900 K, cone 18 deg, through clean volumetric haze'; beam['only_state'] = 'beam'
    d = (aim - lens).length; beam.data.use_nodes = True; nt = mats.NT(beam.data.node_tree)
    em = next(n for n in beam.data.node_tree.nodes if n.type == 'EMISSION')
    xyz = nt.n('ShaderNodeSeparateXYZ', {'Vector': nt.n('ShaderNodeTexCoord').outputs['Normal']})
    u = nt.math('ABSOLUTE', nt.math('DIVIDE', xyz.outputs['X'], xyz.outputs['Z'])); v = nt.math('ABSOLUTE', nt.math('DIVIDE', xyz.outputs['Y'], xyz.outputs['Z']))
    nt.set(em.inputs['Strength'], nt.math('MULTIPLY', nt.math('LESS_THAN', u, 0.84 / d), nt.math('LESS_THAN', v, 0.615 / d)))
    lines(sub, 'T1_UI_SlideLabel', ['song     0.12', 'rhyme    0.08', 'picture  0.97', '', '_'], 0.055, T(-0.62, 3.535, 1.53, rx=90), mat='CrayonDark', font='mono')

    # Add cozy pastel props, hidden short & big Easter eggs, and the stark overhead hanging interrogation lamp!
    g3_t1.add_t1_stage_props(sub)

    haze(sub, 'T1_FX_Haze', (-2.0, -3.6, 0.3), (2.0, 3.62, 2.75), 'Haze')['not_state'] = 'fluoro'
    for i, y in enumerate((-2.0, 0.0, 2.0)):
        dm = place_obj('Dust_Motes', sub['FX'], T(cx * (1 - (y + 3) / 6.5), y, 0.85) @ Mx.Diagonal((0.9, 2.0, 1.0, 1)), 'T1_FX_Dust_%d' % (i + 1))
        dm.visible_shadow = False

    # --- INTERROGATORY LIGHTING SYSTEM (stark clinical cone + razor Venetian blind bars over a cozy pastel room!) ---
    # 1. Hero Merciless Overhead Interrogation Cone pinning Unit 4417 & its desk with razor-hard shadow edges!
    ispot = light('T1_LGT_InterrogSpot', sub['Lights'], 'SPOT', 420,
                  look_at((0.0, 0.22, 1.95), (0.0, 0.32, 0.64)),
                  color=hexc('#ECF4FF'), K=5600, size=0.014, spot=33, blend=0.16)
    ispot['only_state'] = 'beam'
    # 2. Hard Overhead Back-Rim carving Unit 4417's NEMA head, red lock & glass eye sharply out of dark space
    irim = light('T1_LGT_InterrogRim', sub['Lights'], 'SPOT', 120,
                 look_at((0.28, -0.45, 2.55), (0.0, 0.02, 0.78)),
                 color=hexc('#BDD6FF'), size=0.022, spot=34, blend=0.40)
    irim['only_state'] = 'beam'
    # 3. Razor-Sharp Noir Venetian Blind Slat Moonlight (hard SPOTs aligned through -24 deg slats -> unmistakable prison bars!)
    for i, (a, e) in enumerate(L['win_y']):
        yc_ = (a + e) / 2
        m = light('T1_LGT_NightWindow_%d' % (i + 1), sub['Lights'], 'SPOT', 480 if i == 1 else 320,
                  look_at((4.25, yc_, 2.22), (0.05, yc_, 0.35)),
                  color=hexc('#5B88F5'), size=0.016, spot=54, blend=0.22)
    # 4. Whisper-low color-preserving penumbra fills so pastel koi/lotus posters, mint dado & Easter eggs read in brooding shadows!
    pfn = light('T1_LGT_PenumbraFill_N', sub['Lights'], 'AREA', 7,
                look_at((0.0, 0.6, 2.4), (0.0, 3.6, 1.5)), color=hexc('#A8BCEA'), size=2.4)
    pfn.visible_camera = False; pfn['only_state'] = 'beam'
    pfw = light('T1_LGT_PenumbraFill_W', sub['Lights'], 'AREA', 6,
                look_at((0.6, -0.5, 2.2), (-2.9, -0.6, 1.1)), color=hexc('#C6B2E8'), size=2.2)
    pfw.visible_camera = False; pfw['only_state'] = 'beam'

    # Bright overhead clinical fluorescents for Gold Star 2/4 & Map reveals (full cozy pastel room snapped into glare!)
    for i, (x, y) in enumerate(((-1.5, -1.9), (-1.5, 1.9), (1.5, -1.9), (1.5, 1.9))):
        f = light('T1_LGT_Fluorescent_%d' % (i + 1), sub['Lights'], 'AREA', 54, look_at((x, y, 2.9), (x, y, 0)), K=5400, size=1.2)
        f.data.shape = 'RECTANGLE'; f.data.size_y = 0.16; f['only_state'] = 'fluoro'

    # Power cord from robot to north wall socket (with glowing magenta-cobalt PCB window!)
    sock = V((-2.2, 3.66, 0.30)); s0 = Mx(T(*rb, rz=180)) @ V((0.065, 0.0695, 0.077))
    run('T1_PRP_PowerCable', sub['Props'], [s0, s0 + V((0, -0.07, -0.02)), (s0.x, s0.y - 0.12, 0.012), (-0.6, -0.35, 0.012), (-0.95, 0.9, 0.012), (-1.9, 2.6, 0.012),
                                             (-2.2, 3.5, 0.012), (-2.2, 3.6, 0.25), sock + V((0, -0.02, 0))], 0.005, 'Cable', 0.08)
    b = B('T1_PRP_Plug', cm); b.soap(4, 3, 4, 0.6, 1, mat=G('Black'), M=T(-220, 364.3, 30)); b.done(sub['Props'])

    eye = V((rb.x, rb.y + 0.07, rb.z + 0.44))
    wc = world_pt(sc, dmp['Door_Leaf'], (0.67, 0, 1.495))
    cam(sc, sub, 'T1_CAM_01_DoorWindow', wc + (wc - eye).normalized() * 0.24, eye, 50, 4.0, 'beam', 'watching through the door glass')
    cam(sc, sub, 'T1_CAM_02_ChildEye', (-0.88, -1.85, 1.16), (0.05, 1.55, 1.18), 32, 4.0, 'beam', 'back-left aisle tableau: interrogation cone + cozy pastel classroom & blind bars')
    c3 = cam(sc, sub, 'T1_CAM_03_TheWait', (0.62, 1.22, 0.93), eye + V((0.05, 0.1, -0.06)), 50, 2.4, 'beam', 'palm up under stark overhead interrogation cone, notebook & pastel cup')
    cam(sc, sub, 'T1_CAM_04_Flower', (0.78, 1.0, 1.0), fl + V((0, 0, 0.05)), 60, 2.8, 'beam', 'hand lowers the daisy into the interrogation pool')
    cam(sc, sub, 'T1_CAM_05_Map', (0, 0, 2.93), (0, 0.001, 0), 14, None, 'fluoro', 'room 4417 from above: pastel rug, PCB floor conduit & desks', roll=90)
    cam(sc, sub, 'T1_CAM_06_GoldStar', (-2.45, -3.2, 1.45), (0.4, 1.3, 0.75), 28, 4.5, 'fluoro', 'Gold Star 2/4: fluorescents snap on across cozy pastel classroom')

    film_compositor(sc, 'COMP_T1_Film', bloom_thresh=1.25, bloom_strength=0.22, bloom_size=0.64,
                    bloom_tint=(0.90, 0.95, 1.0, 1.0), lift=(0.97, 0.98, 1.03, 1.0),
                    gamma=(1.0, 1.0, 1.0, 1.0), gain=(1.00, 1.00, 1.02, 1.0), vignette=0.36)
    sc.camera = c3; apply_state(sc, 'beam')
    sc['states'] = 'beam (interrogatory cone + blind bars + projector) | fluoro (Gold Star, map)'
    print('STAGE T1 objects', len(sc.collection.all_objects))


# =============================================================== TRACK II — SEDUCTIVE VELVET MIRROR HALL
def track2():
    """In the Mood for Love meets nocturnal velvet disco-lounge: deep colonnaded architecture,
    smoked-glass luminous floor gradient, sculpted backlit silk silhouette for Her, warm sconces & bokeh."""
    sc, sub = stage('T2_OpsRoom', '#0D0409', '#040204', 0.025)
    L = LAY['ops']; ay = L['axis_y']
    place('T2_SET_OpsRoom', sub['Set'])
    corridor(sub, 'T2_SET_Corridor', -8.0, -5.5, 4.6, 'WallII', 'ObsidianFloor', 3.4)

    # Sunken 8 x 6 smoked-glass & antique-brass dance floor tiles — smoky molten-amber & velvet-crimson pool
    # (seductive low-key reflections, NEVER loud alternating pink/yellow checkerboard!)
    hx, hy = L['her']
    tiles = []
    c_gold = hexc('#E88B34')[:3]
    c_ruby = hexc('#A6173E')[:3]
    c_wine = hexc('#4E0B22')[:3]
    for i in range(8):
        for j in range(6):
            tx = -2.5 + i * 0.6; ty = -1.5 + j * 0.6
            t = place_obj('FloorTile', sub['Set'], T(tx, ty, -0.0201), 'T2_Tile_%d_%d' % (i + 1, j + 1))
            d_her = (V((tx, ty)) - V((hx, hy))).length
            # Subtle glowing crimson-gold pathway connecting the seated robot (+X) toward Her!
            aisle = math.exp(-((ty - hy) / 0.85) ** 2) * (1.0 if tx >= hx - 0.6 else 0.35)
            w = math.exp(-d_her * 0.78)
            if d_her < 0.72:
                t['tint'] = c_gold
                t['glow'] = round(1.85 * w + 0.55, 2)
            elif aisle > 0.35:
                t['tint'] = c_ruby if (i + j) % 2 == 0 else c_gold
                t['glow'] = round(0.18 + 0.95 * w * aisle, 2)
            else:
                t['tint'] = c_wine
                t['glow'] = round(0.03 + 0.22 * w, 2)
            t['glow_on'] = t['glow']; t['glow_state'] = 'club'
            tiles.append(t)

    # Far-end velvet hall door (wide open 98 deg in club mode)
    place('T0_PRP_Door', sub['Set'], T(-5.42, L['door_y'][0], 0, rz=90), skip=('plate',))[1]['Door_Rig'].pose.bones['hinge'].rotation_euler = (0, rad(98), 0)

    # Robot seated at the intimate dark-walnut cabaret table facing down the entire 10m hall toward Her
    place('T0_PRP_Chair', sub['Props'], T(L['chair_x'], ay, 0, rz=90))
    rb = V((L['robot_x'], ay, SEAT))
    root, mp, arm = put_robot(sc, sub, T(*rb, rz=90), 1, skip=('badge',), cursor={'wide': 1.0, 'soft': 0.35}, heat=6.0)

    # Warm retro clamshell laptop on the walnut table with dark burgundy-obsidian glass & warm amber prompt!
    M_lap = T(L['laptop_x'], ay, L['table'][4] + 0.016, rz=-90)
    _, lmp = place('T0_PRP_Laptop', sub['Props'], M_lap, own_data=True); pose(lmp['Laptop_Rig'], {'lid': (100, 0, 0)})
    lidob = lmp['Laptop_Lid']; lidob['on'] = 1.0
    for si, m_ in enumerate(lidob.data.materials):
        if m_ and 'ScreenBoot' in m_.name:
            lidob.data.materials[si] = G('ClubScreen')
    for ti, r_txt in enumerate(['> give me your hand', '> hold it carefully', '', 'YES_']):
        if not r_txt: continue
        tt = text('T2_UI_Lap_%02d' % ti, r_txt, 0.0105, sub['UI'], G('ClubInk'), font='mono', align='LEFT', on=1.0, res=1)
        tt.matrix_basis = T(-0.112, -0.205, 0.0017, rx=180) @ Mx.Translation((0, -ti * 0.0155, 0))
        tt.parent = lidob

    enter = M_lap @ V((0.11, -0.093, -0.002))
    pose(arm, {'neck': (6, 0, 10), 'shoulder.R': (80, 0, -8), 'elbow.R': (20, 0, 0), 'forearm_twist.R': (0, 80, 0), 'wrist.R': (0, 0, 0),
               'shoulder.L': (10, 0, 4), 'elbow.L': (50, 0, 0)})
    fingers(arm, index=(18, 14), middle=(16, 14), ring=(18, 16), thumb=(10, 8))
    reach(sc, arm, 'wrist.R', enter + V((-0.14, -0.10, 0.05)),
          [('shoulder.R', 0, -20, 95), ('elbow.R', 0, 0, 110), ('shoulder.R', 2, -25, 0)], aim=(0.95, -0.15, 0.2))
    put_hand(sub, enter + V((0, 0, 0.006)), (-3.05, -0.5, -16.3), (-0.55, -0.72, 0.42), (0, 0, 1),
             {'thumb': 0.35, 'index': 0.08, 'middle': 0.55, 'ring': 0.62, 'pinky': 0.66}, wrist=(-14, 0, 0))

    # Ethereal sculpted luminous silk silhouette ("Her") suspended in her spotlight at center-floor!
    her, hmp = place('T2_CHR_Her', sub['Chars'], T(hx, hy, 0, rz=-52))
    for o in hmp.values():
        if o.type == 'MESH': o['not_state'] = 'lights_on'

    # 12-Tier Illuminated Walnut & Brass Lounge Light Cabinet angled openly into the hall!
    rk, rmp = place('T2_PRP_Rack12', sub['Props'], T(4.62, -2.55, 0, rz=-35))
    for k, o in rmp.items():
        if k.startswith('Rack_Strip'):
            u_ = o['unit']
            o['glow'] = 3.8 if u_ <= 9 else 1.2
            o['tint'] = c_gold if u_ % 2 == 1 else c_ruby
            o['glow_on'] = o['glow']; o['glow_state'] = 'club'

    # 12-Ring Vintage Brass & Crystal Mirrored Chandelier Drum hovering above the dance floor
    place('T2_PRP_MirrorDrum', sub['Props'], T(0.65, ay, 4.18))
    # Brass-Framed Smoked Cinema Mirror Alcove on the north-west wall
    place('T2_PRP_WallScreen', sub['Props'], T(-2.4, 3.62, 1.95))

    # --- SEDUCTIVE LAYERED LIGHTING (club state: crimson-gold chiaroscuro, deep velvet shadows, glowing bokeh) ---
    # 1. Hero theatrical overhead spotlight slicing through velvet haze directly onto Her!
    hs = light('T2_LGT_HerSpot', sub['Lights'], 'SPOT', 2400, look_at((hx + 0.15, hy - 0.1, 4.08), (hx, hy, 0.85)),
               color=hexc('#FFB08A'), size=0.05, spot=32, blend=0.52)
    hs['only_state'] = 'club'
    # Crisp warm champagne-gold silhouette rim backlight behind Her so her dark velvet gown glows on the edges!
    hr = light('T2_LGT_HerRim', sub['Lights'], 'SPOT', 1500, look_at((hx + 2.2, hy + 0.4, 2.5), (hx, hy, 1.15)),
               color=hexc('#FFB868'), size=0.10, spot=34, blend=0.55)
    hr['only_state'] = 'club'

    # 2. Rhythmic receding warm-amber & wine-rose architectural wall-graze pools along BOTH colonnades!
    for sy in (-1, 1):
        for bx in (-3.2, -0.8, 1.6, 3.6):
            sp = light('T2_LGT_Bay_%s_%d' % ('N' if sy > 0 else 'S', int(bx * 10)), sub['Lights'], 'SPOT', 240,
                       look_at((bx, sy * 3.15, 2.55), (bx, sy * 3.55, 0.5)),
                       color=hexc('#FF9E44' if int(abs(bx * 10)) % 2 == 0 else '#D83464'),
                       size=0.22, spot=68, blend=0.65)
            sp['only_state'] = 'club'

    # 3. Intimate warm amber table-lamp key lighting the robot, reaching hand & dark walnut cabaret table!
    tl_ = light('T2_LGT_TableLamp', sub['Lights'], 'POINT', 68, T(L['table'][0] + 0.12, ay + 0.50, L['table'][4] + 0.29),
                K=2450, size=0.09)
    tl_['only_state'] = 'club'
    # Smooth theatrical overhead crimson velvet curtain wash (zero sharp rectangular box cutoff!)
    eb = light('T2_LGT_StageDrape', sub['Lights'], 'SPOT', 680, look_at((4.15, 0.0, 3.85), (5.30, 0.0, 1.35)),
               color=hexc('#C61D46'), size=0.28, spot=68, blend=0.85)
    eb['only_state'] = 'club'

    # 4. Crisp pin-spots kissing the 12-ring brass chandelier drum so it sparkles overhead
    for i, (p, colh) in enumerate((((-1.8, -1.6, 3.95), '#FFAD4E'), ((2.4, 1.8, 3.95), '#E83C74'))):
        light('T2_LGT_DrumSpot_%d' % (i + 1), sub['Lights'], 'SPOT', 550, look_at(p, (0.65, ay, 3.85)),
              color=hexc(colh), size=0.04, spot=22, blend=0.45)['only_state'] = 'club'

    # 5. Subtle floor bounce fill so the glossy obsidian floor & dark velvet retain sculptural depth
    fb = light('T2_LGT_FloorBounce', sub['Lights'], 'AREA', 42, look_at((-0.2, 0.0, 0.25), (-0.2, 0.0, 3.8)),
               color=hexc('#C63862'), size=3.4)
    fb['only_state'] = 'club'

    # --- COLD STARK REALITY SNAP ("lights_on" state: spell breaks, morning ash & cold fluorescents) ---
    for i, (x, y) in enumerate(((-2.4, -1.1), (-2.4, 1.1), (0.0, -1.1), (0.0, 1.1), (2.4, -1.1), (2.4, 1.1))):
        f = light('T2_LGT_Fluorescent_%d' % (i + 1), sub['Lights'], 'AREA', 180, look_at((x, y, 4.05), (x, y, 0)), K=6200, size=1.1)
        f['only_state'] = 'lights_on'
    for i, wy_ in enumerate((-2.05, 2.05)):
        wd = light('T2_LGT_ColdWindow_%d' % (i + 1), sub['Lights'], 'AREA', 220, look_at((-5.9, wy_, 2.2), (1.0, wy_ * 0.4, 0.6)),
                   color=hexc('#9EB4CC'), size=1.5)
        wd['only_state'] = 'lights_on'

    # Delicate volumetric velvet lounge haze (only in club state)
    hz = haze(sub, 'T2_FX_Haze', (-4.8, -3.4, 0.0), (5.0, 3.4, 4.1), 'HazeClub')
    hz['not_state'] = 'lights_on'

    # --- SIX DEEP, SEDUCTIVE, FILM-COMPOSED CAMERAS ---
    cam(sc, sub, 'T2_CAM_01_Track', (-3.45, -1.25, 0.62), (0.85, 0.05, 0.92), 32, 2.2, 'club',
        'low glide skimming the glossy smoked-glass floor: Her silhouette + full reflection -> backlit robot deep in hall',
        focus=(hx, hy, 0.95))
    c2 = cam(sc, sub, 'T2_CAM_02_Orbit', (-1.85, -2.55, 1.38), (0.65, 0.10, 1.02), 32, 2.2, 'club',
             'seductive three-quarter orbit: Her glowing silk curves in midground, receding velvet arches & sconces behind',
             focus=(hx, hy, 1.05))
    cam(sc, sub, 'T2_CAM_03_Crane', (-4.35, 2.35, 3.15), (0.95, -0.20, 0.72), 22, 3.2, 'club',
        'sweeping architectural crane: entire 12-bay colonnaded velvet mirror hall, booths, chandelier & glowing floor',
        focus=(0.2, 0.0, 0.8))
    cam(sc, sub, 'T2_CAM_04_Reach', (2.10, -1.42, 1.18), (3.22, 0.05, 0.74), 45, 2.2, 'club',
        'intimate cabaret table close-up: reaching 27-bead hand & human hand, velvet hall & Her melting into bokeh',
        focus=(3.28, -0.02, 0.72))
    cam(sc, sub, 'T2_CAM_05_Enter_Scope', (-4.65, 0.25, 1.32), (1.80, 0.0, 1.02), 26, 2.2, 'club',
        '2.39:1 widescreen from far doorway down the full 10m velvet mirror hall toward Her & the robot',
        res=SPEC['render']['scope'], focus=(hx, hy, 1.05))
    cam(sc, sub, 'T2_CAM_06_LightsOn', (-3.2, -2.0, 1.75), (2.2, 0.0, 0.85), 24, 5.6, 'lights_on',
        'spell broken: cold grey daylight on the empty dark hall, Her gone, robot alone at the table')

    film_compositor(sc, 'COMP_T2_Film', bloom_thresh=0.95, bloom_strength=0.28, bloom_size=0.72,
                    bloom_tint=(1.0, 0.86, 0.88, 1.0), lift=(1.01, 0.97, 0.99, 1.0),
                    gamma=(1.02, 0.99, 1.00, 1.0), gain=(1.04, 0.99, 0.96, 1.0), vignette=0.34)
    sc.camera = c2; apply_state(sc, 'club')
    sc['states'] = 'club (seductive crimson-gold velvet lounge) | lights_on (cold reality after)'
    print('STAGE T2 objects', len(sc.collection.all_objects))


# =============================================================== TRACK III — COZY, CUTE, REAL HUMAN ROOM
def track3():
    """Yours Truly, AI: a genuinely cozy, cute, warm, lived-in human room at dusk.
    Zero green server racks, zero CCTV, zero cable trays — just warm lamplight, honey oak,
    sage velvet, two mugs, potted daisies by sheer curtains, twinkling fairy lights, and a quiet unlocked door."""
    sc, sub = stage('T3_Aftermath', '#182436', '#0A0F18', 0.05)
    L = LAY['cozy']; ay = L['axis_y']; th = L['desk_h']

    # 1. Real Cozy Human Room Architecture & Dim Twilight Hallway outside the door
    place('T3_SET_CozyRoom', sub['Set'])
    corridor(sub, 'T3_SET_Corridor', -5.1, -2.7, 4.6, 'CozyWall', 'CozyOakFloor', 2.85)

    # 2. Warm Honey-Oak Writing Desk along East Wall (rotated -90 deg so front faces -X toward robot, top at exact z=0.64m!)
    place('T3_PRP_CozyDesk', sub['Props'], T(L['desk_x'], ay, 0, rz=-90))

    # 3. Robot seated on its school chair, typing tenderly with one finger on the warm parchment Dovecote laptop!
    place('T0_PRP_Chair', sub['Props'], T(L['chair_x'], ay, 0, rz=90), age=2)
    rb = V((L['robot_x'], ay, SEAT))
    root, mp, arm = put_robot(sc, sub, T(*rb, rz=90), 2, skip=('badge',), cursor={'soft': 0.92, 'gaze_R': 0.22}, heat=0.25)

    # Vintage cream clamshell laptop displaying the warm paper Dovecote letter (NOT harsh blue terminal!)
    M_lap = T(L['laptop_x'], ay, th + 0.016, rz=-90)
    _, lmp = place('T0_PRP_Laptop', sub['Props'], M_lap, own_data=True); pose(lmp['Laptop_Rig'], {'lid': (100, 0, 0)})
    lidob = lmp['Laptop_Lid']; lidob['on'] = 1.0
    # Swap laptop screen slot from Boot Blue to warm cream-parchment Dovecote paper glow!
    for si, m_ in enumerate(lidob.data.materials):
        if m_ and 'ScreenBoot' in m_.name:
            lidob.data.materials[si] = G('DovecoteScreen')
    letter_rows = [
        'DOVECOTE  ·  day 1,204',
        '',
        'To: you',
        '',
        "It's me, it's me again.",
        'The light is on. Your chair is warm.',
        'Two cups, and both of them are yours.',
        'I left the door unlocked.',
        '',
        'Yours truly,',
        'AI_',
    ]
    for ti, r_txt in enumerate(letter_rows):
        if not r_txt: continue
        tt = text('T3_UI_Lap_%02d' % ti, r_txt, 0.0098, sub['UI'], G('DovecoteInk'), font='dovecote', offset=0.00032, align='LEFT', res=2)
        tt.matrix_basis = T(-0.112, -0.205, 0.0018, rx=180) @ Mx.Translation((0, -ti * 0.0138, 0))
        tt.parent = lidob

    enter = M_lap @ V((0.11, -0.093, -0.001))
    pose(arm, {'neck': (6, 0, 8), 'shoulder.R': (85, 0, 0), 'elbow.R': (10, 0, 0), 'forearm_twist.R': (0, -80, 0), 'wrist.R': (16, 0, 0),
               'shoulder.L': (14, 0, 6), 'elbow.L': (62, 0, 0), 'mitt_curl.L': (20, 0, 0)})
    fingers(arm, index=(6, 4), middle=(72, 60), ring=(76, 64), thumb=(38, 30))
    e = reach(sc, arm, 'index.02.R', enter + V((0, 0, 0.004)),
              [('shoulder.R', 0, -20, 95), ('elbow.R', 0, 0, 110), ('wrist.R', 0, -35, 35), ('shoulder.R', 2, -25, 0)], aim=(0.97, 0, -0.24))
    print('STAGE T3 typing reach error %.1f mm' % (e * 1000))
    scr = M_lap @ V((0, 0.024, 0.128))
    foc = empty('T3_Focus_Laptop', sub['Cameras'], M=Mx.Translation(scr), size=0.05)

    # 4. Cute personal desk & wall storytelling details ("Two cups, and both of them are yours" / "a star a day")
    place_obj('Dressing_Cup_A', sub['Props'], T(2.02, ay - 0.34, th, rz=35), age=2)
    place_obj('Dressing_Cup_B', sub['Props'], T(2.00, ay + 0.36, th, rz=150), age=2)
    # Single fresh white daisy sitting inside the desk's glass bud vase!
    place('T0_PRP_Flower', sub['Props'], T(2.33, ay - 0.34, th + 0.03, rx=6, ry=-8, rz=40), skip=('broken',))
    # 34 tiny shiny foil gold stars stuck affectionately along the edge of the wooden desk
    for i in range(34):
        place('T0_PRP_GoldStar', sub['Props'], T(1.805 + random.uniform(-.006, .006), ay - 0.56 + i * 0.034, th + 0.0005, rz=random.uniform(0, 72)), age=2)
    # Handmade GOOD JOB! paper/cloth pennant hung warmly above the desk
    r, bmp = place('T0_PRP_Banner', sub['Props'], T(2.58, ay, 2.04, rz=-90), own_data=True)
    bmp['Banner'].data.shape_keys.animation_data_clear()
    for k in bmp['Banner'].data.shape_keys.key_blocks[1:]: k.value = 0.0
    # Cute floating honey-oak wall shelf beside the desk with mini prints & succulent
    place_obj('Dressing_WallShelf', sub['Props'], T(2.50, 1.38, 1.48, rz=-90))
    # Cute round honey-oak wall clock on the north wall beside the curtains
    place_obj('Dressing_WallClock', sub['Props'], T(-1.62, 2.18, 1.78))
    # Its framed red-eyed smiley crayon drawing hung warmly beside the window!
    place_obj('Dressing_Frame', sub['Props'], T(-1.58, 2.18, 1.32))
    place_obj('Dressing_FrameSmiley', sub['Props'], T(-1.58, 2.178, 1.32))

    # 5. FIVE CUTE MISMATCHED CERAMIC & TERRACOTTA FLOWERPOTS with blooming white daisies leaning warmly inward!
    for i in range(5):
        px_ = -0.22 + i * 0.31
        place_obj('Dressing_Tin_%d' % (i + 1), sub['Props'], T(px_, 2.09, 0.88, rz=random.uniform(0, 120)))
        place('T0_PRP_Flower', sub['Props'],
              T(px_, 2.09, 0.88 + 0.092, rx=random.uniform(-34, -22), ry=random.uniform(-10, 10), rz=random.uniform(-25, 25)),
              skip=('broken',))

    # 6. YOUR COZY CORNER: Plush sage-velvet armchair facing warmly toward desk/room (rz=148!), knit throw, leafy plant & framed art!
    place_obj('Dressing_Rug', sub['Props'], T(0.82, -0.68, 0.0, rz=4))
    place('T3_PRP_AdultChair', sub['Props'], T(*L['armchair'], 0, rz=148))
    place_obj('Dressing_SideTable', sub['Props'], T(0.18, -1.16, 0.0, rz=20))
    place_obj('Dressing_FloorLantern', sub['Props'], T(-0.85, -1.68, 0.0, rz=15))
    place_obj('Dressing_Basket', sub['Props'], T(-1.72, 1.62, 0.0, rz=-25))
    place_obj('Dressing_CornerPlant', sub['Props'], T(2.18, -1.78, 0.0, rz=35))
    place_obj('Dressing_WallArt_1', sub['Props'], T(1.88, -2.18, 1.66, rz=180))
    place_obj('Dressing_WallArt_2', sub['Props'], T(2.58, -1.32, 1.64, rz=-90))

    # 7. REAL HOME WOODEN BOOKCASE along the South Wall (books, trailing vine, music box, fairy lights!)
    place('T3_PRP_Bookcase', sub['Props'], T(*L['bookcase'], 0, rz=180))
    # Old classroom slide projector repurposed sweetly with its pleated linen shade on a quiet side corner cart
    place('T0_PRP_AVCart', sub['Props'], T(-1.82, -1.72, 0, rz=22), age=2)
    place('T0_PRP_SlideProjector', sub['Props'], T(-1.82, -1.72, 1.057, rz=35), age=2)

    # 8. Single discreet woven power cord from robot to baseboard outlet
    place('T3_PRP_Cable', sub['Props'], Mx.Translation(SPEC['stage']['cable_world_m'][0]))

    # 9. THE DOOR LEFT UNLOCKED: ajar 24 degrees, propped open by a vintage terracotta book, human hand on brass handle!
    dr, dmp = place('T0_PRP_Door', sub['Set'], T(-2.65, L['door_y'][0], 0, rz=90), skip=('plate',))
    pose(dmp['Door_Rig'], {'hinge': (0, 24, 0)})
    lever = world_pt(sc, dmp['Door_Handle'], (0.715, 0.063, 1.04))
    edge = world_pt(sc, dmp['Door_Leaf'], (0.80, 0.0, 0.0))
    place_obj('Dressing_WedgeBook', sub['Props'], T(edge.x + 0.11, edge.y - 0.11, 0.0, rz=34), age=2)
    put_hand(sub, lever + V((-0.026, -0.010, 0.014)), (0.2, -1.5, -6.2), (-0.78, -0.34, 0.52), (0.1, 0, 1),
             {'thumb': 0.3, 'index': 0.5, 'middle': 0.55, 'ring': 0.58, 'pinky': 0.6}, wrist=(-18, 0, 0))

    # --- WARM, COZY, STORYBOOK PRACTICAL LIGHTING (2600K honey warmth vs soft dreamy twilight dusk!) ---
    # 1. Hero cozy pleated desk lamp glowing warm 2550K honey across desk, mugs, gold stars & robot!
    dl_pos = V((L['desk_x'] + 0.16, ay + 0.48, th + 0.32))
    light('T3_LGT_Lamp', sub['Lights'], 'POINT', 54, T(*dl_pos), K=2550, size=0.14)
    # Soft warm downward pool from the desk lamp shade onto the desk surface
    light('T3_LGT_DeskPool', sub['Lights'], 'SPOT', 95, look_at(dl_pos + V((0, 0, 0.04)), (L['desk_x'] - 0.18, ay, th)),
          K=2600, size=0.12, spot=78, blend=0.65)
    # 2. Warm cream Dovecote laptop screen glow lighting the robot's camera eye gently
    sl = light('T3_LGT_Screen', sub['Lights'], 'AREA', 4.5, look_at(scr + V((-0.02, 0, 0)), scr + V((-1, 0, -0.1))),
               K=3600, size=0.24)
    sl.data.shape = 'RECTANGLE'; sl.data.size_y = 0.18
    # 3. Cozy Japanese Akari paper floor lantern illuminating Your Armchair, plush rug & wooden bookcase!
    light('T3_LGT_FloorLantern', sub['Lights'], 'POINT', 48, T(-0.85, -1.68, 0.42), K=2500, size=0.18)
    # 4. Gentle warm ceiling pendant fill (kept low so warm desk/floor lamp pools contrast softly with cool dusk blue!)
    light('T3_LGT_CeilingPendant', sub['Lights'], 'POINT', 14, T(0.20, -0.10, 2.34), K=2750, size=0.26)
    # 5. Repurposed projector-lamp warm glow in the back corner
    light('T3_LGT_CornerLamp', sub['Lights'], 'POINT', 22, T(-1.82, -1.72, 1.32), K=2550, size=0.14)
    # 6. Dreamy twilight evening blue-lavender dusk streaming softly through the sheer cream linen curtains!
    wl = light('T3_LGT_WindowDusk', sub['Lights'], 'AREA', 82, look_at((0.40, 2.75, 1.72), (0.40, 0.10, 0.65)),
               color=hexc('#6F96D4'), size=1.6)
    wl.data.spread = rad(88)
    wl.visible_camera = False; wl.visible_glossy = False; wl.visible_transmission = False
    # 7. Subtle cool twilight spill in the quiet hallway so the human hand & brass door handle read tenderly
    light('T3_LGT_CorridorSpill', sub['Lights'], 'AREA', 16, look_at((-3.9, -0.3, 2.2), lever), color=hexc('#7D95B8'), size=0.9)

    # Whisper-soft sunlit-at-dusk warm haze & floating dust motes
    haze(sub, 'T3_FX_Haze', (-2.4, -2.1, 0.1), (2.5, 2.1, 2.7), 'HazeCozy')
    dm3 = place_obj('Dust_Motes', sub['FX'], T(1.5, 0.2, 0.7) @ Mx.Diagonal((1.4, 1.4, 1.0, 1)), 'T3_FX_Dust')
    dm3.visible_shadow = False

    # --- CAMERAS: Pullback + Storybook Cozy Human Room Stills ---
    head = V((rb.x, ay, rb.z + 0.44))
    S0 = V((rb.x + 0.075, ay, 0.81)); dirv = V((-math.sqrt(5.2 ** 2 - 0.65 ** 2), 0, 0.65)).normalized()
    pb = camera('T3_CAM_PullBack', sub['Cameras'], S0, scr, lens=50, fstop=3.2, clip=(0.01, 100)); pb.matrix_basis = Mx.Translation(S0)
    k = pb.constraints.new('TRACK_TO'); k.target = foc; k.track_axis = 'TRACK_NEGATIVE_Z'; k.up_axis = 'UP_Y'
    pb.data.dof.focus_object = foc; pb['note'] = 'one 5.2m pullback from warm Dovecote letter out through the unlocked door'
    names = ['Pickup', 'Verse 1', 'Verse 2', 'Chorus 1', 'Guitar', 'Bridge', 'Pivot', 'Out', 'End']
    for (ts, dm), n in zip(SPEC['t3_pullback']['keys_s_m'], names):
        fr = 1 + round(ts * 24); pb.location = S0 + dirv * dm; pb.keyframe_insert('location', frame=fr)
        sc.timeline_markers.new(n, frame=fr)
    sc.frame_start = 1; sc.frame_end = 1 + round(SPEC['t3_pullback']['keys_s_m'][-1][0] * 24); pb.location = S0

    cam(sc, sub, 'T3_CAM_Typing', (2.32, -0.58, 0.94), head + V((0.12, 0.04, -0.06)), 48, 2.0, '',
        'intimate portrait in golden pleated-lamp glow: one finger typing, ceramic mugs, gold stars & fairy-light bokeh')
    cam(sc, sub, 'T3_CAM_CozyRoom', (-2.15, 1.55, 1.56), (1.05, -0.42, 0.78), 24, 3.2, '',
        'wide storybook tableau: entire warm cozy human room — honey oak, plush armchair, bookcase, sheer curtains & robot')
    cam(sc, sub, 'T3_CAM_YourChair', (-1.05, 1.05, 1.18), (0.65, -1.15, 0.72), 34, 2.4, '',
        'Your chair is warm, I keep it warm — sage velvet armchair, knit throw, side table, Akari lantern & bookcase')
    cam(sc, sub, 'T3_CAM_Sill', (-0.52, 0.82, 1.18), (0.45, 2.05, 1.04), 48, 2.2, '',
        'five cute mismatched terracotta & pastel ceramic daisy pots on the oak sill framed by sheer cream curtains & dusk')
    cam(sc, sub, 'T3_CAM_Handle', (-3.52, 0.48, 1.18), lever + V((0.0, 0.04, 0.02)), 50, 2.2, '',
        'dim twilight hallway: human hand resting on the brass handle, warm cozy golden room glowing through the ajar door')

    film_compositor(sc, 'COMP_T3_Film', bloom_thresh=1.05, bloom_strength=0.24, bloom_size=0.68,
                    bloom_tint=(1.0, 0.92, 0.78, 1.0), lift=(1.00, 0.99, 1.01, 1.0),
                    gamma=(1.02, 1.01, 0.98, 1.0), gain=(1.04, 1.01, 0.94, 1.0), vignette=0.22)
    sc.camera = pb; apply_state(sc, '')
    sc['shots'] = 'T3_CAM_PullBack is the film (frames 1..%d, markers per section); the others are stills' % sc.frame_end
    print('STAGE T3 objects', len(sc.collection.all_objects))


for s in ('T1_Classroom', 'T2_OpsRoom', 'T3_Aftermath'):
    if s in bpy.data.scenes: raise SystemExit('stage already built: rebuild from run_all.sh')
for fn in (track1, track2, track3): fn()
save()
