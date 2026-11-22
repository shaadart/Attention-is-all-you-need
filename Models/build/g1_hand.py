"""T0_CHR_HumanHand: sculptural right hand, forearm, tailored dark wool coat sleeve.
Fingers point -Z, palm faces -Y, thumb at -X. Pivot = wrist. cm."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import mats
G = mats.get
AID = 'T0_CHR_HumanHand'
col, root = asset(AID)


def c(*a): return tuple(x * cm for x in a)


KZ = -9.2
DIG = [('index', -3.05, 7.3, 0.88, 0.0), ('middle', -1.0, 8.1, 0.90, -0.35), ('ring', 1.0, 7.5, 0.85, -0.1), ('pinky', 2.85, 5.9, 0.72, 0.6)]
PH = (0.44, 0.31, 0.25)
TB = V((-3.3, -0.9, -2.6)); TD = V((-0.60, -0.30, -0.74)).normalized(); TL = (3.4, 3.3, 2.9)
FWD = (0, -1, 0)
bones = [('forearm', c(0, 0, 26), c(0, 0, 0), None, FWD), ('wrist', c(0, 0, 0), c(0, 0, KZ), 'forearm', FWD)]
for n, x, ln, r, dz in DIG:
    z = KZ + dz; par = 'wrist'
    for i, f in enumerate(PH):
        bones.append(('%s.0%d' % (n, i + 1), c(x, 0, z), c(x, 0, z - ln * f), par, FWD)); par = bones[-1][0]; z -= ln * f
p = TB.copy(); par = 'wrist'
for i, l in enumerate(TL):
    bones.append(('thumb.0%d' % (i + 1), c(*p), c(*(p + TD * l)), par, (0.75, -0.6, 0))); par = bones[-1][0]; p = p + TD * l
arm = armature('Hand_Rig', col, bones, root)
limit(arm, 'wrist', x=(-70, 60), z=(-25, 25))
for n in [d[0] for d in DIG] + ['thumb']:
    for i, mx in enumerate((90, 100, 70)): limit(arm, '%s.0%d' % (n, i + 1), x=(-8, mx) if n != 'thumb' else (-10, (35, 55, 75)[i]))
    arm['curl_' + n] = 0.0
    arm.id_properties_ui('curl_' + n).update(min=0.0, max=1.0, description='0 open, 1 closed')
    for i, k in enumerate((1.45, 1.6, 1.1) if n != 'thumb' else (0.5, 0.85, 1.2)):
        driver(arm.pose.bones['%s.0%d' % (n, i + 1)], 'rotation_euler', 'c*%.2f' % k, {'c': (arm, '["curl_%s"]' % n)}, 0)

b = B('Hand_Skin', cm)


def blend(t, edges, names):
    w = {}
    for i, n in enumerate(names):
        a = 1.0 if i == 0 else min(max((t - edges[i - 1]) / 0.12 + 0.5, 0), 1)
        z = 1.0 if i == len(names) - 1 else min(max((edges[i] - t) / 0.12 + 0.5, 0), 1)
        w[n] = a * z
    s = sum(w.values()); return {k: v / s for k, v in w.items()}


def digit(name, p0, d, ln, r, ph, parent, nail=True):
    d = V(d).normalized(); q = V((0, 0, -1)).rotation_difference(d).to_matrix().to_4x4()
    M = Mx.Translation(p0) @ q
    e1 = ph[0]; e2 = ph[0] + ph[1]; prof = []
    for t, k in ((-0.16, 1.00), (0.0, 1.08), (0.14, 0.96), (e1 - 0.08, 0.90), (e1, 1.03), (e1 + 0.08, 0.87),
                 (e2 - 0.07, 0.82), (e2, 0.91), (e2 + 0.07, 0.80), (0.89, 0.74), (0.96, 0.58), (0.99, 0.32), (1.0, 0.0)):
        prof.append((r * k, -t * ln))
    f = b.lathe(prof, 14, G('Skin'), M)
    names = [parent] + ['%s.0%d' % (name, i + 1) for i in range(3)]
    Mi = M.inverted()
    b.weight(f, lambda co: blend(-(Mi @ co).z / ln, (0.0, e1, e2), names))
    if nail:
        f = b.soap(r * 1.18, 0.20, ln * 0.14, 0.08, 1, mat=G('Nail'), M=M @ T(0, r * 0.65, -ln * 0.89, rx=-6))
        b.weight(f, lambda co: {names[-1]: 1.0})


def taper(v):
    t = (v.z + 5) / 10
    cup = -0.14 * (v.x / 4.3) ** 2
    return V((v.x * (0.88 - 0.27 * t) / 0.88 + 0.24 * t, v.y * (1 - 0.14 * t) + cup, v.z))


f = b.soap(8.6, 2.7, 10.4, (1.4, 1.25, 1.5), 4, mat=G('Skin'), M=T(0, 0, -4.6), warp=taper)
b.weight(f, lambda co: {'wrist': 1.0})
# Sculpted subtle dorsal knuckle ridges & soft thenar/hypothenar pads for grounded anatomy
for _, x, _, r, dz in DIG:
    kf = b.sphere(r * 0.92, 10, 5, G('Skin'), T(x, 0.62, KZ + dz + 0.35) @ Mx.Diagonal((1.0, 0.72, 0.9, 1)))
    b.weight(kf, lambda co: {'wrist': 1.0})
f = b.sphere(2.25, 12, 6, G('Skin'), T(-2.5, -0.78, -3.6, ry=-24) @ Mx.Diagonal((0.8, 0.64, 1.35, 1)))
b.weight(f, lambda co: {'wrist': 0.6, 'thumb.01': 0.4})
f = b.sphere(1.45, 10, 5, G('Skin'), T(2.6, -0.72, -4.6) @ Mx.Diagonal((0.8, 0.58, 2.1, 1)))
b.weight(f, lambda co: {'wrist': 1.0})
for n, x, ln, r, dz in DIG: digit(n, (x, 0, KZ + dz), (0, 0, -1), ln, r, PH, 'wrist')
tl = sum(TL)
digit('thumb', TB - TD * 0.3, TD, tl, 1.08, (TL[0] / tl, TL[1] / tl, TL[2] / tl), 'wrist')

# Forearm, crisp cotton shirt cuff, and understated dark wool tailored coat sleeve
EL = Mx.Diagonal((1, 0.75, 1, 1))
f = b.lathe([(2.7, -0.6), (2.86, 0.5), (3.02, 2.6), (3.38, 6.2), (3.76, 9.5)], 16, G('Skin'), EL)
b.weight(f, lambda co: blend(max(co.z, 0) / 26 + 0.02, (0.06,), ['wrist', 'forearm']))
f = b.lathe([(3.68, 9.6), (3.74, 6.7), (4.02, 6.5), (4.26, 6.7), (4.30, 9.8)], 16, G('Shirt'), EL)
f += b.lathe([(4.18, 10.6), (4.22, 8.2), (4.42, 8.0), (4.60, 8.2), (4.66, 14.5), (4.92, 27.4), (0, 27.4)], 18, G('Uniform'), EL)
# Understated thin tailored antique-brass braid & cuff buttons (human tailoring, not cartoon bands)
for z, r in ((10.2, 0.09), (10.9, 0.13)):
    f += b.tube([(4.66 * cos(2 * pi * i / 28), 4.66 * 0.75 * sin(2 * pi * i / 28), z) for i in range(28)], r, 6, mat=G('Braid'), closed=True, up=(0, 0, 1))
for bz in (12.2, 13.8, 15.4):
    f += b.sphere(0.36, 8, 4, G('Braid'), T(4.62, 0, bz) @ Mx.Diagonal((0.45, 1, 1, 1)))
b.weight(f, lambda co: {'forearm': 1.0})
sk = b.done(col, root, angle=60)
m = sk.modifiers.new('Armature', 'ARMATURE'); m.object = arm
sk.modifiers.move(len(sk.modifiers) - 1, 0)

ALL = [d[0] for d in DIG] + ['thumb']
POSES = {1: {}, 20: {n: 0.22 for n in ALL}, 40: {'thumb': 0.75, 'index': 0.5, 'middle': 0.3, 'ring': 0.25, 'pinky': 0.2},
         60: {'thumb': 0.6, 'index': 0.8, 'middle': 0.82, 'ring': 0.85, 'pinky': 0.88}}
for fr, p in POSES.items():
    for n in ALL:
        arm['curl_' + n] = p.get(n, 0.0); arm.keyframe_insert('["curl_%s"]' % n, frame=fr)
pose(arm, {'wrist': (0, 0, 0)}, 1); pose(arm, {'wrist': (-12, 0, 6)}, 20); pose(arm, {'wrist': (10, 0, 0)}, 40); pose(arm, {'wrist': (-20, 0, 0)}, 60)
arm['poses'] = '1 open | 20 relaxed | 40 pinch (pin, place, unclip) | 60 grip (handle, hand-hold)'
bpy.context.scene.frame_set(1)
uv_asset(AID)
bay(AID, az=-28, el=8)
print('HAND tris', tris_of(asset_meshes(AID)), 'bones', len(arm.data.bones))
save()
