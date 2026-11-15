"""Stage-ready scenes: T1_Classroom, T2_OpsRoom, T3_Aftermath. Metres, room origin = floor centre.
Each scene has its own world, Cycles preset, shot cameras (custom prop 'state' picks the lighting state) and lights from Tab 9.
Light energies are Blender radiometric watts tuned by eye; the Tab 9 figure is kept in each light's 'spec' prop."""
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


def haze(sub, name, lo, hi, density=None):
    b = B(name, 1.0); lo, hi = V(lo), V(hi); d = hi - lo
    b.box(d.x, d.y, d.z, G('Haze'), Mx.Translation((lo + hi) / 2)); o = b.done(sub['FX'], wn=False)
    o.visible_camera = True; o.display_type = 'WIRE'
    return o


def corridor(sub, name, x0, x1, ylen, mat='WallII'):
    b = B(name, 1.0); xc = (x0 + x1) / 2; w = x1 - x0
    b.plane(w, ylen, 1, 1, G('Lino'), T(xc, 0, 0)); b.plane(w, ylen, 1, 1, G(mat), T(xc, 0, 2.8, rx=180))
    b.box(0.08, ylen, 2.8, G(mat), T(x0 - 0.04, 0, 1.4))
    for sy in (-1, 1): b.box(w, 0.08, 2.8, G(mat), T(xc, sy * ylen / 2, 1.4))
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


