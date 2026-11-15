"""Track II: operations room set and props. cm."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import mats
G = mats.get
L = LAY['ops']
RACK_Z0, RACK_PITCH = 8.0, 15.6


def opsroom():
    AID = 'T2_SET_OpsRoom'; col, root = asset(AID)
    W, D, H, t = L['W'] * 100, L['D'] * 100, L['H'] * 100, L['t'] * 100; Wm = G('WallII')
    b = B('OpsRoom_Subfloor', cm); b.plane(W, D, 1, 1, G('FloorII'), T(0, 0, -4))
    for sy in (-1, 1): b.box(W, t, 4, Wm, T(0, sy * (D / 2 - t / 2), -2))
    for sx in (-1, 1): b.box(t, D, 4, Wm, T(sx * (W / 2 - t / 2), 0, -2))
    b.done(col, root, wn=False, nodim=1)   # raised-floor void: 4 cm below the room datum
    b = B('OpsRoom_Ceiling', cm); b.plane(W, D, 1, 1, G('CeilII'), T(0, 0, H, rx=180))
    for i in range(9): b.box(1.6, D, 0.8, G('WhitePlastic'), T(-240 + i * 60, 0, H - 0.4))
    for j in range(1, 6): b.box(W, 1.6, 0.8, G('WhitePlastic'), T(0, -180 + j * 60, H - 0.4))
    ceil = b.done(col, root, wn=False)
    b = B('OpsRoom_Panels', cm)
    for (x, y) in ((-90, -60), (-90, 60), (90, -60), (90, 60)): b.box(57, 57, 0.6, G('Tube'), T(x, y, H - 0.5))
    b.done(col, root, wn=False, on=0.0)
    wx = [x * 100 for x in L['win_x']]; wz = [z * 100 for z in L['win_z']]
    b = B('OpsRoom_Wall_N', cm); y = D / 2 - t / 2
    wall(b, 'x', y, -W / 2, W / 2, 0, H, t, [(wx[0], wx[1], wz[0], wz[1])], mat_hi=Wm)
    xc = (wx[0] + wx[1]) / 2
    b.box(wx[1] - wx[0], 0.8, wz[1] - wz[0], G('Glass'), T(xc, y, (wz[0] + wz[1]) / 2))
    for (w, h, x, z) in ((150, 4, xc, wz[0] + 2), (150, 4, xc, wz[1] - 2), (4, 120, wx[0] + 2, 155), (4, 120, wx[1] - 2, 155), (3, 120, xc, 155)):
        b.box(w, 5, h, G('RackSteel'), T(x, y - 1, z))
    b.soap(158, 24, 3, 0.5, 1, mat=G('Ply'), M=T(xc, y - 14, wz[0] - 1.5))     # the sill
    wn = b.done(col, root, grain=1.0)
    b = B('OpsRoom_Sky', cm); b.plane(260, 200, 1, 1, G('Strip'), T(xc, D / 2 + 30, 155, rx=90)); b.done(col, root, wn=False, nodim=1, glow=0.02, tint=hexc('#0F1A24')[:3])
    b = B('OpsRoom_Wall_S', cm); wall(b, 'x', -D / 2 + t / 2, -W / 2, W / 2, 0, H, t, mat_hi=Wm)
    b.soap(8.5, 1.2, 8.5, 0.3, 1, mat=G('WhitePlastic'), M=T(150, -D / 2 + t + 0.6, 30))
    for x in (148.5, 151.5): b.box(0.6, 0.3, 1.6, G('Black'), T(x, -D / 2 + t + 1.25, 30))
    ws = b.done(col, root)
    b = B('OpsRoom_Wall_W', cm); wall(b, 'y', -W / 2 + t / 2, -D / 2, D / 2, 0, H, t, [(L['door_y'][0] * 100, L['door_y'][1] * 100, 0, 205)], mat_hi=Wm); ww = b.done(col, root)
    b = B('OpsRoom_Wall_E', cm); wall(b, 'y', W / 2 - t / 2, -D / 2, D / 2, 0, H, t, mat_hi=Wm); b.done(col, root)
    tx, ty, td, tl, th = [v * 100 for v in L['table']]
    b = B('OpsRoom_Table', cm)
    b.soap(td, tl, 3, 0.4, 1, mat=G('Table'), M=T(tx, ty, th - 1.5))
    for sx in (-1, 1):
        for sy in (-1, 1): b.box(4, 4, th - 3, G('RackSteel'), T(tx + sx * (td / 2 - 6), ty + sy * (tl / 2 - 8), (th - 3) / 2))
    for sy in (-1, 1): b.box(td - 16, 3, 3, G('RackSteel'), T(tx, ty + sy * (tl / 2 - 8), 14))
    b.box(2, tl - 20, 30, G('RackSteel'), T(tx + td / 2 - 6, ty, th - 20))
    b.done(col, root)
    for o in (ceil, ws, ww): o.visible_camera = False
    finish(AID, room=True, az=-40)


def rack12():
    AID = 'T2_PRP_Rack12'; col, root = asset(AID); S = G('RackSteel')
    b = B('Rack_Frame', cm)
    for sx in (-1, 1):
        for sy in (-1, 1): b.box(3, 3, 191, S, T(sx * 28.5, sy * 23.5, 101.5))
    b.soap(60, 50, 6, 0.5, 1, mat=S, M=T(0, 0, 3)); b.soap(60, 50, 3, 0.5, 1, mat=S, M=T(0, 0, 198.5))
    b.tube([(24, 21, 8), (24, 21, 196)], 1.6, 5, caps=(0, 0), mat=G('Cable'))      # the lift: one trunk up the spine
    for i in range(12):
        z = RACK_Z0 + i * RACK_PITCH
        b.box(54, 46, 1.2, S, T(0, 0, z + 0.6))
        b.box(54, 20, 11, S, T(0, 12.5, z + 6.7))
        for k, x in enumerate((17, 19.5, 22)): b.box(0.9, 0.3, 0.9, G(('LedGreen', 'LedAmber', 'LedGreen')[(i + k) % 3]), T(x, 2.4, z + 4))
        b.box(8, 0.3, 4.5, G('Black'), T(-4, 2.42, z + 5.5))
    b.done(col, root)
    for i in range(12):
        z = RACK_Z0 + i * RACK_PITCH
        b = B('Rack_Strip_%02d' % (i + 1), cm); b.box(47, 0.4, 1.1, G('Strip'), T(0, 2.35, z + 10.2))
        b.done(col, root, wn=False, glow=2.0, tint=hexc(PAL['II']['cyan'])[:3], unit=i + 1)
        t = text('Rack_No_%02d' % (i + 1), '%02d' % (i + 1), 0.03, col, G('BadgeText'), parent=root, res=1)
        t.matrix_basis = T(-0.215, 0.0236, (z + 5.2) * cm, rx=90)
    finish(AID, az=-28, el=8)


def mirrordrum():
    AID = 'T2_PRP_MirrorDrum'; col, root = asset(AID)
    arm = armature('MirrorDrum_Rig', col, [('spin', c0, c1, None, (0, -1, 0)) for c0, c1 in (((0, 0, -0.08), (0, 0, -0.28)),)], root)
    limit(arm, 'spin', y=(-360, 360))
    b = B('MirrorDrum_Mount', cm)
    b.lathe([(0, 0), (4.5, 0), (4.5, -2.4), (3.6, -3), (1.4, -3), (1.4, -8.2), (0, -8.2)], 12, G('RackSteel'))
    b.done(col, root)
    b = B('MirrorDrum_Drum', cm)
    b.lathe([(0, -8.2), (14.3, -8.2), (14.3, -28), (0, -28)], 16, G('Black'))
    for i in range(12):   # 12 mirror bands, each faceted and offset: bands, not a ball
        zt = -8.5 - i * 1.6; f = b.lathe([(14.55, zt), (15.0, zt - 0.75), (14.55, zt - 1.5)], 16, G('Chrome'), T(rz=i * 11.25))
        for x in f: x.smooth = False
    bone_parent(b.done(col, wn=False, angle=5), arm, 'spin')
    pose(arm, {'spin': (0, 0, 0)}, 1); pose(arm, {'spin': (0, 40, 0)}, 20)
    finish(AID, az=-25, el=6)


def wallscreen():
    AID = 'T2_PRP_WallScreen'; col, root = asset(AID)
    b = B('WallScreen', cm)
    b.box(200, 3.2, 115, G('RackSteel'), T(0, -0.15, 0))
    b.plane(194, 109, 1, 1, G('Screen'), T(0, -1.78, 0, rx=90))
    for x in (-60, 60): b.box(10, 1.0, 40, G('RackSteel'), T(x, 1.75, 0))
    b.done(col, root, wn=False, on=1.0)
    finish(AID, az=-22, el=5)


def her():
    AID = 'T2_CHR_Her'; col, root = asset(AID)
    arm = armature('Her_Rig', col, [('spin', (0, 0, 0), (0, 0, 0.3), None, (0, -1, 0))], root)
    limit(arm, 'spin', y=(-360, 360))
    lines = ['YES', 'I', 'WILL', 'TAKE', 'ME UP', 'GIVE', 'ME', 'YOUR', 'HAND', 'HOLD', 'IT', 'CAREFULLY']    # twelve lines; she is text
    sizes = [min(0.435 / (0.6 * len(s)), 0.17) for s in lines]
    hs = [s * 0.74 for s in sizes]; gap = (1.6 - sum(hs)) / (len(lines) - 1); z = 1.605
    for i, (s, sz, h) in enumerate(zip(lines, sizes, hs)):
        z -= h / 2
        t = text('Her_%02d_%s' % (i + 1, s.replace(' ', '')), s, sz, col, G('Her'), extrude=0.004, res=1)
        t.matrix_world = Mx(); bone_parent(t, arm, 'spin'); t.matrix_basis = T(0, 0, z, rx=90, rz=0) 
        t.matrix_basis = Mx.Rotation(rad(-80 + i * 14.5), 4, 'Z') @ T(0, 0, z, rx=90)
        z -= h / 2 + gap
    ts = [o for o in col.objects if o.type == 'MESH']
    for _ in range(3):   # fit the column to exactly 160 cm
        bpy.context.view_layer.update(); lo, hi = bbox(ts); org = bay_origin(AID); k = 1.6 / (hi.z - lo.z)
        for o in ts:
            m = o.matrix_basis.copy(); m.translation.z = (m.translation.z - (lo.z - org.z)) * k + (lo.z - org.z) * 0 ; o.matrix_basis = m
    pose(arm, {'spin': (0, 0, 0)}, 1); pose(arm, {'spin': (0, 25, 0)}, 20)
    finish(AID, uv=None, az=-15, el=4)


for fn in sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ('opsroom', 'rack12', 'mirrordrum', 'wallscreen', 'her'):
    globals()[fn]()
save()
