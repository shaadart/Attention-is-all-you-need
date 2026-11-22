"""Shared toolkit for the Attention trilogy asset build. Blender 5.2, headless.
Everything is built at real scale (1 BU = 1 m) so no object needs a scale apply."""
import bpy, bmesh, json, math, os, random
from math import radians as rad, sin, cos, tan, pi
from mathutils import Vector as V, Matrix as Mx, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REPO = os.path.dirname(ROOT)
SPEC = json.load(open(os.path.join(ROOT, '_spec.json')))
MASTER = os.path.join(ROOT, 'Attention_Trilogy_Master.blend')
A = {a['id']: a for a in SPEC['assets']}
MS = SPEC['materials']
PAL = SPEC['palette']
ROOTS = {'T0': 'T0_Shared', 'T1': 'T1_TrackI_Classroom', 'T2': 'T2_TrackII_OpsRoom', 'T3': 'T3_TrackIII_Aftermath'}
ROWY = {'T0': 0.0, 'T1': -10.5, 'T2': -24.0, 'T3': -37.0}
cm = 0.01

_FD = os.path.join(REPO, 'Fonts', 'dist')
_FALLBACK = '/usr/share/fonts/liberation/LiberationMono-Bold.ttf'


def _font_path(name):
    p = os.path.join(_FD, name)
    return p if os.path.exists(p) else _FALLBACK


FONTS = {
    'mono': _font_path('AIAYN-Room4417.ttf'),
    'vt': _font_path('AIAYN-Monitor16.ttf'),
    'dovecote': _font_path('AIAYN-Dovecote.ttf'),
    'crayon': _font_path('AIAYN-Crayon4417.ttf'),
    'herclub': _font_path('AIAYN-HerClub.ttf'),
    'sub': _font_path('AIAYN-TwentySeven.ttf'),
}


def hexc(h, a=1.0):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (a,)


def T(x=0, y=0, z=0, rx=0, ry=0, rz=0):
    return Mx.Translation((x, y, z)) @ Euler((rad(rx), rad(ry), rad(rz))).to_matrix().to_4x4()


def _mx(M):
    if M is None: return Mx()
    if isinstance(M, Mx): return M
    return Mx.Translation(M)


def scene(name='ASSETS'):
    s = bpy.data.scenes.get(name)
    if not s:
        s = bpy.data.scenes.new(name)
    return s


def coll(name, parent=None):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name)
        (parent or scene().collection).children.link(c)
    return c


def root_coll(key):
    return coll(ROOTS[key])


# ---------------------------------------------------------------- geometry
def _axis(h, r, k, extra):
    if k == 0 or r <= 0:
        return [(-h, -1.0)] + [(e, 0.0) for e in sorted(extra) if -h < e < h] + [(h, 1.0)]
    i = h - r
    inner = sorted(set([-i, i] + [e for e in extra if -i + 1e-6 < e < i - 1e-6]))
    return ([(-i, -tan(pi / 4 * j / k)) for j in range(k, 0, -1)] + [(p, 0.0) for p in inner]
            + [(i, tan(pi / 4 * j / k)) for j in range(1, k + 1)])


def _fillet(pts, radius, n):
    pts = [V(p) for p in pts]
    if radius <= 0 or len(pts) < 3: return pts
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        a, b, c = pts[i - 1], pts[i], pts[i + 1]
        u = (a - b).normalized(); w = (c - b).normalized(); ang = u.angle(w)
        if ang > pi - 1e-3:
            out.append(b); continue
        t = min(radius / tan(ang / 2), (a - b).length * 0.49, (c - b).length * 0.49)
        rr = t * tan(ang / 2); cen = b + (u + w).normalized() * (rr / sin(ang / 2))
        v0 = b + u * t - cen; v1 = b + w * t - cen
        axis = v0.cross(v1).normalized(); tot = v0.angle(v1)
        for j in range(n + 1):
            out.append(cen + Mx.Rotation(tot * j / n, 3, axis) @ v0)
    out.append(pts[-1])
    return out


