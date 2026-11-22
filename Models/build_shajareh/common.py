"""Standalone Blender 5.2 geometry, scene, camera, lighting, and compositor toolkit
for the Shajareh Tayyebeh Primary School & Neighbourhood production scene.
Real-world metric scale: 1 Blender Unit = 1 metre.
"""
import math
import os
import random
from math import radians as rad, sin, cos, tan, pi
import bpy
import bmesh
from mathutils import Vector as V, Matrix as Mx, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.dirname(HERE)
TEX_DIR = os.path.join(MODELS_DIR, 'shajareh_textures')
PREV_DIR = os.path.join(MODELS_DIR, 'previews', 'shajareh_tayyebeh')
OUT_BLEND = os.path.join(MODELS_DIR, 'Shajareh_Tayyebeh_Strike.blend')


def hexc(h, a=1.0):
    """Convert sRGB hex string to scene-linear RGBA tuple."""
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (a,)


def T(x=0.0, y=0.0, z=0.0, rx=0.0, ry=0.0, rz=0.0, sx=1.0, sy=1.0, sz=1.0):
    """4x4 TRS matrix with Euler angles in degrees."""
    m = Mx.Translation((x, y, z)) @ Euler((rad(rx), rad(ry), rad(rz)), 'XYZ').to_matrix().to_4x4()
    if sx != 1.0 or sy != 1.0 or sz != 1.0:
        m = m @ Mx.Diagonal((sx, sy, sz, 1.0))
    return m


def _mx(M):
    if M is None:
        return Mx.Identity(4)
    if isinstance(M, Mx):
        return M
    return Mx.Translation(M)


def look_at(pos, target, roll=0.0, up=(0.0, 0.0, 1.0)):
    """Camera/light world transform matrix at pos aimed cleanly at target (-Z forward, +Y up)."""
    pos = V(pos)
    target = V(target)
    d = (target - pos).normalized()
    q = d.to_track_quat('-Z', 'Y')
    return Mx.Translation(pos) @ q.to_matrix().to_4x4() @ Mx.Rotation(rad(roll), 4, 'Z')


def get_coll(name, parent=None, scene=None):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        target_parent = parent if parent is not None else (scene or bpy.context.scene).collection
        target_parent.children.link(c)
    return c


def make_empty(name, col, parent=None, M=None, size=0.25, kind='PLAIN_AXES'):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = size
    e.empty_display_type = kind
    col.objects.link(e)
    if parent is not None:
        e.parent = parent
    e.matrix_basis = _mx(M)
    return e


def link_instance(name, mesh_data, col, M=None, parent=None, **props):
    """Create a lightweight object sharing mesh_data (zero duplicate geometry memory)."""
    ob = bpy.data.objects.new(name, mesh_data)
    col.objects.link(ob)
    if parent is not None:
        ob.parent = parent
    ob.matrix_basis = _mx(M)
    for k, v in props.items():
        ob[k] = v
    return ob


def _axis_pts(half, r, k, extra=()):
    if k == 0 or r <= 0:
        return [(-half, -1.0)] + [(e, 0.0) for e in sorted(extra) if -half < e < half] + [(half, 1.0)]
    inner_h = half - r
    inner = sorted(set([-inner_h, inner_h] + [e for e in extra if -inner_h + 1e-6 < e < inner_h - 1e-6]))
    return (
        [(-inner_h, -tan(pi / 4.0 * j / k)) for j in range(k, 0, -1)]
        + [(p, 0.0) for p in inner]
        + [(inner_h, tan(pi / 4.0 * j / k)) for j in range(1, k + 1)]
    )


