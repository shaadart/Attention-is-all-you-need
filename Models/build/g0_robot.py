"""T0_CHR_Robot: the hybrid of Tab 3. Faces -Y, its right is -X. Pivot = seat contact. All inputs in cm."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import mats
G = mats.get

init()
AID = 'T0_CHR_Robot'
col, root = asset(AID)


def c(*a): return tuple(x * cm for x in a)


AX = 12.3   # arm centreline |x|
FWD = (0, -1, 0)
bones = [
    ('root', c(0, 0, 0), c(0, 0, 6), None, FWD),
    ('torso', c(0, 0, 6), c(0, 0, 32), 'root', FWD),
    ('neck', c(0, 0, 32), c(0, 0, 35), 'torso', FWD),
    ('chest_door', c(0, -6.8, 27.5), c(0, -6.8, 9.5), 'torso', FWD),
    ('shoulder.R', c(-AX, 0, 28.5), c(-AX, 0, 13.5), 'torso', FWD),
    ('elbow.R', c(-AX, 0, 13.5), c(-AX, 0, 5.5), 'shoulder.R', FWD),
    ('forearm_twist.R', c(-AX, 0, 5.5), c(-AX, 0, -2.5), 'elbow.R', FWD),
    ('wrist.R', c(-AX, 0, -2.5), c(-AX, 0, -13), 'forearm_twist.R', (1, 0, 0)),
    ('shoulder.L', c(AX, 0, 28.5), c(AX, 0, 13.5), 'torso', FWD),
    ('elbow.L', c(AX, 0, 13.5), c(AX, 0, -2.5), 'shoulder.L', FWD),
    ('wrist.L', c(AX, 0, -2.5), c(AX, 0, -7.5), 'elbow.L', (-1, 0, 0)),
    ('mitt_curl.L', c(AX, 0, -7.5), c(AX, 0, -12), 'wrist.L', (-1, 0, 0)),
]
FX = -AX - 0.2
FING = {'index': -2.8, 'middle': 0.0, 'ring': 2.8}
for n, y in FING.items():
    bones += [(n + '.01.R', c(FX, y, -13), c(FX, y, -17.5), 'wrist.R', (1, 0, 0)),
              (n + '.02.R', c(FX, y, -17.5), c(FX, y, -21), n + '.01.R', (1, 0, 0))]
TB = V((-AX + 0.3, -4.3, -8.5)); TD = V((0.28, -0.5, -0.82)).normalized()
bones += [('thumb.01.R', c(*TB), c(*(TB + TD * 4.5)), 'wrist.R', (1, 0, 0.3)),
          ('thumb.02.R', c(*(TB + TD * 4.5)), c(*(TB + TD * 8)), 'thumb.01.R', (1, 0, 0.3))]
arm = armature('Robot_Rig', col, bones, root)
assert len(arm.data.bones) == 20
L = SPEC['robot']['limits_deg']
limit(arm, 'torso')
limit(arm, 'neck', x=L['neck']['pitch'], z=L['neck']['roll'])
limit(arm, 'chest_door', x=L['chest_door'])
limit(arm, 'shoulder.R', x=L['shoulder']['pitch'], z=(-L['shoulder']['spread'][1], 0))
limit(arm, 'shoulder.L', x=L['shoulder']['pitch'], z=L['shoulder']['spread'])
for s in 'RL': limit(arm, 'elbow.' + s, x=L['elbow'])
limit(arm, 'forearm_twist.R', y=L['forearm_twist.R'])
for s in 'RL': limit(arm, 'wrist.' + s, x=L['wrist'])
for n in list(FING) + ['thumb']:
    for i in '12': limit(arm, '%s.0%s.R' % (n, i), x=(0, 90))
limit(arm, 'mitt_curl.L', x=(0, 70))


def part(b, bone, **props):
    o = b.done(col, **props); bone_parent(o, arm, bone); return o


def racetrack(a, r, n=8):
    return [(a + r * sin(pi * i / n), -r * cos(pi * i / n)) for i in range(n + 1)] + \
           [(-a - r * sin(pi * i / n), r * cos(pi * i / n)) for i in range(n + 1)]


# ---- head: moulded ply shell, the light slit is the only face
HZ = 43; SZ = 1.0
b = B('Robot_Head', cm)
f = b.soap(20, 14, 16, (3.4, 3.4, 2.4), 3, xs=(-4.5, 4.5), zs=(SZ - 0.6, SZ + 0.6), mat=G('Ply'), M=T(0, 0, HZ))
b.recess(b.pick(f, lambda p, n: n.y < -0.9 and abs(p.x) < 4.5 and abs(p.z - HZ - SZ) < 0.6), 2.4, G('Rubber'))
b.tube([(x, -7.03, HZ + SZ + z) for x, z in racetrack(3.75, 0.95)], 0.22, 6, mat=G('Rubber'), closed=True, up=(0, -1, 0))
for sx in (-1, 1):   # brass pivot bolts where ears would be
    b.cyl(0.9, 0.35, 12, 0.12, G('Brass'), T(sx * 10.0, 0, HZ - 1, ry=sx * 90))
part(b, 'neck')

b = B('Robot_Cursor', cm)   # the light in the slot: 8.6 x 0.5 bar, shape keys give it expression
b.plane(8.6, 0.5, 16, 2, G('Cursor'), T(0, -5.9, HZ + SZ, rx=90))
cur = part(b, 'neck', wn=False); cur['on'] = 1.0
cur.shape_key_add(name='Basis', from_mix=False)
base = [v.co.copy() for v in cur.data.vertices]; z0 = (HZ + SZ) * cm
KEYS = {'point': lambda p: V((p.x * 0.14, p.y, z0 + (p.z - z0) * 2.2)),      # a single cursor block
        'wide': lambda p: V((p.x, p.y, z0 + (p.z - z0) * 2.2)),              # attending
        'squint': lambda p: V((p.x, p.y, z0 + (p.z - z0) * 0.3)),
        'soft': lambda p: V((p.x, p.y, p.z - 0.0032 * (p.x / 0.043) ** 2)),   # ends fall: tender
        'lift': lambda p: V((p.x, p.y, p.z + 0.0032 * (p.x / 0.043) ** 2)),   # ends rise: glad
        'tilt': lambda p: V((p.x, p.y, p.z + 0.0030 * (p.x / 0.043))),        # the question
        'gaze_L': lambda p: V((p.x + 0.032, p.y, p.z)), 'gaze_R': lambda p: V((p.x - 0.032, p.y, p.z))}
for k, fn in KEYS.items():
    sk = cur.shape_key_add(name=k, from_mix=False); sk.value = 0.0
    for i, p in enumerate(base): sk.data[i].co = fn(p)
gz = light('Robot_Gaze_LGT', col, 'SPOT', 4.0, look_at(c(0, -6.0, HZ + SZ), c(0, -60, HZ + SZ - 6)), color=hexc(MS['cursor']['hex']),
           size=0.004, spot=42, blend=0.6)
bone_parent(gz, arm, 'neck')

b = B('Robot_Neck', cm)   # rubber bellows
b.lathe([(0, 0), (2.5, 0), (2.5, 0.3), (1.9, 0.75), (2.5, 1.2), (1.9, 1.65), (2.5, 2.1), (1.9, 2.55), (2.3, 3.0), (0, 3.0)], 16, G('Rubber'), T(0, 0, 32))
part(b, 'neck')

# ---- torso: door pocket in front (seam glows), louvred vents and hand-hold behind
TZ = 19; DZ0, DZ1 = -9.5, 8.5
b = B('Robot_Torso', cm)
f = b.soap(22, 14, 26, (2.5, 2.5, 1.8), 3, xs=(-8.3, 8.3, -4.5, 4.5, -3.75, 3.75), zs=(DZ0 - 0.3, DZ1 + 0.3, 7.2, 10.2, -9.0, 0.9),
           mat=G('Ply'), M=T(0, 0, TZ))
b.recess(b.pick(f, lambda p, n: n.y < -0.9 and abs(p.x) < 8.3 and DZ0 - 0.3 < p.z - TZ < DZ1 + 0.3), 0.5, G('Seams'))
b.recess(b.pick(f, lambda p, n: n.y > 0.9 and abs(p.x) < 3.75 and 7.2 < p.z - TZ < 10.2), 4.2, G('Ply'))
b.recess(b.pick(f, lambda p, n: n.y > 0.9 and abs(p.x) < 4.5 and -9.0 < p.z - TZ < 0.9), 1.3, G('Black'))


def msk(p, n):
    z = p.z - TZ; r = 0.0
    if n.y < -0.5:
        if abs(p.x) <= 8.31 and DZ0 - 0.31 <= z <= DZ1 + 0.31: d = min(abs(abs(p.x) - 8.3), abs(z - DZ0 + 0.3), abs(z - DZ1 - 0.3))
        else: d = math.hypot(max(abs(p.x) - 8.3, 0), max(z - DZ1 - 0.3, DZ0 - 0.3 - z, 0))
        r = max(0.0, 1 - d / 2.4) * (1.5 if z > DZ1 else 1.0)
    if n.y > 0.5 and 0.8 < z < 7.0 and abs(p.x) < 6.5: r = 0.85 * (1 - (z - 0.8) / 7.5)
    return (min(r, 1.0), 0, 0, 1)


b.paint_fn(msk)
b.tube([(x, 7.03, TZ + 8.7 + z) for x, z in racetrack(3.0, 1.5)], 0.3, 6, mat=G('Rubber'), closed=True, up=(0, 1, 0))
for i in range(13):   # 13 louvres leave the 12 vent slots of 8 x 0.4
    b.box(8.9, 1.1, 0.36, G('Pressed'), T(0, 6.35, TZ - 8.8 + i * 0.79, rx=-28))
b.lathe([(0.9, 0), (1.1, 0.15), (1.1, 0.5), (0.55, 0.5), (0.55, 0.1), (0, 0.1)], 12, G('Rubber'), T(6.5, 6.95, TZ - 11.3, rx=-90))  # cable socket
part(b, 'torso')

b = B('Robot_ChestDoor', cm)
b.soap(16, 0.6, 18, 0.22, 2, mat=G('Ply'), M=T(0, -6.8, TZ + (DZ0 + DZ1) / 2))
b.cyl(0.32, 15.2, 10, 0.08, G('Brass'), T(-7.6, -7.15, TZ + DZ1 - 0.05, ry=90))       # piano hinge on the top edge
for x in (-6.9, 6.9):
    for z in (DZ0 + 1.1, DZ1 - 1.6):
        b.cyl(0.28, 0.12, 8, 0.05, G('Brass'), T(x, -7.1, TZ + z, rx=90))
b.soap(2.6, 0.25, 1.5, 0.08, 1, mat=G('Brass'), M=T(0, -7.2, TZ + DZ0 + 0.3))             # latch plate
b.tube([(-0.7, -7.3, TZ + DZ0 + 0.5), (-0.7, -7.75, TZ + DZ0 + 0.5), (0.7, -7.75, TZ + DZ0 + 0.5), (0.7, -7.3, TZ + DZ0 + 0.5)], 0.11, 6, 0.3, 3,
       mat=G('Steel'))
door = part(b, 'chest_door')

b = B('Robot_BadgeGhost', cm)   # the rectangle the badge kept clean: never ages
b.plane(5, 2, 1, 1, G('Ply'), T(0, -7.105, TZ + DZ0 + 2.6, rx=90))
part(b, 'chest_door', wn=False, age_lock=0)

b = B('Robot_Badge', cm)
b.soap(5, 0.3, 2, 0.12, 2, mat=G('Badge'), M=T(0, -7.3, TZ + DZ0 + 2.6))
b.tube([(0, -7.2, TZ + DZ0 + 1.6), (0, -7.6, TZ + DZ0 + 1.1), (0, -7.6, TZ + DZ0 + 0.5)], 0.07, 6, 0.2, 3, mat=G('Steel'))
badge = part(b, 'chest_door', variant='badge')
t = text('Robot_BadgeText', SPEC['materials']['badge']['text'], 0.0078, col, G('BadgeText'), variant='badge', res=1)
t.matrix_world = Mx(); bone_parent(t, arm, 'chest_door')
t.matrix_basis = T(0, -7.46 * cm, (TZ + DZ0 + 2.6) * cm, rx=90)

b = B('Robot_ShoulderStar', cm)   # gold star, left shoulder
vs = [(0, 0, 0)] + [((1.0 if i % 2 == 0 else 0.42) * sin(pi * i / 5), (1.0 if i % 2 == 0 else 0.42) * cos(pi * i / 5), 0) for i in range(10)]
b._add(vs, [(0, 1 + i, 1 + (i + 1) % 10) for i in range(10)], G('Foil'), T(7.6, -2.5, 32.03, rz=18), smooth=False, recalc=False)
part(b, 'torso', wn=False, variant='star')

# ---- pelvis and sled legs
b = B('Robot_Pelvis', cm)
b.soap(18, 12, 6, 0.9, 1, mat=G('Pressed'), M=T(0, 0, 3))
for sx in (-1, 1):
    x = sx * 5.6
    b.tube([(x, -4, 1.6), (x, -25.75, 1.6), (x, -25.75, -25.75), (x, -11.75, -25.75)], 1.25, 8, 4.2, 6, caps=(0, 1), mat=G('Enamel'))
    b.cyl(1.45, 2.4, 10, 0.3, G('Rubber'), T(x, -11.0, -25.75, rx=90))      # ferrule on the runner end
    b.cyl(1.55, 0.5, 10, 0.1, G('Rubber'), T(x, -6.0, 1.6, rx=90))          # grommet at the pelvis
part(b, 'torso')

# ---- arms
for s, sx in (('R', -1), ('L', 1)):
    x = sx * AX
    b = B('Robot_ArmUpper.' + s, cm)
    b.cyl(1.0, 1.4, 10, 0.1, G('Steel'), T(sx * 10.9, 0, 28.5, ry=sx * 90))
    b.sphere(1.75, 12, 6, G('Rubber'), T(x, 0, 28.5))
    b.tube([(x, 0, 27.5), (x, 0, 14.5)], 1.1, 10, caps=(0, 0), mat=G('Enamel'))
    part(b, 'shoulder.' + s, nodim=1)
    b = B('Robot_Forearm.' + s, cm)
    b.sphere(1.6, 12, 6, G('Rubber'), T(x, 0, 13.5))
    zend = 5.5 if s == 'R' else -1.6
    b.tube([(x, 0, 12.5), (x, 0, zend)], 1.1, 10, caps=(0, 1), mat=G('Enamel'))
    part(b, 'elbow.' + s, nodim=1)
b = B('Robot_ForearmTwist.R', cm)
b.cyl(1.3, 0.8, 12, 0.15, G('Steel'), T(-AX, 0, 4.9))
b.tube([(-AX, 0, 5.0), (-AX, 0, -1.6)], 1.1, 10, caps=(1, 1), mat=G('Enamel'))
part(b, 'forearm_twist.R', nodim=1)

# ---- right hand: adult scale, gum palm, 27 beads
b = B('Robot_Palm.R', cm)
b.lathe([(0, 0), (1.5, 0), (1.5, 0.25), (1.05, 0.6), (1.5, 0.95), (1.2, 1.3), (0, 1.3)], 12, G('Rubber'), T(-AX, 0, -3.6))   # wrist bellows
b.soap(0.9, 9, 9.5, 0.3, 2, mat=G('Steel'), M=T(-AX - 0.65, 0, -8.25))
b.soap(1.3, 8.5, 9.0, (0.5, 0.9, 0.9), 2, mat=G('Palm'), M=T(-AX + 0.45, 0, -8.25))
for i in range(7):   # 7-hole grille (microphone)
    a = 0 if i == 0 else 2 * pi * i / 6; rr = 0 if i == 0 else 0.95
    b.lathe([(0, 0.05), (0.3, 0.05), (0.3, 0)], 6, G('Black'), T(-AX + 1.08, rr * cos(a), -7.6 + rr * sin(a), ry=90))
for y in FING.values():
    b.cyl(0.7, 0.9, 10, 0.12, G('Steel'), T(FX, y, -13.4))
b.sphere(0.85, 10, 5, G('Steel'), T(*TB))
part(b, 'wrist.R', nodim=1)

bead_me = None
BH = 0.82


def bead(name, pos, bone, k):
    global bead_me
    if bead_me is None:
        bb = B('Robot_Bead', cm)
        bb.lathe([(0.25, -BH / 2), (0.52, -BH / 2 + 0.06), (0.7, 0), (0.52, BH / 2 - 0.06), (0.25, BH / 2)], 9, G('Beads'))
        o = bb.done(col, wn=False); bead_me = o.data
    else:
        o = bpy.data.objects.new(name, bead_me); col.objects.link(o)
    o.name = name; o['nodim'] = 1; o.matrix_basis = Mx()
    bone_parent(o, arm, bone)
    return o


def digit(name, p0, d, nb, mat_tip):
    """rod + knuckle + ferrule per segment; beads slide along the rod with the curl (driver)."""
    d = V(d).normalized(); q = V((0, 0, -1)).rotation_difference(d).to_matrix().to_4x4()
    p0 = V(p0); p1 = p0 + d * 4.5; p2 = p1 + d * 3.5
    for seg, (a, e, bn) in enumerate(((p0, p1, name + '.01.R'), (p1, p2, name + '.02.R'))):
        b = B('Robot_%s.0%d.R' % (name.capitalize(), seg + 1), cm)
        b.tube([a, e], 0.4, 8, caps=(1, 1), mat=G('Steel'))
        b.sphere(0.55, 8, 4, G('Steel'), Mx.Translation(a))
        if seg == 1:
            b.lathe([(0, -1.15), (0.55, -1.1), (0.8, -0.8), (0.8, -0.1), (0.62, 0.0), (0.4, 0.0)], 12, G(mat_tip), Mx.Translation(e) @ q @ T(0, 0, 0.9))
        part(b, bn, nodim=1)
        n = nb[seg]; span = 4.5 - 0.6 if seg == 0 else 3.5 - 1.45
        for i in range(n):
            t = 0.55 + BH / 2 + i * (span - BH) / max(n - 1, 1) if seg == 0 else 0.5 + BH / 2 + i * (span - BH) / max(n - 1, 1)
            o = bead('Robot_Bead_%s_%d%d' % (name, seg + 1, i + 1), None, bn, 0)
            o.matrix_basis = Mx.Translation((a + d * t) * cm) @ q
            gap = (n - 1 - i) * 0.0009
            for ax in range(3):
                if abs(d[ax]) > 1e-4:
                    driver(o, 'location', '%.6f+%.6f*max(r,0)' % ((a + d * t)[ax] * cm, d[ax] * gap / 1.5708),
                           {'r': (arm, 'pose.bones["%s"].rotation_euler[0]' % bn)}, ax)


for n, y in FING.items():
    digit(n, (FX, y, -13), (0, 0, -1), (4, 3), 'RubberIndex' if n == 'index' else 'Rubber')
digit('thumb', TB, TD, (3, 3), 'Rubber')
assert sum(1 for o in col.objects if o.name.startswith('Robot_Bead')) == 27

# ---- left hand: a single mitt
b = B('Robot_Mitt.L', cm)
b.lathe([(0, 0), (1.5, 0), (1.5, 0.25), (1.05, 0.6), (1.4, 0.95), (0, 0.95)], 12, G('Rubber'), T(AX, 0, -3.0))
b.soap(3, 6, 4.9, (1.2, 1.4, 0.9), 2, mat=G('Ply'), M=T(AX, 0, -5.3))
part(b, 'wrist.L', nodim=1)
b = B('Robot_MittTip.L', cm)
b.soap(3, 6, 4.4, (1.3, 2.2, 1.9), 2, mat=G('Ply'), M=T(AX, 0, -9.8))
b.soap(0.5, 4.6, 3.4, 0.24, 2, mat=G('Rubber'), M=T(AX - 1.45, 0, -9.7))
part(b, 'mitt_curl.L', nodim=1)

for o in col.objects:
    if o.type == 'MESH' and 'age' not in o: o['age'] = 0
    if o.type == 'MESH': o['heat'] = 0.0

# ---- test poses: 1 rest, 20 the wait (tilt + palm up), 40 holding (35 %), 60 closed, door open
P0 = {b.name: (0, 0, 0) for b in arm.pose.bones}
WAIT = dict(P0, **{'neck': (5, 0, 15), 'shoulder.R': (22, 0, -6), 'elbow.R': (72, 0, 0), 'forearm_twist.R': (0, 80, 0), 'wrist.R': (-8, 0, 0),
                   'shoulder.L': (6, 0, 4), 'elbow.L': (30, 0, 0), 'mitt_curl.L': (15, 0, 0)})
for n in list(FING) + ['thumb']:
    WAIT[n + '.01.R'] = (10, 0, 0); WAIT[n + '.02.R'] = (8, 0, 0)
HOLD = dict(WAIT); CLOSED = dict(WAIT, chest_door=(75, 0, 0), neck=(12, 0, 0))
for n in list(FING) + ['thumb']:
    HOLD[n + '.01.R'] = (31, 0, 0); HOLD[n + '.02.R'] = (31, 0, 0)
    CLOSED[n + '.01.R'] = (88, 0, 0); CLOSED[n + '.02.R'] = (85, 0, 0)
for fr, p in ((1, P0), (20, WAIT), (40, HOLD), (60, CLOSED)): pose(arm, p, fr)
kb = cur.data.shape_keys.key_blocks
for fr, vals in ((1, {}), (20, {'tilt': 0.8, 'wide': 0.35}), (40, {'point': 1.0, 'gaze_R': 0.6}), (60, {'squint': 1.0, 'soft': 0.7})):
    for k in KEYS:
        kb[k].value = vals.get(k, 0.0); kb[k].keyframe_insert('value', frame=fr)
arm['poses'] = '1 rest | 20 the wait | 40 flower hold 35% | 60 closed + chest door 75'

bpy.context.scene.frame_set(1)
uv_asset(AID, ('UV_Shell', 'UV_Wear'))
bay(AID, az=-32, el=10)
print('ROBOT tris', tris_of(asset_meshes(AID)), sorted(((tris_of([o]), o.name) for o in asset_meshes(AID)), reverse=True)[:14])
save()