class B:
    """Accumulates primitives into one mesh object. All primitives are quads (tri fans only at poles/caps)."""

    def __init__(s, name, u=1.0):
        s.name = name; s.bm = bmesh.new(); s.mats = []; s.u = u

    def mi(s, mat):
        if mat is None: return 0
        if mat not in s.mats: s.mats.append(mat)
        return s.mats.index(mat)

    def _add(s, vs, fs, mat=None, M=None, smooth=True, recalc=True):
        M = Mx.Diagonal((s.u, s.u, s.u, 1)) @ _mx(M); bv = [s.bm.verts.new(M @ V(v)) for v in vs]; out = []; mi = s.mi(mat)
        for f in fs:
            try: bf = s.bm.faces.new([bv[i] for i in f])
            except ValueError: continue
            bf.material_index = mi; bf.smooth = smooth; out.append(bf)
        if recalc and out: bmesh.ops.recalc_face_normals(s.bm, faces=out)
        for f in out: f.normal_update()
        return out

    def soap(s, w, d, h, r=0.004, k=2, xs=(), ys=(), zs=(), mat=None, M=None, warp=None):
        """Rounded box, centred. r is one radius or (rx, ry, rz); xs/ys/zs add grid lines for recesses."""
        R = (r, r, r) if isinstance(r, (int, float)) else r
        hs = (w / 2, d / 2, h / 2)
        R = tuple(min(R[i], hs[i] * 0.999) for i in range(3))
        ax = [_axis(hs[i], R[i], k, (xs, ys, zs)[i]) for i in range(3)]
        n = [len(a) for a in ax]; idx = {}; vs = []; fs = []

        def vid(t):
            if t not in idx:
                q = V((ax[0][t[0]][0], ax[1][t[1]][0], ax[2][t[2]][0]))
                dd = V((ax[0][t[0]][1], ax[1][t[1]][1], ax[2][t[2]][1]))
                if dd.length > 0: dd.normalize()
                idx[t] = len(vs); vs.append(q + V((dd.x * R[0], dd.y * R[1], dd.z * R[2])))
            return idx[t]

        for a in range(3):
            b, c = (a + 1) % 3, (a + 2) % 3
            for e in (0, n[a] - 1):
                for i in range(n[b] - 1):
                    for j in range(n[c] - 1):
                        q = []
                        for ib, ic in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                            t = [0, 0, 0]; t[a] = e; t[b] = ib; t[c] = ic; q.append(vid(tuple(t)))
                        fs.append(q)
        if warp: vs = [warp(v) for v in vs]
        return s._add(vs, fs, mat, M)

    def box(s, w, d, h, mat=None, M=None):
        return s.soap(w, d, h, 0, 0, mat=mat, M=M)

    def recess(s, faces, depth, mat=None, scale=1.0):
        """Push a face region inwards with walls (real thickness, no booleans)."""
        faces = [f for f in faces if f.is_valid]; fset = set(faces)
        nrm = sum((f.normal for f in faces), V()).normalized()
        vl = {v for f in faces for v in f.verts}
        cen = sum((v.co for v in vl), V()) / len(vl)
        vmap = {v: s.bm.verts.new(cen + (v.co - cen) * scale - nrm * depth * s.u) for v in vl}
        new = []; floor = []
        for f in faces:
            nf = s.bm.faces.new([vmap[v] for v in f.verts]); floor.append(nf)
            nf.material_index = s.mi(mat) if mat else f.material_index; nf.smooth = f.smooth; new.append(nf)
        for f in faces:
            for e in f.edges:
                if sum(1 for lf in e.link_faces if lf in fset) == 1:
                    a, b = e.verts
                    wf = s.bm.faces.new([a, b, vmap[b], vmap[a]])
                    wf.material_index = s.mi(mat) if mat else f.material_index; wf.smooth = False; new.append(wf)
        bmesh.ops.delete(s.bm, geom=faces, context='FACES_ONLY')
        isl = set(new); stack = list(new)
        while stack:
            f = stack.pop()
            for e in f.edges:
                for lf in e.link_faces:
                    if lf not in isl: isl.add(lf); stack.append(lf)
        bmesh.ops.recalc_face_normals(s.bm, faces=list(isl))
        for f in isl: f.normal_update()
        return floor

    def tube(s, pts, r, seg=10, fillet=0, fseg=5, caps=(1, 1), mat=None, M=None, closed=False, up=None, rs=None):
        P = [V(p) for p in pts] if closed else _fillet(pts, fillet, fseg)
        n = len(P); vs = []; fs = []; tang = []
        for i in range(n):
            a = P[i - 1] if (i > 0 or closed) else P[i]
            b = P[(i + 1) % n] if (i < n - 1 or closed) else P[i]
            tang.append((b - a).normalized())
        t0 = tang[0]; ref = V((0, 0, 1)) if abs(t0.z) < 0.9 else V((1, 0, 0))
        nv = (ref - t0 * ref.dot(t0)).normalized()
        for i in range(n):
            if i > 0:
                nv = tang[i - 1].rotation_difference(tang[i]) @ nv
            if up: nv = V(up)
            nv = (nv - tang[i] * nv.dot(tang[i])).normalized(); bv = tang[i].cross(nv)
            rr = rs[i] if rs else r
            for j in range(seg):
                a = 2 * pi * j / seg; vs.append(P[i] + (nv * cos(a) + bv * sin(a)) * rr)
        for i in range(n if closed else n - 1):
            i2 = (i + 1) % n
            for j in range(seg):
                j2 = (j + 1) % seg; fs.append((i * seg + j, i * seg + j2, i2 * seg + j2, i2 * seg + j))
        if not closed:
            for end, ring in ((0, 0), (1, n - 1)):
                if caps[end]:
                    c = len(vs); vs.append(P[ring])
                    for j in range(seg): fs.append((ring * seg + j, ring * seg + (j + 1) % seg, c))
        return s._add(vs, fs, mat, M)

    def lathe(s, prof, seg=16, mat=None, M=None):
        vs = []; ring = []; fs = []
        for (r, z) in prof:
            if r < 1e-7:
                ring.append((len(vs), 1)); vs.append((0, 0, z))
            else:
                ring.append((len(vs), seg)); vs += [(r * cos(2 * pi * j / seg), r * sin(2 * pi * j / seg), z) for j in range(seg)]
        for a, b in zip(ring, ring[1:]):
            for j in range(seg):
                j2 = (j + 1) % seg
                if a[1] == 1 and b[1] == 1: continue
                if a[1] == 1: fs.append((a[0], b[0] + j, b[0] + j2))
                elif b[1] == 1: fs.append((a[0] + j, b[0], a[0] + j2))
                else: fs.append((a[0] + j, a[0] + j2, b[0] + j2, b[0] + j))
        return s._add(vs, fs, mat, M)

    def cyl(s, r, h, seg=16, b=0.001, mat=None, M=None):
        b = min(b, r * 0.9, h * 0.45)
        return s.lathe([(0, 0), (r - b, 0), (r, b), (r, h - b), (r - b, h), (0, h)], seg, mat, M)

    def sphere(s, r, seg=12, rings=6, mat=None, M=None, sz=1.0):
        return s.lathe([(r * sin(pi * i / rings), -r * sz * cos(pi * i / rings)) for i in range(rings + 1)], seg, mat, M)

    def plane(s, w, d, nx=1, ny=1, mat=None, M=None, fn=None):
        """XY grid, normal +Z. fn(x, y) -> (x, y, z) optionally displaces."""
        vs = [(-w / 2 + w * i / nx, -d / 2 + d * j / ny, 0) for j in range(ny + 1) for i in range(nx + 1)]
        if fn: vs = [fn(*v[:2]) for v in vs]
        fs = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i)
              for j in range(ny) for i in range(nx)]
        return s._add(vs, fs, mat, M, recalc=False)

    def curtain(s, w, h, folds=7, depth=5.0, nx=28, nz=10, tie_y=None, tie_pull=0.0, mat=None, M=None):
        """Pleated hanging fabric panel in XZ plane (normal -Y), width w, height h (z in [0..h])."""
        vs = []
        for j in range(nz + 1):
            v = j / nz  # 0 bottom .. 1 top
            z = v * h
            # subtle natural belly flare toward bottom + optional tie-back gather
            gather = 1.0
            if tie_y is not None:
                dt = abs(v - tie_y)
                gather = 1.0 - tie_pull * math.exp(-(dt / 0.22) ** 2)
            for i in range(nx + 1):
                u = i / nx
                x = (u - 0.5) * w * gather
                if tie_y is not None and tie_pull > 0:
                    # shift toward outer edge (+w/2 if tie_pull>0)
                    x += (1.0 - gather) * w * 0.42
                amp = depth * (0.55 + 0.45 * (1.0 - v))
                y = amp * sin(u * folds * 2 * pi) + 0.35 * amp * sin(u * folds * 4 * pi + 0.7) * (1.0 - v)
                vs.append((x, y, z))
        fs = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i)
              for j in range(nz) for i in range(nx)]
        return s._add(vs, fs, mat, M, smooth=True, recalc=True)

    def pick(s, faces, fn):
        return [f for f in faces if f.is_valid and fn(f.calc_center_median() / s.u, f.normal)]

    def hole(s, front, back, depth):
        """Through-hole with walls: recess the front region to the back surface, then open both ends."""
        fl = s.recess(front, depth)
        bmesh.ops.delete(s.bm, geom=[f for f in fl + back if f.is_valid], context='FACES_ONLY')

    def xform(s, M):
        D = Mx.Diagonal((s.u, s.u, s.u, 1))
        bmesh.ops.transform(s.bm, matrix=D @ _mx(M) @ D.inverted(), verts=s.bm.verts)
        s.bm.normal_update()

    def weight(s, faces, fn):
        if not hasattr(s, 'groups'): s.groups = []
        dl = s.bm.verts.layers.deform.verify()
        for v in {v for f in faces if f.is_valid for v in f.verts}:
            for g, w in fn(v.co / s.u).items():
                if w <= 0.001: continue
                if g not in s.groups: s.groups.append(g)
                v[dl][s.groups.index(g)] = w

    def paint(s, faces, rgba, layer='Mask'):
        lay = s.bm.loops.layers.float_color.get(layer) or s.bm.loops.layers.float_color.new(layer)
        for f in faces:
            if f.is_valid:
                for l in f.loops: l[lay] = rgba

    def paint_fn(s, fn, layer='Mask'):
        lay = s.bm.loops.layers.float_color.get(layer) or s.bm.loops.layers.float_color.new(layer)
        for f in s.bm.faces:
            for l in f.loops: l[lay] = fn(l.vert.co / s.u, f.normal)

    def done(s, col, parent=None, angle=38, wn=True, **props):
        me = bpy.data.meshes.new(s.name); s.bm.normal_update(); s.bm.to_mesh(me); s.bm.free()
        for m in s.mats: me.materials.append(m)
        me.set_sharp_from_angle(angle=rad(angle))
        ob = bpy.data.objects.new(s.name, me); col.objects.link(ob)
        for g in getattr(s, 'groups', []): ob.vertex_groups.new(name=g)
        if wn:
            m = ob.modifiers.new('WeightedNormal', 'WEIGHTED_NORMAL'); m.keep_sharp = True
        if parent: ob.parent = parent
        for k, v in props.items(): ob[k] = v
        return ob