def fillet_pts(pts, radius, seg=4):
    pts = [V(p) for p in pts]
    if radius <= 0.0 or len(pts) < 3:
        return pts
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        a, b, c = pts[i - 1], pts[i], pts[i + 1]
        u = (a - b)
        w = (c - b)
        if u.length < 1e-6 or w.length < 1e-6:
            out.append(b)
            continue
        u.normalize()
        w.normalize()
        ang = u.angle(w)
        if ang > pi - 1e-3 or ang < 1e-3:
            out.append(b)
            continue
        t = min(radius / tan(ang / 2.0), (a - b).length * 0.45, (c - b).length * 0.45)
        rr = t * tan(ang / 2.0)
        cen = b + (u + w).normalized() * (rr / sin(ang / 2.0))
        v0 = b + u * t - cen
        v1 = b + w * t - cen
        axis = v0.cross(v1)
        if axis.length < 1e-6:
            out.append(b)
            continue
        axis.normalize()
        tot = v0.angle(v1)
        for j in range(seg + 1):
            out.append(cen + Mx.Rotation(tot * j / seg, 3, axis) @ v0)
    out.append(pts[-1])
    return out


class MeshBuilder:
    """Clean procedural bmesh builder with multi-material, smooth/sharp shading, and UV helpers."""

    def __init__(self, name, scale=1.0):
        self.name = name
        self.bm = bmesh.new()
        self.mats = []
        self.u = scale

    def mi(self, mat):
        if mat is None:
            return 0
        if mat not in self.mats:
            self.mats.append(mat)
        return self.mats.index(mat)

    def _add(self, vs, fs, mat=None, M=None, smooth=True, recalc=True, uvs=None):
        mat_x = Mx.Diagonal((self.u, self.u, self.u, 1.0)) @ _mx(M)
        bv = [self.bm.verts.new(mat_x @ V(v)) for v in vs]
        mi = self.mi(mat)
        uv_lay = self.bm.loops.layers.uv.verify() if uvs is not None else None
        out = []
        for fi, f in enumerate(fs):
            try:
                bf = self.bm.faces.new([bv[i] for i in f])
            except ValueError:
                continue
            bf.material_index = mi
            bf.smooth = smooth
            if uvs is not None:
                fuv = uvs[fi]
                for lp, uv in zip(bf.loops, fuv):
                    lp[uv_lay].uv = uv
            out.append(bf)
        if recalc and out:
            bmesh.ops.recalc_face_normals(self.bm, faces=out)
        for f in out:
            f.normal_update()
        return out

    def soap(self, w, d, h, r=0.004, k=2, xs=(), ys=(), zs=(), mat=None, M=None, smooth=True):
        """Chamfered/rounded box centered at origin."""
        R = (r, r, r) if isinstance(r, (int, float)) else r
        hs = (w * 0.5, d * 0.5, h * 0.5)
        R = tuple(min(R[i], hs[i] * 0.995) for i in range(3))
        ax = [_axis_pts(hs[i], R[i], k, (xs, ys, zs)[i]) for i in range(3)]
        n = [len(a) for a in ax]
        idx = {}
        vs = []
        fs = []

        def vid(t):
            if t not in idx:
                q = V((ax[0][t[0]][0], ax[1][t[1]][0], ax[2][t[2]][0]))
                dd = V((ax[0][t[0]][1], ax[1][t[1]][1], ax[2][t[2]][1]))
                if dd.length > 0:
                    dd.normalize()
                idx[t] = len(vs)
                vs.append(q + V((dd.x * R[0], dd.y * R[1], dd.z * R[2])))
            return idx[t]

        for a in range(3):
            b, c = (a + 1) % 3, (a + 2) % 3
            for e in (0, n[a] - 1):
                for i in range(n[b] - 1):
                    for j in range(n[c] - 1):
                        q = []
                        for ib, ic in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                            t = [0, 0, 0]
                            t[a] = e
                            t[b] = ib
                            t[c] = ic
                            q.append(vid(tuple(t)))
                        fs.append(q)
        return self._add(vs, fs, mat, M, smooth=smooth)

    def box(self, w, d, h, mat=None, M=None, smooth=False):
        return self.soap(w, d, h, 0.0, 0, mat=mat, M=M, smooth=smooth)

    def lathe(self, prof, seg=24, mat=None, M=None, smooth=True, axis='Z', uv_axial=None):
        """Revolve (r, z_or_y) profile around axis ('Z' or 'Y'). Optional uv_axial=(u0, u1) maps cylinder UVs."""
        vs = []
        ring = []
        fs = []
        fuvs = [] if uv_axial is not None else None
        zs = [p[1] for p in prof]
        zmin, zmax = min(zs), max(zs)
        zspan = max(zmax - zmin, 1e-6)
        for (r, z) in prof:
            if r < 1e-6:
                ring.append((len(vs), 1, z))
                vs.append((0.0, 0.0, z) if axis == 'Z' else (0.0, z, 0.0))
            else:
                ring.append((len(vs), seg, z))
                for j in range(seg):
                    ang = 2.0 * pi * j / seg
                    if axis == 'Z':
                        vs.append((r * cos(ang), r * sin(ang), z))
                    else:
                        vs.append((r * cos(ang), z, r * sin(ang)))
        for a, b in zip(ring, ring[1:]):
            ua = (a[2] - zmin) / zspan
            ub = (b[2] - zmin) / zspan
            if uv_axial is not None:
                ua = uv_axial[0] + ua * (uv_axial[1] - uv_axial[0])
                ub = uv_axial[0] + ub * (uv_axial[1] - uv_axial[0])
            for j in range(seg):
                j2 = (j + 1) % seg
                va = j / seg
                vb = (j + 1) / seg
                if a[1] == 1 and b[1] == 1:
                    continue
                if a[1] == 1:
                    fs.append((a[0], b[0] + j, b[0] + j2))
                    if fuvs is not None:
                        fuvs.append(((ua, va), (ub, va), (ub, vb)))
                elif b[1] == 1:
                    fs.append((a[0] + j, b[0], a[0] + j2))
                    if fuvs is not None:
                        fuvs.append(((ua, va), (ub, va), (ua, vb)))
                else:
                    fs.append((a[0] + j, a[0] + j2, b[0] + j2, b[0] + j))
                    if fuvs is not None:
                        fuvs.append(((ua, va), (ua, vb), (ub, vb), (ub, va)))
        return self._add(vs, fs, mat, M, smooth=smooth, uvs=fuvs)

    def cyl(self, r, h, seg=20, bevel=0.001, mat=None, M=None, axis='Z', centered=False):
        b = min(bevel, r * 0.45, h * 0.42)
        z0 = -h * 0.5 if centered else 0.0
        z1 = h * 0.5 if centered else h
        if b > 1e-6:
            prof = [(0, z0), (r - b, z0), (r, z0 + b), (r, z1 - b), (r - b, z1), (0, z1)]
        else:
            prof = [(0, z0), (r, z0), (r, z1), (0, z1)]
        return self.lathe(prof, seg, mat, M, axis=axis)

    def hollow_cyl(self, r_out, r_in, h, seg=24, mat=None, M=None, axis='Z', centered=False):
        z0 = -h * 0.5 if centered else 0.0
        z1 = h * 0.5 if centered else h
        prof = [(r_in, z0), (r_out, z0), (r_out, z1), (r_in, z1), (r_in, z0)]
        return self.lathe(prof, seg, mat, M, axis=axis)

    def sphere(self, r, seg=18, rings=10, mat=None, M=None, sz=1.0):
        prof = [(r * sin(pi * i / rings), -r * sz * cos(pi * i / rings)) for i in range(rings + 1)]
        return self.lathe(prof, seg, mat, M)

    def tube(self, pts, r, seg=10, fillet=0.0, fseg=4, caps=(1, 1), mat=None, M=None, closed=False, rs=None):
        P = [V(p) for p in pts] if closed else fillet_pts(pts, fillet, fseg)
        n = len(P)
        if n < 2:
            return []
        vs = []
        fs = []
        tang = []
        for i in range(n):
            a = P[i - 1] if (i > 0 or closed) else P[i]
            b = P[(i + 1) % n] if (i < n - 1 or closed) else P[i]
            dv = b - a
            tang.append(dv.normalized() if dv.length > 1e-7 else V((0, 0, 1)))
        t0 = tang[0]
        ref = V((0, 0, 1)) if abs(t0.z) < 0.9 else V((1, 0, 0))
        nv = (ref - t0 * ref.dot(t0)).normalized()
        for i in range(n):
            if i > 0:
                nv = tang[i - 1].rotation_difference(tang[i]) @ nv
            nv = (nv - tang[i] * nv.dot(tang[i])).normalized()
            bv = tang[i].cross(nv)
            rr = rs[i] if rs is not None else r
            for j in range(seg):
                ang = 2.0 * pi * j / seg
                vs.append(P[i] + (nv * cos(ang) + bv * sin(ang)) * rr)
        for i in range(n if closed else n - 1):
            i2 = (i + 1) % n
            for j in range(seg):
                j2 = (j + 1) % seg
                fs.append((i * seg + j, i * seg + j2, i2 * seg + j2, i2 * seg + j))
        if not closed:
            for end, ring_idx in ((0, 0), (1, n - 1)):
                if caps[end]:
                    c = len(vs)
                    vs.append(P[ring_idx])
                    for j in range(seg):
                        fs.append((ring_idx * seg + j, ring_idx * seg + (j + 1) % seg, c))
        return self._add(vs, fs, mat, M)

    def cyl_between(self, p0, p1, r, seg=12, bevel=0.001, mat=None):
        v0, v1 = V(p0), V(p1)
        dv = v1 - v0
        ln = dv.length
        if ln < 1e-5:
            return []
        q = V((0, 0, 1)).rotation_difference(dv.normalized()).to_matrix().to_4x4()
        return self.cyl(r, ln, seg, min(bevel, r * 0.4, ln * 0.2), mat, Mx.Translation(v0) @ q)

    def strut_between(self, p0, p1, w, d, r=0.002, mat=None):
        v0, v1 = V(p0), V(p1)
        dv = v1 - v0
        ln = dv.length
        if ln < 1e-5:
            return []
        mid = (v0 + v1) * 0.5
        q = V((0, 0, 1)).rotation_difference(dv.normalized()).to_matrix().to_4x4()
        return self.soap(w, d, ln, min(r, w * 0.3, d * 0.3), 1, mat=mat, M=Mx.Translation(mid) @ q)

    def plane(self, w, d, nx=1, ny=1, mat=None, M=None, fn=None, smooth=True, uv_box=False):
        vs = [(-w * 0.5 + w * i / nx, -d * 0.5 + d * j / ny, 0.0)
              for j in range(ny + 1) for i in range(nx + 1)]
        if fn:
            vs = [fn(v[0], v[1]) for v in vs]
        fs = []
        fuvs = [] if uv_box else None
        for j in range(ny):
            for i in range(nx):
                i00 = j * (nx + 1) + i
                i10 = i00 + 1
                i11 = i00 + (nx + 1) + 1
                i01 = i00 + (nx + 1)
                fs.append((i00, i10, i11, i01))
                if fuvs is not None:
                    fuvs.append((
                        (i / nx, j / ny),
                        ((i + 1) / nx, j / ny),
                        ((i + 1) / nx, (j + 1) / ny),
                        (i / nx, (j + 1) / ny),
                    ))
        return self._add(vs, fs, mat, M, smooth=smooth, recalc=False, uvs=fuvs)

    def airfoil_fin(self, root_chord, tip_chord, span, sweep, thick_root, thick_tip, mat=None, M=None, axis_span='X', mirror_x=False):
        """Precision diamond/hexagonal aerodynamic airfoil fin extending along +X (or -X if mirror_x) or +Z."""
        def prof_pts(chord, thick, y_off, s_pos):
            pts_2d = [
                (-chord * 0.50, 0.0),
                (-chord * 0.28, thick * 0.5),
                (chord * 0.28, thick * 0.5),
                (chord * 0.50, 0.0),
                (chord * 0.28, -thick * 0.5),
                (-chord * 0.28, -thick * 0.5),
            ]
            if axis_span == 'X':
                sx = -s_pos if mirror_x else s_pos
                return [(sx, y_off + py, pz) for (py, pz) in pts_2d]
            return [(pz, y_off + py, s_pos) for (py, pz) in pts_2d]

        r_pts = prof_pts(root_chord, thick_root, 0.0, 0.0)
        t_pts = prof_pts(tip_chord, thick_tip, sweep, span)
        vs = r_pts + t_pts
        n = len(r_pts)
        fs = []
        for i in range(n):
            i2 = (i + 1) % n
            if mirror_x:
                fs.append((i2, i, n + i, n + i2))
            else:
                fs.append((i, i2, n + i2, n + i))
        fs.append(tuple(range(n)) if mirror_x else tuple(reversed(range(n))))
        fs.append(tuple(reversed(range(n, 2 * n))) if mirror_x else tuple(range(n, 2 * n)))
        return self._add(vs, fs, mat, M, smooth=False)

    def wall_with_openings(self, axis, pos, u0, u1, z0, z1, thick, openings=(), mat=None, M=None):
        """Construct clean solid wall segments around rectangular window/door openings."""
        pieces = []
        cur = u0
        for (a, e, za, ze) in sorted(openings):
            a_c = max(a, u0)
            e_c = min(e, u1)
            if e_c <= a_c:
                continue
            if a_c > cur:
                pieces.append((cur, a_c, z0, z1))
            if za > z0:
                pieces.append((a_c, e_c, z0, za))
            if ze < z1:
                pieces.append((a_c, e_c, ze, z1))
            cur = max(cur, e_c)
        if cur < u1:
            pieces.append((cur, u1, z0, z1))
        out = []
        for (a, e, za, ze) in pieces:
            if e - a < 1e-4 or ze - za < 1e-4:
                continue
            if axis == 'x':
                loc = T((a + e) * 0.5, pos, (za + ze) * 0.5)
                out.extend(self.box(e - a, thick, ze - za, mat, _mx(M) @ loc))
            else:
                loc = T(pos, (a + e) * 0.5, (za + ze) * 0.5)
                out.extend(self.box(thick, e - a, ze - za, mat, _mx(M) @ loc))
        return out

    def to_mesh(self, angle=38.0, box_uv_scale=None):
        me = bpy.data.meshes.new(self.name)
        self.bm.normal_update()
        if box_uv_scale is not None:
            uv_lay = self.bm.loops.layers.uv.verify()
            s = float(box_uv_scale)
            for f in self.bm.faces:
                n = f.normal
                ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
                for lp in f.loops:
                    co = lp.vert.co
                    if az >= ax and az >= ay:
                        lp[uv_lay].uv = (co.x * s, co.y * s)
                    elif ax >= ay:
                        lp[uv_lay].uv = (co.y * s, co.z * s)
                    else:
                        lp[uv_lay].uv = (co.x * s, co.z * s)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        if angle is not None:
            me.set_sharp_from_angle(angle=rad(angle))
        return me

    def done(self, col, parent=None, M=None, angle=38.0, wn=False, box_uv_scale=None, **props):
        me = self.to_mesh(angle=angle, box_uv_scale=box_uv_scale)
        ob = bpy.data.objects.new(self.name, me)
        col.objects.link(ob)
        if wn:
            mod = ob.modifiers.new('WeightedNormal', 'WEIGHTED_NORMAL')
            mod.keep_sharp = True
        if parent is not None:
            ob.parent = parent
        if M is not None:
            ob.matrix_basis = _mx(M)
        for k, v in props.items():
            ob[k] = v
        return ob


