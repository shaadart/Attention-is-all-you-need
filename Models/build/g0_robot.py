"""T0_CHR_Robot: UNIT 4417 — Clean-Room Telemetry Rig (Hero D: #05 Pale-Grey Junction Box + Red Face Lock + Camera Eye x #06 Abstract Orthopedic Lab Body).
Faces -Y, its right is -X. Pivot = seat contact (z=0). All inputs in cm."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from lib import _fillet
import mats
G = mats.get

init()
AID = 'T0_CHR_Robot'
col, root = asset(AID)


def c(*a): return tuple(x * cm for x in a)


AX = 12.3   # arm centreline |x| (exact match for Track I/II/III reach kinematics)
FWD = (0, -1, 0)
bones = [
    ('root', c(0, 0, 0), c(0, 0, 6), None, FWD),
    ('torso', c(0, 0, 6), c(0, 0, 32), 'root', FWD),
    ('neck', c(0, 0, 32), c(0, 0, 35.5), 'torso', FWD),
    ('chest_door', c(0, -5.0, 27.0), c(0, -5.0, 11.2), 'torso', FWD),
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


def cyl_between(b, p0, p1, r, seg=10, bevel=0.06, mat=None):
    """Cylinder aligned from p0 to p1 in cm."""
    v0, v1 = V(p0), V(p1); dv = v1 - v0; ln = dv.length
    if ln < 1e-4: return
    q = V((0, 0, 1)).rotation_difference(dv.normalized()).to_matrix().to_4x4()
    b.cyl(r, ln, seg, min(bevel, r * 0.4, ln * 0.2), mat, Mx.Translation(v0) @ q)


def strut_between(b, p0, p1, w, d, mat=None):
    """Chamfered rectangular machined strut aligned from p0 to p1 in cm."""
    v0, v1 = V(p0), V(p1); dv = v1 - v0; ln = dv.length
    if ln < 1e-4: return
    mid = (v0 + v1) * 0.5
    q = V((0, 0, 1)).rotation_difference(dv.normalized()).to_matrix().to_4x4()
    b.soap(w, d, ln, min(w, d) * 0.18, 1, mat=mat, M=Mx.Translation(mid) @ q)


def conduit(b, pts, r=0.48, seg=8, rings=9, mat=None):
    """Dark corrugated flexible cable conduit along a polyline."""
    P = _fillet(pts, 1.2, 3)
    b.tube(P, r * 0.78, seg, 0, 1, mat=mat)
    lens = [0.0]
    for a, e in zip(P, P[1:]): lens.append(lens[-1] + (e - a).length)
    tot = lens[-1]
    if tot < 1e-3: return
    for k in range(1, rings):
        s = tot * k / rings
        for i in range(len(P) - 1):
            if lens[i] <= s <= lens[i + 1]:
                t = (s - lens[i]) / max(lens[i + 1] - lens[i], 1e-5)
                pt = P[i].lerp(P[i + 1], t)
                dv = (P[i + 1] - P[i]).normalized()
                q = V((0, 0, 1)).rotation_difference(dv).to_matrix().to_4x4()
                b.cyl(r, 0.26, seg, 0.07, mat, Mx.Translation(pt - dv * 0.13) @ q)
                break


# ========================================================================
# 1. HEAD: Hero D Clean Matte Pale-Grey Aluminum NEMA Junction Box
#          + Prominent Red Anodized Face Lock + Razor-Sharp Dark Camera Eye
# ========================================================================
HZ = 43.4                           # preserves Track III pullback camera height (z=43.8 cm)
HY = 1.8                            # centers NEMA box over dorsal spine & clears T3_CAM_PullBack f1 under +6 deg pitch
CX_CAM, CZ_CAM = 1.8, HZ + 0.5      # dark recessed Leica/C-mount camera eye tightly beside red lock
CX_CUR, CZ_CUR = -3.8, HZ - 3.6     # subtle low-profile optical status/gaze slit keeping deadpan negative space!

b = B('Robot_Head', cm)
# Crisp machined pale-grey aluminum NEMA junction box + weatherproof gasket + flanged front lid
b.soap(16.0, 9.4, 14.4, 0.42, 2, mat=G('JunctionBox'), M=T(0, 0.6, HZ))
b.soap(16.3, 0.40, 14.7, 0.18, 1, mat=G('Rubber'), M=T(0, -4.25, HZ))
# NOTE: soap() xs/zs are in LOCAL coordinates relative to M!
lid = b.soap(16.8, 1.9, 15.2, 0.36, 2,
             xs=(CX_CUR - 2.3, CX_CUR + 2.3),
             zs=(CZ_CUR - HZ - 0.45, CZ_CUR - HZ + 0.45),
             mat=G('JunctionBox'), M=T(0, -5.35, HZ))
# Subtle clean horizontal recessed gaze/rangefinder window (leaves vast eerie deadpan space on left!)
b.recess(b.pick(lid, lambda p, n: n.y < -0.9 and CX_CUR - 2.3 < p.x < CX_CUR + 2.3 and abs(p.z - CZ_CUR) < 0.45), 1.1, G('Black'))
b.soap(5.1, 0.20, 1.35, 0.08, 1, mat=G('MachAlum'), M=T(CX_CUR, -6.32, CZ_CUR))
b.soap(4.6, 0.26, 0.95, 0.06, 1, mat=G('Black'), M=T(CX_CUR, -6.36, CZ_CUR))

# 4 crisp recessed Allen socket-head corner bolts (iconic #05 / Hero D detail)
for sx in (-1, 1):
    for sz in (-1, 1):
        b.cyl(0.60, 0.14, 10, 0.04, G('Steel'), T(sx * 7.1, -6.30, HZ + sz * 6.25, rx=90))
        b.cyl(0.40, 0.26, 10, 0.04, G('MachAlum'), T(sx * 7.1, -6.34, HZ + sz * 6.25, rx=90))
        b.cyl(0.20, 0.30, 6, 0.02, G('Black'), T(sx * 7.1, -6.38, HZ + sz * 6.25, rx=90))

# Stamped circular conduit knockouts on both side walls (#05 industrial DNA)
for sx in (-1, 1):
    for kz in (HZ + 2.6, HZ - 2.6):
        b.cyl(1.52, 0.14, 12, 0.05, G('Steel'), T(sx * 8.02, 0.7, kz, ry=sx * 90))
        b.cyl(1.26, 0.18, 12, 0.04, G('JunctionBox'), T(sx * 8.04, 0.7, kz, ry=sx * 90))
        b.cyl(0.86, 0.22, 10, 0.04, G('Steel'), T(sx * 8.06, 0.7, kz, ry=sx * 90))

# Rear head service details (visible during Track III's entire 2-minute pullback!)
b.soap(8.4, 0.30, 4.4, 0.12, 1, mat=G('MachAlum'), M=T(-1.2, 5.35, HZ + 1.4))   # stamped stainless asset spec plate
for sx in (-3.6, 3.6):
    for sz in (-1.6, 1.6):
        b.cyl(0.18, 0.22, 6, 0.03, G('Steel'), T(-1.2 + sx, 5.48, HZ + 1.4 + sz, rx=-90))
for i in range(4):                                                              # subtle rear enclosure vent slots
    b.box(5.8, 0.22, 0.28, G('Black'), T(-1.2, 5.32, HZ - 2.6 - i * 0.85))
b.cyl(0.88, 0.68, 10, 0.08, G('MachAlum'), T(4.2, 5.2, HZ - 3.6, rx=-90))       # machined rear cable gland
b.soap(7.6, 5.8, 0.5, 0.18, 1, mat=G('MachAlum'), M=T(0, 0.2, HZ - 7.3))        # underside gimbal baseplate

# PROMINENT RED ANODIZED FACE LOCK (wrapping +X edge & projecting cleanly onto front face!)
LZ = HZ + 0.1
b.soap(3.1, 0.72, 4.6, 0.16, 1, mat=G('LockRed'), M=T(6.7, -6.50, LZ))          # bold anodized crimson lock housing
b.soap(0.55, 3.8, 2.7, 0.14, 1, mat=G('LockRed'), M=T(8.46, -4.75, LZ))         # side wrap toggle clasp arm
b.cyl(0.32, 3.1, 8, 0.05, G('Steel'), T(8.56, -2.95, LZ - 1.55))                # stainless hinge barrel pin
# Subtle machined dark-steel key-cylinder + vertical keyhole slot inside the red face lock
b.cyl(0.64, 0.22, 12, 0.04, G('Steel'), T(6.7, -6.86, LZ + 0.85, rx=90))
b.box(0.16, 0.28, 0.68, G('Black'), T(6.7, -6.96, LZ + 0.85))                   # keyhole slot
b.soap(2.2, 0.36, 0.65, 0.08, 1, mat=G('Steel'), M=T(6.7, -6.90, LZ - 0.85))    # horizontal locking bolt slide
b.tube([(5.3, -6.55, LZ - 0.55), (4.65, -7.28, LZ - 0.55), (4.65, -7.28, LZ - 1.35), (5.3, -6.55, LZ - 1.35)],
       0.12, 6, 0.18, 2, mat=G('Steel'))                                        # padlock lockout shackle loop

# RAZOR-SHARP RECESSED DARK GLASS CAMERA EYE (tightly adjacent to the red face lock)
b.soap(4.2, 0.34, 4.2, 0.20, 1, mat=G('Steel'), M=T(CX_CAM, -6.38, CZ_CAM))     # dark anodized C-mount flange
for sx in (-1.6, 1.6):
    for sz in (-1.6, 1.6):
        b.cyl(0.18, 0.18, 6, 0.03, G('MachAlum'), T(CX_CAM + sx, -6.54, CZ_CAM + sz, rx=90))
M_CAM = T(CX_CAM, -6.45, CZ_CAM, rx=90)
# Deep dark machined optical barrel with fine ochre index ring and dark recessed chamber
b.lathe([(1.74, 0.0), (1.74, 0.36), (1.60, 0.44), (1.60, 0.94), (1.48, 1.02), (1.48, 1.34),
         (1.28, 1.42), (1.16, 1.42), (1.16, 0.72), (0.0, 0.72)], 18, G('Steel'), M_CAM)
b.lathe([(1.66, 0.48), (1.66, 0.88), (1.59, 0.88), (1.59, 0.48)], 18, G('Rubber'), M_CAM)    # matte black focus ring
b.lathe([(1.53, 1.06), (1.53, 1.22), (1.47, 1.22), (1.47, 1.06)], 18, G('ActOchre'), M_CAM)  # thin ochre index ring
b.cyl(1.12, 0.12, 16, 0.02, G('Black'), T(CX_CAM, -7.08, CZ_CAM, rx=90))                     # jet-black optical chamber
b.sphere(1.08, 16, 8, G('OpticGlass'), T(CX_CAM, -7.36, CZ_CAM) @ Mx.Diagonal((1.0, 0.34, 1.0, 1.0)))  # dark convex glass optic
# Twin subtle jewel micro-LEDs tucked neatly between camera eye and red face lock
b.sphere(0.16, 6, 4, G('LedCyan'), T(4.45, -6.44, HZ + 1.65))
b.sphere(0.16, 6, 4, G('LedAmber'), T(4.45, -6.44, HZ + 0.95))
b.xform(T(0, HY, 0))
part(b, 'neck')

# Removable head safety lockout pin/tag (variant='badge': locked in Track I; removed in Track II/III!)
b = B('Robot_HeadLockPin', cm)
b.tube([(4.65, -7.22, LZ - 0.1), (4.65, -7.22, LZ - 1.9), (5.3, -7.22, LZ - 1.9)], 0.11, 6, 0.18, 2, mat=G('Brass'))
b.soap(0.95, 0.28, 1.35, 0.08, 1, mat=G('LockRed'), M=T(4.65, -7.22, LZ - 2.35))
b.xform(T(0, HY, 0))
part(b, 'neck', variant='badge', nodim=1)

# Slim rear-offset telemetry whip stub on top of head (nodim=1)
b = B('Robot_HeadAntenna', cm)
b.cyl(0.42, 0.50, 6, 0.05, G('Brass'), T(5.8, 2.2 + HY, HZ + 7.2))
b.cyl(0.22, 3.6, 8, 0.07, G('Rubber'), T(5.8, 2.2 + HY, HZ + 7.65))
b.sphere(0.26, 6, 4, G('LockRed'), T(5.8, 2.2 + HY, HZ + 11.25))
part(b, 'neck', nodim=1)

# Robot_Cursor: expressive optical status bar with exact 8 shape keys preserved for g6_stage.py
b = B('Robot_Cursor', cm)
b.plane(4.3, 0.48, 16, 2, G('Cursor'), T(CX_CUR, -6.51 + HY, CZ_CUR, rx=90))
cur = part(b, 'neck', wn=False); cur['on'] = 1.0
cur.shape_key_add(name='Basis', from_mix=False)
base = [v.co.copy() for v in cur.data.vertices]; z0 = CZ_CUR * cm; x0 = CX_CUR * cm
KEYS = {'point': lambda p: V((x0 + (p.x - x0) * 0.16, p.y, z0 + (p.z - z0) * 2.1)),
        'wide': lambda p: V((p.x, p.y, z0 + (p.z - z0) * 2.1)),
        'squint': lambda p: V((p.x, p.y, z0 + (p.z - z0) * 0.3)),
        'soft': lambda p: V((p.x, p.y, p.z - 0.0024 * ((p.x - x0) / 0.022) ** 2)),
        'lift': lambda p: V((p.x, p.y, p.z + 0.0024 * ((p.x - x0) / 0.022) ** 2)),
        'tilt': lambda p: V((p.x, p.y, p.z + 0.0022 * ((p.x - x0) / 0.022))),
        'gaze_L': lambda p: V((p.x + 0.014, p.y, p.z)), 'gaze_R': lambda p: V((p.x - 0.014, p.y, p.z))}
for k, fn in KEYS.items():
    sk = cur.shape_key_add(name=k, from_mix=False); sk.value = 0.0
    for i, p in enumerate(base): sk.data[i].co = fn(p)
gz = light('Robot_Gaze_LGT', col, 'SPOT', 4.0, look_at(c(CX_CAM, -7.3 + HY, CZ_CAM), c(0, -60, CZ_CAM - 6)),
           color=hexc(MS['cursor']['hex']), size=0.004, spot=42, blend=0.6)
bone_parent(gz, arm, 'neck')

# ========================================================================
# 2. NECK: Exposed Brushed-Aluminum Gimbal + Ochre Pitch Pistons + Corrugated Conduit
# ========================================================================
b = B('Robot_Neck', cm)
b.lathe([(0, 0), (1.75, 0), (1.75, 0.35), (1.30, 0.8), (1.75, 1.25), (1.30, 1.7), (1.75, 2.15),
         (1.30, 2.6), (1.75, 3.05), (1.55, 3.9), (0, 3.9)], 12, G('Rubber'), T(0, 0.6, 32.0))
b.soap(5.8, 2.6, 1.2, 0.20, 1, mat=G('MachAlum'), M=T(0, 0.6, 32.1))
for sx in (-1, 1):
    cyl_between(b, (sx * 2.8, -0.9, 31.4), (sx * 2.3, -1.5, 34.1), 0.50, 8, 0.06, G('ActOchre'))
    cyl_between(b, (sx * 2.3, -1.5, 33.9), (sx * 2.0, -1.9, 36.1), 0.24, 8, 0.04, G('Chrome'))
    b.cyl(0.40, 0.55, 8, 0.05, G('Brass'), T(sx * 2.8, -0.9, 31.4, ry=90))
conduit(b, [(4.2, 5.4 + HY, HZ - 3.6), (4.8, 6.2 + HY, 35.6), (3.6, 6.4, 31.6), (2.2, 5.0, 29.8)], 0.42, 6, 8, G('Rubber'))
part(b, 'neck')

# ========================================================================
# 3. TORSO: Hero D Sleek Abstract Clean-Room Lab Chassis
#           (Sculpted Angled Yoke + Narrow Smoky Polycarbonate 12-Blade Core + Gov Control Bays)
# ========================================================================
TZ = 19.0
b = B('Robot_Torso', cm)

# --- 3a. Abstract Sculpted Brushed-Aluminum Spine & Swept Clavicle Truss ---
# Narrow twin dorsal aluminum columns + central dark-steel spine (real negative space under shoulders!)
for sx in (-3.3, 3.3):
    b.soap(1.2, 1.9, 25.0, 0.16, 1, mat=G('MachAlum'), M=T(sx, 2.9, TZ))
b.soap(1.6, 1.7, 25.2, 0.16, 1, mat=G('Steel'), M=T(0, 4.0, TZ))
# Raised central aluminum neck turret + swept angled clavicle struts dipping to shoulder drums!
b.soap(7.6, 6.8, 2.4, 0.40, 2, mat=G('MachAlum'), M=T(0, 0.5, 30.8))
strut_between(b, (-3.4, 0.3, 30.8), (-10.2, 0.0, 28.8), 2.1, 3.6, G('MachAlum'))  # swept right clavicle
strut_between(b, (3.4, 0.3, 30.8), (10.2, 0.0, 28.8), 1.8, 3.0, G('MachAlum'))    # leaner left clavicle
b.soap(4.6, 5.8, 2.5, 0.35, 1, mat=G('MilOlive'), M=T(-7.8, 0.2, 29.3))           # muted sage right yoke housing
b.soap(3.8, 5.2, 2.1, 0.35, 1, mat=G('MilOlive'), M=T(7.6, 0.3, 29.4))            # muted sage left yoke housing
# Sculpted narrow waist/pelvic bridge (creates iconic tapered V-truss industrial silhouette!)
b.soap(12.8, 8.2, 2.8, 0.40, 1, mat=G('MachAlum'), M=T(0, 0.5, 7.6))
b.soap(9.8, 7.0, 1.4, 0.22, 1, mat=G('MilOlive'), M=T(0, 0.2, 9.5))
# Dark compute backplane plenum + machined upper/lower collars + slim central vertical divider
b.soap(8.6, 3.6, 16.4, 0.18, 1, mat=G('Black'), M=T(0, 1.4, 19.0))
b.soap(9.6, 6.4, 0.85, 0.16, 1, mat=G('MachAlum'), M=T(0, -1.2, 27.5))
b.soap(9.6, 6.4, 0.85, 0.16, 1, mat=G('MachAlum'), M=T(0, -1.2, 10.5))
b.soap(0.62, 4.5, 16.6, 0.10, 1, mat=G('MachAlum'), M=T(0, -1.9, 19.0))

# --- 3b. THE 12 FINELY SPACED VERTICAL CYAN & AMBER COMPUTE BLADES ---
for sx in (-1, 1):
    for j in range(6):
        bx = sx * (0.76 + j * 0.66)
        is_inner = j < 3
        b.box(0.18, 4.3, 15.4, G('PCB'), T(bx, -0.6, 19.0))
        b.box(0.24, 0.48, 14.8, G('CoreAmber' if is_inner else 'CoreCyan'), T(bx, -3.0, 19.0))
        b.soap(0.34, 0.95, 0.48, 0.05, 1, mat=G('MachAlum'), M=T(bx, -2.5, 26.85))

# Diagonal precision sage & ochre orthopedic torso micro-actuators (visible through negative space!)
cyl_between(b, (-8.6, 1.3, 28.0), (-5.5, 1.8, 10.0), 0.58, 8, 0.06, G('MilOlive'))
cyl_between(b, (-8.6, 1.3, 28.0), (-7.0, 1.5, 19.2), 0.76, 8, 0.06, G('ActOchre'))
cyl_between(b, (8.4, 1.5, 28.0), (5.5, 1.8, 10.0), 0.52, 8, 0.06, G('MachAlum'))
cyl_between(b, (8.4, 1.5, 28.0), (6.9, 1.6, 19.6), 0.68, 8, 0.06, G('MilOlive'))

# Smoky translucent polycarbonate side shields + corner standoffs wrapping the narrow blade core
for sx in (-1, 1):
    b.box(0.22, 5.6, 16.0, G('SmokyPoly'), T(sx * 4.78, -1.2, 19.0))
    for sz in (12.2, 25.8):
        b.cyl(0.22, 0.32, 6, 0.03, G('MachAlum'), T(sx * 4.88, -3.4, sz, ry=sx * 90))

# --- 3c. GOV CONTROL BAY #1: FLUSH DRIVER / FIRMWARE CASSETTE BAY (Left Flank +X) ---
b.soap(4.0, 5.4, 9.4, 0.28, 1, mat=G('JunctionBox'), M=T(7.2, -1.1, 19.4))
b.soap(3.0, 0.9, 6.6, 0.12, 1, mat=G('Black'), M=T(7.2, -3.55, 19.0))
b.soap(2.6, 2.3, 5.8, 0.14, 1, mat=G('ActOchre'), M=T(7.2, -3.6, 19.0))         # solid-state driver cassette
b.soap(2.3, 0.30, 5.2, 0.08, 1, mat=G('MachAlum'), M=T(7.2, -4.75, 19.0))
b.tube([(6.45, -4.85, 17.8), (6.45, -5.40, 17.8), (6.45, -5.40, 20.2), (6.45, -4.85, 20.2)], 0.10, 6, 0.2, 2, mat=G('Chrome'))
for sz in (15.2, 23.2):
    b.cyl(0.38, 0.42, 8, 0.05, G('Brass'), T(8.65, -3.85, sz, rx=90))           # captive thumbscrews
b.cyl(0.18, 0.60, 6, 0.04, G('Chrome'), T(5.8, -3.85, 23.2, rx=72))             # write-protect toggle
for i, lm in enumerate(('LedGreen', 'LedAmber', 'LedRed')):
    b.sphere(0.17, 6, 4, G(lm), T(6.55 + i * 0.68, -3.88, 23.2))

# --- 3d. GOV CONTROL BAY #2: EXPOSED STAINLESS PATCH PANEL (Right Lower Flank -X) ---
b.soap(4.2, 5.2, 9.6, 0.28, 1, mat=G('MachAlum'), M=T(-7.2, -1.0, 16.4))
b.soap(3.8, 0.32, 0.68, 0.06, 1, mat=G('CautionYellow'), M=T(-7.2, -3.68, 12.2))
# 2 miniature knurled coaxial BNC ports
for cx_bnc in (-8.15, -6.30):
    b.cyl(0.45, 0.65, 10, 0.05, G('Chrome'), T(cx_bnc, -3.65, 20.0, rx=90))
    b.cyl(0.26, 0.72, 8, 0.03, G('Black'), T(cx_bnc, -3.72, 20.0, rx=90))
    b.cyl(0.09, 0.78, 6, 0.02, G('Brass'), T(cx_bnc, -3.76, 20.0, rx=90))
# DB-25 serial diagnostic port
b.soap(2.7, 0.38, 1.05, 0.08, 1, mat=G('Steel'), M=T(-7.2, -3.72, 18.1))
b.box(2.1, 0.42, 0.54, G('Black'), T(-7.2, -3.76, 18.1))
# RJ45 Ethernet jack + green LED + brass physical override key-switch
b.soap(1.20, 0.38, 1.10, 0.06, 1, mat=G('Steel'), M=T(-8.1, -3.70, 16.1))
b.box(0.80, 0.42, 0.72, G('Black'), T(-8.1, -3.75, 16.1))
b.sphere(0.13, 6, 4, G('LedGreen'), T(-8.1, -3.88, 16.85))
b.cyl(0.56, 0.44, 10, 0.05, G('Brass'), T(-6.2, -3.70, 16.1, rx=90))
b.box(0.18, 0.44, 0.76, G('Steel'), T(-6.2, -4.05, 16.1))
# Red 4-bank micro DIP switch block
b.soap(2.7, 0.36, 1.00, 0.06, 1, mat=G('LockRed'), M=T(-7.2, -3.72, 14.0))
for i in range(4):
    b.box(0.26, 0.28, 0.44, G('Paper'), T(-8.12 + i * 0.61, -3.96, 14.0 + (0.11 if i % 2 else -0.11)))

# --- 3e. GOV CONTROL BAY #3: HEAVY LOCKING UMBILICAL MANIFOLD + CORRUGATED CONDUITS ---
# Primary locking bayonet port sits at EXACT (6.5, 7.0, 7.8) for Track I & III stage cables!
b.soap(7.6, 2.2, 5.0, 0.24, 1, mat=G('Steel'), M=T(5.7, 5.2, 8.5))
b.lathe([(1.10, 0), (1.10, 0.42), (0.90, 0.52), (0.90, 1.15), (0.60, 1.15), (0.60, 0.28), (0, 0.28)],
        12, G('MachAlum'), T(6.5, 6.0, 7.8, rx=-90))
b.cyl(0.55, 0.35, 10, 0.05, G('Rubber'), T(6.5, 6.75, 7.8, rx=-90))
# Secondary DATA/TELEM bayonet socket + dangling chained aluminum dust cap
b.lathe([(0.90, 0), (0.90, 0.36), (0.74, 0.45), (0.74, 0.96), (0.50, 0.96), (0.50, 0.22), (0, 0.22)],
        10, G('Steel'), T(3.8, 6.0, 7.8, rx=-90))
for px, pz in ((-0.17, 0.13), (0.17, 0.13), (0.0, -0.17)):
    b.cyl(0.08, 0.38, 6, 0.02, G('Brass'), T(3.8 + px, 6.62, 7.8 + pz, rx=-90))
b.tube([(3.8, 6.65, 7.0), (3.5, 7.2, 5.4), (3.9, 7.0, 4.1)], 0.07, 5, 0.2, 2, mat=G('Chrome'))
b.cyl(0.70, 0.48, 10, 0.06, G('MachAlum'), T(3.9, 7.0, 3.6))
# Flank locking data umbilical plug (left torso flank) + dark corrugated cable conduits
b.cyl(0.90, 1.0, 10, 0.09, G('MachAlum'), T(9.2, 1.4, 14.2, ry=90))
b.cyl(0.65, 0.55, 10, 0.06, G('LockRed'), T(10.0, 1.4, 14.2, ry=90))
conduit(b, [(9.4, 1.4, 14.2), (9.4, 4.5, 12.6), (8.0, 5.9, 9.6)], 0.44, 6, 7, G('Rubber'))
conduit(b, [(2.5, 5.6, 9.2), (1.5, 6.2, 15.0), (2.0, 5.6, 24.0), (2.4, 4.4, 29.0)], 0.42, 6, 8, G('Rubber'))
conduit(b, [(-3.2, 5.0, 9.0), (-5.0, 5.6, 15.0), (-6.4, 4.6, 24.5), (-7.2, 3.0, 28.5)], 0.42, 6, 8, G('Rubber'))

# --- 3f. DORSAL CARRY BAIL, SHROUDED RED E-STOP & 12 EXHAUST LOUVERS ---
b.soap(9.4, 1.9, 13.2, 0.24, 1, mat=G('MilOlive'), M=T(0, 4.8, 18.2))
b.soap(7.8, 0.85, 11.0, 0.12, 1, mat=G('Black'), M=T(0, 5.45, 17.8))
for i in range(12):   # 12 rear cooling louvers matching 12 transformer layers
    b.box(7.6, 0.92, 0.30, G('Pressed'), T(0, 5.80, 12.6 + i * 0.92, rx=-28))
for sx in (-3.9, 3.9):
    b.soap(0.78, 1.9, 2.1, 0.10, 1, mat=G('MachAlum'), M=T(sx, 5.8, 27.8))
b.tube([(-3.9, 6.4, 27.8), (-3.9, 7.8, 28.2), (3.9, 7.8, 28.2), (3.9, 6.4, 27.8)], 0.40, 8, 0.6, 2, mat=G('Steel'))
b.cyl(0.56, 5.4, 10, 0.10, G('Rubber'), T(-2.7, 7.8, 28.2, ry=90))              # dorsal rubber carry handle
# Shrouded Red Emergency-Stop Mushroom Switch on rear-right upper shoulder deck
b.cyl(1.32, 0.90, 12, 0.09, G('CautionYellow'), T(-6.2, 2.8, 30.8))
b.cyl(0.58, 1.10, 8, 0.05, G('Steel'), T(-6.2, 2.8, 30.9))
b.sphere(0.96, 12, 6, G('LockRed'), T(-6.2, 2.8, 31.95) @ Mx.Diagonal((1.0, 1.0, 0.55, 1.0)))


def msk(p, n):
    """Vertex scorch mask above the 12 rear vents and front compute-bay rim."""
    r = 0.0
    if n.y > 0.4 and 22.0 < p.z < 30.8 and abs(p.x) < 5.6:
        r = 0.9 * (1.0 - (p.z - 22.0) / 9.2)
    if n.y < -0.4 and 25.0 < p.z < 30.8 and abs(p.x) < 5.0:
        r = max(r, 0.75 * (1.0 - (p.z - 25.0) / 6.2))
    return (min(max(r, 0.0), 1.0), 0, 0, 1)


b.paint_fn(msk)
part(b, 'torso')

# ========================================================================
# 4. CHEST GATE: Beveled Smoky Polycarbonate Cowling Over 12 Compute Blades
# ========================================================================
b = B('Robot_ChestDoor', cm)
b.soap(9.8, 0.48, 0.80, 0.10, 1, mat=G('MachAlum'), M=T(0, -4.65, 26.6))
b.soap(9.8, 0.48, 1.45, 0.10, 1, mat=G('MachAlum'), M=T(0, -4.65, 11.4))
for sx in (-4.55, 4.55):
    b.soap(0.64, 0.48, 15.8, 0.10, 1, mat=G('MachAlum'), M=T(sx, -4.65, 19.0))
for gz_bar in (15.4, 22.6):
    b.cyl(0.15, 8.6, 6, 0.03, G('Steel'), T(-4.3, -4.85, gz_bar, ry=90))
# Beveled 3-facet smoky translucent polycarbonate shield catching crisp lab reflections!
b.box(7.8, 0.22, 14.0, G('SmokyPoly'), T(0, -4.62, 19.0))
for sx in (-1, 1):
    b.box(0.85, 0.22, 14.0, G('SmokyPoly'), T(sx * 4.20, -4.40, 19.0, rz=sx * -28))
    for sz in (13.0, 25.0):
        b.cyl(0.22, 0.34, 6, 0.03, G('MachAlum'), T(sx * 4.55, -4.78, sz, rx=90))
b.cyl(0.26, 9.0, 8, 0.06, G('Brass'), T(-4.5, -4.95, 27.0, ry=90))
b.soap(2.5, 0.24, 1.15, 0.06, 1, mat=G('Brass'), M=T(0, -5.0, 11.1))
b.tube([(-0.62, -5.08, 11.3), (-0.62, -5.52, 11.3), (0.62, -5.52, 11.3), (0.62, -5.08, 11.3)], 0.10, 6, 0.18, 2, mat=G('Steel'))
door = part(b, 'chest_door')

b = B('Robot_BadgeGhost', cm)   # unfaded clean aluminum rectangle under MONITOR lockout tag
b.plane(4.8, 1.8, 1, 1, G('MachAlum'), T(0, -4.92, 11.6, rx=90))
part(b, 'chest_door', wn=False, age_lock=0)

b = B('Robot_Badge', cm)        # removable physical MONITOR safety lockout tag (variant='badge')
b.soap(5.0, 0.32, 2.0, 0.10, 2, mat=G('Badge'), M=T(0, -5.16, 11.6))
b.tube([(0, -5.06, 10.6), (0, -5.46, 10.2), (0, -5.46, 11.3)], 0.08, 6, 0.18, 2, mat=G('Steel'))
badge = part(b, 'chest_door', variant='badge')
t = text('Robot_BadgeText', SPEC['materials']['badge']['text'], 0.0078, col, G('BadgeText'), variant='badge', res=1)
t.matrix_world = Mx(); bone_parent(t, arm, 'chest_door')
t.matrix_basis = T(0, -5.34 * cm, 11.6 * cm, rx=90)

b = B('Robot_ShoulderStar', cm)   # child's shiny gold foil star on cold sage/aluminum left shoulder!
vs = [(0, 0, 0)] + [((1.0 if i % 2 == 0 else 0.42) * sin(pi * i / 5), (1.0 if i % 2 == 0 else 0.42) * cos(pi * i / 5), 0) for i in range(10)]
b._add(vs, [(0, 1 + i, 1 + (i + 1) % 10) for i in range(10)], G('Foil'), T(7.5, -1.6, 30.52, rz=18), smooth=False, recalc=False)
part(b, 'torso', wn=False, variant='star')

# ========================================================================
# 5. PELVIS & ORTHOPEDIC INDUSTRIAL STATION SLED (Exact Chair Footprint)
# ========================================================================
b = B('Robot_Pelvis', cm)
b.soap(16.2, 10.8, 5.2, 0.55, 2, mat=G('Steel'), M=T(0, 0.2, 3.0))
b.soap(10.6, 11.4, 2.6, 0.24, 1, mat=G('MilOlive'), M=T(0, 0.2, 3.2))
for sx in (-1, 1):
    x = sx * 5.6
    # Exposed lateral hip rotary drums + machined aluminum clevis yokes (#06 DNA)
    b.cyl(1.8, 2.2, 12, 0.14, G('MachAlum'), T(x - sx * 1.1, -3.2, 2.2, ry=sx * 90))
    b.cyl(0.85, 2.5, 10, 0.06, G('Brass'), T(x - sx * 1.25, -3.2, 2.2, ry=sx * 90))
    # Dark gunmetal structural cantilever sled rails (exact chair clearance!)
    b.tube([(x, -4.0, 1.6), (x, -25.75, 1.6), (x, -25.75, -25.75), (x, -11.75, -25.75)],
           1.12, 10, 3.6, 4, caps=(0, 1), mat=G('Steel'))
    # Parallel ochre thigh actuator + machined knee clevis + shin damper piston!
    cyl_between(b, (x + sx * 1.0, -5.5, 2.4), (x + sx * 1.0, -17.5, 2.4), 0.65, 8, 0.06, G('MilOlive'))
    cyl_between(b, (x + sx * 1.0, -17.0, 2.4), (x + sx * 1.0, -24.5, 2.4), 0.30, 8, 0.04, G('Chrome'))
    b.soap(2.8, 3.2, 3.2, 0.22, 1, mat=G('MachAlum'), M=T(x, -24.6, 0.6))
    b.cyl(0.55, 3.2, 8, 0.05, G('Brass'), T(x - 1.6, -24.6, 0.6, ry=90))
    cyl_between(b, (x, -23.0, -1.5), (x, -23.0, -12.5), 0.68, 8, 0.06, G('ActOchre'))
    cyl_between(b, (x, -23.0, -12.0), (x, -23.0, -23.0), 0.30, 8, 0.04, G('Chrome'))
    b.tube([(x - sx * 0.9, -6.5, 0.2), (x - sx * 1.2, -23.0, -0.5), (x - sx * 0.9, -23.5, -19.5)], 0.22, 6, 1.2, 2, mat=G('Cable'))
    b.cyl(1.42, 2.6, 10, 0.22, G('Rubber'), T(x, -11.0, -25.75, rx=90))         # rubber leveling ferrule
    b.cyl(1.48, 0.55, 10, 0.08, G('Rubber'), T(x, -6.0, 1.6, rx=90))
b.cyl(0.58, 11.2, 8, 0.06, G('MachAlum'), T(-5.6, -24.2, -21.5, ry=90))         # lower aluminum stabilizer bar
part(b, 'torso')

# ========================================================================
# 6. ARMS: Exposed Brushed-Aluminum Orthopedic Linkages + Sage/Ochre Micro-Actuators
# ========================================================================
for s, sx in (('R', -1), ('L', 1)):
    x = sx * AX
    b = B('Robot_ArmUpper.' + s, cm)
    b.cyl(1.22, 2.2, 10, 0.10, G('MachAlum'), T(sx * 10.2, 0, 28.5, ry=sx * 90))
    b.cyl(1.98, 2.3, 12, 0.16, G('Steel'), T(x - sx * 1.15, 0, 28.5, ry=sx * 90))
    b.cyl(1.02, 0.42, 10, 0.06, G('Brass'), T(x + sx * 1.15, 0, 28.5, ry=sx * 90))
    b.tube([(x, 0.35, 27.2), (x, 0.35, 14.5)], 0.86, 10, caps=(0, 0), mat=G('MachAlum'))
    b.cyl(1.08, 7.6, 10, 0.12, G('MilOlive' if s == 'L' else 'ActOchre'), T(x + sx * 0.55, -0.82, 19.6))
    b.cyl(0.46, 6.2, 8, 0.05, G('Chrome'), T(x + sx * 0.55, -0.82, 14.4))
    b.soap(2.2, 2.2, 1.0, 0.14, 1, mat=G('MachAlum'), M=T(x + sx * 0.2, -0.2, 26.8))
    b.tube([(x - sx * 0.7, 1.4, 27.5), (x - sx * 1.05, 2.0, 21.0), (x - sx * 0.6, 1.35, 14.5)], 0.24, 6, 1.0, 2, mat=G('Cable'))
    part(b, 'shoulder.' + s, nodim=1)

    b = B('Robot_Forearm.' + s, cm)
    b.cyl(1.66, 2.3, 12, 0.14, G('Steel'), T(x - sx * 1.15, 0, 13.5, ry=sx * 90))
    b.cyl(0.78, 2.6, 8, 0.06, G('Brass'), T(x - sx * 1.30, 0, 13.5, ry=sx * 90))
    zend = 5.5 if s == 'R' else -1.6
    b.tube([(x, 0, 12.6), (x, 0, zend)], 0.88, 10, caps=(0, 1), mat=G('MachAlum'))
    b.cyl(1.12, (6.0 if s == 'R' else 10.5), 10, 0.10, G('MilOlive' if s == 'R' else 'ActOchre'),
          T(x + sx * 0.35, -0.48, (6.0 if s == 'R' else 1.2)))
    part(b, 'elbow.' + s, nodim=1)

# Right forearm twist + ISO-9409 Quick-Release Wrist Tool Coupler
b = B('Robot_ForearmTwist.R', cm)
b.cyl(1.38, 1.0, 12, 0.12, G('MachAlum'), T(-AX, 0, 4.6))
b.tube([(-AX, 0, 5.0), (-AX, 0, -1.2)], 0.88, 10, caps=(1, 1), mat=G('Steel'))
b.cyl(1.30, 1.4, 12, 0.10, G('ActOchre'), T(-AX, 0, 1.2))
b.cyl(1.66, 0.85, 12, 0.10, G('MachAlum'), T(-AX, 0, -2.0))
b.cyl(1.76, 0.42, 12, 0.05, G('Brass'), T(-AX, 0, -1.6))
b.cyl(1.72, 0.16, 12, 0.02, G('LedCyan'), T(-AX, 0, -2.15))
part(b, 'forearm_twist.R', nodim=1)

# ========================================================================
# 7. RIGHT HAND: Adult Precision Tactile Manipulator + 27 Bone-White Beads
# ========================================================================
b = B('Robot_Palm.R', cm)
b.lathe([(0, 0), (1.50, 0), (1.50, 0.25), (1.05, 0.6), (1.50, 0.95), (1.20, 1.3), (0, 1.3)],
        12, G('Rubber'), T(-AX, 0, -3.6))
b.soap(0.92, 9.0, 9.5, 0.3, 2, mat=G('Steel'), M=T(-AX - 0.65, 0, -8.25))
b.soap(0.38, 6.2, 6.4, 0.14, 1, mat=G('MachAlum'), M=T(-AX - 1.10, 0, -7.8))
b.soap(1.3, 8.5, 9.0, (0.5, 0.9, 0.9), 2, mat=G('Palm'), M=T(-AX + 0.45, 0, -8.25))
for i in range(7):
    a = 0 if i == 0 else 2 * pi * i / 6; rr = 0 if i == 0 else 0.95
    b.lathe([(0, 0.05), (0.3, 0.05), (0.3, 0)], 6, G('Black'), T(-AX + 1.08, rr * cos(a), -7.6 + rr * sin(a), ry=90))
for y in FING.values():
    b.cyl(0.70, 0.92, 10, 0.10, G('MachAlum'), T(FX, y, -13.4))
b.sphere(0.85, 10, 5, G('MachAlum'), T(*TB))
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
    """Rod + knuckle + ferrule per segment; 27 beads slide along the rods via curl drivers."""
    d = V(d).normalized(); q = V((0, 0, -1)).rotation_difference(d).to_matrix().to_4x4()
    p0 = V(p0); p1 = p0 + d * 4.5; p2 = p1 + d * 3.5
    for seg, (a, e, bn) in enumerate(((p0, p1, name + '.01.R'), (p1, p2, name + '.02.R'))):
        b = B('Robot_%s.0%d.R' % (name.capitalize(), seg + 1), cm)
        b.tube([a, e], 0.4, 8, caps=(1, 1), mat=G('Steel'))
        b.sphere(0.55, 8, 4, G('MachAlum'), Mx.Translation(a))
        if seg == 1:
            b.lathe([(0, -1.15), (0.55, -1.1), (0.8, -0.8), (0.8, -0.1), (0.62, 0.0), (0.4, 0.0)],
                    12, G(mat_tip), Mx.Translation(e) @ q @ T(0, 0, 0.9))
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

# ========================================================================
# 8. LEFT HAND: Clinical Clamping Stabilizer Pad (Asymmetric Counterpart)
# ========================================================================
b = B('Robot_Mitt.L', cm)
b.lathe([(0, 0), (1.45, 0), (1.45, 0.25), (1.0, 0.6), (1.35, 0.95), (0, 0.95)], 12, G('Rubber'), T(AX, 0, -3.0))
b.soap(2.7, 5.6, 4.9, (0.8, 1.0, 0.6), 2, mat=G('MilOlive'), M=T(AX, 0, -5.3))
b.cyl(0.50, 3.0, 8, 0.05, G('Brass'), T(AX - 1.5, 0, -7.4, ry=90))
part(b, 'wrist.L', nodim=1)
b = B('Robot_MittTip.L', cm)
b.soap(2.7, 5.6, 4.4, (0.9, 1.4, 1.2), 2, mat=G('MachAlum'), M=T(AX, 0, -9.8))
b.soap(0.6, 4.5, 3.4, 0.22, 2, mat=G('Rubber'), M=T(AX - 1.42, 0, -9.7))
part(b, 'mitt_curl.L', nodim=1)

for o in col.objects:
    if o.type == 'MESH' and 'age' not in o: o['age'] = 0
    if o.type == 'MESH': o['heat'] = 0.0

# ---- test poses: 1 rest, 20 the wait (tilt + palm up), 40 holding (35 %), 60 closed, gate open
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
arm['poses'] = '1 rest | 20 the wait | 40 flower hold 35% | 60 closed + polycarbonate gate 75'

bpy.context.scene.frame_set(1)
uv_asset(AID, ('UV_Shell', 'UV_Wear'))
bay(AID, az=-32, el=10)
print('ROBOT tris', tris_of(asset_meshes(AID)), sorted(((tris_of([o]), o.name) for o in asset_meshes(AID)), reverse=True)[:14])
save()