def text(name, body, size, col, mat=None, M=None, font='mono', extrude=0.0, offset=0.0, align='CENTER', parent=None, mesh=True, res=2, **props):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size; cu.extrude = extrude; cu.offset = offset
    cu.align_x = align; cu.align_y = 'CENTER'; cu.resolution_u = res
    f = FONTS.get(font)
    if f and os.path.exists(f): cu.font = bpy.data.fonts.load(f, check_existing=True)
    ob = bpy.data.objects.new(name, cu); (bpy.context.scene.collection if mesh else col).objects.link(ob)
    if mesh:
        bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)
        ob = bpy.data.objects.new(name, me); col.objects.link(ob)
    if mat: ob.data.materials.append(mat)
    ob.matrix_world = _mx(M)
    if parent:
        ob.parent = parent; ob.matrix_basis = _mx(M)
    for k, v in props.items(): ob[k] = v
    return ob


def empty(name, col, parent=None, M=None, size=0.05, kind='PLAIN_AXES'):
    e = bpy.data.objects.new(name, None); e.empty_display_size = size; e.empty_display_type = kind
    col.objects.link(e)
    if parent: e.parent = parent
    e.matrix_basis = _mx(M)
    return e


def uv_quad(name, col, w, h, mat, M=None, parent=None, **props):
    """Single planar quad in XZ facing -Y (normal (0,-1,0)) with exact 0..1 UV + UV_Wear preserved."""
    bm = bmesh.new()
    u1 = bm.loops.layers.uv.new('UV')
    u2 = bm.loops.layers.uv.new('UV_Wear')
    hw, hh = w * 0.5, h * 0.5
    vs = [bm.verts.new(p) for p in ((-hw, 0.0, -hh), (hw, 0.0, -hh), (hw, 0.0, hh), (-hw, 0.0, hh))]
    f = bm.faces.new(vs)
    for lp, uv in zip(f.loops, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))):
        lp[u1].uv = uv; lp[u2].uv = uv
    me = bpy.data.meshes.new(name); bm.normal_update(); bm.to_mesh(me); bm.free()
    if mat: me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); col.objects.link(ob)
    if parent: ob.parent = parent
    ob.matrix_basis = _mx(M)
    ob['keep_uv'] = 1
    for k, v in props.items(): ob[k] = v
    return ob