def uv_quad_obj(col, name, w, h, mat, M=None, parent=None, facing='-Y'):
    """Single clean planar quad with exact 0..1 UVs (no mirroring)."""
    bm = bmesh.new()
    uv_lay = bm.loops.layers.uv.verify()
    hw, hh = w * 0.5, h * 0.5
    if facing == '-Y':
        pts = ((-hw, 0.0, -hh), (hw, 0.0, -hh), (hw, 0.0, hh), (-hw, 0.0, hh))
    elif facing == '+Y':
        pts = ((hw, 0.0, -hh), (-hw, 0.0, -hh), (-hw, 0.0, hh), (hw, 0.0, hh))
    else:  # +Z
        pts = ((-hw, -hh, 0.0), (hw, -hh, 0.0), (hw, hh, 0.0), (-hw, hh, 0.0))
    vs = [bm.verts.new(p) for p in pts]
    f = bm.faces.new(vs)
    for lp, uv in zip(f.loops, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))):
        lp[uv_lay].uv = uv
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    if mat is not None:
        me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    if parent is not None:
        ob.parent = parent
    ob.matrix_basis = _mx(M)
    return ob


def make_camera(name, col, pos, target, lens=30.0, fstop=None, focus_dist=None,
                parent=None, clip=(0.05, 4000.0), roll=0.0, sensor_width=36.0):
    c = bpy.data.cameras.new(name)
    c.lens = lens
    c.sensor_width = sensor_width
    c.clip_start, c.clip_end = clip
    if fstop is not None:
        c.dof.use_dof = True
        c.dof.aperture_fstop = fstop
        c.dof.aperture_blades = 9
        c.dof.focus_distance = focus_dist if focus_dist is not None else (V(target) - V(pos)).length
    o = bpy.data.objects.new(name, c)
    col.objects.link(o)
    if parent is not None:
        o.parent = parent
    o.matrix_basis = look_at(pos, target, roll=roll)
    return o