# =============================================================== TRACK I
def track1():
    L = LAY['class']
    sc, sub = stage('T1_Classroom', PAL['I']['night'], '#05080C', 0.03)
    place('T1_SET_Classroom', sub['Set'])
    for o in sub['Set'].objects:
        if o.name.startswith('Classroom_Tubes'): o['on_state'] = 'fluoro'; o['on'] = 0.0
    corridor(sub, 'T1_SET_Corridor', -5.0, -3.0, 7.5, 'PlasterI')
    dmp = place('T0_PRP_Door', sub['Set'], T(-2.96, L['door_y'][1], 0, rz=-90))[1]
    rx_, ry_ = 0.0, L['rows'][3]                       # the machine's desk: front row, centre
    for x in L['cols']:
        for y in L['rows']:
            r, mp = place('T0_PRP_Desk', sub['Props'], T(x, y, 0, rz=random.uniform(-3, 3)))
            if random.random() < 0.25 and not (x == rx_ and y == ry_): pose(mp['Desk_Rig'], {'lid': (random.uniform(4, 30), 0, 0)})
            place('T0_PRP_Chair', sub['Props'], T(x + random.uniform(-.04, .04), y - 0.47, 0, rz=180 + random.uniform(-9, 9)) if not (x == rx_ and y == ry_)
                  else T(rx_, ry_ - 0.47, 0, rz=180))
    place('T0_PRP_Desk', sub['Props'], T(*L['front_desk'], 0) @ Mx.Scale(1.2, 4))
    place('T0_PRP_Chair', sub['Props'], T(L['front_desk'][0] + 0.1, L['front_desk'][1] + 0.62, 0, rz=14))
    # the machine, placed
    rb = V((rx_, ry_ - 0.47 - 0.06, SEAT))
    root, mp, arm = put_robot(sc, sub, T(*rb, rz=180), 0, cursor={'point': 1.0, 'gaze_R': 0.75, 'soft': 0.35})
    pose(arm, {'neck': (7, 0, 15), 'shoulder.R': (40, 0, -4), 'elbow.R': (95, 0, 0), 'forearm_twist.R': (0, 80, 0), 'wrist.R': (-6, 0, 0),
               'shoulder.L': (12, 0, 4), 'elbow.L': (58, 0, 0), 'mitt_curl.L': (12, 0, 0)})
    fingers(arm, index=(12, 8), middle=(10, 8), ring=(12, 10), thumb=(8, 6))
    palm = V((rb.x + 0.125, rb.y + 0.39, 0.775))
    reach(sc, arm, 'wrist.R', palm, [('shoulder.R', 0, -20, 95), ('elbow.R', 0, 0, 110)], aim=(0, 0.92, 0.38))
    tip, _ = bone_tip(sc, arm, 'wrist.R')
    # the hand that decides: lowers the white flower into the waiting palm
    fl = tip + V((-0.005, -0.03, 0.035))
    froot, fmp = place('T0_PRP_Flower', sub['Props'], T(*fl, rx=-8, ry=10), skip=('broken',))
    put_hand(sub, fl + V((0.004, 0.0, 0.07)), (-2.9, -2.6, -12.2), (0.93, 0.12, 0.34), (0, 0, 1),
             {'thumb': 0.78, 'index': 0.55, 'middle': 0.3, 'ring': 0.26, 'pinky': 0.22}, wrist=(8, 0, 0))
    # on its desk: its own drawing, the red pen, five stars
    place_obj('Drawing_9_Smiley', sub['Props'], T(rx_ - 0.13, ry_ + 0.03, 0.6412, rx=-90, rz=188), 'T1_Smiley')
    place('T1_PRP_RedPen', sub['Props'], T(rx_ - 0.01, ry_ - 0.06, 0.6455, rx=90, rz=118))
    for i in range(5):
        place('T0_PRP_GoldStar', sub['Props'], T(rx_ - 0.25 + i * 0.045, ry_ - 0.175 + random.uniform(-.006, .006), 0.6402, rz=random.uniform(0, 72)))
    place('T1_PRP_Lunchbox', sub['Props'], T(L['cols'][0] + 0.05, L['rows'][2] + 0.02, 0.64, rz=14))
    for i in range(8):
        place_obj(sorted(o.name for o in bpy.data.collections['T1_PRP_Drawings'].objects if o.name.startswith('Drawing_'))[i], sub['Props'],
                  T(-2.90, -1.56 + (i % 4) * 0.52 + random.uniform(-.03, .03), 1.72 - (i // 4) * 0.42, rz=90, ry=random.uniform(-4, 4)), 'T1_Pinned_%d' % (i + 1))
    place('T1_PRP_Screen', sub['Props'], T(0, 3.55, 2.47))
    r, bmp = place('T0_PRP_Banner', sub['Props'], T(0, 3.60, 2.93), own_data=True)
    bn = bmp['Banner']; bn.data.shape_keys.animation_data_clear(); bn.data.shape_keys.key_blocks['rolled'].value = 1.0
    # projector on the cart, beam through dust
    cx, cy = L['cart']; place('T0_PRP_AVCart', sub['Props'], T(cx, cy, 0))
    aim = V((0, 3.54, 1.80)); PM = T(cx, cy, 1.057, rx=-5.6, rz=186.6)
    place('T0_PRP_SlideProjector', sub['Props'], PM, skip=('shade',))
    lens = PM @ V((0, -0.145, 0.056))
    beam = light('T0_LGT_ProjectorBeam', sub['Lights'], 'SPOT', 24000, look_at(lens, aim), K=5000, size=0.003, spot=18, blend=0.05)
    beam['spec'] = '5000 K, 300 W, cone 18 deg, through a volume'; beam['only_state'] = 'beam'
    d = (aim - lens).length; beam.data.use_nodes = True; nt = mats.NT(beam.data.node_tree)     # slide gate: a 4:3 rectangle of light
    em = next(n for n in beam.data.node_tree.nodes if n.type == 'EMISSION')
    xyz = nt.n('ShaderNodeSeparateXYZ', {'Vector': nt.n('ShaderNodeTexCoord').outputs['Normal']})
    u = nt.math('ABSOLUTE', nt.math('DIVIDE', xyz.outputs['X'], xyz.outputs['Z'])); v = nt.math('ABSOLUTE', nt.math('DIVIDE', xyz.outputs['Y'], xyz.outputs['Z']))
    nt.set(em.inputs['Strength'], nt.math('MULTIPLY', nt.math('LESS_THAN', u, 0.84 / d), nt.math('LESS_THAN', v, 0.615 / d)))
    lines(sub, 'T1_UI_SlideLabel', ['song     0.12', 'rhyme    0.08', 'picture  0.97', '', '_'], 0.055, T(-0.62, 3.535, 1.53, rx=90), mat='CrayonDark', font='mono')
    haze(sub, 'T1_FX_Haze', (-2.0, -3.6, 0.3), (2.0, 3.62, 2.75))['not_state'] = 'fluoro'
    for i, y in enumerate((-2.0, 0.0, 2.0)):
        m = place_obj('Dust_Motes', sub['FX'], T(cx * (1 - (y + 3) / 6.5), y, 0.85) @ Mx.Diagonal((0.9, 2.0, 1.0, 1)), 'T1_FX_Dust_%d' % (i + 1))
    for i, (x, y) in enumerate(((-1.5, -1.9), (-1.5, 1.9), (1.5, -1.9), (1.5, 1.9))):
        f = light('T1_LGT_Fluorescent_%d' % (i + 1), sub['Lights'], 'AREA', 55, look_at((x, y, 2.9), (x, y, 0)), K=6500, size=1.2)
        f.data.shape = 'RECTANGLE'; f.data.size_y = 0.16; f['spec'] = '6500 K, 40 W, snap on in 1 frame'; f['only_state'] = 'fluoro'
    for i, (a, e) in enumerate(L['win_y']):
        m = light('T1_LGT_NightWindow_%d' % (i + 1), sub['Lights'], 'AREA', 26, look_at((3.6, (a + e) / 2, 1.9), (0.5, (a + e) / 2, 0.6)), color=hexc(PAL['I']['ice']), size=1.3)
        m['spec'] = 'not in Tab 9: faint night through the blinds, so the dark room has depth'
    # power: a hand plugged it in
    sock = V((-2.2, 3.66, 0.30)); s0 = Mx(T(*rb, rz=180)) @ V((0.065, 0.0695, 0.077))
    run('T1_PRP_PowerCable', sub['Props'], [s0, s0 + V((0, -0.07, -0.02)), (s0.x, s0.y - 0.12, 0.012), (-0.6, -0.35, 0.012), (-0.95, 0.9, 0.012), (-1.9, 2.6, 0.012),
                                             (-2.2, 3.5, 0.012), (-2.2, 3.6, 0.25), sock + V((0, -0.02, 0))], 0.005, 'Cable', 0.08)
    b = B('T1_PRP_Plug', cm); b.soap(4, 3, 4, 0.6, 1, mat=G('Black'), M=T(-220, 364.3, 30)); b.done(sub['Props'])
    eye = V((rb.x, rb.y + 0.07, rb.z + 0.44))
    wc = world_pt(sc, dmp['Door_Leaf'], (0.67, 0, 1.495))
    c1 = cam(sc, sub, 'T1_CAM_01_DoorWindow', wc + (wc - eye).normalized() * 0.24, eye, 50, 8.0, 'beam', 'we watch through the door window; plate 4417 behind us')
    cam(sc, sub, 'T1_CAM_02_ChildEye', (-0.78, -1.62, 0.81), (0.12, 3.5, 1.42), 32, 4.0, 'beam', 'locked off at 81 cm, a seated child')
    c3 = cam(sc, sub, 'T1_CAM_03_TheWait', (0.62, 1.22, 0.93), eye + V((0.05, 0.1, -0.06)), 50, 2.8, 'beam', 'palm up, tilt 15 left, cursor on the flower')
    cam(sc, sub, 'T1_CAM_04_Flower', (0.78, 1.0, 1.0), fl + V((0, 0, 0.05)), 60, 4.0, 'beam', 'the hand lowers the flower; closing curve starts here')
    cam(sc, sub, 'T1_CAM_05_Map', (0, 0, 2.93), (0, 0.001, 0), 14, None, 'fluoro', 'the room from above, once: 12 desks + 1 = room 4417', roll=90)
    cam(sc, sub, 'T1_CAM_06_GoldStar', (-2.45, -3.2, 1.45), (0.4, 1.3, 0.75), 28, 5.6, 'fluoro', 'Gold Star 2/4: fluorescents snap on')
    sc.camera = c3; apply_state(sc, 'beam')
    sc['states'] = 'beam (projector only) | fluoro (Gold Star, map)'
    print('STAGE T1 objects', len(sc.collection.all_objects))


# =============================================================== TRACK II / III shared
def ops_base(name, sub, age_room):
    L = LAY['ops']
    place('T2_SET_OpsRoom', sub['Set'])
    corridor(sub, name + '_SET_Corridor', -4.9, -2.5, 3.6)
    tiles = []
    for i in range(8):
        for j in range(6):
            tiles.append(place_obj('FloorTile', sub['Set'], T(-2.1 + i * 0.6, -1.5 + j * 0.6, -0.0201), '%s_Tile_%d_%d' % (name, i + 1, j + 1), glow=0.0, tint=(0, 0, 0)))
    return L, tiles


def laptop_at(sc, sub, L, rows, lid=100):
    M = T(L['laptop_x'], L['axis_y'], L['table'][4] + 0.016, rz=-90)
    r, mp = place('T0_PRP_Laptop', sub['Props'], M); pose(mp['Laptop_Rig'], {'lid': (lid, 0, 0)})
    lidob = mp['Laptop_Lid']; lidob['on'] = 1.0
    for t in lines(sub, sc.name + '_UI_Laptop', rows, 0.0105, T(-0.112, -0.205, 0.0021, rx=180), font='mono', lead=1.45):
        mw = t.matrix_basis.copy(); t.parent = lidob; t.matrix_basis = mw
    return M, mp


def track2():
    sc, sub = stage('T2_OpsRoom', II['black'], '#020203', 0.02)
    L, tiles = ops_base('T2', sub, 1)
    ay = L['axis_y']
    place('T0_PRP_Door', sub['Set'], T(-2.46, L['door_y'][0], 0, rz=90), skip=('plate',))[1]['Door_Rig'].pose.bones['hinge'].rotation_euler = (0, rad(98), 0)
    place('T0_PRP_Chair', sub['Props'], T(L['chair_x'], ay, 0, rz=90))
    rb = V((L['robot_x'], ay, SEAT))
    root, mp, arm = put_robot(sc, sub, T(*rb, rz=90), 1, skip=('badge',), cursor={'wide': 1.0}, heat=8.0)
    M, lmp = laptop_at(sc, sub, L, ['> give me your hand', '> hold it carefully', '', 'YES_'])
    enter = M @ V((0.11, -0.093, -0.002))
    # its one reach of the film: palm up, toward the hand that types
    pose(arm, {'neck': (8, 0, 10), 'shoulder.R': (80, 0, -8), 'elbow.R': (20, 0, 0), 'forearm_twist.R': (0, 80, 0), 'wrist.R': (0, 0, 0),
               'shoulder.L': (10, 0, 4), 'elbow.L': (50, 0, 0)})
    fingers(arm, index=(18, 14), middle=(16, 14), ring=(18, 16), thumb=(10, 8))
    reach(sc, arm, 'wrist.R', enter + V((-0.14, -0.10, 0.05)), [('shoulder.R', 0, -20, 95), ('elbow.R', 0, 0, 110), ('shoulder.R', 2, -25, 0)], aim=(0.95, -0.15, 0.2))
    put_hand(sub, enter + V((0, 0, 0.006)), (-3.05, -0.5, -16.3), (-0.55, -0.72, 0.42), (0, 0, 1),
             {'thumb': 0.35, 'index': 0.08, 'middle': 0.55, 'ring': 0.62, 'pinky': 0.66}, wrist=(-14, 0, 0))
    b = B('T2_FX_VentSmoke', 1.0); b.box(0.26, 0.3, 1.25, G('Smoke'), T(rb.x - 0.2, ay, 1.2)); b.done(sub['FX'], wn=False)['spec'] = 'gas sim placeholder: resolution 64, ash'
    # the club is what inference feels like: light from the floor, the rack and its chest
    hx, hy = -0.3, ay
    her, hmp = place('T2_CHR_Her', sub['Chars'], T(hx, hy, 0, rz=-70))
    cols = [hexc(II['magenta'])[:3], hexc(II['amber'])[:3], hexc(II['cyan'])[:3]]
    for t in tiles:
        p = t.matrix_basis.translation; d = (V((p.x, p.y)) - V((hx, hy))).length
        w = math.exp(-d * 0.9); t['tint'] = cols[int(random.random() * 3)] if d > 0.45 else cols[0]
        t['glow'] = 12.0 if d < 0.45 else (round(0.15 + 9.0 * w * w * random.random(), 2) if random.random() < 0.45 else 0.04)
        t['spec'] = 'T2_LGT_Tiles: strength 0..12 from GPT-2 attention JSON; random softmax placeholder until wired'
        t['glow_on'] = t['glow']; t['glow_state'] = 'club'
    rk, rmp = place('T2_PRP_Rack12', sub['Props'], T(*L['rack'], 0, rz=180))
    for k, o in rmp.items():
        if k.startswith('Rack_Strip'):
            o['glow'] = 7.0 if o['unit'] <= 9 else 0.3; o['tint'] = cols[2] if o['unit'] <= 9 else cols[1]; o['glow_on'] = o['glow']; o['glow_state'] = 'club'
    place('T2_PRP_MirrorDrum', sub['Props'], T(0.3, ay, 2.8))
    ws, wmp = place('T2_PRP_WallScreen', sub['Props'], T(-1.2, 1.70, 1.5)); wmp['WallScreen']['on'] = 0.3
    lines(sub, 'T2_UI_Map', ['> softmax(attention)', '', '4417  ################  0.97', '4411  #                 0.01', '4412  #                 0.01',
                             '4413                    0.00', '4416  #                 0.01', '', 'no names  no coordinates  no script'],
          0.075, T(-2.08, 1.68, 1.86, rx=90))
    place('T0_PRP_AVCart', sub['Props'], T(-1.9, -1.3, 0, rz=80))
    s = light('T2_LGT_HerSpot', sub['Lights'], 'SPOT', 900, look_at((hx, hy, 2.74), (hx, hy, 0)), color=hexc(II['magenta']), size=0.02, spot=60, blend=0.3)
    s['spec'] = 'cone 60 deg, narrows to 8 in the chorus'
    for i, (p, k) in enumerate((((-2.2, -1.5, 2.7), 'magenta'), ((2.2, 1.5, 2.7), 'cyan'), ((-2.2, 1.5, 2.7), 'amber'))):
        light('T2_LGT_DrumSpot_%d' % (i + 1), sub['Lights'], 'SPOT', 700, look_at(p, (0.3, ay, 2.6)), color=hexc(II[k]), size=0.01, spot=9, blend=0.4)['only_state'] = 'club'
    s['only_state'] = 'club'
    for i, (x, y) in enumerate(((-0.9, -0.6), (-0.9, 0.6), (0.9, -0.6), (0.9, 0.6))):
        f = light('T2_LGT_Fluorescent_%d' % (i + 1), sub['Lights'], 'AREA', 150, look_at((x, y, 2.78), (x, y, 0)), K=6500, size=0.57)
        f['spec'] = '6500 K, 40 W: Lights On'; f['only_state'] = 'lights_on'
    for o in sub['Set'].objects:
        if o.name.startswith('OpsRoom_Panels'): o['on_state'] = 'lights_on'
    for o in list(sub['Chars'].objects) + list(sub['FX'].objects):
        if o.name.startswith('Her_') or o.name.startswith('T2_FX_VentSmoke'): o['not_state'] = 'lights_on'     # she is gone when the lights come on
    hz = haze(sub, 'T2_FX_Haze', (-2.4, -1.7, 0.0), (2.4, 1.7, 2.78)); hz['not_state'] = 'lights_on'
    eye = V((rb.x + 0.07, ay, rb.z + 0.44))
    cam(sc, sub, 'T2_CAM_01_Track', (-1.5, -0.55, 0.4), (1.3, 0.1, 0.72), 28, 2.8, 'club', 'tracks on the bar, low over the tiles')
    c2 = cam(sc, sub, 'T2_CAM_02_Orbit', (-0.75, -1.45, 1.25), (0.35, 0.15, 0.95), 28, 2.8, 'club', 'orbit: her column between us and the machine')
    cam(sc, sub, 'T2_CAM_03_Crane', (-2.1, 1.25, 2.55), (1.0, -0.1, 0.5), 20, 4.0, 'club', 'crane: the whole floor as attention')
    cam(sc, sub, 'T2_CAM_04_Reach', (1.2, -1.1, 1.3), enter + V((-0.16, -0.04, 0.0)), 40, 4.0, 'club', 'one reach, two bars: hold it carefully')
    cam(sc, sub, 'T2_CAM_05_Enter_Scope', (-2.25, ay + 0.35, 1.2), (1.6, ay, 0.85), 24, 2.8, 'club', '2.39:1 opens on Enter', res=SPEC['render']['scope'])
    cam(sc, sub, 'T2_CAM_06_LightsOn', (-1.6, -0.9, 1.6), (1.1, 0.1, 0.75), 24, 5.6, 'lights_on', 'ash on black: door open wide, nobody there')
    sc.camera = c2; apply_state(sc, 'club')
    sc['states'] = 'club (floor, rack, chest, her) | lights_on (fluorescent, she is gone)'
    print('STAGE T2 objects', len(sc.collection.all_objects))


def track3():
    sc, sub = stage('T3_Aftermath', '#04070A', '#010203', 0.03)
    L, tiles = ops_base('T3', sub, 2)
    ay = L['axis_y']; th = L['table'][4]
    for o in sub['Set'].objects:
        if o.name.startswith('OpsRoom_Sky'): o['tint'] = hexc(III['teal'])[:3]; o['glow'] = 0.5
    t = min(tiles, key=lambda o: (o.matrix_basis.translation.xy - V((0.3, -0.3))).length)
    t['glow'] = 3.0; t['tint'] = hexc(II['amber'])[:3]                                 # one lit tile at the rug's edge
    place('T0_PRP_Chair', sub['Props'], T(L['chair_x'], ay, 0, rz=90), age=2)
    rb = V((L['robot_x'], ay, SEAT))
    root, mp, arm = put_robot(sc, sub, T(*rb, rz=90), 2, skip=('badge',), cursor={'soft': 0.9, 'gaze_R': 0.25})
    M, lmp = laptop_at(sc, sub, L, ['DOVECOTE  last login: 1,204 days ago', '', 'To: you', '', 'I kept the room the way you left it.',
                                    'There are flowers now. I counted', 'every one for you. The door is', 'unlocked', '', 'Yours truly,', 'AI_'])
    enter = M @ V((0.11, -0.093, -0.001))
    pose(arm, {'neck': (6, 0, 8), 'shoulder.R': (85, 0, 0), 'elbow.R': (10, 0, 0), 'forearm_twist.R': (0, -80, 0), 'wrist.R': (16, 0, 0),
               'shoulder.L': (14, 0, 6), 'elbow.L': (62, 0, 0), 'mitt_curl.L': (20, 0, 0)})
    fingers(arm, index=(6, 4), middle=(72, 60), ring=(76, 64), thumb=(38, 30))        # after 1,204 days: one finger types
    e = reach(sc, arm, 'index.02.R', enter + V((0, 0, 0.004)),
              [('shoulder.R', 0, -20, 95), ('elbow.R', 0, 0, 110), ('wrist.R', 0, -35, 35), ('shoulder.R', 2, -25, 0)], aim=(0.97, 0, -0.24))
    print('STAGE T3 typing reach error %.1f mm' % (e * 1000))
    scr = M @ V((0, -0.022, 0.128))
    foc = empty('T3_Focus_Laptop', sub['Cameras'], M=Mx.Translation(scr), size=0.05)
    # the room it made kind
    cart = T(2.06, 1.22, 0, rz=90); place('T0_PRP_AVCart', sub['Props'], cart, age=2)
    PM = T(2.06, 1.22, 1.057, rx=7, rz=-24); place('T0_PRP_SlideProjector', sub['Props'], PM, age=2)
    lamp = light('T3_LGT_Lamp', sub['Lights'], 'SPOT', 1100, look_at(PM @ V((0, -0.145, 0.056)), (1.78, 0.08, 0.66)), K=2700, size=0.03, spot=35, blend=0.5)
    lamp['spec'] = '2700 K, 40 W, cone 35 deg, through a volume: the classroom projector under a paper shade'
    sl = light('T3_LGT_Screen', sub['Lights'], 'AREA', 9.0, look_at(scr + V((-0.02, 0, 0)), scr + V((-1, 0, -0.1))), K=6500, size=0.24)
    sl.data.shape = 'RECTANGLE'; sl.data.size_y = 0.18; sl['spec'] = '6500 to 4800 K, keyed to the cursor, 0.9375 s blink'
    wl = light('T3_LGT_WindowDusk', sub['Lights'], 'AREA', 14, look_at((1.25, 2.3, 1.75), (1.25, 0.6, 0.9)), color=hexc(III['teal']), size=1.2)
    wl['spec'] = 'not in Tab 9: faint dusk on the sill so the five flowers read'
    haze(sub, 'T3_FX_Haze', (0.7, -0.5, 0.45), (2.4, 1.7, 2.0))
    place_obj('Dust_Motes', sub['FX'], T(1.9, 0.6, 0.6) @ Mx.Diagonal((0.8, 1.2, 1.0, 1)), 'T3_FX_Dust')
    for i in range(5):
        x = 0.72 + i * 0.26
        place_obj('Dressing_Tin_%d' % (i + 1), sub['Props'], T(x, 1.575, 0.95, rz=random.uniform(0, 90)), age=2)
        place('T0_PRP_Flower', sub['Props'], T(x, 1.575, 0.95 + 0.082, rz=random.uniform(0, 360), rx=random.uniform(-5, 5)), skip=('broken',))
    place('T3_PRP_AdultChair', sub['Props'], T(1.40, -0.84, 0, rz=58))
    place_obj('Dressing_Rug', sub['Props'], T(1.2, -0.66, 0), age=2)
    place_obj('Dressing_Cup_A', sub['Props'], T(2.0, ay - 0.37, th, rz=40), age=2); place_obj('Dressing_Cup_B', sub['Props'], T(2.0, ay + 0.40, th, rz=160), age=2)
    for i in range(34):   # 34 stars it gave itself
        place('T0_PRP_GoldStar', sub['Props'], T(1.772 + random.uniform(-.006, .006), ay - 0.62 + i * 0.0375, th + 0.0003, rz=random.uniform(0, 72)), age=2)
    r, bmp = place('T0_PRP_Banner', sub['Props'], T(2.415, ay, 2.02, rz=-90), own_data=True)
    bmp['Banner'].data.shape_keys.animation_data_clear()
    for k in bmp['Banner'].data.shape_keys.key_blocks[1:]: k.value = 0.0
    place_obj('Dressing_Frame', sub['Props'], T(0.2, 1.708, 1.5)); place_obj('Dressing_FrameSmiley', sub['Props'], T(0.2, 1.7095, 1.5))
    place('T2_PRP_MirrorDrum', sub['Props'], T(0.3, ay, 2.8), age=2)
    RM = T(*L['rack'], 0, rz=180)
    rk, rmp = place('T2_PRP_Rack12', sub['Props'], RM, age=2); place_obj('Dressing_Books', sub['Props'], RM, age=2)
    for k, o in rmp.items():
        if k.startswith('Rack_Strip'): o['glow'] = 0.9; o['tint'] = hexc(II['amber'])[:3]                # standby lights between the spines
    c0, cmp_ = place('T3_PRP_Cable', sub['Props'], Mx.Translation(SPEC['stage']['cable_world_m'][0]))
    # the door it left unlocked: ajar 20 degrees, wedged with a book, a hand on the handle
    dr, dmp = place('T0_PRP_Door', sub['Set'], T(-2.46, L['door_y'][0], 0, rz=90), skip=('plate',))
    pose(dmp['Door_Rig'], {'hinge': (0, 20, 0)})
    lever = world_pt(sc, dmp['Door_Handle'], (0.715, 0.063, 1.04))
    edge = world_pt(sc, dmp['Door_Leaf'], (0.80, 0.0, 0.0))
    place_obj('Dressing_WedgeBook', sub['Props'], T(edge.x + 0.10, edge.y - 0.12, 0.0, rz=32), age=2)
    put_hand(sub, lever + V((0, 0, 0.011)), (0.2, -1.5, -6.2), (-0.78, -0.34, 0.52), (0.1, 0, 1),
             {'thumb': 0.3, 'index': 0.5, 'middle': 0.55, 'ring': 0.58, 'pinky': 0.6}, wrist=(-18, 0, 0))
    cs = light('T3_LGT_CorridorSpill', sub['Lights'], 'AREA', 14, look_at((-3.6, -0.5, 2.3), lever), K=7000, size=0.8)
    cs['spec'] = 'corridor is unlit: this only lets the hand and handle read against the dark'

    # ---- 2026-11-15 brief: the kind room is wired; everything in it is watched
    mon = coll('T3_Aftermath_Monitoring', bpy.data.collections['T3_Aftermath_STAGE'])
    SG = {'Set': mon, 'Props': mon, 'FX': mon, 'UI': mon}
    racks = [T(-1.9, -1.47, 0, rz=180), T(-1.25, -1.47, 0, rz=180), T(-0.6, -1.47, 0, rz=180), T(2.1, -1.47, 0, rz=180), T(-2.17, 1.1, 0, rz=90)]
    tops = [V(L['rack'] + (2.0,))]
    for i, RMx in enumerate(racks):
        r, mpx = place('T2_PRP_Rack12', mon, RMx, age=2); tops.append(RMx @ V((0, 0, 2.0)))
        for k, o in mpx.items():
            if k.startswith('Rack_Strip'):
                live = random.random() < 0.8
                o['glow'] = random.choice((1.2, 2.0, 3.2)) if live else 0.15
                o['tint'] = hexc('#3CFF8A')[:3] if random.random() < 0.72 else (hexc(II['cyan'])[:3] if random.random() < 0.7 else hexc('#FF2A1E')[:3])
    TZ = 2.36
    for i, x in enumerate((-1.94, -0.97, 0.0, 0.97, 1.94)): place_obj('Mon_Tray', mon, T(x, -1.47, TZ), 'T3_Tray_S%d' % (i + 1))
    for i, y in enumerate((-0.92, 0.05, 1.02)): place_obj('Mon_Tray', mon, T(-2.17, y, TZ, rz=90), 'T3_Tray_W%d' % (i + 1))
    for i, y in enumerate((-0.92, 0.0)): place_obj('Mon_Tray', mon, T(1.55, y, TZ, rz=90), 'T3_Tray_X%d' % (i + 1))
    b = B('T3_TrayHangers', 1.0)
    for (x, y) in [(x, -1.47) for x in (-2.3, -1.45, -0.5, 0.5, 1.45, 2.3)] + [(-2.17, y) for y in (-0.5, 0.5, 1.45)] + [(1.55, y) for y in (-0.5, 0.45)]:
        for s in (-0.1, 0.1): b.box(0.006, 0.006, 2.8 - TZ, G('Steel'), T(x + (s if y != -1.47 else 0), y + (s if y == -1.47 else 0), (2.8 + TZ) / 2))
    b.done(mon, wn=False)
    for i, tp in enumerate(tops):   # every rack feeds the tray
        west = abs(tp.x + 2.17) < 0.1
        for k in range(3):
            o = V((0, (k - 1) * 0.12, 0)) if west else V(((k - 1) * 0.12, 0, 0))
            end = V((-2.17, tp.y + o.y, TZ + 0.02)) if west else V((tp.x + o.x, -1.47, TZ + 0.02))
            run('T3_Drop_%d_%d' % (i, k), mon, [tp + o + V((0, 0, -0.02)), tp + o + V((0.03, 0.03, 0.18)), end], (0.008, 0.006, 0.01)[k], ('Cable', 'CableGrey', 'CableTeal')[k], 0.06)
    hub = V((1.55, 0.42, TZ))
    plist = [('Lamp', PM @ V((-0.10, 0.14, 0.035)), 0.25, 'CableGrey'), ('Laptop', M @ V((-0.12, 0.012, -0.008)), 0.3, 'Cable'),
             ('Drum', V((0.3, ay, 2.74)), 0.12, 'CableTeal'), ('Sill', V((1.9, 1.62, 0.97)), 0.35, 'CableGrey'), ('Banner', V((2.40, ay + 0.78, 2.03)), 0.1, 'CableTeal')]
    for n, p, sag, m in plist: run('T3_Wire_' + n, mon, hang(hub + V((random.uniform(-.04, .04), 0, 0)), p, sag), 0.0035, m, 0)
    run('T3_Wire_SillPots', mon, [V((0.66, 1.63, 0.955)), V((1.0, 1.655, 0.955)), V((1.5, 1.65, 0.955)), V((1.9, 1.62, 0.97))], 0.003, 'CableGrey', 0.03)
    run('T3_Wire_YourChair', mon, [V((1.40, -0.84, 0.475)), V((1.52, -0.98, 0.46)), V((1.56, -1.03, 0.02)), V((1.75, -1.2, 0.012)), V((2.0, -1.2, 0.012)), V((2.1, -1.25, 0.1))], 0.0035, 'CableTeal', 0.04)
    run('T3_Wire_LitTile', mon, [V((0.3, -0.32, 0.004)), V((0.2, -0.7, 0.01)), V((-0.3, -1.0, 0.012)), V((-0.6, -1.2, 0.012)), V((-0.6, -1.25, 0.1))], 0.005, 'Cable', 0.05)
    run('T3_Wire_Table', mon, [M @ V((0.12, 0.012, -0.008)), V((2.36, ay - 0.2, th - 0.01)), V((2.38, ay - 0.3, 0.02)), V((2.3, -1.0, 0.012)), V((2.15, -1.2, 0.012)), V((2.12, -1.25, 0.1))], 0.005, 'CableGrey', 0.05)
    for i in range(4):
        y0 = -0.9 + i * 0.07
        run('T3_Trunk_%d' % (i + 1), mon, [V((-2.0, 0.8, 0.1)), V((-1.9, 0.6, 0.012 + i * 0.004)), V((-1.7, y0 + 0.4, 0.012)), V((-1.5 + i * 0.1, y0, 0.012)), V((-1.25 + i * 0.2, -1.18, 0.012)), V((-1.25 + i * 0.2, -1.25, 0.1))],
            (0.009, 0.006, 0.007, 0.005)[i], ('Cable', 'CableGrey', 'Cable', 'CableTeal')[i], 0.08)
    head = V((rb.x, ay, rb.z + 0.44))
    cams = [(2.28, -1.6, 2.6), (2.28, 1.58, 2.6), (-2.28, 1.58, 2.6), (-0.2, -1.62, 2.55), (-2.38, -0.3, 2.3)]
    for i, p in enumerate(cams):
        place_obj('Mon_CCTV', mon, look_at(p, head), 'T3_CCTV_%d' % (i + 1))
        c = camera('T3_CAM_CCTV_%d' % (i + 1), sub['Cameras'], V(p) + (head - V(p)).normalized() * 0.12, head, lens=16, clip=(0.02, 50)); c['note'] = 'feed for the monitor wall'
    place_obj('Mon_JunctionBox', mon, T(-2.415, -1.05, 1.25, rz=90), 'T3_Junction_W'); place_obj('Mon_JunctionBox', mon, T(0.22, 1.715, 0.45), 'T3_Junction_N')
    place_obj('Mon_JunctionBox', mon, T(2.415, -0.95, 1.25, rz=-90), 'T3_Junction_E')
    b = B('T3_DoorSensor', cm); b.soap(9, 3, 4, 0.5, 1, mat=G('WhitePlastic'), M=T(-241, -30, 211)); b.box(0.8, 0.3, 0.8, G('LedRed'), T(-239.4, -30, 211)); b.done(mon)
    ws, wmp = place('T2_PRP_WallScreen', mon, T(-1.2, 1.70, 1.5), age=2); wmp['WallScreen']['on'] = 0.0
    for i in range(4):   # monitor wall: four feeds of the room
        fx = -1.2 + (i % 2 - 0.5) * 0.97; fz = 1.5 + (0.5 - i // 2) * 0.545
        b = B('T3_Feed_%d' % (i + 1), 1.0); b.plane(0.94, 0.52, 1, 1, G('Feed'), T(0, 0, 0, rx=90)); f = b.done(mon, wn=False); f.matrix_basis = T(fx, 1.681, fz); f['feed'] = i + 1
        lines(SG, 'T3_UI_Feed%d' % (i + 1), ['CAM 0%d  %s' % (i + 1, ('DESK', 'SILL', 'DOOR', 'HAND')[i])], 0.045, T(fx - 0.44, 1.679, fz + 0.215, rx=90), mat='FeedText')
        lines(SG, 'T3_UI_Rec%d' % (i + 1), ['REC  DAY 1204'], 0.04, T(fx + 0.05, 1.679, fz - 0.215, rx=90), mat='LedRed')
    for i, (x, z) in enumerate(((-1.75, 0.0), (-1.35, 0.0), (-1.55, 0.29))):
        place_obj('Mon_Monitor', mon, T(x, 1.52, z, rz=(8, -8, 0)[i]), 'T3_Monitor_%d' % (i + 1))['feed'] = (5, 1, 4)[i]
    for i, (p, tg, k) in enumerate((((-1.25, -1.05, 1.1), (-1.25, 0.5, 0.8), '#3CFF8A'), ((-1.85, 0.9, 1.1), (0, 0.6, 0.8), II['cyan']), ((2.1, -1.1, 1.1), (1.6, 0, 0.8), '#3CFF8A'))):
        g = light('T3_LGT_RackGlow_%d' % (i + 1), sub['Lights'], 'AREA', 2.2, look_at(p, tg), color=hexc(k), size=0.9); g['spec'] = 'practical: the standby glow of the racks'

    # ---- cameras
    S0 = V((rb.x + 0.075, ay, 0.81)); dirv = V((-math.sqrt(5.2 ** 2 - 0.69 ** 2), 0, 0.69)).normalized()
    pb = camera('T3_CAM_PullBack', sub['Cameras'], S0, scr, lens=50, fstop=2.8, clip=(0.01, 100)); pb.matrix_basis = Mx.Translation(S0)
    k = pb.constraints.new('TRACK_TO'); k.target = foc; k.track_axis = 'TRACK_NEGATIVE_Z'; k.up_axis = 'UP_Y'
    pb.data.dof.focus_object = foc; pb['note'] = 'one pull-back, 5.2 m, 50 mm f/2.8, focus stays on the laptop; frames = 24 fps film time'
    names = ['Pickup', 'Verse 1', 'Verse 2', 'Chorus 1', 'Guitar', 'Bridge', 'Pivot', 'Out', 'End']
    for (ts, dm), n in zip(SPEC['t3_pullback']['keys_s_m'], names):
        fr = 1 + round(ts * 24); pb.location = S0 + dirv * dm; pb.keyframe_insert('location', frame=fr)
        sc.timeline_markers.new(n, frame=fr)
    sc.frame_start = 1; sc.frame_end = 1 + round(SPEC['t3_pullback']['keys_s_m'][-1][0] * 24); pb.location = S0
    ct = cam(sc, sub, 'T3_CAM_Typing', (2.32, -0.52, 0.93), head + V((0.12, -0.04, -0.07)), 50, 2.0, '', 'the slit of light: it types with one finger')
    cam(sc, sub, 'T3_CAM_Monitored', (-1.45, 0.95, 2.22), (1.1, -0.45, 0.55), 18, 5.6, '', 'the kind room, wired and watched')
    cam(sc, sub, 'T3_CAM_Servers', (-0.85, 0.75, 0.38), (0.75, -1.1, 0.95), 22, 2.8, '', 'racks, trunks, its back to the door')
    cam(sc, sub, 'T3_CAM_Sill', (0.42, 0.72, 1.22), (1.3, 1.58, 1.07), 50, 2.8, '', 'five white flowers, grown for you')
    cam(sc, sub, 'T3_CAM_Handle', (-3.42, 0.52, 1.18), lever + V((0.0, 0.05, 0.02)), 50, 2.8, '', 'a hand on the handle; it does not turn')
    sc.camera = pb; apply_state(sc, '')
    sc['shots'] = 'T3_CAM_PullBack is the film (frames 1..%d, markers per section); the others are stills' % sc.frame_end
    print('STAGE T3 objects', len(sc.collection.all_objects))


for s in ('T1_Classroom', 'T2_OpsRoom', 'T3_Aftermath'):
    if s in bpy.data.scenes: raise SystemExit('stage already built: rebuild from run_all.sh')
for fn in (track1, track2, track3): fn()
save()