# ---------------------------------------------------------------- rigging
def armature(name, col, bones, parent=None):
    ad = bpy.data.armatures.new(name); ob = bpy.data.objects.new(name, ad); col.objects.link(ob)
    if parent: ob.parent = parent
    vl = bpy.context.view_layer; vl.update()
    for o in bpy.context.selected_objects: o.select_set(False)
    vl.objects.active = ob; ob.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for bn, head, tail, par, z in bones:
        eb = ad.edit_bones.new(bn); eb.head = head; eb.tail = tail
        if par: eb.parent = ad.edit_bones[par]
        eb.align_roll(V(z))
    bpy.ops.object.mode_set(mode='OBJECT')
    ob.select_set(False)
    for pb in ob.pose.bones: pb.rotation_mode = 'XYZ'
    ad.display_type = 'STICK'; ob.show_in_front = True
    return ob


def bone_parent(ob, arm, bone):
    b = arm.data.bones[bone]
    ob.parent = arm; ob.parent_type = 'BONE'; ob.parent_bone = bone
    ob.matrix_parent_inverse = (b.matrix_local @ Mx.Translation((0, b.length, 0))).inverted()


def limit(arm, bone, x=None, y=None, z=None):
    pb = arm.pose.bones[bone]; c = pb.constraints.new('LIMIT_ROTATION'); c.owner_space = 'LOCAL'
    for i, (ax, rng) in enumerate((('x', x), ('y', y), ('z', z))):
        setattr(c, 'use_limit_' + ax, True)
        lo, hi = rng if rng else (0, 0)
        setattr(c, 'min_' + ax, rad(lo)); setattr(c, 'max_' + ax, rad(hi))
        pb.lock_rotation[i] = rng is None
    pb.lock_location = (True, True, True)


def pose(arm, d, key=None):
    for bn, e in d.items():
        pb = arm.pose.bones[bn]; pb.rotation_euler = [rad(a) for a in e]
        if key is not None: pb.keyframe_insert('rotation_euler', frame=key)


def driver(idblock, path, expr, vars_, index=-1):
    fc = idblock.driver_add(path, index) if index >= 0 else idblock.driver_add(path)
    d = fc.driver; d.type = 'SCRIPTED'; d.expression = expr
    for n, (idb, dp) in vars_.items():
        v = d.variables.new(); v.name = n; v.type = 'SINGLE_PROP'
        v.targets[0].id = idb; v.targets[0].data_path = dp
    return fc


# ---------------------------------------------------------------- assets / bays
def _cell(a):
    d = a['dims']
    m = max(d[0], d[1]) / 100 if d and len(d) >= 2 else 3.4
    return max(2.6, m * 1.15 + 1.4)


def bay_origin(aid):
    x = 0.0
    for a in SPEC['assets']:
        if a['col'] != A[aid]['col']: continue
        c = _cell(a)
        if a['id'] == aid: return V((x + c / 2, ROWY[a['col']], 0))
        x += c + 1.2