def make_light(name, col, kind, energy, M, color=(1.0, 1.0, 1.0), size=1.0,
               angle_deg=0.6, spot_deg=45.0, blend=0.3, parent=None, K=None):
    l = bpy.data.lights.new(name, kind)
    l.energy = energy
    l.color = color[:3]
    if K is not None:
        l.use_temperature = True
        l.temperature = K
    if kind == 'AREA':
        l.size = size
    elif kind == 'SUN':
        l.angle = rad(angle_deg)
    elif kind == 'SPOT':
        l.spot_size = rad(spot_deg)
        l.spot_blend = blend
        l.shadow_soft_size = size
    else:
        l.shadow_soft_size = size
    o = bpy.data.objects.new(name, l)
    col.objects.link(o)
    if parent is not None:
        o.parent = parent
    o.matrix_basis = _mx(M)
    return o


def setup_cycles_agx(sc, res=(2560, 1164), pct=100, samples=128, fps=24):
    """Configure Cycles CPU + OpenImageDenoise + AgX Medium High Contrast cinema pipeline."""
    sc.render.engine = 'CYCLES'
    c = sc.cycles
    c.device = 'CPU'
    c.samples = samples
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.02
    c.use_denoising = True
    try:
        c.denoiser = 'OPENIMAGEDENOISE'
        c.denoising_prefilter = 'ACCURATE'
    except TypeError:
        pass
    c.max_bounces = 8
    c.diffuse_bounces = 4
    c.glossy_bounces = 4
    c.transmission_bounces = 8
    c.transparent_max_bounces = 16
    c.volume_bounces = 1
    c.caustics_reflective = False
    c.caustics_refractive = False
    c.sample_clamp_direct = 16.0
    c.sample_clamp_indirect = 8.0

    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = pct
    sc.render.fps = fps
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = 'PNG'
    sc.unit_settings.system = 'METRIC'
    sc.unit_settings.scale_length = 1.0
    try:
        sc.view_settings.view_transform = 'AgX'
        sc.view_settings.look = 'AgX - Medium High Contrast'
        sc.view_settings.exposure = 0.0
    except TypeError:
        pass