def asset(aid):
    c = coll(aid, root_coll(A[aid]['col']))
    r = empty(aid, c, M=bay_origin(aid), size=0.1, kind='ARROWS')
    return c, r


def asset_meshes(aid, dims_only=False):
    return [o for o in bpy.data.collections[aid].objects if o.type == 'MESH' and not (dims_only and o.get('nodim'))]


def bbox(objs):
    dg = bpy.context.evaluated_depsgraph_get(); lo = V((1e9,) * 3); hi = V((-1e9,) * 3)
    for o in objs:
        e = o.evaluated_get(dg)
        for c in e.bound_box:
            p = e.matrix_world @ V(c)
            lo = V(map(min, lo, p)); hi = V(map(max, hi, p))
    return lo, hi


def uv_asset(aid, names=('UV', 'UV_Wear')):
    obs = asset_meshes(aid); seen = set(); uniq = []
    for o in obs:
        if o.get('keep_uv'): continue
        if o.data.name not in seen and len(o.data.polygons): seen.add(o.data.name); uniq.append(o)
    if not uniq: return
    vl = bpy.context.view_layer; vl.update()
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in uniq:
        if not o.data.uv_layers: o.data.uv_layers.new(name=names[0])
        o.select_set(True)
    vl.objects.active = uniq[0]
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=rad(66), island_margin=0.002, scale_to_bounds=False)
    try: bpy.ops.uv.pack_islands(margin=0.002)
    except Exception as e: print('pack skipped', aid, e)
    bpy.ops.object.mode_set(mode='OBJECT')
    for o in uniq:
        o.select_set(False); me = o.data
        if len(me.uv_layers) < 2:
            src = me.uv_layers[0]; dst = me.uv_layers.new(name=names[1])
            buf = [0.0] * (len(me.loops) * 2); src.uv.foreach_get('vector', buf); dst.uv.foreach_set('vector', buf)


def light(name, col, kind, energy, M, color=(1, 1, 1), size=0.5, spot=45, blend=0.3, parent=None, K=None, **kw):
    l = bpy.data.lights.new(name, kind); l.energy = energy; l.color = color[:3]
    if K: l.use_temperature = True; l.temperature = K
    if kind == 'AREA': l.size = size
    elif kind == 'SPOT': l.spot_size = rad(spot); l.spot_blend = blend; l.shadow_soft_size = size
    else: l.shadow_soft_size = size
    for k, v in kw.items(): setattr(l, k, v)
    o = bpy.data.objects.new(name, l); col.objects.link(o)
    if parent: o.parent = parent
    o.matrix_basis = _mx(M)
    return o


def look_at(pos, target, roll=0):
    d = (V(target) - V(pos)).normalized()
    q = d.to_track_quat('-Z', 'Y')
    return Mx.Translation(pos) @ q.to_matrix().to_4x4() @ Mx.Rotation(rad(roll), 4, 'Z')


def camera(name, col, pos, target, lens=50, fstop=None, focus=None, parent=None, clip=(0.05, 200), roll=0):
    c = bpy.data.cameras.new(name); c.lens = lens; c.sensor_width = 36; c.clip_start, c.clip_end = clip
    if fstop:
        c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.dof.aperture_blades = 7
        c.dof.focus_distance = (V(focus if focus is not None else target) - V(pos)).length
    o = bpy.data.objects.new(name, c); col.objects.link(o)
    if parent: o.parent = parent
    o.matrix_basis = look_at(pos, target, roll)
    return o


def bay(aid, az=-35, el=16, room=False, note=''):
    import mats
    c = coll(aid + '_bay', bpy.data.collections[aid]); org = bay_origin(aid)
    bpy.context.scene.frame_set(20)
    lo, hi = bbox(asset_meshes(aid)) if asset_meshes(aid) else (org - V((.3, .3, 0)), org + V((.3, .3, .6)))
    cen = (lo + hi) / 2; R = max((hi - lo).length / 2, 0.02)
    cell = _cell(A[aid]); d = A[aid]['dims']
    if not room:
        b = B(aid + '_floor'); S = cell - 0.1
        b.plane(S, S, 1, 1, mats.get('Bay_Cyc'))
        b.done(c, wn=False, fade=S / 2).location = (cen.x, cen.y, min(lo.z, org.z))
    lab = '%s   %s cm' % (aid, ' x '.join(str(x) for x in d)) if d else aid
    sz = max(0.0015, min(0.09, R * 0.09))
    lp0 = V((cen.x, cen.y, min(lo.z, org.z) + 0.001)) + Mx.Rotation(rad(az), 3, 'Z') @ V((0, -R * 0.9, 0))
    text(aid + '_label', lab + ('   ' + note if note else ''), sz, c, mats.get('Bay_Label'),
         M=Mx.Translation(lp0) @ Mx.Rotation(rad(az), 4, 'Z'), mesh=False)
    lens = 50 if not room else 24; half = math.atan(13.5 / lens) * 0.92
    dist = R / sin(half) if not room else R * 1.55
    dr = V((sin(rad(az)) * cos(rad(el)), -cos(rad(az)) * cos(rad(el)), sin(rad(el))))
    if room: dr = V((sin(rad(az)) * cos(rad(42)), -cos(rad(az)) * cos(rad(42)), sin(rad(42))))
    camera(aid + '_cam', c, cen + dr * dist, cen, lens=lens, clip=(0.01, 300))
    L = R * 3.2 if not room else R * 0.5
    e = 16 * L * L if not room else 320

    def lp(a, h, k): return cen + V((sin(rad(a)), -cos(rad(a)), h)).normalized() * L * k
    if room:
        for i, (x, y) in enumerate(((-.25, -.25), (.25, .25), (-.25, .25))):
            p = V((cen.x + x * (hi.x - lo.x), cen.y + y * (hi.y - lo.y), hi.z - 0.5))
            light('%s_L%d' % (aid, i), c, 'AREA', e, look_at(p, p - V((0, 0, 1))), size=1.8, K=(3400, 4800, 4000)[i])
    else:
        light(aid + '_key', c, 'AREA', e, look_at(lp(az - 38, 0.75, 1), cen), size=R * 1.6, K=3800)
        light(aid + '_fill', c, 'AREA', e * 0.28, look_at(lp(az + 55, 0.25, 1.1), cen), size=R * 3.0, K=6800)
        light(aid + '_rim', c, 'AREA', e * 1.5, look_at(lp(az + 160, 0.9, 1.0), cen), size=R * 1.2, K=5400)
    return c


def place(aid, col, M=None, age=None, own_data=False, skip=(), **props):
    src = bpy.data.collections[aid]; mp = {}
    for o in src.objects:
        if o.get('variant') in skip and o.get('variant'): continue
        c = o.copy()
        if own_data and o.data: c.data = o.data.copy()
        col.objects.link(c); mp[o] = c
    for o, c in mp.items():
        if o.parent in mp:
            c.parent = mp[o.parent]; c.parent_type = o.parent_type
            if o.parent_type == 'BONE': c.parent_bone = o.parent_bone
            c.matrix_parent_inverse = o.matrix_parent_inverse.copy()
        elif o.parent is not None: c.parent = None
        for m in c.modifiers:
            if getattr(m, 'object', None) in mp: m.object = mp[m.object]
        cons = list(c.constraints) + ([k for pb in c.pose.bones for k in pb.constraints] if c.type == 'ARMATURE' else [])
        for k in cons:
            if getattr(k, 'target', None) in mp: k.target = mp[k.target]
        ad = c.animation_data
        if ad:
            ad.action = None
            for fc in ad.drivers:
                for v in fc.driver.variables:
                    for t in v.targets:
                        if t.id in mp: t.id = mp[t.id]
        c.visible_camera = True
        if c.type == 'MESH':
            if age is not None: c['age'] = o['age_lock'] if o.get('age_lock') is not None else age
            for k, v in props.items(): c[k] = v
    root = mp[bpy.data.objects[aid]]
    root.matrix_basis = _mx(M)
    return root, {o.name: c for o, c in mp.items()}


def tris_of(objs):
    dg = bpy.context.evaluated_depsgraph_get(); n = 0
    for o in objs:
        me = o.evaluated_get(dg).data
        n += sum(len(p.vertices) - 2 for p in me.polygons)
    return n


def render_setup(sc, res=(3840, 2880), pct=50, samples=192):
    sc.render.engine = 'CYCLES'; c = sc.cycles
    c.device = 'CPU'; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.02
    c.use_denoising = True
    try:
        c.denoiser = 'OPENIMAGEDENOISE'
        c.denoising_prefilter = 'ACCURATE'
    except TypeError: pass
    c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 4; c.transmission_bounces = 6
    c.transparent_max_bounces = 16; c.volume_bounces = 0
    c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_direct = 14.0; c.sample_clamp_indirect = 8
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.resolution_percentage = pct
    sc.render.fps = SPEC['render']['fps']; sc.render.film_transparent = False
    sc.render.image_settings.file_format = 'PNG'
    sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 1.0
    try:
        sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    except TypeError: pass
    sc['preset'] = '4K-ready: 3840x2880 (4:3) at %d%% = 1920x1440 master; set 100%% for UHD' % pct