def setup_cinema_compositor(sc, name='CMP_RussoBrothers_IMAX', bloom_thresh=1.30, bloom_strength=0.16,
                            bloom_size=0.62, lift=(0.978, 0.990, 1.012, 1.0),
                            gamma=(0.995, 1.0, 1.005, 1.0), gain=(1.035, 1.010, 0.975, 1.0),
                            vignette=0.26, lens_dist=-0.006, dispersion=0.0032):
    """Russo Brothers / IMAX Anamorphic 35mm optical finishing:
    subtle horizontal anamorphic glint streaks + restrained bloom + teal/ochre film color balance + vignette.
    """
    ng = bpy.data.node_groups.get(name) or bpy.data.node_groups.new(name, 'CompositorNodeTree')
    ng.nodes.clear()
    if not ng.interface.items_tree:
        ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    N, L = ng.nodes, ng.links
    rl = N.new('CompositorNodeRLayers')
    rl.scene = sc

    # 1. Restrained horizontal anamorphic streak flare on bright metallic titanium/sapphire sun glints!
    gl_st = N.new('CompositorNodeGlare')
    for k, v in (('Type', 'STREAKS'), ('Quality', 'HIGH')):
        try:
            gl_st.inputs[k].default_value = v
        except (TypeError, ValueError):
            try:
                gl_st.inputs[k].default_value = v.title()
            except Exception:
                pass
    for k, val in (('Threshold', 2.4), ('Strength', 0.14), ('Streaks', 2), ('Streaks Angle', 0.0), ('Fade', 0.88), ('Tint', (0.86, 0.94, 1.0, 1.0))):
        if k in gl_st.inputs:
            try:
                gl_st.inputs[k].default_value = val
            except Exception:
                pass
    L.new(rl.outputs['Image'], gl_st.inputs['Image'])

    # 2. Soft filmic halation bloom
    gl = N.new('CompositorNodeGlare')
    for k, v in (('Type', 'BLOOM'), ('Quality', 'HIGH')):
        try:
            gl.inputs[k].default_value = v
        except (TypeError, ValueError):
            try:
                gl.inputs[k].default_value = v.title()
            except Exception:
                pass
    gl.inputs['Threshold'].default_value = bloom_thresh
    gl.inputs['Strength'].default_value = bloom_strength
    gl.inputs['Size'].default_value = bloom_size
    gl.inputs['Saturation'].default_value = 1.04
    gl.inputs['Tint'].default_value = (1.0, 0.95, 0.88, 1.0)
    L.new(gl_st.outputs['Image'], gl.inputs['Image'])

    cb = N.new('CompositorNodeColorBalance')
    for v in ('LIFT_GAMMA_GAIN', 'Lift/Gamma/Gain'):
        try:
            cb.inputs['Type'].default_value = v
            break
        except (TypeError, ValueError):
            pass
    rgba_in = {s.name: s for s in cb.inputs if s.type == 'RGBA'}
    if 'Lift' in rgba_in:
        rgba_in['Lift'].default_value = lift
    if 'Gamma' in rgba_in:
        rgba_in['Gamma'].default_value = gamma
    if 'Gain' in rgba_in:
        rgba_in['Gain'].default_value = gain
    L.new(gl.outputs['Image'], cb.inputs['Image'])

    ld = N.new('CompositorNodeLensdist')
    ld.inputs['Distortion'].default_value = lens_dist
    ld.inputs['Dispersion'].default_value = dispersion
    try:
        ld.inputs['Fit'].default_value = True
    except Exception:
        pass
    L.new(cb.outputs['Image'], ld.inputs['Image'])

    prev = ld.outputs['Image']
    if vignette > 0.001:
        em = N.new('CompositorNodeEllipseMask')
        em.inputs['Position'].default_value = (0.5, 0.5)
        em.inputs['Size'].default_value = (0.88, 0.88)
        bl = N.new('CompositorNodeBlur')
        bl.inputs['Size'].default_value = (190.0, 190.0)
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