def film_compositor(sc, name, bloom_thresh=1.2, bloom_strength=0.22, bloom_size=0.65, bloom_tint=(1.0, 0.94, 0.86, 1.0),
                    lift=(1.0, 1.0, 1.0, 1.0), gamma=(1.0, 1.0, 1.0, 1.0), gain=(1.0, 1.0, 1.0, 1.0),
                    vignette=0.28, lens_dist=-0.008, dispersion=0.004):
    """Unified 35mm optical finishing: subtle halation/bloom, film color balance, micro lens optics & soft vignette."""
    ng = bpy.data.node_groups.get(name) or bpy.data.node_groups.new(name, 'CompositorNodeTree')
    ng.nodes.clear()
    if not ng.interface.items_tree:
        ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    N, L = ng.nodes, ng.links
    rl = N.new('CompositorNodeRLayers')
    rl.scene = sc

    gl = N.new('CompositorNodeGlare')
    for k, v in (('Type', 'BLOOM'), ('Quality', 'HIGH')):
        try: gl.inputs[k].default_value = v
        except (TypeError, ValueError):
            try: gl.inputs[k].default_value = v.title()
            except Exception: pass
    gl.inputs['Threshold'].default_value = bloom_thresh
    gl.inputs['Strength'].default_value = bloom_strength
    gl.inputs['Size'].default_value = bloom_size
    gl.inputs['Saturation'].default_value = 1.08
    gl.inputs['Tint'].default_value = bloom_tint
    L.new(rl.outputs['Image'], gl.inputs['Image'])

    cb = N.new('CompositorNodeColorBalance')
    for v in ('LIFT_GAMMA_GAIN', 'Lift/Gamma/Gain'):
        try: cb.inputs['Type'].default_value = v; break
        except (TypeError, ValueError): pass
    rgba_in = {s.name: s for s in cb.inputs if s.type == 'RGBA'}
    if 'Lift' in rgba_in: rgba_in['Lift'].default_value = lift
    if 'Gamma' in rgba_in: rgba_in['Gamma'].default_value = gamma
    if 'Gain' in rgba_in: rgba_in['Gain'].default_value = gain
    L.new(gl.outputs['Image'], cb.inputs['Image'])

    ld = N.new('CompositorNodeLensdist')
    ld.inputs['Distortion'].default_value = lens_dist
    ld.inputs['Dispersion'].default_value = dispersion
    try: ld.inputs['Fit'].default_value = True
    except Exception: pass
    L.new(cb.outputs['Image'], ld.inputs['Image'])

    prev = ld.outputs['Image']
    if vignette > 0.001:
        em = N.new('CompositorNodeEllipseMask')
        em.inputs['Position'].default_value = (0.5, 0.5)
        em.inputs['Size'].default_value = (0.86, 0.86)
        bl = N.new('CompositorNodeBlur')
        bl.inputs['Size'].default_value = (180.0, 180.0)
        L.new(em.outputs['Mask'], bl.inputs['Image'])
        mx = N.new('ShaderNodeMix')
        mx.data_type = 'RGBA'
        mx.blend_type = 'MULTIPLY'
        mx.inputs['Factor'].default_value = vignette
        L.new(prev, mx.inputs[6])
        L.new(bl.outputs['Image'], mx.inputs[7])
        prev = mx.outputs[2]

    go = N.new('NodeGroupOutput')
    L.new(prev, go.inputs[0])
    sc.compositing_node_group = ng
    sc.render.use_compositing = True


def world(name, top, bottom, strength=1.0):
    w = bpy.data.worlds.new(name); w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
    tc = nt.nodes.new('ShaderNodeTexCoord'); sx = nt.nodes.new('ShaderNodeSeparateXYZ')
    rp = nt.nodes.new('ShaderNodeValToRGB'); bg = nt.nodes.new('ShaderNodeBackground'); out = nt.nodes.new('ShaderNodeOutputWorld')
    nt.links.new(tc.outputs['Generated'], sx.inputs[0]); nt.links.new(sx.outputs['Z'], rp.inputs[0])
    rp.color_ramp.elements[0].position = 0.35; rp.color_ramp.elements[0].color = hexc(bottom)
    rp.color_ramp.elements[1].position = 0.75; rp.color_ramp.elements[1].color = hexc(top)
    nt.links.new(rp.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = strength
    nt.links.new(bg.outputs[0], out.inputs[0])
    return w


def save():
    bpy.ops.wm.save_as_mainfile(filepath=MASTER, compress=True)


def init():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for c in list(bpy.data.collections): bpy.data.collections.remove(c)
    sc = bpy.context.scene; sc.name = 'ASSETS'
    sc.world = world('WLD_Studio', '#0A090D', '#030305', 1.0)
    render_setup(sc)
    for k in ROOTS: root_coll(k)
    sc.frame_start = 1; sc.frame_end = 60; sc.frame_set(1)


def finish(aid, uv=('UV', 'UV_Wear'), **kw):
    for o in asset_meshes(aid):
        if 'age' not in o: o['age'] = 0
    bpy.context.scene.frame_set(1)
    if uv: uv_asset(aid, uv)
    bay(aid, **kw)
    bpy.context.scene.frame_set(1)
    print('BUILT %-24s tris %6d / %s' % (aid, tris_of(asset_meshes(aid)), A[aid]['tris']))


def wall(b, axis, pos, u0, u1, z0, z1, t, openings=(), mat_lo=None, mat_hi=None, zsplit=None):
    pieces = []; cur = u0
    for (a, e, za, ze) in sorted(openings):
        if a > cur: pieces.append((cur, a, z0, z1))
        if za > z0: pieces.append((a, e, z0, za))
        if ze < z1: pieces.append((a, e, ze, z1))
        cur = e
    if cur < u1: pieces.append((cur, u1, z0, z1))
    for (a, e, za, ze) in pieces:
        for (lo, hi, m) in (((za, min(ze, zsplit), mat_lo), (max(za, zsplit), ze, mat_hi)) if zsplit else ((za, ze, mat_hi),)):
            if hi - lo < 1e-6: continue
            if axis == 'x': b.box(e - a, t, hi - lo, m, T((a + e) / 2, pos, (lo + hi) / 2))
            else: b.box(t, e - a, hi - lo, m, T(pos, (a + e) / 2, (lo + hi) / 2))


# Stage layout shared by set builders and scene assembly (metres, room origin = floor centre)
LAY = {
    'class': {'W': 6.0, 'D': 7.5, 'H': 3.0, 't': 0.08, 'door_y': (1.6, 2.5),
              'win_y': ((-3.05, -1.55), (-0.75, 0.75), (1.55, 3.05)), 'win_z': (0.9, 2.3),
              'cols': (-1.5, 0.0, 1.5), 'rows': (-2.7, -1.65, -0.6, 0.45),
              'front_desk': (0.0, 2.0), 'robot_chair': (0.0, 1.45), 'cart': (0.75, -3.05)},
    'ops': {'W': 11.0, 'D': 7.6, 'H': 4.2, 't': 0.14, 'door_y': (-0.45, 0.45), 'axis_y': 0.0,
            'table': (3.55, 0.0, 0.72, 1.54, 0.64), 'laptop_x': 3.55, 'robot_x': 2.965, 'chair_x': 3.025,
            'her': (-0.35, 0.0), 'rack': (4.75, -2.55), 'bays_x': (-4.0, -2.4, -0.8, 0.8, 2.4, 4.0)},
    'cozy': {'W': 5.4, 'D': 4.6, 'H': 2.85, 't': 0.10, 'door_y': (-0.82, 0.08),
             'win_x': (-0.55, 1.35), 'win_z': (0.88, 2.22), 'axis_y': 0.07,
             'desk_x': 2.12, 'desk_h': 0.64, 'laptop_x': 2.13, 'robot_x': 1.545, 'chair_x': 1.605,
             'bookcase': (0.15, -2.02), 'armchair': (0.92, -0.96)},
}


def place_obj(name, col, M=None, new_name=None, **props):
    c = bpy.data.objects[name].copy(); c.parent = None; col.objects.link(c); c.matrix_basis = _mx(M); c.visible_camera = True
    if new_name: c.name = new_name
    for k, v in props.items(): c[k] = v
    return c


# ---------------------------------------------------------------- stage helpers
def stage(name, top, bottom, strength):
    sc = bpy.data.scenes.new(name); render_setup(sc); sc.world = world('WLD_' + name, top, bottom, strength)
    root = bpy.data.collections.new(name + '_STAGE'); sc.collection.children.link(root)
    return sc, {k: coll('%s_%s' % (name, k), root) for k in ('Set', 'Props', 'Chars', 'Lights', 'Cameras', 'FX', 'UI')}


def ev(sc):
    vl = sc.view_layers[0]; vl.update(); return vl.depsgraph


def world_pt(sc, ob, p=(0, 0, 0)):
    return ob.evaluated_get(ev(sc)).matrix_world @ V(p)


def bone_tip(sc, arm, bone):
    a = arm.evaluated_get(ev(sc)); pb = a.pose.bones[bone]
    return a.matrix_world @ pb.tail, (a.matrix_world.to_3x3() @ (pb.tail - pb.head)).normalized()


def reach(sc, arm, tip, target, dofs, aim=None, w_aim=0.06):
    target = V(target); aim = V(aim).normalized() if aim else None

    def err():
        p, d = bone_tip(sc, arm, tip)
        return (p - target).length + (w_aim * (d - aim).length if aim else 0)
    best = err(); step = 16.0
    while step > 0.15:
        moved = False
        for bn, ax, lo, hi in dofs:
            pb = arm.pose.bones[bn]; cur = math.degrees(pb.rotation_euler[ax])
            for s in (step, -step):
                v = min(max(cur + s, lo), hi)
                if abs(v - cur) < 1e-6: continue
                pb.rotation_euler[ax] = rad(v); e = err()
                if e < best - 1e-6: best = e; cur = v; moved = True
                else: pb.rotation_euler[ax] = rad(cur)
        if not moved: step /= 2
    return best


def frame(z, yhint):
    z = V(z).normalized(); y = V(yhint); y = (y - z * y.dot(z)).normalized(); x = y.cross(z)
    return Mx((x, y, z)).transposed().to_4x4()


def hang(a, b, sag, n=8):
    a, b = V(a), V(b)
    return [a.lerp(b, i / n) - V((0, 0, sag * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]


def run(name, col, pts, r=0.004, mat='Cable', fillet=0.05, seg=5):
    import mats
    b = B(name, 1.0); b.tube(pts, r, seg, fillet, 3, mat=mats.get(mat)); return b.done(col, wn=False)


def apply_state(sc, state):
    for o in sc.collection.all_objects:
        if o is None: continue
        if o.get('only_state'): o.hide_render = o['only_state'] != state; o.hide_viewport = o.hide_render
        if o.get('on_state'): o['on'] = 1.0 if o['on_state'] == state else 0.0
        if o.get('not_state'): o.hide_render = o['not_state'] == state; o.hide_viewport = o.hide_render
        if o.get('glow_state'): o['glow'] = o['glow_on'] if o['glow_state'] == state else 0.0
    sc['state'] = state


def cam(sc, sub, name, pos, target, lens=50, fstop=None, state=None, note='', roll=0, res=None, focus=None):
    c = camera(name, sub['Cameras'], pos, target, lens=lens, fstop=fstop, focus=focus, roll=roll, clip=(0.02, 100))
    c['state'] = state or ''; c['note'] = note
    if res: c['res'] = res
    return c
