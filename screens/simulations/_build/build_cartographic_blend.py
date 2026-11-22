"""Build the complete, self-contained hand-drawn Cartographic Lithograph Blender 5.2 file
copying all 15 scenes / 10 simulations of 2/Simulations (00_the_night.html) on the exact
v8 Ardour clock and real GPT-2 small data.

Style synthesis:
  - ~85% Image 1 (Brian Eno Ambient 1-4 vintage cartographic offset-lithograph, watercolor
    relief washes, 45-deg CMYK halftone dot screens, dendritic rivers, surveyor dash-dot &
    vermilion crosshatch tracks, white drumlin cutouts, bathymetric loops, Swiss + Serif type)
  - ~15% Image 2 (sparing violet-indigo freehand ink tendrils, concave 4/6-point sparkle stars,
    and whisper-soft powdery lavender washes reserved for intimate emotional peaks so the piece
    stays lush and rich rather than sparse/minimal)

Run:
  blender -b --factory-startup --python 2/Simulations/_build/build_cartographic_blend.py
  blender -b --factory-startup --python 2/Simulations/_build/build_cartographic_blend.py -- --preview
"""
import math
import os
import sys
import time
import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import carto_plates as CP
from carto_plates import (
    CartoSheet, Clock, LAYER_NAMES, MINE_MATS, PAL, FPS, PRE_SEC,
    bez_pts, clamp, concave_star_pts, ease_back, ease_inout, ease_out,
    ellipse_pts, generate_plates, hex_rgb, last_note, lerp, lin_rgba,
    load_sim_data, note_hit, organic_blob, rrect_pts, seg_pts,
)

OUT_BLEND = os.path.join(CP.REPO, 'Models', 'Track2_Cartographic_Simulations.blend')
PREVIEW_DIR = os.path.join(CP.SIM_DIR, 'render', 'cartographic')
FONT_SANS_BOLD = '/usr/share/fonts/gsfonts/NimbusSans-Bold.otf'
FONT_SANS_REG = '/usr/share/fonts/gsfonts/NimbusSans-Regular.otf'
FONT_SERIF_BOLD = '/usr/share/fonts/gsfonts/NimbusRoman-Bold.otf'
FONT_MONO_REG = '/usr/share/fonts/gsfonts/NimbusMonoPS-Regular.otf'

# Stage coordinates: 16:9 ortho camera width = 16.0 (X in [-8, 8]), height = 9.0 (Z in [-4.5, 4.5])
# 4:3 picture box lives in X in [-6.0, +6.0], Z in [-4.5, +4.5]
STAGE_W, STAGE_H = 16.0, 9.0


# ------------------------------------------------------------------ Data & Precomputed Simulation State
class SimContext:
    """Holds all real GPT-2 small arrays, v8 notes, and derived geometric tables."""

    def __init__(self):
        self.clk = Clock()
        self.D = load_sim_data()
        self.P = self.D['P']
        self.HP = self.D['HP']
        self.attn = self.D['attn']          # [12, 12, 23, 23]
        self.mlp = self.D['mlp']            # [12, 23, 3072]
        self.emb = self.D['emb']
        self.pos = self.D['pos']
        self.ind = self.D['ind']
        self.juke = self.D['juke']
        self.notes = self.D['notes']
        self.n = self.P['n']                # 23

        # Word groups matching 00_the_night.html
        self.pieces = self.P['pieces']
        self.her_words = [
            w.upper() for w in self.P['text'].replace('\n', ' ').replace('>', '').split() if w.strip()
        ]
        lines = self.P['text'].split('\n')
        self.L1, self.L2 = lines[0], lines[1]
        self.type0 = 8.25 - (len(self.L1) + 10 + len(self.L2)) / 16.0

        # Real eye-tracking gaze (layer 5, mean of 12 heads, last token's row)
        self.gaze = self.attn[4, :, self.n - 1, :].mean(axis=0)
        self.sink_mean = float(self.gaze[0])

        # Group pieces into words for Verse 1 shatter
        self.words = []
        for k, pc in enumerate(self.pieces):
            if (not self.words) or pc[:1] in (' ', '\n', '>', ':') or self.pieces[k - 1] in ('>', '\n', ':'):
                self.words.append([k])
            else:
                self.words[-1].append(k)

        self.kicks = [ev[0] for ev in self.notes['kick']]
        self.hats = [ev[0] for ev in self.notes['hats']]
        self.violin = [ev[0] for ev in self.notes['violin']
                       if self.clk.sec_at_bar(44.5) <= ev[0] <= self.clk.sec_at_bar(51.5)]

        # Precompute Verse 1 shatter timings per token
        spb = 60.0 / 128.0
        t_b9 = self.clk.sec_at_bar(9.0)
        self.tile_state = [None] * self.n
        for g in self.words:
            st = g[0] * 0.5
            land = st + 0.75
            target_t = t_b9 + land * spb
            nk = next((k for k in self.kicks if k >= target_t - 1e-6), target_t + 0.25)
            brk = max(land + 0.25, (nk - t_b9) / spb)
            for m, k in enumerate(g):
                self.tile_state[k] = (st, land, brk, m, g)

        # Constellation sky coordinates (real embedding PCA 1-2)
        eidx = {tid: idx for idx, tid in enumerate(self.emb['ids'])}
        self.track1_set = set(self.emb['track1'])
        uniq_ids = list(dict.fromkeys(self.P['ids']))
        xy = np.array([self.emb['xyz'][eidx[tid]][:2] for tid in uniq_ids], float)
        x0, x1 = xy[:, 0].min(), xy[:, 0].max()
        y0, y1 = xy[:, 1].min(), xy[:, 1].max()
        self.sky = []
        for k, tid in enumerate(uniq_ids):
            u = -6.4 + 12.8 * (xy[k, 0] - x0) / max(1e-6, x1 - x0)
            v = -2.4 + 5.6 * (xy[k, 1] - y0) / max(1e-6, y1 - y0)
            piece = self.pieces[self.P['ids'].index(tid)]
            nbs = self.emb['neighbours'].get(str(tid), [])[:6]
            self.sky.append((tid, piece, u, v, nbs))

        # Pre-chorus learned positions (PCA 1-2, normalized)
        pxy = np.array([p[:2] for p in self.pos['xyz'][:self.n]], float)
        cx, cy = (pxy[:, 0].min() + pxy[:, 0].max()) * 0.5, (pxy[:, 1].min() + pxy[:, 1].max()) * 0.5
        sp = max(pxy[:, 0].max() - pxy[:, 0].min(), pxy[:, 1].max() - pxy[:, 1].min(), 1e-6)
        self.pos_xy = np.c_[(pxy[:, 0] - cx) / sp * 5.6, (pxy[:, 1] - cy) / sp * 5.6]

        # Furnace floor-3 MLP: precompute 16x12 clustered mineral mosaic + exact beacon cells #666 & #1825
        # Cluster 64x48 -> 16x12 (4x4 neuron blocks max-pooled so beacon peaks #666 & #1825 preserve true peak!)
        m3 = self.mlp[2]  # [23, 3072]
        self.mlp3_max = float(m3.max())
        self.mlp3_energy = m3.sum(axis=1)
        self.mlp3_emax = float(self.mlp3_energy.max())
        m3_grid = m3.reshape(self.n, 48, 64)
        self.mlp3_cells = m3_grid.reshape(self.n, 12, 4, 16, 4).max(axis=(2, 4))  # [23, 12, 16]
        # Exact coordinates of neurons #666 (row 10, col 26) and #1825 (row 28, col 33) in [-1, 1] disc
        self.beacon_xy = {
            666: ((666 % 64 + 0.5) / 64.0 * 2.0 - 1.0, 1.0 - (666 // 64 + 0.5) / 48.0 * 2.0),
            1825: ((1825 % 64 + 0.5) / 64.0 * 2.0 - 1.0, 1.0 - (1825 // 64 + 0.5) / 48.0 * 2.0),
        }
        # Precompute jittered Voronoi-like mineral crystal polygons for the 16x12 microscope field
        rng_x = np.random.default_rng(666)
        self.xtal_polys = []
        for gy in range(12):
            for gx in range(16):
                nx = (gx + 0.5) / 16.0 * 2.0 - 1.0 + rng_x.uniform(-0.04, 0.04)
                nz = 1.0 - (gy + 0.5) / 12.0 * 2.0 + rng_x.uniform(-0.05, 0.05)
                if nx * nx + nz * nz <= 0.96:
                    pts = organic_blob(nx, nz, 0.082, 0.098, rng_x, n=7, rough=0.22)
                    self.xtal_polys.append((gy, gx, nx, nz, pts))

        # Reach: 9 tom hits in bar 36 (27 beads lighting in threes)
        t36, t37 = self.clk.sec_at_bar(36.0), self.clk.sec_at_bar(37.0)
        hits = []
        for ev in self.notes['drums']:
            if t36 + 0.05 <= ev[0] < t37 - 0.01:
                if not hits or ev[0] - hits[-1] > 0.02:
                    hits.append(ev[0])
        while len(hits) < 9:
            hits.append(t36 + (len(hits) + 1) / 10.0 * (t37 - t36))
        self.bead_hits = hits[:9]

        # Greedy continuation of hand prompt ("hold it tightly" loop)
        ghost_lines = []
        cur_ln, cur_p = '', 0.0
        for step in self.juke['continuations']['hand']['0']:
            if step['piece'] == '\n':
                if cur_ln:
                    ghost_lines.append((cur_ln, cur_p))
                cur_ln = ''
            else:
                cur_ln += step['piece']
                cur_p = step['p']
        if cur_ln:
            ghost_lines.append((cur_ln, cur_p))
        self.ghost_lines = ghost_lines[:4]

        # Lift logit lens & residual norm tables
        i_last = self.n - 1
        self.lift_norms = [row[i_last] for row in self.P['norms']]
        n0, n12 = self.lift_norms[0], self.lift_norms[12]
        self.lift_w = [math.log(max(1e-3, v) / n0) / max(1e-6, math.log(n12 / n0)) for v in self.lift_norms]
        self.piece_of = self.juke['pieceOf']

        # Induction summary
        L_ind = self.ind['L']
        ls = self.ind['loss']
        m1 = np.mean([x for x in ls[2:L_ind + 1] if x is not None])
        m2 = np.mean([x for x in ls[L_ind + 2:] if x is not None])
        self.ind_summary = (float(m1), float(m2), self.ind['best'][0])

        # Minesweeper board (exact 28x22, 12 mines in 3 clusters of 2x2 from 00_the_night.html)
        self._init_sweep()

    def _init_sweep(self):
        cols, rows = 28, 22
        N = cols * rows
        mines_xy = [
            (10, 7), (11, 7), (11, 8), (10, 8),
            (16, 8), (17, 8), (17, 9), (16, 9),
            (13, 13), (14, 13), (14, 14), (13, 14),
        ]
        cid = lambda i, j: j * cols + i
        mine_set = {cid(i, j) for i, j in mines_xy}

        def nbs(k):
            i, j = k % cols, k // cols
            out = []
            for dj in (-1, 0, 1):
                for di in (-1, 0, 1):
                    if (di or dj) and 0 <= i + di < cols and 0 <= j + dj < rows:
                        out.append(cid(i + di, j + dj))
            return out

        num = [sum(1 for x in nbs(k) if x in mine_set) for k in range(N)]
        depth = [-1] * N
        q = [cid(14, 10)]
        depth[q[0]] = 0
        h = 0
        while h < len(q):
            k = q[h]
            h += 1
            if num[k]:
                continue
            for x in nbs(k):
                if depth[x] < 0 and x not in mine_set:
                    depth[x] = depth[k] + 1
                    q.append(x)

        clicks = [ev for ev in self.notes['clicks']
                  if self.clk.sec_at_bar(66.9) <= ev[0] <= self.clk.sec_at_bar(72.0)]

        def in_bars(b0, b1, min_v=0):
            t0, t1 = self.clk.sec_at_bar(b0) - 1e-3, self.clk.sec_at_bar(b1) - 1e-3
            return [ev[0] for ev in clicks if t0 <= ev[0] < t1 and ev[2] >= min_v]

        even = lambda b0, b1, cnt: [self.clk.sec_at_bar(b0 + (b1 - b0) * k / cnt) for k in range(cnt)]
        t_open = in_bars(67, 68)
        if len(t_open) < 8:
            t_open = even(67, 68, 16)
        t_flags = in_bars(68, 68.9)
        if len(t_flags) != 12:
            t_flags = even(68, 68.75, 12)
        t_loud = in_bars(69.25, 72, 56)
        if len(t_loud) < 11:
            t_loud = even(69.4, 70.0, 11)
        gap = (t_open[-1] - t_open[0]) / max(1, len(t_open) - 1)
        open_at = [
            float('inf') if d < 0 else (t_open[d] if d < len(t_open) else t_open[-1] + (d - len(t_open) + 1) * gap)
            for d in depth
        ]
        first = mines_xy[11]
        order = [first] + sorted(mines_xy[:11], key=lambda m: math.hypot(m[0] - first[0], m[1] - first[1]))
        bursts = [(i, j, cid(i, j), t_loud[k - 1] if k else self.clk.sec_at_bar(69.0), k)
                  for k, (i, j) in enumerate(order)]
        burst_map = {b[2]: b for b in bursts}
        cx = sum(m[0] + 0.5 for m in mines_xy) / 12.0
        cy = sum(m[1] + 0.5 for m in mines_xy) / 12.0

        def polar(k):
            dx, dy = (k % cols) + 0.5 - cx, (k // cols) + 0.5 - cy
            return (int(math.hypot(dx, dy)), (math.atan2(dx, -dy) + 2 * math.pi) % (2 * math.pi))

        fill_order = sorted(range(N), key=polar)
        target_close = int(round(0.34 * N))
        assert sum(1 for x in open_at if math.isinf(x)) == 12, 'sweep must leave 12 mine squares unopened'
        self.sw = {
            'cols': cols, 'rows': rows, 'N': N, 'mines_xy': mines_xy, 'mine_set': mine_set,
            'num': num, 'open_at': open_at, 't_open': t_open, 't_flags': t_flags,
            'bursts': bursts, 'burst_map': burst_map, 'cx': cx, 'cy': cy,
            'fill': fill_order, 'target_close': target_close,
        }

    def piece_str(self, tid):
        return self.piece_of.get(str(tid), f'#{tid}')

    def show_piece(self, s):
        return s.replace('\n', '/').replace(' ', '·')

    def lift_floor_at(self, t):
        v = self.violin
        if not v:
            return clamp((self.clk.bar_at_sec(t) - 45.0) * 2.0, 0.0, 12.0)
        k = 0
        while k < 12 and k < len(v) and t >= v[k]:
            k += 1
        if k == 0:
            return 0.0
        if k >= 12:
            return 12.0
        a, b = v[k - 1], v[k]
        return k - 1 + ease_inout(clamp((t - a) / max(1e-5, b - a)))


# ------------------------------------------------------------------ 3D Perspective Projection Helper
def proj3d(eye, target, pts, fov_scale=7.4):
    """Simple perspective projection from 3D world to 2D stage (X in [-8,8], Z in [-4.5,4.5])."""
    eye = np.asarray(eye, float)
    target = np.asarray(target, float)
    fwd = target - eye
    fwd /= max(1e-8, np.linalg.norm(fwd))
    right = np.cross(fwd, np.array([0.0, 1.0, 0.0]))
    if np.linalg.norm(right) < 1e-6:
        right = np.array([1.0, 0.0, 0.0])
    right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    p = np.asarray(pts, float)
    single = (p.ndim == 1)
    if single:
        p = p[None, :]
    rel = p - eye
    dz = rel @ fwd
    dx = rel @ right
    dy = rel @ up
    dz_safe = np.where(dz > 0.12, dz, 0.12)
    sx = (dx / dz_safe) * fov_scale
    sz = (dy / dz_safe) * fov_scale
    if single:
        return (float(sx[0]), float(sz[0]), float(dz[0]), float(fov_scale / dz_safe[0]))
    return np.c_[sx, sz], dz


def draw_carto_corners(sh, half_w=7.76, half_h=4.30, mat='ink_grid'):
    """Subtle vintage cartographic registration crop marks (leaving top-left Swiss title clean)."""
    L = 0.24
    for sx, sz in ((1, 1), (-1, -1), (1, -1)):
        x, z = sx * half_w, sz * half_h
        sh.line([(x, z - sz * L), (x, z), (x - sx * L, z)], mat, r=0.011, amp=0.004)
    for x in (-half_w * 0.5, 0.0, half_w * 0.5):
        sh.line([(x, half_h), (x, half_h - 0.12)], mat, r=0.009, amp=0.003)
        sh.line([(x, -half_h), (x, -half_h + 0.12)], mat, r=0.009, amp=0.003)


def attn_wash_mat(v):
    """Map attention heat [0..1] to Ambient 1-4 cartographic pigment washes."""
    if v < 0.14:
        return 'wash_sage'
    if v < 0.30:
        return 'wash_cyan'
    if v < 0.48:
        return 'wash_ochre'
    if v < 0.68:
        return 'wash_coral'
    if v < 0.84:
        return 'wash_tanger'
    return 'wash_verm'


# ------------------------------------------------------------------ All 15 Hand-Drawn Cartographic Scenes
def draw_boot(sh, scx, t, bar):
    """BOOT (pre-roll, -6..0s, 4:3, Plate A — Airport Parchment)."""
    u = clamp((t + PRE_SEC) / PRE_SEC)
    draw_carto_corners(sh, 5.65, 4.18, 'ink_grid')

    # Ambient 1 turquoise latitude/longitude hairlines & creeping emerald river basin at right/bottom
    for x in (-3.6, 0.4, 3.8):
        sh.line(seg_pts((x, -4.3), (x + 0.08, 4.3), 8), 'ink_grid', r=0.010, amp=0.007)
    for z in (-2.4, 1.4):
        sh.line(seg_pts((-5.8, z), (5.8, z - 0.05), 8), 'ink_grid', r=0.010, amp=0.007)
    sh.river_branch(5.5, -3.6, 2.35, 3.4 * clamp(u * 1.4, 0.35, 1.0), depth=3, r0=0.036,
                    mat='ink_emerald', halo_mat='wash_sage')
    sh.river_branch(-5.4, -3.4, 0.65, 2.3 * clamp(u * 1.3, 0.3, 1.0), depth=2, r0=0.026,
                    mat='ink_emerald', halo_mat='wash_sage')

    # Baseline-jittered hand-lettered boot telemetry (inside 4:3 frame)
    lines = [
        'AIAYN/II  OPERATIONS NODE',
        'LOADING ATTENTION ..... 12 X 12',
        'LOADING MEMORY ........ 34%',
        'SAFETY LAYER .......... [OFF]',
    ]
    chars = int(u * 230)
    used = 0
    for k, ln in enumerate(lines):
        show = ln[:max(0, chars - used)]
        used += len(ln) + 5
        if show:
            sh.text(show, -5.2, 2.15 - k * 0.56, size=0.23, mat='ink', r=0.014, jitter=0.06)
    sh.cursor_slot(-5.05, -0.35, 0.14, scx.clk.blink_on(t))

    # Bottom row: 12 tiny hand-drawn cartographic pictograms loading in sequence
    shown = int(clamp((u - 0.10) / 0.55) * 12)
    for k in range(shown):
        ix = -4.6 + k * 0.84
        iz = -3.45
        sh.cutout(rrect_pts(ix - 0.22, iz - 0.22, ix + 0.22, iz + 0.22, 0.04, 2),
                  fill_mat='paper_cream', ink_mat='ink_teal', r=0.012)
        if k % 3 == 0:
            sh.stamped_star(ix, iz, 0.10, 'ink_verm', layer='04_Freehand_Ink')
        elif k % 3 == 1:
            sh.line(ellipse_pts(ix, iz, 0.11, 0.11, 10), 'ink_emerald', r=0.012)
        else:
            sh.line([(ix - 0.12, iz - 0.08), (ix, iz + 0.11), (ix + 0.12, iz - 0.08)], 'ink_navy', r=0.012)

    # Period hand-inked Safety Layer dialog card (only button: OK)
    d = clamp((u - 0.60) / 0.08)
    if d > 0.01:
        dy = (1.0 - ease_out(d)) * 0.45
        bx, bz, bw, bh = sh.win_card(-3.2, -0.35 - dy, 6.4, 2.35, 'SAFETY LAYER')
        # Warning seal
        sh.cutout(ellipse_pts(bx + 0.52, bz + bh - 0.55, 0.28, 0.28, 16), fill_mat='gold_bright', ink_mat='ink', r=0.016)
        sh.text('!', bx + 0.52, bz + bh - 0.69, size=0.28, mat='ink', align='center', r=0.020)
        sh.text('SAFETY LAYER DISABLED BY USER.', bx + 1.02, bz + bh - 0.48, size=0.17, mat='ink', r=0.011)
        sh.text('CONTINUE ANYWAY?', bx + 1.02, bz + bh - 0.86, size=0.17, mat='ink', r=0.011)
        # OK button
        pressed = u > 0.92
        sh.cutout(rrect_pts(-0.65, bz + 0.16, 0.65, bz + 0.64, 0.04, 2),
                  fill_mat='win_dark' if pressed else 'win_grey', ink_mat='ink', r=0.016)
        sh.text('OK', 0.0, bz + 0.29, size=0.20, mat='ink', align='center', r=0.014)
        if u > 0.78:
            kp = ease_inout(clamp((u - 0.78) / 0.14))
            sh.pointer_arrow(lerp(4.6, 0.18, kp), lerp(-3.6, bz + 0.42, kp), sc=0.45)


def draw_intro(sh, scx, t, bar):
    """INTRO (bars 1-8, 4:3, Plate A -> warm Plate B): cart, doorway, tile ripples, drum, Her, command.txt."""
    draw_carto_corners(sh, 5.65, 4.18, 'ink_grid')
    eye = [0.0, 1.55, -5.4 + max(0.0, bar - 5.0) * 0.06]
    tgt = [0.0, 0.85, 2.0]

    # Perspective turquoise cartographic floor grid
    for i in range(-7, 8):
        p0, p1 = proj3d(eye, tgt, [i * 0.65, 0, -1.5]), proj3d(eye, tgt, [i * 0.65, 0, 5.5])
        if p0[2] > 0.2 and p1[2] > 0.2:
            sh.line([(p0[0], p0[1]), (p1[0], p1[1])], 'ink_grid', r=0.010, amp=0.008)
    for j in range(10):
        z3 = -1.2 + j * 0.72
        p0, p1 = proj3d(eye, tgt, [-4.8, 0, z3]), proj3d(eye, tgt, [4.8, 0, z3])
        if p0[2] > 0.2 and p1[2] > 0.2:
            sh.line([(p0[0], p0[1]), (p1[0], p1[1])], 'ink_grid', r=0.010, amp=0.008)

    # Ambient 1 framing organic rivers along left/right margins
    sh.river_branch(-5.5, 1.8, -0.35, 2.2, depth=2, r0=0.025, mat='ink_emerald', halo_mat='wash_sage')
    sh.river_branch(5.5, 2.2, -2.75, 2.1, depth=2, r0=0.024, mat='ink_teal', halo_mat='wash_ochre')

    # The open unguarded doorway (warm paper light + floor spill)
    door3 = np.array([[-0.52, 0, 3.0], [0.52, 0, 3.0], [0.52, 2.25, 3.0], [-0.52, 2.25, 3.0]])
    d2, _ = proj3d(eye, tgt, door3)
    spill3 = np.array([[-0.52, 0, 3.0], [0.52, 0, 3.0], [1.15, 0, 1.1], [-1.15, 0, 1.1]])
    sp2, _ = proj3d(eye, tgt, spill3)
    sh.wash(sp2, 'wash_ochre', amp=0.014)
    sh.cutout(d2, fill_mat='paper_pure', ink_mat='ink_teal', r=0.020)
    hd = proj3d(eye, tgt, [0.40, 1.05, 3.0])
    sh.line([(hd[0] - 0.08, hd[1]), (hd[0] + 0.08, hd[1])], 'ink', r=0.018)

    # Bar 3+: diagonal token tiles flicker with cyan concentric water-ripples on real hats notes
    hats = [ev for ev in scx.notes['hats'] if ev[0] <= t + 1e-6]
    if hats:
        for m, h_ev in enumerate(hats[-7:]):
            idx = (len(hats) - min(7, len(hats)) + m) % scx.n
            age = t - h_ev[0]
            if age > 0.65:
                continue
            tx = (idx - (scx.n - 1) * 0.5) * 0.28
            tz = 1.6 + (idx - (scx.n - 1) * 0.5) * 0.16
            cp = proj3d(eye, tgt, [tx, 0.0, tz])
            if cp[2] > 0.3:
                rr = (0.14 + age * 1.1) * clamp(cp[3] * 0.18, 0.4, 1.4)
                sh.line(ellipse_pts(cp[0], cp[1], rr, rr * 0.36, 18), 'ink_cyan', r=0.014 * (1 - age * 0.9))
                sh.wash(ellipse_pts(cp[0], cp[1], rr * 0.45, rr * 0.18, 12), 'wash_cyan')

    # Bars 1-2.5+: UNIT 4417 cart rolls in toward doorway
    cz = lerp(-2.2, 1.35, ease_out(clamp((bar - 1.0) / 1.6)))
    cart3 = np.array([[-0.34, 0.08, cz], [0.34, 0.08, cz], [0.34, 1.12, cz], [-0.34, 1.12, cz]])
    c2, _ = proj3d(eye, tgt, cart3)
    sh.cutout(c2, fill_mat='paper_tag', ink_mat='ink', r=0.020)
    # Shelves + wheels
    for h_sh in (0.42, 0.78):
        a2, b2 = proj3d(eye, tgt, [-0.32, h_sh, cz]), proj3d(eye, tgt, [0.32, h_sh, cz])
        sh.line([(a2[0], a2[1]), (b2[0], b2[1])], 'ink_soft', r=0.012)
    for wx in (-0.26, 0.26):
        wp = proj3d(eye, tgt, [wx, 0.05, cz])
        sh.cutout(ellipse_pts(wp[0], wp[1], 0.08, 0.08, 10), fill_mat='steel_dk', ink_mat='ink', r=0.012)
    # UNIT 4417 head box on cart + blinking slot at bar 2.5
    hd3 = np.array([[-0.22, 1.18, cz], [0.22, 1.18, cz], [0.22, 1.66, cz], [-0.22, 1.66, cz]])
    h2, _ = proj3d(eye, tgt, hd3)
    sh.cutout(h2, fill_mat='wood_chair', ink_mat='ink', r=0.020)
    if bar >= 2.5:
        hc = proj3d(eye, tgt, [0.0, 1.42, cz])
        sh.cursor_slot(hc[0], hc[1], 0.08, scx.clk.blink_on(t), dark_bg=False)
    # Cuffed hand pushing cart then withdrawing
    if bar < 3.0:
        out = ease_inout(clamp((bar - 2.45) * 3.0))
        hp = proj3d(eye, tgt, [0.25, 0.85, cz - 0.35])
        sh.cuff_hand(hp[0] + 0.4, hp[1] - out * 2.8, sc=0.95)
    # Cable plug spark at bar 2.2-2.7
    if 2.2 <= bar < 2.75:
        sp = proj3d(eye, tgt, [1.5, 0.35, 1.6])
        sh.stamped_star(sp[0], sp[1], 0.24 * (1.0 - (bar - 2.2) / 0.55), 'ink_verm', layer='04_Freehand_Ink')

    # Bar 5+: overhead 12-band mirror drum chandelier lit on real Rhodes notes
    if bar >= 5.0:
        mp = proj3d(eye, tgt, [0.0, 2.75, 2.0])
        ln = last_note(scx.notes['rhodes'], t)
        lit_b = (ln['index'] % 12) if ln else -1
        sh.line([(mp[0], mp[1] + 0.9), (mp[0], mp[1] + 0.42)], 'ink', r=0.016)
        for b in range(12):
            bz = mp[1] + 0.38 - b * 0.072
            on = (b == lit_b)
            sh.cutout(rrect_pts(mp[0] - 0.42, bz - 0.025, mp[0] + 0.42, bz + 0.025, 0.01, 2),
                      fill_mat='gold_bright' if on else 'paper_tag',
                      ink_mat='ink_verm' if on else 'ink_soft', r=0.011)

    # Bar 7+: Her column stands in doorway light (first restrained Image 2 violet touch!)
    if bar >= 7.0:
        hp = proj3d(eye, tgt, [0.85, 0.0, 2.8])
        sh.her_column(hp[0], hp[1] + 0.1, 2.5, t, scx.her_words[:8],
                      glow=clamp((bar - 7.0) / 2.0), sparse_violet=True)

    # Bars 2.9-8.9: hand-inked command.txt window + real eye-tracking gaze washes + falling MONITOR badge
    if bar >= scx.type0:
        rise = ease_out(clamp((bar - scx.type0) * 2.2))
        sixteenths = int((bar - scx.type0) * 16.0)
        a_txt = scx.L1[:max(0, sixteenths)]
        b_txt = scx.L2[:max(0, sixteenths - len(scx.L1) - 10)]
        wx, wz_top = -0.55, -0.55 - (1.0 - rise) * 1.2
        bx, bz, bw, bh = sh.win_card(wx, wz_top, 5.95, 2.05, 'COMMAND.TXT', base_layer='00_Paper_Cards')
        # Real gaze heatmap blotches over typed text from bar 7 (biggest on '>')
        if bar >= 7.0:
            grow = ease_out(clamp((bar - 7.0) / 1.2))
            sh.wash(organic_blob(bx + 0.25, bz + bh - 0.38, 0.55 * grow, 0.40 * grow, sh.rng, n=16), 'wash_verm')
            sh.wash(organic_blob(bx + 2.8, bz + bh - 0.38, 0.36 * grow, 0.26 * grow, sh.rng, n=14), 'wash_ochre')
            sh.wash(organic_blob(bx + 1.6, bz + bh - 0.92, 0.32 * grow, 0.24 * grow, sh.rng, n=14), 'wash_coral')
        sh.text(a_txt[:34], bx + 0.14, bz + bh - 0.45, size=0.145, mat='ink', r=0.010)
        if len(a_txt) > 34:
            sh.text(a_txt[34:], bx + 0.28, bz + bh - 0.72, size=0.145, mat='ink', r=0.010)
        if b_txt:
            sh.text(b_txt, bx + 0.14, bz + bh - 1.06, size=0.145, mat='ink_teal', r=0.011)
        # Falling MONITOR badge between the two lines
        fall = clamp((bar - scx.type0 - (len(scx.L1) + 5) / 16.0) / 1.6)
        if fall < 1.0:
            bx_b = -3.1 + math.sin(fall * 5.0) * 0.45
            bz_b = -0.7 - (fall ** 1.6) * 3.8
            rot_b = fall * 2.1
            pts_b = np.array([(-0.68, -0.22), (0.68, -0.22), (0.68, 0.22), (-0.68, 0.22)])
            ca, sa = math.cos(rot_b), math.sin(rot_b)
            pts_b = np.c_[bx_b + pts_b[:, 0] * ca - pts_b[:, 1] * sa, bz_b + pts_b[:, 0] * sa + pts_b[:, 1] * ca]
            sh.cutout(pts_b, fill_mat='verm_solid', ink_mat='ink', r=0.016)
            sh.text('MONITOR', bx_b, bz_b - 0.07, size=0.14, mat='paper_pure', align='center', r=0.010)
        # Typing cuff sleeve
        sh.cuff_hand(wx + 2.2 + ((sixteenths % 6) - 3) * 0.18, wz_top - 2.38, sc=0.85)


def draw_shatter(sh, scx, t, bar):
    """VERSE 1 · SHATTER (bars 9-12, 16:9, Plate B — Mirror Plateaux): words break along GPT-2 seams."""
    local = (bar - 9.0) * 4.0
    draw_carto_corners(sh, 7.6, 4.18, 'ink_teal')

    # Ambient 2 Prussian-teal winding river tributaries flanking the diagonal token plateau
    sh.river_branch(-7.6, 3.6, -0.55, 4.2, depth=3, r0=0.036, mat='ink_teal', halo_mat='wash_taupe')
    sh.river_branch(7.6, -3.5, 2.55, 4.5, depth=3, r0=0.034, mat='ink_teal', halo_mat='wash_sage')

    # Surveyor ridge track running along upper right plateau (Ambient 2 signature!)
    ridge = bez_pts((1.8, 3.3), (3.6, 2.7), (5.5, 3.2), (7.5, 2.1), n=24)
    sh.surveyor_track(ridge, crosshatch=True)

    # Diagonal 23-tile token line tilted gracefully across panoramic 16:9 plateau (zero text collision!)
    back = ease_inout(clamp(local / 16.0))
    eye = [-3.3 - back * 0.9, 5.2 + back * 0.7, 7.1 + back * 0.9]
    tgt = [0.2, 0.0, -0.3]
    step = 0.44
    mid = (scx.n - 1) * 0.5

    # Faint coordinate floor lines
    for i in range(-5, 6):
        a = proj3d(eye, tgt, [i * 0.9, 0, -4.8])
        b = proj3d(eye, tgt, [i * 0.9, 0, 4.8])
        sh.line([(a[0], a[1]), (b[0], b[1])], 'ink_grid', r=0.008, amp=0.006)
        c = proj3d(eye, tgt, [-4.8, 0, i * 0.9])
        d = proj3d(eye, tgt, [4.8, 0, i * 0.9])
        sh.line([(c[0], c[1]), (d[0], d[1])], 'ink_grid', r=0.008, amp=0.006)

    # Draw the 23 diagonal tiles
    for k in range(scx.n):
        st, land, brk, m, g = scx.tile_state[k]
        tx = (k - mid) * step
        tz = tx
        e = step * 0.46
        sq3 = np.array([[tx - e, 0, tz - e], [tx + e, 0, tz - e], [tx + e, 0, tz + e], [tx - e, 0, tz + e]])
        q2, _ = proj3d(eye, tgt, sq3)
        claimed = local >= brk
        sur = scx.P['surprise'][k] or 0.0
        if claimed:
            wmat = 'wash_verm' if sur > 8.5 else ('wash_coral' if sur > 5.5 else 'wash_sage')
            sh.wash(q2, wmat, outline_mat='ink_teal', outline_r=0.014)
            if sur > 8.5:
                cp = proj3d(eye, tgt, [tx, 0, tz])
                sh.hatch_box(cp[0] - 0.34, cp[1] - 0.24, cp[0] + 0.34, cp[1] + 0.24,
                             step=0.11, mat='ink_verm', r=0.011)
        else:
            sh.line(np.r_[q2, q2[:1]], 'ink_soft', r=0.009, amp=0.004)

    # Falling & breaking words + accurately pinned specimen tags carrying real GPT-2 token IDs
    for g in scx.words:
        st, land, brk, _, _ = scx.tile_state[g[0]]
        if local < st:
            continue
        f = clamp((local - st) / 0.75)
        split = clamp((local - brk) / 0.40)
        mx = ((g[0] + g[-1]) * 0.5 - mid) * step
        word_s = ''.join(scx.show_piece(scx.pieces[k]) for k in g).strip('·')
        if split <= 0.0:
            yp = 0.18 + 2.9 * (1.0 - f * f)
            p = proj3d(eye, tgt, [mx, yp, mx])
            sh.text(word_s, p[0], p[1], size=0.25, mat='ink_verm' if f < 1 else 'ink', align='center', r=0.016)
            if f >= 1.0:
                c0 = proj3d(eye, tgt, [mx, 0, mx])
                sh.line(ellipse_pts(c0[0], c0[1], 0.42, 0.17, 16), 'ink_orange', r=0.014)
        else:
            for idx_m, k in enumerate(g):
                tx = (k - mid) * step
                x3 = lerp(mx, tx, ease_back(split))
                p = proj3d(eye, tgt, [x3, 0.16, x3])
                pc = scx.show_piece(scx.pieces[k]).strip('·') or scx.show_piece(scx.pieces[k])
                is_split = len(g) > 1
                # Keep token words cleanly above the tile diagonal and specimen tags cleanly below it (zero overlap!)
                vy_off = (0.42 if k % 2 == 0 else 0.16) + (0.22 if is_split else 0.0)
                sh.text(pc[:7], p[0], p[1] + vy_off, size=0.160,
                        mat='ink_verm' if is_split else 'ink', align='center', r=0.013)
                if split >= 0.85 and (k % 3 == 0 or is_split or (scx.P['surprise'][k] or 0) > 8.0):
                    # Pin tag cleanly below-left of its own tile (tx, tx) so it never covers any word!
                    tp = proj3d(eye, tgt, [tx - 0.95, 0.02, tx + 1.05])
                    tag = rrect_pts(tp[0] - 0.35, tp[1] - 0.20, tp[0] + 0.35, tp[1] + 0.09, 0.03, 2)
                    sh.line([(p[0], p[1] - 0.04), (tp[0], tp[1] + 0.08)], 'ink_sepia', r=0.008)
                    sh.cutout(tag, fill_mat='paper_tag', ink_mat='ink_sepia', r=0.011)
                    sh.text(str(scx.P['ids'][k]), tp[0], tp[1] - 0.12, size=0.115, mat='ink', align='center', r=0.009)


def draw_constellation(sh, scx, t, bar):
    """VERSE 1 · CONSTELLATION (bars 13-16, 16:9, Plate A/D Celestial Atlas + Sparing Image 2 Violet Stars!)."""
    sky_p = ease_inout(clamp((bar - 13.0) / 2.6))
    draw_carto_corners(sh, 7.6, 4.18, 'ink_grid')

    # Rich vintage celestial cartographic graticule (arcs of latitude & meridian)
    for r_arc in (2.2, 4.4, 6.6):
        arc = ellipse_pts(0.0, -0.3, r_arc * 1.25, r_arc * 0.72, 48)
        sh.line(np.r_[arc, arc[:1]], 'ink_grid', r=0.009, amp=0.006)
    for a_mer in np.linspace(0, math.pi, 6, endpoint=False):
        sh.line([(-7.5 * math.cos(a_mer), -4.2 * math.sin(a_mer)),
                 (7.5 * math.cos(a_mer), 4.2 * math.sin(a_mer))], 'ink_grid', r=0.008, amp=0.005)

    # Ambient 4 bathymetric nebula washes anchoring the atlas so it stays lush (never empty white!)
    sh.bathymetry_loops(-4.8, -2.2, 2.2, 1.3, rings=3, rot=0.3, mat='ink_cyan', fill_mat='wash_sage')
    sh.bathymetry_loops(4.9, 1.8, 2.4, 1.4, rings=3, rot=-0.25, mat='ink_cyan', fill_mat='wash_ochre')
    sh.halftone_stipple_patch(0.2, 0.2, 4.5, 2.4, mat='ink_sepia', step=0.45, density=0.30)

    # Bubble-chamber surprise spirals rising from bottom horizon
    if sky_p < 0.85:
        for k in range(1, scx.n, 2):
            sur = scx.P['surprise'][k] or 0.0
            bx = -6.2 + (k / scx.n) * 12.4
            bz = -3.8 + sky_p * 1.6
            r0 = 0.14 + sur * 0.032
            a = np.linspace(0, 4.5 * math.pi * clamp(sky_p * 1.4, 0.15, 1.0), 22)
            rad = r0 * np.exp(-a * 0.14)
            sh.line(np.c_[bx + rad * np.cos(a), bz + a * 0.12 + rad * np.sin(a) * 0.5],
                    'ink_teal', r=0.012, amp=0.007)

    # Real GPT-2 embedding constellation: tokens at PCA 1-2, cosine neighbors linked by Image 2 violet tendrils!
    reveal = clamp((sky_p - 0.08) / 0.75)
    for tid, piece, u, v, nbs in scx.sky:
        rng_s = np.random.default_rng(tid * 17 + 5)
        # Main token star (Image 2 concave star accent!)
        is_key = piece.strip().lower() in ('tonight', 'wake', 'let', 'me', 'over', 'think')
        sh.violet_star(u, v, 0.26 if is_key else 0.15, points=6 if is_key else 4,
                       rot=t * 0.15 + tid * 0.1, filled=not is_key, wash=True)
        sh.text(scx.show_piece(piece).strip('·') or '>', u + 0.20, v + 0.10,
                size=0.17 if is_key else 0.13, mat='ink' if not is_key else 'violet_deep',
                r=0.013 if is_key else 0.010)
        # Nearest cosine neighbors (real cosine distance = 1 - cos)
        for m, (nid, npiece, cos_v) in enumerate(nbs[:4]):
            k_rev = clamp(reveal * 5.0 - m * 0.7)
            if k_rev <= 0.02:
                continue
            ang = rng_s.uniform(0, 2 * math.pi)
            dist = (1.0 - cos_v) * 2.3
            nx = u + math.cos(ang) * dist * 1.25 * k_rev
            ny = v + math.sin(ang) * dist * 0.85 * k_rev
            # Restrained violet tendril for key words, crisp teal cartographic line for others
            if is_key and m < 2:
                sh.violet_tendril((u, v), (nx, ny), bow=0.18, forks=0, r=0.011)
            else:
                sh.line(seg_pts((u, v), (nx, ny), 6), 'ink_teal', r=0.009, amp=0.010)
            if k_rev > 0.85:
                is_t1 = nid in scx.track1_set
                if is_t1:
                    sh.cutout(ellipse_pts(nx, ny, 0.09, 0.09, 10), fill_mat='cyan_bright', ink_mat='ink_teal', r=0.012)
                else:
                    sh.dot(nx, ny, 0.045, 'ink_navy')
                if m < 2 or is_t1:
                    sh.text(scx.show_piece(npiece).strip('·')[:7], nx + 0.10, ny - 0.05,
                            size=0.105, mat='ink_teal' if is_t1 else 'ink_soft', r=0.008)


def draw_prechorus(sh, scx, t, bar):
    """PRE-CHORUS (bars 17-20.75, 16:9, Plate A — Airport Parchment; 20.75 = 11 frames black air)."""
    if bar >= 20.75:
        # Exact 11-frame blackout beat of air before Chorus 1
        return
    local = (bar - 17.0) * 4.0
    rot = ease_inout(clamp(local / 15.0)) * (math.pi * 0.5)
    ca, sa = math.cos(rot), math.sin(rot)
    R = lambda x, z: (x * ca - z * sa, x * sa + z * ca)

    # Ambient 1 corner rivers framing the rotating ballroom topographic survey
    sh.river_branch(-7.6, -3.9, 0.55, 3.2, depth=3, r0=0.032, mat='ink_emerald', halo_mat='wash_sage')
    sh.river_branch(7.6, 3.8, -2.55, 3.2, depth=3, r0=0.032, mat='ink_emerald', halo_mat='wash_sage')

    # Rotating surveyor chart frame + hatched border
    fr = 3.75
    box_pts = np.array([R(-fr, -fr), R(fr, -fr), R(fr, fr), R(-fr, fr)])
    sh.line(np.r_[box_pts, box_pts[:1]], 'ink_teal', r=0.022)
    outer_pts = np.array([R(-fr - 0.25, -fr - 0.25), R(fr + 0.25, -fr - 0.25),
                          R(fr + 0.25, fr + 0.25), R(-fr - 0.25, fr + 0.25)])
    sh.line(np.r_[outer_pts, outer_pts[:1]], 'ink_grid', r=0.011)

    # 23x23 diagonal coordinate grid (light tile k on step k)
    step = int(local)
    cell = (fr * 1.85) / scx.n
    mid = (scx.n - 1) * 0.5
    for k in range(0, scx.n, 2):
        x0 = (k - mid) * cell
        sh.line([R(x0, -fr * 0.92), R(x0, fr * 0.92)], 'ink_grid', r=0.008, amp=0.005)
        sh.line([R(-fr * 0.92, x0), R(fr * 0.92, x0)], 'ink_grid', r=0.008, amp=0.005)
    for k in range(min(scx.n, step + 1)):
        cx = (k - mid) * cell
        e = cell * 0.45
        sq = np.array([R(cx - e, cx - e), R(cx + e, cx - e), R(cx + e, cx + e), R(cx - e, cx + e)])
        sh.wash(sq, 'wash_verm' if k == step else 'wash_ochre', outline_mat='ink_teal', outline_r=0.010)

    # Real GPT-2 learned position curve (POSXY) rendered as Ambient 2 surveyor dash-dot + vermilion crosshatch!
    upto = min(scx.n, step + 1)
    if upto >= 2:
        pts_rot = np.array([R(px, pz) for px, pz in scx.pos_xy[:upto]])
        sh.surveyor_track(pts_rot, crosshatch=True)

    # Alternating inked footprints stamping down along the real learned position curve
    for k in range(upto):
        px, pz = scx.pos_xy[k]
        nx, nz = scx.pos_xy[min(scx.n - 1, k + 1)]
        ang = math.atan2(nz - pz, nx - px) + rot
        side = 1 if (k % 2) else -1
        rx, rz = R(px, pz)
        fx = rx - math.sin(ang) * side * 0.24
        fz = rz + math.cos(ang) * side * 0.24
        # Hand-drawn shoe sole print (heel + toe oval)
        foot = ellipse_pts(0, 0, 0.22, 0.10, 14)
        cf, sf = math.cos(ang), math.sin(ang)
        frot = np.c_[fx + foot[:, 0] * cf - foot[:, 1] * sf, fz + foot[:, 0] * sf + foot[:, 1] * cf]
        sh.cutout(frot, fill_mat='paper_cream', ink_mat='ink_navy', r=0.015)
        sh.text(str(k + 1), fx - math.sin(ang) * side * 0.36, fz + math.cos(ang) * side * 0.36,
                size=0.16, mat='ink', align='center', r=0.011)


def _draw_rose_mandala(sh, scx, cx, cz, R, rot, cur, breathe, ghost=False):
    """Draw the 12-head Layer-5 causal attention compass-rose mandala in Ambient 1-4 lithograph pigments."""
    W30 = math.pi / 6.0
    # Group 23 rows into 8 crisp radial rings (averaging real attention weights so every wedge cell reads clearly!)
    bands = [(0, 3), (3, 6), (6, 9), (9, 12), (12, 15), (15, 18), (18, 20), (20, 23)]
    for h in range(12):
        is_cur = (h == cur)
        a_base = rot + h * W30
        flip = (h % 2 == 1)
        for bi, (r0_i, r1_i) in enumerate(bands):
            rad0 = R * ((r0_i / scx.n) ** 0.85)
            rad1 = R * ((r1_i / scx.n) ** 0.85)
            # Subdivide arc into 4 angular key-buckets (bucket 0 = attention sink '>'!)
            nb = min(4, bi + 1)
            for jb in range(nb):
                k0 = int(jb * r1_i / nb)
                k1 = max(k0 + 1, int((jb + 1) * r1_i / nb))
                val = float(scx.attn[4, h, r0_i:r1_i, k0:k1].max())
                heat = clamp(math.sqrt(val) * 1.55 * (1.0 if is_cur else 0.72) * (0.78 + 0.22 * breathe))
                fa0 = (jb / nb) * W30
                fa1 = ((jb + 1) / nb) * W30
                if flip:
                    fa0, fa1 = W30 - fa1, W30 - fa0
                ang0, ang1 = a_base + fa0, a_base + fa1
                # Sector quad
                a_out = np.linspace(ang0, ang1, 5)
                a_in = np.linspace(ang1, ang0, 5)
                poly = np.r_[
                    np.c_[cx + rad1 * np.cos(a_out), cz + rad1 * np.sin(a_out)],
                    np.c_[cx + rad0 * np.cos(a_in), cz + rad0 * np.sin(a_in)],
                ]
                if ghost:
                    if heat > 0.35:
                        sh.wash(poly, 'wash_sepia' if heat < 0.65 else 'wash_cyan', amp=0.008)
                else:
                    sh.wash(poly, attn_wash_mat(heat), amp=0.008)
                    # Peak sink cells get Ambient 3 white pill flash or stamped star!
                    if is_cur and jb == 0 and heat > 0.72 and bi >= 3:
                        am = 0.5 * (ang0 + ang1)
                        rm = 0.5 * (rad0 + rad1)
                        sh.radiance_pill(cx + rm * math.cos(am), cz + rm * math.sin(am),
                                         (rad1 - rad0) * 0.75, 0.14, am)
                    elif is_cur and heat > 0.55 and bi % 2 == 0:
                        am = 0.5 * (ang0 + ang1)
                        rm = 0.5 * (rad0 + rad1)
                        sh.stamped_star(cx + rm * math.cos(am), cz + rm * math.sin(am), 0.08, 'ink_navy')

        # Crisp hand-drawn compass spoke leadwork
        sh.line([(cx, cz), (cx + R * math.cos(a_base), cz + R * math.sin(a_base))],
                'ink_navy' if not ghost else 'ink_soft', r=0.022 if is_cur else 0.012, amp=0.010)
    # Outer & inner concentric bathymetric mandala rings
    for rr in (R * 0.25, R * 0.55, R * 0.82, R):
        ring = ellipse_pts(cx, cz, rr, rr, 48)
        sh.line(np.r_[ring, ring[:2]], 'ink_navy' if not ghost else 'ink_soft',
                r=0.020 if rr == R else 0.011, amp=0.010)


def draw_chorus1(sh, scx, t, bar):
    """CHORUS 1 (bars 21-26, 16:9, Plate C Radiance Halftone + Plate D Bathymetry): 3 cutting angles."""
    local = (bar - 21.0) * 4.0
    hc = int(local // 2)
    cur = hc % 12
    breathe = 0.45 + 0.55 * max(note_hit(scx.notes['kick'], t, 0.16), note_hit(scx.notes['snare'], t, 0.16))
    since = (local - 2 * hc) * 60.0 / 128.0
    snap = ease_back(clamp(since / 0.125)) if hc > 0 else 1.0
    rot = math.pi - (hc - 1 + snap + 0.5) * (math.pi / 6.0)
    shot = int((local + 1) // 2) % 3

    draw_carto_corners(sh, 7.6, 4.18, 'ink_navy')

    if shot == 0:
        # (a) Full 12-head cartographic rose mandala
        _draw_rose_mandala(sh, scx, 0.0, 0.0, 4.35 + 0.18 * breathe, rot, cur, breathe)
        # Ambient 3 diagonal white pills & stamped navy stars floating in corners
        for px, pz, ang in ((-6.2, 2.5, 0.8), (-5.8, -2.6, 0.9), (6.1, 2.3, 0.75), (5.9, -2.4, 0.85)):
            sh.radiance_pill(px, pz, 1.15, 0.22, ang)
        for sx, sz in ((-6.7, 0.6), (-5.2, -3.4), (6.6, -0.4), (5.4, 3.3)):
            sh.stamped_star(sx, sz, 0.12, 'ink_navy')
        # Center compass eye jewel (Ambient 4 turquoise jewel)
        sh.cutout(ellipse_pts(0.0, 0.0, 0.26, 0.26, 18), fill_mat='paper_cream', ink_mat='ink_navy', r=0.020)
        sh.wash(ellipse_pts(0.0, 0.0, 0.16, 0.16, 14), 'wash_pond')

    elif shot == 1:
        # (b) The 3x4 Room-4417 desk attention pools on a cartographic grid floor
        for gx in np.linspace(-7.4, 7.4, 15):
            sh.line([(gx, -4.3), (gx, 4.3)], 'ink_grid', r=0.008, amp=0.006)
        for gz in np.linspace(-4.2, 4.2, 9):
            sh.line([(-7.5, gz), (7.5, gz)], 'ink_grid', r=0.008, amp=0.006)
        src = (-7.4, 4.6)
        for k in range(12):
            dx = (k % 3 - 1) * 2.55 + 0.85
            dz = (1.5 - k // 3) * 1.85 - 0.1
            is_cur = (k == cur)
            # Soft watercolor light ray from upper-left doorway
            ray = np.array([src, (dx - 0.4, dz - 0.35), (dx + 0.4, dz + 0.35)])
            if is_cur:
                sh.wash(ray, 'wash_ochre', amp=0.015)
            # Concentric bathymetric pool carrying head k's real mean attention weight
            mean_w = float(np.sqrt(scx.attn[4, k]).mean())
            rx = (0.82 if is_cur else 0.56) * (0.85 + 0.25 * breathe)
            sh.bathymetry_loops(dx, dz, rx * 1.25, rx * 0.78, rings=4 if is_cur else 3,
                                rot=-0.28, mat='ink_verm' if is_cur else 'ink_cyan',
                                fill_mat='wash_tanger' if is_cur else attn_wash_mat(mean_w * 1.6))
            sh.text(f'H{k + 1:02d}', dx, dz - 0.08, size=0.16,
                    mat='ink' if is_cur else 'ink_teal', align='center', r=0.013)
        # Her column standing along the left doorway wall on a clean paper-cream cutout band (sparing Image 2 violet!)
        sh.cutout(organic_blob(-5.65, -0.35, 1.35, 3.35, sh.rng, n=22, rough=0.08),
                  fill_mat='paper_cream', ink_mat='ink_navy', r=0.014)
        sh.her_column(-5.65, -3.5, 6.2, t, scx.her_words[:10], glow=breathe, sparse_violet=True)

    else:
        # (c) Macro close-up on active head's upper causal rows (rows 15..22) with real token IDs!
        W30 = math.pi / 5.2
        cx, cz = -7.2, -5.8
        rows = list(range(max(0, scx.n - 8), scx.n))
        for ri, i in enumerate(rows):
            r0 = 4.6 + ri * 0.92
            r1 = r0 + 0.86
            # Show 8 grouped columns along the arc (col 0 = '>' sink)
            ncols = min(8, i + 1)
            for jc in range(ncols):
                k0 = int(jc * (i + 1) / ncols)
                k1 = max(k0 + 1, int((jc + 1) * (i + 1) / ncols))
                v = float(scx.attn[4, cur, i, k0:k1].max())
                heat = clamp(math.sqrt(v) * 1.65 * (0.8 + 0.2 * breathe))
                a0 = 0.22 + (jc / ncols) * (W30 * 1.65)
                a1 = 0.22 + ((jc + 1) / ncols) * (W30 * 1.65)
                ao = np.linspace(a0, a1, 5)
                ai = np.linspace(a1, a0, 5)
                poly = np.r_[np.c_[cx + r1 * np.cos(ao), cz + r1 * np.sin(ao)],
                             np.c_[cx + r0 * np.cos(ai), cz + r0 * np.sin(ai)]]
                sh.wash(poly, attn_wash_mat(heat), outline_mat='ink_navy', outline_r=0.016)
                am, rm = 0.5 * (a0 + a1), 0.5 * (r0 + r1)
                tx, tz = cx + rm * math.cos(am), cz + rm * math.sin(am)
                if -7.4 < tx < 7.4 and -4.0 < tz < 4.0:
                    sh.text(str(scx.P['ids'][k0]), tx, tz - 0.06, size=0.145, mat='ink', align='center', r=0.011)
            # Query piece label along left radial edge
            rm = 0.5 * (r0 + r1)
            qx, qz = cx + rm * math.cos(0.18), cz + rm * math.sin(0.18)
            if -7.6 < qx < 7.0 and -4.1 < qz < 4.1:
                sh.text(scx.show_piece(scx.pieces[i]).strip('·')[:7], qx - 0.25, qz, size=0.18,
                        mat='ink_verm', align='right', r=0.014)


def draw_softmax(sh, scx, t, bar):
    """SOFTMAX IRIS (bars 27-28, 16:9, Plate D — On Land Bathymetry): T 1.00 -> 0.12, sum(p)=1."""
    local = (bar - 27.0) * 4.0
    fade = ease_inout(clamp(local / 2.0))
    closing = ease_inout(clamp((local - 2.0) / 5.5))
    T = lerp(1.0, 0.12, closing)
    cur = int(((bar - 21.0) * 4.0) // 2) % 12

    # Real softmax reweighting of last token's attention row (exact math verified!)
    row = scx.attn[4, cur, scx.n - 1, :scx.n].astype(np.float64)
    q = np.power(row + 1e-12, 1.0 / T)
    p = q / q.sum()
    assert abs(float(p.sum()) - 1.0) < 1e-6, 'softmax must sum to 1'
    win = int(np.argmax(row))
    others = [j for j in range(scx.n) if j != win]

    # Ambient 4 bathymetric pools whose areas sum identically to 1!
    disc = 2.15
    for j in range(scx.n):
        rad = disc * math.sqrt(float(p[j]))
        if rad < 0.06:
            continue
        if j == win:
            px, pz = 0.0, 0.0
        else:
            k = others.index(j)
            ang = math.pi + (k + 0.5) / len(others) * 2.0 * math.pi
            rr = lerp(3.4, 2.75, closing)
            px, pz = math.cos(ang) * rr * 1.45, math.sin(ang) * rr * 0.92
        sh.bathymetry_loops(px, pz, rad, rad * 0.92, rings=4 if j == win else 2,
                            mat='ink_verm' if j == win else 'ink_cyan',
                            fill_mat='wash_ochre' if j == win else 'wash_cyan')

    # Her column standing in the narrowing center iris + single Image 2 violet 6-point star halo
    if closing > 0.28:
        a_h = clamp((closing - 0.28) / 0.4)
        sh.violet_star(0.0, 0.0, 1.85 * a_h, points=6, rot=t * 0.12, filled=False, wash=True)
        sh.her_column(0.0, -1.6, 3.2, t, scx.her_words[:8], glow=a_h, sparse_violet=True)

    # Closing 9-blade hand-engraved mechanical iris shutter!
    if closing > 0.02:
        ra = lerp(6.8, disc * 1.05, closing)
        twist = 0.25 + closing * 1.15
        n_b = 9
        verts = [(ra * math.cos(twist + k * 2 * math.pi / n_b),
                  ra * math.sin(twist + k * 2 * math.pi / n_b),
                  twist + k * 2 * math.pi / n_b) for k in range(n_b)]
        # Outer dark sepia-steel iris blades
        for k in range(n_b):
            x0, z0, a0 = verts[k]
            x1, z1, a1 = verts[(k + 1) % n_b]
            ox0, oz0 = 10.5 * math.cos(a0 + 0.7), 10.5 * math.sin(a0 + 0.7)
            ox1, oz1 = 10.5 * math.cos(a1 + 0.7), 10.5 * math.sin(a1 + 0.7)
            blade = np.array([(x0, z0), (x1, z1), (ox1, oz1), (ox0, oz0)])
            sh.cutout(blade, fill_mat='steel_dk' if k % 2 == 0 else 'steel', ink_mat='ink', r=0.022)
            # Engraved blade seam + curved arc
            c_mid = (0.5 * (x0 + ox0) + math.cos(a0 + 0.35) * 1.2, 0.5 * (z0 + oz0) + math.sin(a0 + 0.35) * 1.2)
            sh.line(bez_pts((x0, z0), c_mid, c_mid, (ox0, oz0), 12), 'paper_cream', r=0.011)
        # Inner aperture ring
        ap = np.array([(v[0], v[1]) for v in verts])
        sh.line(np.r_[ap, ap[:2]], 'ink_gold', r=0.026)

    # Live Temperature caption hand-lettered cleanly at top-right
    sh.text(f'T = {T:.2f}', 7.2, 3.85, size=0.24, mat='ink_verm', align='right', r=0.016)


def draw_furnace(sh, scx, t, bar):
    """VERSE 2 · FURNACE (bars 29-31, 16:9, Plate B/C): Floor-3 MLP thin-section & beacons #666, #1825."""
    word_i = min(scx.n - 1, max(0, int((bar - 29.0) * 8.0)))
    heat = float(scx.mlp3_energy[word_i] / max(1e-6, scx.mlp3_emax))
    pull = ease_inout(clamp((bar - 30.75) / 1.0))
    ez = lerp(1.0, 0.56, pull)
    R = 3.95 * ez

    draw_carto_corners(sh, 7.6, 4.18, 'ink_sepia')
    # Ambient 2 surrounding terrain rivers
    sh.river_branch(-7.5, -3.5, 0.65, 3.2, depth=2, r0=0.030, mat='ink_teal', halo_mat='wash_taupe')
    sh.river_branch(7.5, 3.5, -2.5, 3.2, depth=2, r0=0.030, mat='ink_teal', halo_mat='wash_taupe')

    # From bar 30.75 pull back to reveal hand-drawn riveted chest door & 12 curling smoke vents
    if pull > 0.02:
        w, h = R * 3.1, R * 2.8
        sh.cutout(rrect_pts(-w * 0.5, -h * 0.5, w * 0.5, h * 0.5, 0.28, 4),
                  fill_mat='paper_tag', ink_mat='ink', r=0.024)
        sh.line(np.r_[rrect_pts(-w * 0.45, -h * 0.45, w * 0.45, h * 0.45, 0.20, 3), [(-w * 0.45, -h * 0.45)]],
                'ink_orange', r=0.022)
        for k in range(16):
            a = k / 16.0 * 2.0 * math.pi
            sh.dot(math.cos(a) * R * 1.12, math.sin(a) * R * 1.12, 0.055, 'ink')
        for v in range(12):
            vx = -w * 0.42 + (v + 0.5) * (w * 0.84) / 12.0
            vz = h * 0.41
            sh.cutout(rrect_pts(vx - 0.14, vz - 0.04, vx + 0.14, vz + 0.04, 0.01, 2),
                      fill_mat='verm_solid', ink_mat='ink', r=0.011)
            # Curling ink-smoke tendrils scaled by real MLP heat
            rng_sm = np.random.default_rng(v * 31 + 7)
            s_lin = np.linspace(0, 1, 12)
            sx = vx + np.sin(s_lin * 5.0 + t * 2.2 + v) * (0.28 + 0.35 * heat) * s_lin
            sz = vz + 0.06 + s_lin * (1.2 + 1.1 * heat)
            sh.line(np.c_[sx, sz], 'ink_soft', r=0.014, amp=0.015)

    # Microscope circular field backdrop on 00_Paper_Cards so all mineral washes & beacons MULTIPLY right onto it!
    sh.cutout(ellipse_pts(0.0, 0.0, R, R, 48), fill_mat='paper_cream', ink_mat='ink', r=0.028, layer='00_Paper_Cards')

    # Geological thin-section mineral crystal mosaic driven by real Floor-3 MLP activations!
    raw_cells = scx.mlp3_cells[word_i]
    log_denom = math.log1p(scx.mlp3_max * 0.42)
    for gy, gx, nx, nz, poly in scx.xtal_polys:
        raw = float(raw_cells[gy, gx])
        u = clamp(math.log1p(raw * 3.8) / log_denom)
        pts = poly * (R * 0.90)  # keep strictly inside the circular eyepiece bezel
        if u < 0.14:
            sh.line(np.r_[pts, pts[:2]], 'ink_soft', r=0.007, amp=0.004)
            continue
        wmat = attn_wash_mat(u)
        sh.wash(pts, wmat, outline_mat='ink_sepia' if u > 0.22 else 'ink_soft', outline_r=0.010, amp=0.006)
        if u > 0.58:
            sh.stamped_star(nx * R * 0.90, nz * R * 0.90, 0.06, 'ink_navy')

    # Massive Beacon flare on word 0 (bar 29.0): neurons #666 (62.9) and #1825 (58.7)!
    flare = math.exp(-max(0.0, t - scx.clk.sec_at_bar(29.0)) / 0.16)
    for bid in (666, 1825):
        bv = float(scx.mlp[2, word_i, bid] / max(1e-6, scx.mlp3_max)) * (0.45 + 0.55 * flare if word_i == 0 else 1.0)
        if bv < 0.25:
            continue
        bx, bz = scx.beacon_xy[bid][0] * R * 0.88, scx.beacon_xy[bid][1] * R * 0.88
        rad = R * 0.36 * bv
        sh.wash(organic_blob(bx, bz, rad * 1.15, rad * 1.15, sh.rng, n=20), 'wash_verm')
        sh.wash(organic_blob(bx, bz, rad * 0.72, rad * 0.72, sh.rng, n=16), 'wash_ochre')
        sh.cutout(ellipse_pts(bx, bz, rad * 0.26, rad * 0.26, 14), fill_mat='gold_bright', ink_mat='ink_verm', r=0.016)
        sh.halftone_stipple_patch(bx, bz, rad * 1.2, rad * 1.2, mat='ink_verm', step=0.22, density=0.55)
        # Radiating surveyor compass rays around beacon
        for a in np.linspace(0, 2 * math.pi, 8, endpoint=False):
            sh.line([(bx + math.cos(a) * rad * 0.35, bz + math.sin(a) * rad * 0.35),
                     (bx + math.cos(a) * rad * 1.15, bz + math.sin(a) * rad * 1.15)], 'ink_verm', r=0.015)

    # Microscope surveyor reticle crosshairs + tick marks
    sh.line([(-R * 0.92, 0.0), (R * 0.92, 0.0)], 'ink_navy', r=0.012, amp=0.004)
    sh.line([(0.0, -R * 0.92), (0.0, R * 0.92)], 'ink_navy', r=0.012, amp=0.004)
    for k in range(-8, 9):
        tk = 0.16 if k % 4 == 0 else 0.08
        pos_k = k * R * 0.105
        sh.line([(pos_k, -tk), (pos_k, tk)], 'ink_navy', r=0.010, amp=0.002)
        sh.line([(-tk, pos_k), (tk, pos_k)], 'ink_navy', r=0.010, amp=0.002)

    # Paper specimen slide label (FIG. VI + active token)
    sh.cutout(rrect_pts(4.3, -3.9, 7.35, -3.0, 0.05, 2), fill_mat='paper_tag', ink_mat='ink_sepia', r=0.016)
    sh.text('FIG. VI', 5.82, -3.40, size=0.22, mat='ink', align='center', r=0.014)
    sh.text(f'W{word_i:02d} {scx.show_piece(scx.pieces[word_i]).strip("·")[:6]}', 5.82, -3.74,
            size=0.145, mat='ink_sepia', align='center', r=0.010)


def draw_calm(sh, scx, t, bar):
    """CALM BAR (bar 32, 16:9, Flat Ash-Vellum): everything level except the 3 outlier dims."""
    R = 3.85
    draw_carto_corners(sh, 7.6, 4.18, 'ink_soft')
    sh.cutout(ellipse_pts(0.0, 0.0, R, R, 48), fill_mat='fluoro_wall', ink_mat='ink_soft', r=0.022)
    sh.line([(-R * 0.92, 0.0), (R * 0.92, 0.0)], 'ink_soft', r=0.010, amp=0.003)
    sh.line([(0.0, -R * 0.92), (0.0, R * 0.92)], 'ink_soft', r=0.010, amp=0.003)
    # The 3 massive residual outlier dimensions (#447, #373, #138) that LayerNorm cannot flatten!
    for dim, mag in scx.D['gpt2']['outliers'][:3]:
        z_line = -3.4 + 6.8 * (dim / 768.0)
        pts = seg_pts((-7.8, z_line), (7.8, z_line), 24)
        sh.surveyor_track(pts, crosshatch=(dim == 447), hatch_mat='ink_verm', track_mat='ink_verm')
        sh.text(f'DIM {dim} ({mag:.0f})', 7.2, z_line + 0.16, size=0.17, mat='ink_verm', align='right', r=0.012)


def draw_reach(sh, scx, t, bar):
    """THE REACH (bars 33-36, 16:9, Plate E Sketchbook Parchment + Sparing Image 2 Intimacy!)."""
    if 35.0 <= bar < 36.0:
        # Bar 35: Close-up laptop command.txt typing "give me your hand / hold it carefully" + greedy "tightly" ghost!
        draw_carto_corners(sh, 7.6, 4.18, 'ink_grid')
        sh.river_branch(-7.5, 3.6, -0.6, 3.0, depth=2, r0=0.026, mat='ink_teal', halo_mat='wash_sage')
        sh.river_branch(7.5, 3.4, -2.5, 3.0, depth=2, r0=0.026, mat='ink_teal', halo_mat='wash_ochre')
        step = (bar - 35.0) * 16.0
        typed = max(1, min(len(scx.HP['pieces']), int(step) + 1))
        lines = ''.join(scx.HP['pieces'][:typed]).split('\n')
        ghosts = min(len(scx.ghost_lines), int((bar - 35.75) * 16.0) + 1) if bar >= 35.75 else 0
        bx, bz, bw, bh = sh.win_card(-3.8, 3.65, 7.6, 4.95, 'COMMAND.TXT')
        for k, ln in enumerate(lines):
            sh.text(ln, bx + 0.22, bz + bh - 0.58 - k * 0.55, size=0.22, mat='ink', r=0.014)
        for k in range(ghosts):
            gln, gp = scx.ghost_lines[k]
            sh.text(gln, bx + 0.22, bz + bh - 0.58 - (len(lines) + k) * 0.55,
                    size=0.22, mat='violet_ink' if k == ghosts - 1 else 'ink_soft', r=0.013,
                    layer='05_Violet_Intimacy_Ref2' if k == ghosts - 1 else '04_Freehand_Ink')
        sh.cuff_hand(0.5 + ((typed * 7) % 9 - 4) * 0.14, -2.55, sc=1.45)
        return

    # Bars 33-34 & 36: Rich parchment border contours + Image 2's poetic tender reaching encounter!
    local = (bar - 33.0) * 4.0
    beads = sum(1 for s in scx.bead_hits if t >= s) * 3 if bar >= 36.0 else 0
    shut = 0.0 if bar < 36.0 else ease_inout(clamp(
        (t - scx.bead_hits[0] + 0.12) / max(0.1, scx.bead_hits[-1] - scx.bead_hits[0] + 0.24)
    ))
    draw_carto_corners(sh, 7.6, 4.18, 'ink_grid')

    # Keep warm cartographic context in corners so it NEVER feels bare or sparse!
    sh.river_branch(-7.6, -3.8, 0.55, 3.8, depth=3, r0=0.032, mat='ink_emerald', halo_mat='wash_sage')
    sh.river_branch(7.6, 3.9, -2.6, 3.6, depth=3, r0=0.030, mat='ink_teal', halo_mat='wash_ochre')
    sh.bathymetry_loops(-5.6, 2.4, 1.8, 1.1, rings=3, rot=0.2, mat='ink_cyan', fill_mat='wash_sage')

    # Image 2 restrained focal aura: central 6-point concave star + delicate branching violet tendrils above the encounter!
    sh.violet_star(-0.55, 2.55, 0.85 * (1.0 - 0.22 * shut), points=6, rot=t * 0.08, filled=False, wash=True)
    for side in (-1, 1):
        sh.violet_tendril((-0.55 + side * 0.9, 2.55), (-0.55 + side * 4.1, 3.55), bow=0.28, forks=2, r=0.017)
        sh.violet_star(-0.55 + side * 2.55, 2.15, 0.22, points=4, rot=0.3 * side)

    # Subtle cartographic meridian arc uniting Her and the reaching hand
    arc_m = ellipse_pts(-0.4, -0.35, 3.25, 3.25, 40)
    sh.line(np.r_[arc_m, arc_m[:1]], 'ink_grid', r=0.010, amp=0.008)

    # Her column standing left of center inside a single clean warm-parchment & lavender halo
    sh.wash(organic_blob(-1.65, -0.30, 1.95 * (1 - 0.25 * shut), 2.85, sh.rng, n=24, rough=0.10), 'wash_ochre')
    sh.her_column(-1.65, -2.75, 4.7, t, scx.her_words[:10], glow=1.0 - 0.45 * shut, sparse_violet=True)

    # Sculpted tilted 27-bead robot hand entering from lower-right and curling slowly over Her light
    enter = ease_out(clamp(local / 8.0))
    over = ease_inout(clamp((bar - 36.0) * 1.6)) if bar >= 36.0 else 0.0
    hx = lerp(lerp(8.2, 2.25, enter), 0.72, over)
    sh.robot_hand(hx, -0.55, 2.35, close=shut, beads=beads, violet_aura=True, tilt_deg=24.0)


def draw_chorus2(sh, scx, t, bar):
    """CHORUS 2 · INDUCTION (bars 37-44, 16:9, Plate D Palimpsest): ghost of Chorus 1 printed 3 frames early!"""
    local = (bar - 37.0) * 4.0
    pull = ease_inout(clamp(local / 32.0))
    lead = 3.0 / FPS
    t1 = t - (scx.clk.sec_at_bar(37.0) - scx.clk.sec_at_bar(21.0)) + lead
    bar1 = scx.clk.bar_at_sec(max(0.0, t1))
    hc1 = int(((bar1 - 21.0) * 4.0) // 2)
    cur1 = hc1 % 12
    rot1 = math.pi - (hc1 + 0.5) * (math.pi / 6.0)
    shot = int(((bar - 37.0) * 4.0 + 1) // 2) % 3
    rim = note_hit(scx.notes['kick'], t, 0.20, lead=lead)

    draw_carto_corners(sh, 7.6, 4.18, 'ink_sepia')

    # Double-printed palimpsest ghost of Chorus 1's rose mandala (3 frames early!)
    _draw_rose_mandala(sh, scx, 0.0, 0.0, 4.4, rot1, cur1, 0.6 + 0.4 * rim, ghost=True)

    # Induction arcs linking repeated hook tokens across the top horizon (subtle violet!)
    for k in range(4):
        x0 = -4.6 + k * 1.4
        x1 = x0 + 4.4
        arc = bez_pts((x0, 3.15), (x0 + 1.2, 4.05), (x1 - 1.2, 4.05), (x1, 3.15), 16)
        sh.line(arc, 'violet_ink' if k == 0 else 'ink_teal', r=0.015, amp=0.009,
                layer='05_Violet_Intimacy_Ref2' if k == 0 else '04_Freehand_Ink')

    # Foreground: Her column and closed 27-bead hand, pulling back slowly across 8 bars
    sc = lerp(1.0, 0.68, pull)
    if shot == 0:
        sh.her_column(-1.35 * sc, -2.5 * sc, 4.6 * sc, t, scx.her_words[:9], glow=0.7 + 0.3 * rim)
        sh.robot_hand(1.45 * sc, -0.35 * sc, 2.25 * sc, close=0.85, beads=27, violet_aura=True)
    elif shot == 1:
        sh.her_column(-5.2, -3.2, 5.4 * sc, t, scx.her_words[:9], glow=0.7 + 0.3 * rim)
        sh.robot_hand(1.6 * sc, -0.6 * sc, 1.85 * sc, close=0.85, beads=27, violet_aura=False)
    else:
        sh.robot_hand(-0.4, -0.8, 3.2 * sc, close=0.85, beads=27, violet_aura=True)
        sh.her_column(4.6, -3.1, 5.0 * sc, t, scx.her_words[:8], glow=0.6 + 0.4 * rim)

    # Hook downbeat paper-flash halo (crowd "Yes!" felt, never seen)
    hb = ((t + lead - scx.clk.sec_at_bar(37.0)) * 128.0 / 60.0) % 4.0
    if 0.0 <= hb < 0.7:
        a_fl = math.exp(-hb * 4.5)
        if a_fl > 0.25:
            sh.line(rrect_pts(-7.4, -4.1, 7.4, 4.1, 0.08, 3), 'gold_bright', r=0.045 * a_fl)


def draw_lift(sh, scx, t, bar, frame):
    """THE LIFT (bars 45-50.875, 16:9, Plate A->B->E Stratigraphic River + Sparing Image 2 Blooms!)."""
    if bar >= 50.875:
        # 1 beat of air: single crisp horizontal parchment violin line across dark mezzotint!
        n13 = scx.violin[12] if len(scx.violin) > 12 else scx.clk.sec_at_bar(50.875)
        if t >= n13 - 0.02:
            u = clamp((t - n13) / 0.45)
            sh.line([(-8.0 + u * 2.5, 0.0), (-4.0 + u * 12.5, 0.0)], 'paper_pure', r=0.032, amp=0.008)
        return

    fl = scx.lift_floor_at(t)
    unit = 2.05
    base_z = -0.85
    Y = lambda l: base_z + (l - fl) * unit
    i_last = scx.n - 1
    path = scx.P['path']

    def X(l, k):
        l0 = int(clamp(math.floor(l), 0, 12))
        l1 = min(12, l0 + 1)
        f = clamp(l - l0)
        v = lerp(path[l0][k][1], path[l1][k][1], f)
        spread = 1.55 if k == i_last else 3.25
        return clamp(v * 3.0, -1.5, 1.5) * spread + math.sin(l * 1.1 + t * 0.65 + k * 0.3) * 0.14

    draw_carto_corners(sh, 7.6, 4.18, 'ink_grid')

    # 12 Architectural / Geological Stratigraphic Floor Shelves (Ambient 1/2 cross-section!)
    for l in range(13):
        zy = Y(l)
        if zy < -4.9 or zy > 4.9:
            continue
        passed = (l <= fl)
        # Hatched geological slab
        sh.wash(np.array([(-6.8, zy - 0.14), (6.8, zy - 0.14), (6.8, zy), (-6.8, zy)]),
                'wash_sage' if l % 2 == 0 else 'wash_taupe', amp=0.007)
        sh.hatch_box(-6.8, zy - 0.14, 6.8, zy, step=0.35, mat='ink_grid', r=0.008)
        sh.line([(-6.8, zy), (6.8, zy)], 'ink_teal' if passed else 'ink_grid', r=0.017 if passed else 0.011)
        # Vertical rack columns + floor number
        for xc in (-5.6, -2.8, 2.8, 5.6):
            sh.line([(xc, zy), (xc, zy + unit * 0.92)], 'ink_grid', r=0.008, amp=0.004)
        sh.text(f'{l:02d}', -7.2, zy - 0.08, size=0.24, mat='ink' if passed else 'ink_soft', align='center', r=0.016)
        # Ripple contour ring where the rising river pierced floor l
        if 1 <= l <= int(fl) and l < len(scx.violin):
            age = t - scx.violin[l - 1]
            if 0 <= age < 1.8:
                xs = X(l, i_last)
                sh.line(ellipse_pts(xs, zy, 0.35 + age * 1.6, 0.12 + age * 0.32, 20),
                        'ink_cyan', r=0.014 * math.exp(-age * 0.8))

    # Other 22 tokens climbing quietly as Prussian-teal river threads (real PCA path!)
    steps = max(2, int(fl * 4) + 1)
    ls_arr = np.linspace(0.0, max(0.1, fl), steps)
    for k in range(0, scx.n - 1, 2):
        pts = np.array([(X(lv, k), Y(lv)) for lv in ls_arr])
        pts = pts[(pts[:, 1] > -5.2) & (pts[:, 1] < 5.2)]
        if len(pts) >= 2:
            sh.line(pts, 'ink_teal', r=0.010, amp=0.009)

    # Tributaries pouring into each passed floor: Left = Attention (emerald), Right = MLP (vermilion)
    for l in range(1, min(12, int(fl)) + 1):
        zy = Y(l)
        if zy < -4.9 or zy > 4.9:
            continue
        xs = X(l, i_last)
        wa, wm = scx.P['writes'][l - 1]
        for side, wv, m_ink, m_wsh in ((-1, wa, 'ink_emerald', 'wash_sage'), (1, wm, 'ink_verm', 'wash_coral')):
            p0 = (xs + side * 4.4, zy - unit * 0.55)
            c1 = (xs + side * 2.5, zy - unit * 0.52)
            c2 = (xs + side * 0.6, zy - unit * 0.14)
            curve = bez_pts(p0, c1, c2, (xs, zy), 14)
            rw = 0.014 + 0.012 * math.log1p(wv)
            sh.line(curve, m_ink, r=rw, amp=0.010)
            # Small watercolor wash at confluence
            sh.wash(organic_blob(xs + side * 0.45, zy - 0.12, 0.45, 0.22, sh.rng, n=12), m_wsh)

    # Hero Residual Stream River for the last word:
    # 1) Widening ochre-coral-vermilion sum sheath (real log stream norm x122!)
    pts_core = np.array([(X(lv, i_last), Y(lv)) for lv in ls_arr])
    rads_core = np.array([0.025 + 0.11 * scx.lift_w[min(12, int(round(lv)))] for lv in ls_arr])
    vis = (pts_core[:, 1] > -5.2) & (pts_core[:, 1] < 5.2)
    if np.count_nonzero(vis) >= 2:
        pc = pts_core[vis]
        rc = rads_core[vis]
        sh.add('01_Watercolor_Washes', sh.wob(pc, 0.012), 'wash_coral', r=rc * 1.9, fill=False, taper=False)
        sh.add('04_Freehand_Ink', sh.wob(pc, 0.010), 'ink_verm', r=rc * 0.85, fill=False, taper=False)
        # 2) Constant unchanged Prussian-cyan identity filament x0 running straight up the core!
        sh.add('04_Freehand_Ink', sh.wob(pc, 0.006), 'cyan_bright', r=np.full(len(pc), 0.022), fill=False, taper=False)

    # At each passed floor: delicate Image 2 violet star-blossom cradling the REAL logit-lens word!
    for l in range(1, min(12, int(fl)) + 1):
        zy = Y(l)
        if zy < -4.6 or zy > 4.6:
            continue
        xs = X(l, i_last)
        ids_top, ps_top = scx.P['lens'][l][i_last]
        top_w = scx.show_piece(scx.piece_str(ids_top[0])).strip('·') or 'NL'
        sec_w = scx.show_piece(scx.piece_str(ids_top[1])).strip('·')
        open_f = clamp(fl - l + 1.0)
        # Sparing Image 2 violet botanical blossom + clean paper label halo for the real logit-lens prediction!
        sh.violet_star(xs, zy, (0.30 + 0.25 * ps_top[0]) * open_f, points=6, rot=l * 0.4, filled=False, wash=True)
        sh.violet_tendril((xs, zy), (xs - 0.72, zy + 0.38), bow=0.22, forks=1, r=0.012)
        sh.violet_tendril((xs, zy), (xs + 0.72, zy + 0.38), bow=0.22, forks=1, r=0.012)
        # Clean cream cartographic callout plaque so text never collides with floor hatching
        sh.cutout(rrect_pts(xs + 0.46, zy - 0.28, xs + 2.45, zy + 0.44, 0.05, 2),
                  fill_mat='paper_cream', ink_mat='ink_grid', r=0.010)
        sh.text(top_w[:8], xs + 0.58, zy + 0.09, size=0.28, mat='violet_deep' if l >= 7 else 'ink', r=0.020,
                layer='05_Violet_Intimacy_Ref2' if l >= 7 else '04_Freehand_Ink')
        sh.text(f'{ps_top[0] * 100:.0f}%  {sec_w[:6]}', xs + 0.58, zy - 0.20, size=0.135, mat='ink_soft', r=0.010)

    # EXACT 4 FRAMES AT FLOOR 7 (bar 48, frames 2259..2262): Track I child's crayon smiley with red eyes!
    f_song = int(round(t * FPS))  # 2115..2118 in song-time (= frames 2260..2263 with 145 offset)
    if 2115 <= f_song <= 2118:
        sh.crayon_smiley(X(7, i_last), Y(7), r=0.52)

    # Live equation x_l = x_{l-1} + attn + mlp at top right
    cur_l = max(1, min(12, int(fl + 0.02)))
    sh.text(f'X{cur_l} = X{cur_l - 1} + ATTN + MLP', 7.3, 3.85, size=0.20, mat='ink_teal', align='right', r=0.013)


def draw_lights_out(sh, scx, t, bar):
    """LIGHTS OUT (bars 51-53, 16:9, Plate G Charcoal Mezzotint): 12 rack ticks out 3-against-4, slot, flute."""
    left = 12 if bar < 52.0 else max(0, 12 - int((bar - 52.0) * 6.0))
    for l in range(12):
        on = (l < left) and (bar >= 51.25)
        zl = -3.3 + l * 0.58
        sh.cutout(rrect_pts(-7.2, zl - 0.05, -6.35, zl + 0.05, 0.01, 2),
                  fill_mat='paper_cream' if on else 'steel_dk', ink_mat=None)
    # Central blinking parchment cursor slot (misses one blink at 51.125 under ghost "May-")
    sh.cursor_slot(0.0, 0.0, 0.24, scx.clk.blink_on(t), dark_bg=True)
    # Bar 53.5+: warm golden-ochre watercolor flute beams across the dark plate on real flute notes
    t53 = scx.clk.sec_at_bar(53.4)
    for ev in scx.notes['flute']:
        if t53 <= ev[0] <= t + 1e-6:
            age = t - ev[0]
            env = math.exp(-age / 0.9)
            if env < 0.05:
                continue
            zf = ((ev[1] % 12) / 12.0 - 0.5) * 0.9
            sh.line(seg_pts((-7.8, zf), (7.8, zf), 16), 'gold_bright', r=0.032 * env, amp=0.012)


def draw_lights_on(sh, scx, t, bar):
    """LIGHTS ON (bars 54-62, 4:3 SNAP!, Plate F Cold Drafting Vellum): plain office, 4 cuffs, ops.log."""
    if 61.0 <= bar < 63.0:
        # Bars 61-62: Empty fluorescent doorway (bar 1 framing stripped of dream)
        sh.cutout(np.array([(-6.0, -4.5), (6.0, -4.5), (6.0, -1.35), (-6.0, -1.35)]),
                  fill_mat='fluoro_floor', ink_mat=None)
        for gx in np.linspace(-5.8, 5.8, 13):
            sh.line([(gx, -1.35), (gx * 1.35, -4.5)], 'ink_soft', r=0.009, amp=0.004)
        sh.cutout(rrect_pts(-0.78, -1.35, 0.78, 1.95, 0.02, 2), fill_mat='paper_pure', ink_mat='ink_soft', r=0.016)
        for fx in (-2.4, 0.0, 2.4):
            sh.cutout(rrect_pts(fx - 0.65, 3.65, fx + 0.65, 3.82, 0.01, 2), fill_mat='paper_pure', ink_mat='ink_soft', r=0.010)
        return

    # Plain Severance-symmetry office room (inside 4:3 X in [-6, 6])
    sh.cutout(np.array([(-6.0, -4.5), (6.0, -4.5), (6.0, -1.65), (-6.0, -1.65)]),
              fill_mat='fluoro_floor', ink_mat='ink_soft', r=0.012)
    for gx in np.linspace(-5.8, 5.8, 13):
        sh.line([(gx, -1.65), (gx * 1.3, -4.5)], 'ink_soft', r=0.008, amp=0.003)
    for k in (1, 2, 3):
        zy = -1.65 - (k / 4.0) ** 1.5 * 2.85
        sh.line([(-6.0, zy), (6.0, zy)], 'ink_soft', r=0.008, amp=0.003)
    # 3 overhead fluorescent light tubes
    for fx in (-2.5, 0.0, 2.5):
        sh.cutout(rrect_pts(fx - 0.72, 3.95, fx + 0.72, 4.10, 0.01, 2), fill_mat='paper_pure', ink_mat='ink_soft', r=0.010)

    # Numbered 12-unit steel rack on left
    sh.cutout(rrect_pts(-5.45, -1.65, -3.95, 2.45, 0.03, 2), fill_mat='steel', ink_mat='ink', r=0.018)
    for l in range(12):
        zl = 2.12 - l * 0.32
        sh.cutout(rrect_pts(-5.35, zl - 0.12, -4.05, zl + 0.12, 0.01, 2),
                  fill_mat='win_grey', ink_mat='ink_soft', r=0.009)
        sh.text(f'{12 - l:02d}', -5.22, zl - 0.05, size=0.11, mat='ink', r=0.008)

    # Wall monitor screen with ops.log + flat silhouette feed + away message (bar 59)
    sh.cutout(rrect_pts(-3.35, 0.25, 3.55, 3.65, 0.05, 2), fill_mat='black_ink', ink_mat='ink', r=0.022)
    sh.cutout(rrect_pts(-3.20, 0.40, 3.40, 3.50, 0.03, 2), fill_mat='win_title', ink_mat=None)
    bx, bz, bw, bh = sh.win_card(-2.95, 3.30, 5.2, 1.85, 'OPS.LOG', shadow=False)
    logs = [
        (54.0, 'TARGET 4417 RECEIVED'),
        (56.0, 'ROUTE UPDATED'),
        (57.5, 'PAYLOAD STATUS: READY'),
        (58.0, 'OCCUPANCY: SKIPPED [OFF]'),
        (60.0, 'CLEARANCE: USER'),
    ]
    for k, (b_on, line) in enumerate(logs):
        if bar >= b_on:
            nc = int(math.ceil(len(line) * clamp((bar - b_on) * 3.0)))
            sh.text(line[:nc], bx + 0.10, bz + bh - 0.30 - k * 0.26, size=0.13, mat='ink', r=0.009)
    # Flat silhouette feed window
    fx, fz, fw, fh = sh.win_card(0.65, 2.05, 2.55, 1.50, 'FEED', body_mat='black_ink', shadow=False)
    if bar >= 54.0:
        sl = clamp((bar - 56.0) / 2.0) * fw * 0.45
        sh.cutout(rrect_pts(fx + 0.18 + sl, fz + 0.38, fx + 0.72 + sl, fz + 0.72, 0.02, 2),
                  fill_mat='fluoro_wall', ink_mat=None)
    if bar >= 56.0:
        sh.line([(fx + 0.1, fz + 0.30), (fx + fw - 0.1, fz + 0.30)], 'fluoro_wall', r=0.011)
        sh.line([(fx + 0.1, fz + 0.20), (fx + fw - 0.1, fz + 0.20)], 'fluoro_wall', r=0.011)
    if bar >= 57.5:
        for k in range(3):
            sh.dot(fx + fw * 0.65 + k * 0.16, fz + fh - 0.22, 0.045, 'gold_bright')
    # Away message at bar 59
    if bar >= 59.0:
        ax, az, aw, ah = sh.win_card(-2.85, 1.45, 3.25, 0.90, 'AWAY', shadow=False)
        sh.text('GONE HOME. BACK', ax + 0.10, az + ah - 0.26, size=0.115, mat='ink', r=0.008)
        sh.text('IN THE MORNING :)', ax + 0.10, az + ah - 0.48, size=0.115, mat='ink', r=0.008)

    # Plain office table + 4 pairs of hand-inked steel handcuffs
    sh.cutout(rrect_pts(-3.1, -2.55, 3.1, -2.20, 0.03, 2), fill_mat='steel', ink_mat='ink', r=0.018)
    for lx in (-2.85, 2.70):
        sh.cutout(rrect_pts(lx, -3.95, lx + 0.18, -2.55, 0.02, 2), fill_mat='steel_dk', ink_mat='ink', r=0.014)
    for cx_h in (-2.2, -0.75, 0.75, 2.2):
        sh.handcuffs(cx_h, -2.02, sc=0.42)

    # School chair + small machine (UNIT 4417) with blinking cursor slot
    sh.cutout(rrect_pts(-0.55, -2.20, 0.55, -0.95, 0.04, 2), fill_mat='wood_chair', ink_mat='ink', r=0.016)
    sh.cutout(rrect_pts(-0.42, -0.95, 0.42, -0.25, 0.04, 2), fill_mat='paper_tag', ink_mat='ink', r=0.018)
    sh.cursor_slot(0.0, -0.60, 0.12, scx.clk.blink_on(t), dark_bg=False)


def draw_jukebox(sh, scx, t, bar):
    """THE JUKEBOX (bars 63-66, 4:3, Plate D/A Ledger): real GPT-2 countdown ranks & violet CAPTCHA 'yes'."""
    cdw = scx.juke['countdown']['words']
    wi = 0 if bar < 64 else (1 if bar < 65 else (2 + min(2, int((bar - 65) * 4)) if bar < 65.75 else 5))
    d = cdw[wi]
    R = cdw[5]['ranked'] if bar >= 65.0 else d['ranked']
    step = int(clamp(int((bar - 63.0) * 4.0), 0, 3)) if bar < 64.0 else 3
    zoom = [0.78, 0.90, 1.0, 1.0][step]

    # Subtle cartographic stipple frame behind the wall screen
    draw_carto_corners(sh, 5.65, 4.18, 'ink_teal')

    w_win, h_win = 8.4 * zoom, 6.8 * zoom
    bx, bz, bw, bh = sh.win_card(-w_win * 0.5, h_win * 0.5 + 0.15, w_win, h_win, 'OPS · DISTRIBUTION')

    if bar < 65.75:
        prev_words = '  '.join(q['word'] for q in cdw[:wi])
        if prev_words:
            sh.text(prev_words, bx + 0.18, bz + bh - 0.34, size=0.15 * zoom, mat='ink_soft', r=0.010)
        sh.text('NEXT WORD:', bx + 0.18, bz + bh - 0.68 * zoom, size=0.15 * zoom, mat='ink_teal', r=0.010)
        sh.text(d['word'], bx + 0.18, bz + bh - 1.32 * zoom, size=0.46 * zoom, mat='ink_verm', r=0.026)

        # Scroll position: 3 surges on beats of bar 65 through 3,788 real ranked tokens!
        P3 = max(0, R['at'] - 9)
        if bar < 65.0:
            top = P3
        else:
            b = (bar - 65.0) * 4.0
            surges = [0, 60, 900, P3]
            if b >= 3.0:
                top = P3
            else:
                k_s = int(b)
                f_s = b - k_s
                top = int(round(lerp(surges[k_s], surges[k_s + 1], ease_inout(f_s) if k_s < 2 else ease_out(f_s))))

        # Ranked listbox table (10 visible rows of real GPT-2 vocabulary & probabilities)
        lx0, lz_top = bx + 0.18, bz + bh - 1.55 * zoom
        lw = bw - 0.72
        row_h = 0.42 * zoom
        rows_n = 10
        sh.cutout(rrect_pts(lx0, lz_top - rows_n * row_h - 0.10, lx0 + lw, lz_top, 0.02, 2),
                  fill_mat='paper_pure', ink_mat='ink_soft', r=0.012)
        p0 = max(1e-9, R['p'][0])
        for rk in range(rows_n):
            idx = top + rk
            if idx >= len(R['ids']):
                break
            rz = lz_top - (rk + 0.80) * row_h
            sel = (idx == R['at'])
            if sel:
                sh.cutout(rrect_pts(lx0 + 0.04, rz - 0.06, lx0 + lw - 0.04, rz + row_h * 0.85, 0.01, 2),
                          fill_mat='win_title', ink_mat=None)
            tmat = 'paper_pure' if sel else 'ink'
            sh.text(str(idx + 1), lx0 + 0.92 * zoom, rz, size=0.145 * zoom, mat=tmat, align='right', r=0.010)
            pc_s = scx.show_piece(R['pieces'][idx]).strip('·')[:10]
            sh.text(pc_s, lx0 + 1.12 * zoom, rz, size=0.145 * zoom, mat=tmat, r=0.010)
            bar_w = max(0.08, math.sqrt(R['p'][idx] / p0) * (2.25 * zoom))
            sh.cutout(rrect_pts(lx0 + 3.25 * zoom, rz + 0.02, lx0 + 3.25 * zoom + bar_w, rz + 0.16 * zoom, 0.01, 2),
                      fill_mat='gold_bright' if sel else 'ink_teal', ink_mat=None)
            pct = R['p'][idx] * 100.0
            pct_s = f'{pct:.1f}%' if pct >= 0.1 else f'{pct:.2g}%'
            sh.text(pct_s, lx0 + lw - 0.10, rz, size=0.135 * zoom, mat=tmat, align='right', r=0.009)

        # Vocabulary scrollbar (thumb plunges down to rank 3,789 / 50,257)
        sbx = lx0 + lw + 0.08
        sbh = rows_n * row_h
        sh.cutout(rrect_pts(sbx, lz_top - sbh, sbx + 0.30, lz_top, 0.01, 2), fill_mat='win_grey', ink_mat='ink_soft', r=0.010)
        frac = clamp(top / 50245.0)
        ty = lz_top - 0.25 - frac * (sbh - 0.55)
        sh.cutout(rrect_pts(sbx + 0.03, ty - 0.22, sbx + 0.27, ty + 0.10, 0.01, 2), fill_mat='ink_verm', ink_mat='ink', r=0.010)

    else:
        # Bar 65.75-66: Human verification test — wavy Image 2 violet calligraphic "yes"!!
        passed = (bar >= 66.12)
        typed = int(clamp(int((bar - 65.8125) * 16.0) + 1, 0, 3)) if bar >= 65.8125 else 0
        sh.text('THANK YOU.' if passed else 'TYPE THE WORD YOU SEE:', bx + 0.35, bz + bh - 0.65, size=0.22, mat='ink', r=0.014)
        # CAPTCHA card with whisper-lavender wash + wavy hand-drawn violet "yes" (Image 2 echo!)
        cx0, cz0, cx1, cz1 = -2.4, 0.65, 2.4, 2.35
        sh.cutout(rrect_pts(cx0, cz0, cx1, cz1, 0.04, 2), fill_mat='paper_cream', ink_mat='ink_soft', r=0.014)
        sh.lavender_wash(rrect_pts(cx0 + 0.06, cz0 + 0.06, cx1 - 0.06, cz1 - 0.06, 0.03, 2))
        sh.violet_tendril((cx0 + 0.2, cz0 + 0.45), (cx1 - 0.2, cz1 - 0.35), bow=0.32, forks=1, r=0.016)
        # Hand-drawn wavy "yes"
        for k_ch, (ch, x_ch, z_ch) in enumerate((('Y', -1.05, 1.12), ('E', -0.05, 1.26), ('S', 0.92, 1.08))):
            sh.text(ch, x_ch, z_ch, size=0.82, mat='violet_deep', align='center', r=0.042,
                    layer='05_Violet_Intimacy_Ref2')
        # Input box
        sh.cutout(rrect_pts(-2.4, -0.55, 2.4, 0.22, 0.03, 2), fill_mat='paper_pure', ink_mat='ink', r=0.016)
        sh.text('YES'[:int(typed)], -2.18, -0.30, size=0.34, mat='ink', r=0.022)
        if not passed and scx.clk.blink_on(t):
            sh.line([(-2.12 + int(typed) * 0.28, -0.40), (-2.12 + int(typed) * 0.28, 0.10)], 'ink', r=0.018)
        # Continue button / checkmark
        if passed:
            sh.line([(-0.45, -1.55), (-0.08, -1.95), (0.65, -1.15)], 'ink_emerald', r=0.055)
        else:
            pressed = (66.0 <= bar < 66.12)
            sh.cutout(rrect_pts(-1.25, -2.25, 1.25, -1.45, 0.04, 2),
                      fill_mat='win_dark' if pressed else 'win_grey', ink_mat='ink', r=0.018)
            sh.text('CONTINUE', 0.0, -1.96, size=0.22, mat='ink', align='center', r=0.015)
            if bar >= 65.9:
                kp = ease_inout(clamp((bar - 65.9) / 0.10))
                sh.pointer_arrow(lerp(4.2, 0.15, kp), lerp(-3.6, -1.82, kp), sc=0.52)
        if 65.8 <= bar < 66.12:
            sh.cuff_hand(0.85 + int(typed) * 0.22, -3.55, sc=1.35)


def draw_slide_burst(sh, scx, t, bar):
    """THE SLIDE & BURST (bars 67-71, 4:3, Plate D + C): Full Brian Eno cartographic compound atlas & sweeper!"""
    sw = scx.sw
    T69 = scx.clk.sec_at_bar(69.0)
    lost = (t >= T69)
    zoom = 1.0 + 0.07 * ease_inout(clamp((bar - 67.0) / 4.0))

    # Subtle burst camera shake
    tr = 0.0
    for _, _, _, bt, bn in sw['bursts']:
        a = t - bt
        if 0.0 <= a < 3.0:
            tr += (0.28 if bn else 0.72) * math.exp(-a / 0.30)
    tr = min(1.0, tr)
    dx_sh = tr * tr * 0.18 * math.sin(t * 59.0)
    dy_sh = tr * tr * 0.18 * math.cos(t * 47.0)

    # Outer cartographic survey frame & sweep window chrome (inside 4:3 X in [-6, 6])
    ww, wh = 10.6 * zoom, 8.2 * zoom
    wx0, wz_top = -ww * 0.5 + dx_sh, wh * 0.5 + dy_sh
    bx_w, bz_w, bw_w, bh_w = sh.win_card(wx0, wz_top, ww, wh, 'SWEEP · SECTOR 4417', body_mat='paper_tag', base_layer='00_Paper_Cards')

    # Top LED counters + Floor 7 crayon smiley reset button
    flags_down = sum(1 for ft in sw['t_flags'] if t >= ft)
    timer_v = 0 if t < sw['t_open'][0] else min(999, int(min(t, T69) - sw['t_open'][0]) + 1)
    sh.cutout(rrect_pts(bx_w + 0.15, bz_w + bh_w - 0.72, bx_w + 1.35, bz_w + bh_w - 0.12, 0.02, 2),
              fill_mat='black_ink', ink_mat='ink', r=0.012)
    sh.text(f'{max(0, 12 - flags_down):03d}', bx_w + 0.75, bz_w + bh_w - 0.56, size=0.28,
            mat='ink_verm', align='center', r=0.018)
    sh.cutout(rrect_pts(bx_w + bw_w - 1.35, bz_w + bh_w - 0.72, bx_w + bw_w - 0.15, bz_w + bh_w - 0.12, 0.02, 2),
              fill_mat='black_ink', ink_mat='ink', r=0.012)
    sh.text(f'{timer_v:03d}', bx_w + bw_w - 0.75, bz_w + bh_w - 0.56, size=0.28,
            mat='ink_verm', align='center', r=0.018)
    sh.crayon_smiley(dx_sh, bz_w + bh_w - 0.42, r=0.24)

    # Board region (28 x 22 grid cells)
    board_x0 = bx_w + 0.18
    board_z1 = bz_w + bh_w - 0.88
    board_w = bw_w - 0.36
    board_h = bh_w - 1.04
    cw = board_w / sw['cols']
    ch = board_h / sw['rows']
    cell_xy = lambda i, j: (board_x0 + (i + 0.5) * cw, board_z1 - (j + 0.5) * ch)

    # ---- UNDERNEATH THE BOARD: Genuine Brian Eno Ambient 1+4 hand-tinted topographic compound atlas! ----
    sh.wash(np.array([(board_x0, board_z1 - board_h), (board_x0 + board_w, board_z1 - board_h),
                      (board_x0 + board_w, board_z1), (board_x0, board_z1)]), 'wash_ochre')
    # Surrounding Ambient 1/4 topographic valleys, cyan bathymetry, & branching emerald/teal rivers
    sh.wash(organic_blob(board_x0 + board_w * 0.20, board_z1 - board_h * 0.22, 2.3, 1.5, sh.rng, n=18), 'wash_sage')
    sh.wash(organic_blob(board_x0 + board_w * 0.80, board_z1 - board_h * 0.78, 2.4, 1.4, sh.rng, n=18), 'wash_taupe')
    sh.bathymetry_loops(board_x0 + board_w * 0.20, board_z1 - board_h * 0.74, 2.3, 1.3, rings=4, mat='ink_cyan', fill_mat='wash_cyan')
    sh.river_branch(board_x0 + board_w * 0.96, board_z1 - board_h * 0.12, -2.55, 3.4, depth=3, r0=0.028, mat='ink_teal', halo_mat='wash_sage')
    sh.river_branch(board_x0 + board_w * 0.04, board_z1 - board_h * 0.15, -0.55, 2.8, depth=2, r0=0.024, mat='ink_emerald', halo_mat='wash_sage')
    # Ambient 2 surveyor road track along southern boundary
    sh.surveyor_track(seg_pts((board_x0 + 0.4, board_z1 - board_h + 0.55),
                              (board_x0 + board_w - 0.4, board_z1 - board_h + 0.75), 14), crosshatch=True)
    # Walled U-compound architectural blueprint on 00_Paper_Cards so courtyard/roof washes & bursts multiply cleanly onto it!
    u_x0, u_x1 = board_x0 + board_w * 0.24, board_x0 + board_w * 0.76
    u_z0, u_z1 = board_z1 - board_h * 0.78, board_z1 - board_h * 0.20
    sh.cutout(rrect_pts(u_x0, u_z0, u_x1, u_z1, 0.04, 2), fill_mat='paper_cream', ink_mat='ink_teal', r=0.022, layer='00_Paper_Cards')
    # Shaded terracotta/taupe architectural roof wings around courtyard
    sh.wash(rrect_pts(u_x0 + 0.06, u_z0 + 0.06, u_x0 + 0.92, u_z1 - 0.06, 0.02, 2), 'wash_coral', outline_mat='ink_teal', outline_r=0.012)
    sh.wash(rrect_pts(u_x1 - 1.15, u_z0 + 0.06, u_x1 - 0.06, u_z1 - 0.06, 0.02, 2), 'wash_coral', outline_mat='ink_teal', outline_r=0.012)
    sh.wash(rrect_pts(u_x0 + 0.92, u_z0 + 0.06, u_x1 - 1.15, u_z0 + 0.85, 0.02, 2), 'wash_taupe', outline_mat='ink_teal', outline_r=0.012)
    # Courtyard inner garden + 4 hand-painted trees + turquoise square water tank
    sh.wash(rrect_pts(u_x0 + 0.96, u_z0 + 0.90, u_x1 - 1.20, u_z1 - 0.14, 0.03, 2), 'wash_sage', outline_mat='ink_emerald', outline_r=0.014)
    sh.wash(rrect_pts(u_x0 + 2.05, u_z0 + 1.45, u_x0 + 2.65, u_z0 + 2.05, 0.02, 2), 'wash_pond', outline_mat='ink_teal', outline_r=0.013)
    for tx, tz in ((u_x0 + 1.35, u_z0 + 1.25), (u_x1 - 1.55, u_z0 + 1.25),
                   (u_x0 + 1.35, u_z1 - 0.65), (u_x1 - 1.55, u_z1 - 0.65)):
        sh.wash(organic_blob(tx, tz, 0.26, 0.24, sh.rng, n=12), 'wash_emerald', outline_mat='ink_emerald', outline_r=0.012)
    # Room 4417 (southeast wing): 3x4 desks!
    r44_x0, r44_z0 = u_x1 - 1.15, u_z0 + 0.14
    sh.line([(r44_x0, u_z0), (r44_x0, u_z0 + 1.32), (u_x1, u_z0 + 1.32)], 'ink_navy', r=0.018)
    for dk in range(12):
        dx = r44_x0 + 0.22 + (dk % 3) * 0.28
        dz = r44_z0 + 0.16 + (dk // 3) * 0.25
        sh.cutout(rrect_pts(dx - 0.09, dz - 0.055, dx + 0.09, dz + 0.055, 0.01, 2),
                  fill_mat='paper_tag', ink_mat='ink_navy', r=0.009)
    sh.text('4417', r44_x0 + 0.52, r44_z0 + 1.22, size=0.16, mat='ink_verm', align='center', r=0.012)

    # Soot washes under detonated bursts
    for bi, bj, bk, bt, bn in sw['bursts']:
        a = t - bt
        if a < 0:
            continue
        bx, bz = cell_xy(bi, bj)
        rr = cw * (1.2 + 0.7 * clamp(a / 1.2))
        sh.wash(organic_blob(bx, bz, rr, rr, sh.rng, n=16), 'wash_soot')

    # ---- SWEEPER SQUARES (grouped cleanly so GP stays crisp & light!) ----
    # Bar 71: closing squares cover 34% clockwise from center
    closed_set = set()
    write_head = None
    if bar >= 71.0:
        q0 = scx.clk.q_at_sec(scx.clk.sec_at_bar(71.0))
        q1 = scx.clk.q_at_sec(scx.clk.cut_sec)
        n_cl = int(round(sw['target_close'] * clamp((scx.clk.q_at_sec(t) - q0) / max(1e-5, q1 - q0))))
        closed_set = set(sw['fill'][:n_cl])
        if n_cl < len(sw['fill']):
            wh_k = sw['fill'][n_cl]
            write_head = cell_xy(wh_k % sw['cols'], wh_k // sw['cols'])

    # Draw subtle 28x22 surveyor grid hairlines across board
    for gi in range(0, sw['cols'] + 1, 2):
        gx = board_x0 + gi * cw
        sh.line([(gx, board_z1), (gx, board_z1 - board_h)], 'ink_grid', r=0.006, amp=0.003)
    for gj in range(0, sw['rows'] + 1, 2):
        gz = board_z1 - gj * ch
        sh.line([(board_x0, gz), (board_x0 + board_w, gz)], 'ink_grid', r=0.006, amp=0.003)

    # Draw unopened squares (on bar 67 flood, skip drawing every individual background cell by drawing active band & closed cluster!)
    for k in range(sw['N']):
        i, j = k % sw['cols'], k // sw['cols']
        cx, cz = cell_xy(i, j)
        e_x, e_z = cw * 0.47, ch * 0.47
        if k in closed_set:
            sh.cutout(rrect_pts(cx - e_x, cz - e_z, cx + e_x, cz + e_z, 0.01, 2),
                      fill_mat='win_grey', ink_mat='ink_soft', r=0.008, amp=0.003)
            continue
        if k in sw['mine_set']:
            b_info = sw['burst_map'][k]
            a_b = t - b_info[3]
            m_idx = sw['mines_xy'].index((i, j))
            flagged = (t >= sw['t_flags'][m_idx])
            if a_b < 0:
                sh.cutout(rrect_pts(cx - e_x, cz - e_z, cx + e_x, cz + e_z, 0.01, 2),
                          fill_mat='win_grey', ink_mat='ink', r=0.010)
                if flagged:
                    # Ambient 2 vermilion flag & crosshatch mark!
                    sh.cutout(np.array([(cx - e_x * 0.6, cz + e_z * 0.5), (cx + e_x * 0.5, cz + e_z * 0.1),
                                        (cx - e_x * 0.6, cz - e_z * 0.25)]), fill_mat='verm_solid', ink_mat='ink', r=0.009)
                    sh.line([(cx - e_x * 0.5, cz + e_z * 0.55), (cx - e_x * 0.5, cz - e_z * 0.65)], 'ink', r=0.012)
            else:
                sh.cutout(rrect_pts(cx - e_x, cz - e_z, cx + e_x, cz + e_z, 0.01, 2),
                          fill_mat='verm_solid', ink_mat='ink', r=0.012)
                sh.stamped_star(cx, cz, cw * 0.34, 'ink', layer='04_Freehand_Ink')
            continue

        if t < sw['open_at'][k]:
            # Unopened raised square (subsample visual outline during early flood to keep GP fast!)
            if (i + j) % 1 == 0:
                sh.add('03_Paper_Cutouts', np.array([(cx - e_x, cz - e_z), (cx + e_x, cz - e_z),
                                                     (cx + e_x, cz + e_z), (cx - e_x, cz + e_z)]),
                       'win_grey', r=0.004, fill=True)
                sh.line([(cx - e_x, cz - e_z), (cx + e_x, cz - e_z), (cx + e_x, cz + e_z)], 'ink_soft', r=0.006, amp=0.002)
        else:
            nm = sw['num'][k]
            if nm > 0 and not lost:
                sh.text(str(nm), cx, cz - ch * 0.32, size=ch * 0.62, mat=MINE_MATS[min(7, nm - 1)],
                        align='center', r=0.013)

    # Bar 68 targeting hairline reticle while marks go down
    if 67.9 <= bar < 69.0:
        mi, mj = sw['mines_xy'][min(11, flags_down)]
        rx, rz = cell_xy(mi, mj)
        sh.line([(board_x0, rz), (board_x0 + board_w, rz)], 'ink_verm', r=0.011, amp=0.004)
        sh.line([(rx, board_z1), (rx, board_z1 - board_h)], 'ink_verm', r=0.011, amp=0.004)
        sh.line(ellipse_pts(rx, rz, cw * 1.15, ch * 1.15, 16), 'ink_verm', r=0.016)

    # Bars 69-71: Hand-painted vermilion-coral bursts, Ambient 3 white shards, Ambient 4 cyan shock rings, ink smoke!
    for bi, bj, bk, bt, bn in sw['bursts']:
        a = t - bt
        if a < 0:
            continue
        bx, bz = cell_xy(bi, bj)
        rng_b = np.random.default_rng(4417 + bn * 31)
        # Expanding cyan plotting shockwave ring
        if a < 1.5:
            sh.line(ellipse_pts(bx, bz, a * 4.2, a * 4.2, 28), 'ink_cyan',
                    r=0.020 * (1.0 - a / 1.5) * (0.7 if bn else 1.0))
        # Watercolor fireball petals (richer lithograph blast blooms!)
        if a < 2.6:
            rad = cw * (3.8 if bn == 0 else 2.2) * (1.0 - math.exp(-a / 0.09)) * math.exp(-a * 0.38)
            sh.wash(organic_blob(bx, bz, rad * 1.45, rad * 1.35, rng_b, n=18, rough=0.26), 'wash_verm',
                    outline_mat='ink_orange', outline_r=0.014)
            sh.wash(organic_blob(bx, bz, rad * 0.92, rad * 0.90, rng_b, n=14, rough=0.20), 'wash_tanger')
            sh.halftone_stipple_patch(bx, bz, rad * 1.5, rad * 1.5, mat='ink_verm', step=0.22, density=0.55)
            if a < 0.65:
                sh.cutout(ellipse_pts(bx, bz, rad * 0.45, rad * 0.45, 14), fill_mat='gold_bright', ink_mat='ink_verm', r=0.016)
        # Ambient 3 flying paper-white & grey debris shards
        for q in range(6):
            th = rng_b.uniform(0, 2 * math.pi)
            dist = rng_b.uniform(0.6, 2.2) * (1.0 - math.exp(-3.2 * a))
            sx = bx + math.cos(th) * dist
            sz = bz + math.sin(th) * dist
            if board_x0 < sx < board_x0 + board_w and board_z1 - board_h < sz < board_z1:
                sh.radiance_pill(sx, sz, 0.24, 0.10, th)
        # Curling watercolor smoke plume drifting NE
        if a > 0.15 and bn % 2 == 0:
            for sp in range(3):
                ap = a - sp * 0.35
                if ap > 0:
                    smx = bx + 0.42 * ap + math.sin(ap * 2.1 + sp) * 0.18
                    smz = bz + 0.32 * ap + math.cos(ap * 1.7 + sp) * 0.15
                    sh.wash(organic_blob(smx, smz, 0.32 + ap * 0.22, 0.28 + ap * 0.18, rng_b, n=12), 'wash_smoke')

    # Write-head blinking cursor on bar 71
    if write_head is not None:
        sh.cutout(rrect_pts(write_head[0] - cw * 0.5, write_head[1] - ch * 0.5,
                            write_head[0] + cw * 0.5, write_head[1] + ch * 0.5, 0.01, 2),
                  fill_mat='black_ink', ink_mat=None)
        sh.cursor_slot(write_head[0], write_head[1], ch * 0.42, True, dark_bg=True)


def draw_after(sh, scx, t, bar):
    """AFTER THE CUT (bar 72 -> +5s, 4:3, Plate G Black Mezzotint): cursor + fading reprise of L2."""
    since = t - scx.clk.cut_sec
    if since < 5.0:
        sh.cursor_slot(0.0, 0.0, 0.22, scx.clk.blink_on(t), dark_bg=True)
    if 0.0 <= since < 3.0:
        # Hand-lettered reprise beside cursor while E6 rings for 3 seconds
        sh.text(scx.L2, -0.35, -0.10, size=0.22,
                mat='paper_cream' if since < 2.4 else 'ink_soft', align='right', r=0.013)


# ------------------------------------------------------------------ Scene Dispatcher & Plate Metadata
# (start_bar, name, subtitle, telemetry, map_letter, letter_pos, plate_weights, is_43, dark_text)
# plate_weights = (w_B, w_C, w_D, w_E, w_F, w_G); all zeros = Plate A (Airport Parchment)
SCENE_SPECS = [
    (-1.0,  'BOOT',        'OPERATIONS NODE',          'PRE-ROLL · SAFETY LAYER OFF',          '0',  (4.6, 2.7),   (0, 0, 0, 0, 0, 0),       True,  True),
    (1.0,   'INTRO',       'THE ROOM WAKES',           'L05 · 12 HEADS · SINK 58.5%',          'T',  (4.6, 2.7),   (0.22, 0, 0, 0, 0, 0),    True,  True),
    (9.0,   'VERSE 1',     'SHATTER · TOKENIZATION',   '23 TOKENS · TONIGHT 10.0 NATS',        'T',  (6.2, -2.9),  (1, 0, 0, 0, 0, 0),       False, True),
    (13.0,  'VERSE 1',     'CELESTIAL ATLAS · EMBED',  'PCA 1-2 · 768D COSINE NEIGHBOURS',     'E',  (6.3, -3.1),  (0, 0, 0.55, 0, 0, 0),    False, True),
    (17.0,  'PRE-CHORUS',  'LEARNED POSITIONS',        'POS 0-22 · 90% IN 3 DIMS',             'P',  (6.1, -3.0),  (0, 0, 0, 0, 0, 0),       False, True),
    (20.75, 'AIR',         'ONE BEAT OF AIR',          '11 FRAMES',                            '',   (0, 0),       (0, 0, 0, 0, 0, 1),       False, False),
    (21.0,  'CHORUS 1',    'THE ROSE WINDOW · L05',    '12 HEADS · CAUSAL ATTENTION',          'A',  (6.3, -3.1),  (0, 1, 0, 0, 0, 0),       False, True),
    (27.0,  'SOFTMAX',     'SPOTLIGHT NARROWS',        'T 1.00 TO 0.12 · SUM 1.00',            'S',  (6.2, -3.0),  (0, 0, 1, 0, 0, 0),       False, True),
    (29.0,  'VERSE 2',     'THE FURNACE · FLOOR 3',    'MLP 3072 · #666 62.9 · #1825 58.7',   'M',  (-6.3, -2.9), (1, 0, 0, 0, 0, 0),       False, True),
    (32.0,  'CALM BAR',    'LAYER NORM · LEVEL',       'OUTLIERS · DIM 447 · 373 · 138',       '',   (0, 0),       (0, 0, 0, 0, 1, 0),       False, True),
    (33.0,  'THE REACH',   '27 BEADS · GREEDY LOOP',   'TIGHTLY 7.7% TO 89.3%',                'H',  (-6.2, -3.0), (0, 0, 0, 0.85, 0, 0),    False, True),
    (37.0,  'CHORUS 2',    'INDUCTION · 3F EARLY',     'L06 H06 · LOSS 9.03 TO 0.35 NATS',     'I',  (6.3, -3.1),  (0, 0, 1, 0, 0, 0),       False, True),
    (45.0,  'THE LIFT',    'RESIDUAL STREAM · LENS',   'NORM X122 · IT -> YOU -> I / BYE',     'L',  (6.4, -3.0),  (0.35, 0, 0, 0.35, 0, 0), False, True),
    (50.875,'AIR',         '13TH VIOLIN NOTE',         '',                                     '',   (0, 0),       (0, 0, 0, 0, 0, 1),       False, False),
    (51.0,  'LIGHTS OUT',  '13TH FLOOR · FINAL VOTE',  'VOCAB 50257 · 3 AGAINST 4',            '',   (0, 0),       (0, 0, 0, 0, 0, 1),       False, False),
    (54.0,  'LIGHTS ON',   'PLAIN OFFICE · FINAL F',   'FLUORESCENT 6500K · TARGET 4417',      '',   (0, 0),       (0, 0, 0, 0, 1, 0),       True,  True),
    (63.0,  'JUKEBOX',     'COUNTDOWN · REAL RANKS',   'YES RANK 3789 · P 0.00056%',           '',   (0, 0),       (0, 0, 0.65, 0, 0, 0),    True,  True),
    (67.0,  'THE SLIDE',   'SECTOR 4417 · SWEEP',      '28 X 22 SURVEY · 12 MARKS',            'A',  (4.9, -3.4),  (0, 0, 1, 0, 0, 0),       True,  True),
    (69.0,  'THE BURST',   'IMPACT · 34% COVERED',     '64 BPM · 12 DETONATIONS',              '',   (0, 0),       (0, 0.65, 0.35, 0, 0, 0), True,  True),
    (72.0,  'AFTER CUT',   'E6 RING · SILENCE',        '',                                     '',   (0, 0),       (0, 0, 0, 0, 0, 1),       True,  False),
]


def draw_frame_content(sh, scx, frame):
    t = scx.clk.sec_at_frame(frame)
    bar = scx.clk.bar_at_sec(t)
    if t < 0.0:
        draw_boot(sh, scx, t, bar)
    elif bar < 9.0:
        draw_intro(sh, scx, t, bar)
    elif bar < 13.0:
        draw_shatter(sh, scx, t, bar)
    elif bar < 17.0:
        draw_constellation(sh, scx, t, bar)
    elif bar < 21.0:
        draw_prechorus(sh, scx, t, bar)
    elif bar < 27.0:
        draw_chorus1(sh, scx, t, bar)
    elif bar < 29.0:
        draw_softmax(sh, scx, t, bar)
    elif bar < 32.0:
        draw_furnace(sh, scx, t, bar)
    elif bar < 33.0:
        draw_calm(sh, scx, t, bar)
    elif bar < 37.0:
        draw_reach(sh, scx, t, bar)
    elif bar < 45.0:
        draw_chorus2(sh, scx, t, bar)
    elif bar < 51.0:
        draw_lift(sh, scx, t, bar, frame)
    elif bar < 54.0:
        draw_lights_out(sh, scx, t, bar)
    elif bar < 63.0:
        draw_lights_on(sh, scx, t, bar)
    elif bar < 67.0:
        draw_jukebox(sh, scx, t, bar)
    elif bar < 72.0:
        draw_slide_burst(sh, scx, t, bar)
    else:
        draw_after(sh, scx, t, bar)

    # Airtight 4:3 <-> 16:9 Format Matte curtains on topmost GP layer (zero perspective line bleed!)
    if t < 0.0 or bar < 9.0 or bar >= 54.0:
        wall = 1.0
    elif bar < 9.25:
        wall = 1.0 - ease_out(clamp((t - scx.clk.sec_at_bar(9.0)) / (60.0 / 128.0)))
    else:
        wall = 0.0
    if wall > 0.005:
        x_in = lerp(8.15, 6.0, wall)
        left_curtain = np.array([(-8.8, -5.0), (-x_in, -5.0), (-x_in, 5.0), (-8.8, 5.0)])
        right_curtain = np.array([(x_in, -5.0), (8.8, -5.0), (8.8, 5.0), (x_in, 5.0)])
        sh.add('06_Format_Mattes', left_curtain, 'black_ink', r=0.004, fill=True)
        sh.add('06_Format_Mattes', right_curtain, 'black_ink', r=0.004, fill=True)


# ------------------------------------------------------------------ Keyframe Schedule Builder
def build_keyframe_list(scx):
    """Adaptive musical keyframe schedule (~980 drawn frames) with EXACT sync on every cut & beat."""
    clk = scx.clk
    frames = set()

    def add_range(f0, f1, step):
        for f in range(max(1, f0), min(clk.total_frames, f1) + 1, step):
            frames.add(f)

    # Boot (calm, every 6 frames + dialog arrival)
    add_range(1, 144, 6)
    add_range(92, 144, 3)
    # Intro (bars 1-8, every 4 frames)
    add_range(145, clk.frame_at_bar(9.0) - 1, 4)
    # Verse 1 shatter & constellation (every 3 frames)
    add_range(clk.frame_at_bar(9.0), clk.frame_at_bar(17.0) - 1, 3)
    # Pre-chorus (every 3 frames + EXACT 11-frame blackout at bar 20.75!)
    f_air1 = clk.frame_at_bar(20.75)
    add_range(clk.frame_at_bar(17.0), f_air1 - 1, 3)
    frames.add(f_air1)
    # Chorus 1 & Softmax (bars 21-28, every 3 frames + exact 2-beat shot cuts!)
    add_range(clk.frame_at_bar(21.0), clk.frame_at_bar(29.0) - 1, 3)
    for b_cut in np.arange(21.0, 29.0, 0.5):
        frames.add(clk.frame_at_bar(b_cut))
    # Furnace (bars 29-31, every 3 frames + exact bar 29.0 flare)
    add_range(clk.frame_at_bar(29.0), clk.frame_at_bar(32.0) - 1, 3)
    # Calm bar (bar 32, every 6 frames)
    add_range(clk.frame_at_bar(32.0), clk.frame_at_bar(33.0) - 1, 6)
    # Reach (bars 33-36, every 3 frames + exact bar 35 macro & bar 36 tom hits)
    add_range(clk.frame_at_bar(33.0), clk.frame_at_bar(37.0) - 1, 3)
    for bh in scx.bead_hits:
        frames.add(clk.frame_at_sec(bh))
    # Chorus 2 (bars 37-44, every 4 frames)
    add_range(clk.frame_at_bar(37.0), clk.frame_at_bar(45.0) - 1, 4)
    # Lift (bars 45-50.875, every 3 frames + EXACT 4 frames of floor-7 drawing at song frames 2115..2118!)
    f_air2 = clk.frame_at_bar(50.875)
    add_range(clk.frame_at_bar(45.0), f_air2 - 1, 3)
    for sf in range(2114, 2120):
        frames.add(clk.frame_at_sec(sf / float(FPS)))
    frames.add(f_air2)
    # Lights Out (bars 51-53, every 4 frames)
    add_range(clk.frame_at_bar(51.0), clk.frame_at_bar(54.0) - 1, 4)
    # Lights On (bars 54-62, EXACT 1-frame snap at bar 54, every 6 frames + exact log & doorway frames)
    f54 = clk.frame_at_bar(54.0)
    frames.add(f54 - 1)
    add_range(f54, clk.frame_at_bar(63.0) - 1, 6)
    for b_ev in (54.0, 56.0, 57.5, 58.0, 59.0, 60.0, 61.0):
        frames.add(clk.frame_at_bar(b_ev))
    # Jukebox (bars 63-66, every 3 frames + exact zoom cuts & CAPTCHA beat 65.75 / 66.0)
    add_range(clk.frame_at_bar(63.0), clk.frame_at_bar(67.0) - 1, 3)
    for b_ev in (63.0, 63.25, 63.5, 63.75, 64.0, 65.0, 65.75, 66.0, 66.12):
        frames.add(clk.frame_at_bar(b_ev))
    # Slide & Burst (bars 67-71, every 3 frames + exact burst downbeat bar 69)
    add_range(clk.frame_at_bar(67.0), clk.frame_at_bar(72.0) - 1, 3)
    frames.add(clk.frame_at_bar(69.0))
    # After the Cut (bar 72 -> end, EXACT cut frame, every 6 frames)
    f72 = clk.frame_at_bar(72.0)
    frames.add(f72 - 1)
    add_range(f72, clk.total_frames, 6)
    frames.add(clk.total_frames)

    return sorted(f for f in frames if 1 <= f <= clk.total_frames)


# ------------------------------------------------------------------ Blender Scene Assembly
def set_const_fcurve_interp(anim_data):
    """Ensure boolean/step keyframes snap crisply where requested."""
    if not anim_data or not anim_data.action:
        return
    # Blender 5.x layered actions or legacy fcurves
    act = anim_data.action
    fcurves = getattr(act, 'fcurves', None)
    if fcurves is None and hasattr(act, 'layers'):
        fcurves = []
        for lay in act.layers:
            for st in lay.strips:
                for bag in getattr(st, 'channelbags', []):
                    fcurves.extend(bag.fcurves)
    for fc in (fcurves or []):
        for kp in fc.keyframe_points:
            kp.interpolation = 'CONSTANT'


def make_emissive_mat(name, rgba):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = rgba
    em.inputs['Strength'].default_value = 1.0
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(em.outputs[0], out.inputs[0])
    return m


def build_backdrop_plane(col_bg, scx):
    """Create 16:9 backdrop plane with 7 packed 1280x720 vintage lithograph paper plates & smooth keyframed mixes."""
    t0 = time.time()
    plates_np = generate_plates(1280, 720)
    print(f'  generated 7 lithograph backdrop plates in {time.time() - t0:.1f}s')

    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.0, 1.0, 0.0), rotation=(math.pi / 2.0, 0.0, 0.0))
    plane = bpy.context.active_object
    plane.name = 'Backdrop_Litho_Paper'
    plane.scale = (STAGE_W * 1.02, STAGE_H * 1.02, 1.0)
    bpy.ops.object.transform_apply(scale=True)
    # Move to collection
    for c in list(plane.users_collection):
        c.objects.unlink(plane)
    col_bg.objects.link(plane)

    mat = bpy.data.materials.new('Mat_Litho_Backdrop')
    nt = mat.node_tree
    nt.nodes.clear()
    tc = nt.nodes.new('ShaderNodeTexCoord')
    tc.location = (-1400, 0)

    order = [
        'plate_A_airport', 'plate_B_plateaux', 'plate_C_radiance',
        'plate_D_onland', 'plate_E_intimacy', 'plate_F_fluoro', 'plate_G_mezzotint',
    ]
    tex_nodes = []
    for idx, pname in enumerate(order):
        arr = plates_np[pname]
        h, w, _ = arr.shape
        img = bpy.data.images.new(pname, w, h, alpha=True, float_buffer=False)
        img.pixels.foreach_set(arr.ravel())
        img.pack()
        tn = nt.nodes.new('ShaderNodeTexImage')
        tn.image = img
        tn.extension = 'EXTEND'
        tn.location = (-1050, 700 - idx * 240)
        nt.links.new(tc.outputs['UV'], tn.inputs['Vector'])
        tex_nodes.append(tn)

    # Chain 6 RGBA Mix nodes driven by 6 keyframed Value nodes (w_B..w_G)
    val_nodes = []
    cur_sock = tex_nodes[0].outputs['Color']
    for idx in range(1, len(order)):
        vn = nt.nodes.new('ShaderNodeValue')
        vn.name = f'Weight_{order[idx]}'
        vn.label = f'Weight_{order[idx]}'
        vn.outputs[0].default_value = 0.0
        vn.location = (-680 + idx * 140, 480 - idx * 140)
        val_nodes.append(vn)

        mx = nt.nodes.new('ShaderNodeMix')
        mx.data_type = 'RGBA'
        mx.clamp_factor = True
        mx.location = (-460 + idx * 160, 220 - idx * 120)
        nt.links.new(vn.outputs[0], mx.inputs['Factor'])
        nt.links.new(cur_sock, mx.inputs['A'])
        nt.links.new(tex_nodes[idx].outputs['Color'], mx.inputs['B'])
        cur_sock = mx.outputs['Result']

    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Strength'].default_value = 1.0
    em.location = (650, 0)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    out.location = (900, 0)
    nt.links.new(cur_sock, em.inputs['Color'])
    nt.links.new(em.outputs[0], out.inputs[0])
    plane.data.materials.append(mat)

    # Keyframe plate weights cleanly per scene!
    clk = scx.clk
    for s_idx, spec in enumerate(SCENE_SPECS):
        b_start = spec[0]
        weights = spec[6]  # (w_B, w_C, w_D, w_E, w_F, w_G)
        f_start = 1 if b_start < 0 else clk.frame_at_bar(b_start)
        # Sharp 1-frame snap on AIR, LIGHTS ON, AFTER CUT, CHORUS 1; gentle 8-frame dissolve elsewhere
        sharp = spec[1] in ('AIR', 'LIGHTS ON', 'AFTER CUT', 'CHORUS 1', 'CALM BAR', 'LIGHTS OUT')
        if s_idx > 0:
            prev_w = SCENE_SPECS[s_idx - 1][6]
            f_hold = max(1, f_start - (1 if sharp else 8))
            for vn, wv in zip(val_nodes, prev_w):
                vn.outputs[0].default_value = float(wv)
                vn.outputs[0].keyframe_insert('default_value', frame=f_hold)
        for vn, wv in zip(val_nodes, weights):
            vn.outputs[0].default_value = float(wv)
            vn.outputs[0].keyframe_insert('default_value', frame=f_start)

    return plane


def build_typography(col_type, scx):
    """Create editable Ambient 1-4 Swiss Grotesque top-left lockups, serif map glyphs, & bottom-left telemetry."""
    clk = scx.clk
    vf_sans_b = bpy.data.fonts.load(FONT_SANS_BOLD); vf_sans_b.pack()
    vf_sans_r = bpy.data.fonts.load(FONT_SANS_REG); vf_sans_r.pack()
    vf_serif_b = bpy.data.fonts.load(FONT_SERIF_BOLD); vf_serif_b.pack()
    vf_mono_r = bpy.data.fonts.load(FONT_MONO_REG); vf_mono_r.pack()

    mat_dark = make_emissive_mat('Mat_Type_Ink', lin_rgba('#1F1E1A', 1.0))
    mat_sepia = make_emissive_mat('Mat_Type_SerifMap', lin_rgba('#3B2C1B', 1.0))
    mat_light = make_emissive_mat('Mat_Type_Parchment', lin_rgba('#F2EAC8', 1.0))

    def add_txt(name, body, font, size, x, z, mat, f0, f1, align='LEFT', space_line=1.12):
        cu = bpy.data.curves.new(name, type='FONT')
        cu.body = body
        cu.font = font
        cu.size = size
        cu.align_x = align
        cu.align_y = 'TOP'
        cu.space_line = space_line
        ob = bpy.data.objects.new(name, cu)
        ob.location = (x, -0.22, z)
        ob.rotation_euler = (math.pi / 2.0, 0.0, 0.0)
        ob.data.materials.append(mat)
        col_type.objects.link(ob)

        # Visibility keyframes: hidden before f0, shown [f0..f1], hidden after f1
        for prop in ('hide_viewport', 'hide_render'):
            if f0 > 1:
                setattr(ob, prop, True)
                ob.keyframe_insert(prop, frame=1)
                setattr(ob, prop, True)
                ob.keyframe_insert(prop, frame=f0 - 1)
            setattr(ob, prop, False)
            ob.keyframe_insert(prop, frame=f0)
            if f1 < clk.total_frames:
                setattr(ob, prop, True)
                ob.keyframe_insert(prop, frame=f1 + 1)
        set_const_fcurve_interp(ob.animation_data)
        return ob

    for idx, spec in enumerate(SCENE_SPECS):
        b0, title, subtitle, telem, glyph, gpos, _, is_43, dark_ink = spec
        if title in ('AIR', 'AFTER CUT'):
            continue
        f0 = 1 if b0 < 0 else clk.frame_at_bar(b0)
        f1 = (clk.frame_at_bar(SCENE_SPECS[idx + 1][0]) - 1) if idx + 1 < len(SCENE_SPECS) else clk.total_frames
        x_left = -5.54 if is_43 else -7.44
        m_main = mat_dark if dark_ink else mat_light

        # Ambient 1-4 iconic upper-left Swiss Grotesque stack
        plate_no = idx + 1
        add_txt(f'Hdr_{idx:02d}_Title', f'PLATE {plate_no:02d}  {title}', vf_sans_b, 0.34,
                x_left, 4.14, m_main, f0, f1)
        add_txt(f'Hdr_{idx:02d}_Sub', f'{subtitle}\nATTENTION IS ALL YOU NEED', vf_sans_r, 0.175,
                x_left, 3.74, m_main, f0, f1, space_line=1.18)
        # Bottom-left real GPT-2 scientific telemetry
        if telem:
            add_txt(f'Tel_{idx:02d}', telem, vf_mono_r, 0.145, x_left, -3.96, m_main, f0, f1)
        # Iconic oversized isolated Serif cartographic map letter ('T', 'A', 'I', etc.)
        if glyph:
            add_txt(f'MapGlyph_{idx:02d}_{glyph}', glyph, vf_serif_b, 0.92,
                    gpos[0], gpos[1], mat_sepia if dark_ink else mat_light, f0, f1, align='CENTER')


def build_format_mattes(col_matte, scx):
    """Exact E1 4:3 <-> 16:9 animated curtains: open on bar 9 Enter (1 beat), snap shut on bar 54 Lights On."""
    clk = scx.clk
    mat_m = make_emissive_mat('Mat_Format_Matte', lin_rgba('#090A0E', 1.0))

    mattes = []
    for side, sgn in (('Matte_Left', -1.0), ('Matte_Right', 1.0)):
        bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.0, -0.5, 0.0), rotation=(math.pi / 2.0, 0.0, 0.0))
        ob = bpy.context.active_object
        ob.name = side
        ob.scale = (3.0, STAGE_H * 1.1, 1.0)
        bpy.ops.object.transform_apply(scale=True)
        for c in list(ob.users_collection):
            c.objects.unlink(ob)
        col_matte.objects.link(ob)
        ob.data.materials.append(mat_m)

        # Plane width is 3.0 -> inner edge at X = sgn * (cx - 1.5)
        # Closed 4:3: inner edge at +-6.0 -> cx = +-7.5
        # Open 16:9:  inner edge at +-8.1 -> cx = +-9.6
        cx_closed = sgn * 7.5
        cx_open = sgn * 9.6
        f9 = clk.frame_at_bar(9.0)
        f9_done = f9 + 11  # 1 beat cubic ease-out
        f54 = clk.frame_at_bar(54.0)

        ob.location.x = cx_closed
        ob.keyframe_insert('location', index=0, frame=1)
        ob.keyframe_insert('location', index=0, frame=f9)
        for step_f in range(1, 12):
            u = ease_out(step_f / 11.0)
            ob.location.x = lerp(cx_closed, cx_open, u)
            ob.keyframe_insert('location', index=0, frame=f9 + step_f)
        ob.location.x = cx_open
        ob.keyframe_insert('location', index=0, frame=f54 - 1)
        ob.location.x = cx_closed
        ob.keyframe_insert('location', index=0, frame=f54)
        ob.keyframe_insert('location', index=0, frame=clk.total_frames)
        mattes.append(ob)
    return mattes


def build_compositor(sc, scx):
    """Blender 5.2 Compositor: subtle warm print bloom in dream pass, off at Lights On (bar 54)."""
    nt = bpy.data.node_groups.new('Litho_Compositor', 'CompositorNodeTree')
    sc.compositing_node_group = nt
    nt.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')

    rl = nt.nodes.new('CompositorNodeRLayers')
    rl.location = (-400, 0)
    gl = nt.nodes.new('CompositorNodeGlare')
    gl.location = (0, 0)
    # Use gentle Bloom only on brightest highlights so paper stays crisp!
    try:
        gl.inputs['Type'].default_value = 'BLOOM'
    except Exception:
        pass
    gl.inputs['Threshold'].default_value = 0.92
    gl.inputs['Size'].default_value = 6
    gl.inputs['Strength'].default_value = 0.14
    out = nt.nodes.new('NodeGroupOutput')
    out.location = (400, 0)

    nt.links.new(rl.outputs['Image'], gl.inputs['Image'])
    nt.links.new(gl.outputs['Image'], out.inputs['Image'])

    # Dream pass bloom: subtle 0.14 in bars 1-53, snaps cleanly to 0.0 at Lights On (bar 54)
    clk = scx.clk
    f54 = clk.frame_at_bar(54.0)
    st = gl.inputs['Strength']
    st.default_value = 0.05
    st.keyframe_insert('default_value', frame=1)
    st.default_value = 0.14
    st.keyframe_insert('default_value', frame=clk.frame_at_bar(9.0))
    st.default_value = 0.14
    st.keyframe_insert('default_value', frame=f54 - 1)
    st.default_value = 0.0
    st.keyframe_insert('default_value', frame=f54)


def write_gp_frame(layer, frame, strokes, mat_idx):
    """Write a list of (pts_2d, mat_name, rad_arr, is_fill) strokes into a Blender 5.2 GP v3 frame."""
    d = layer.frames.new(frame).drawing
    if not strokes:
        return
    d.add_strokes([len(p) for p, *_ in strokes])
    pos = np.concatenate([np.c_[p[:, 0], np.zeros(len(p)), p[:, 1]] for p, *_ in strokes])
    rad = np.concatenate([r for _, _, r, _ in strokes])
    d.attributes['position'].data.foreach_set('vector', pos.astype(np.float32).ravel())
    ra = d.attributes.get('radius') or d.attributes.new('radius', 'FLOAT', 'POINT')
    ra.data.foreach_set('value', rad.astype(np.float32))
    fills = [f for *_, f in strokes]
    for name, typ, vals in (
        ('material_index', 'INT', [mat_idx[m] for _, m, _, _ in strokes]),
        ('cyclic', 'BOOLEAN', fills),
        ('fill_id', 'INT', [i + 1 if f else 0 for i, f in enumerate(fills)]),
        ('hide_stroke', 'BOOLEAN', fills),
    ):
        at = d.attributes.get(name) or d.attributes.new(name, typ, 'CURVE')
        at.data.foreach_set('value', vals)
    d.tag_positions_changed()


def build_all():
    t_start = time.time()
    print('Loading real GPT-2 small & Track II v8 musical data...')
    scx = SimContext()
    clk = scx.clk
    print(f'  timeline: {clk.total_frames} frames @ {FPS} fps ({clk.end_sec + PRE_SEC:.2f}s), '
          f'Bar 1 = f145, Bar 9 = f{clk.frame_at_bar(9)}, Bar 54 = f{clk.frame_at_bar(54)}, Bar 72 = f{clk.frame_at_bar(72)}')

    # Clean factory scene
    sc = bpy.context.scene
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    sc.render.resolution_x = 1920
    sc.render.resolution_y = 1080
    sc.render.resolution_percentage = 100
    sc.render.fps = FPS
    sc.frame_start = 1
    sc.frame_end = clk.total_frames
    sc.frame_current = 1
    sc.render.film_transparent = False
    sc.view_settings.view_transform = 'Standard'
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'

    # Clean dark world
    if sc.world and sc.world.node_tree:
        bg_n = next((n for n in sc.world.node_tree.nodes if n.type == 'BACKGROUND'), None)
        if bg_n:
            bg_n.inputs['Color'].default_value = lin_rgba('#090A0E', 1.0)

    # Structured Collections
    col_bg = bpy.data.collections.new('01_Backdrop_Plates')
    col_gp = bpy.data.collections.new('02_HandDrawn_GP')
    col_ty = bpy.data.collections.new('03_Plate_Typography')
    col_mt = bpy.data.collections.new('04_Format_Mattes')
    for c in (col_bg, col_gp, col_ty, col_mt):
        sc.collection.children.link(c)

    # Ortho 16:9 Camera
    cam_data = bpy.data.cameras.new('Cam_Atlas')
    cam_data.type = 'ORTHO'
    cam_data.ortho_scale = STAGE_W
    cam_data.clip_start = 0.1
    cam_data.clip_end = 100.0
    cam = bpy.data.objects.new('Cam_Atlas', cam_data)
    cam.location = (0.0, -15.0, 0.0)
    cam.rotation_euler = (math.pi / 2.0, 0.0, 0.0)
    sc.collection.objects.link(cam)
    sc.camera = cam

    # 1) Packed 7-Plate Lithograph Backdrop Plane
    build_backdrop_plane(col_bg, scx)

    # 2) Editable Ambient 1-4 Swiss + Serif Typography
    build_typography(col_ty, scx)

    # 3) Animated 4:3 <-> 16:9 Format Mattes
    build_format_mattes(col_mt, scx)

    # 4) Main 5-Layer Hand-Drawn Grease Pencil v3 Object
    gp = bpy.data.grease_pencils.new('Track2_Cartographic_GP')
    gp.stroke_depth_order = '2D'
    gp_ob = bpy.data.objects.new('Track2_Cartographic_GP', gp)
    col_gp.objects.link(gp_ob)

    mat_idx = {}
    for mname, (hx, alpha) in PAL.items():
        m = bpy.data.materials.new(f'GP_{mname}')
        bpy.data.materials.create_gpencil_data(m)
        col = lin_rgba(hx, alpha)
        m.grease_pencil.color = col
        m.grease_pencil.fill_color = col
        gp.materials.append(m)
        mat_idx[mname] = len(gp.materials) - 1

    # Create the 7 GP layers (bottom to top in Blender draw order)
    layer_cfg = [
        ('00_Paper_Cards',          'REGULAR',  1.00),
        ('01_Watercolor_Washes',    'MULTIPLY', 0.88),
        ('02_Halftone_Patterns',    'MULTIPLY', 0.92),
        ('03_Paper_Cutouts',        'REGULAR',  1.00),
        ('04_Freehand_Ink',         'REGULAR',  0.97),
        ('05_Violet_Intimacy_Ref2', 'MULTIPLY', 0.88),
        ('06_Format_Mattes',        'REGULAR',  1.00),
    ]
    gp_layers = {}
    for lname, bmode, opac in layer_cfg:
        L = gp.layers.new(lname)
        L.use_lights = False
        L.blend_mode = bmode
        L.opacity = opac
        gp_layers[lname] = L

    # Live organic hand-drawn line boil modifier (boils on 2s; keep Format Mattes razor-straight!)
    boil_mod = gp_ob.modifiers.new('Hand_Boil', 'GREASE_PENCIL_NOISE')
    boil_mod.factor = 0.012
    boil_mod.factor_thickness = 0.12
    boil_mod.factor_strength = 0.06
    boil_mod.noise_scale = 0.55
    boil_mod.use_random = True
    boil_mod.step = 2
    boil_mod.seed = 4417
    if hasattr(boil_mod, 'tree_node_filter'):
        boil_mod.tree_node_filter = '06_Format_Mattes'
        boil_mod.invert_layer_filter = True

    # Bake every frame on our adaptive musical keyframe schedule!
    keyframes = build_keyframe_list(scx)
    print(f'  baking {len(keyframes)} hand-drawn Grease Pencil keyframes across all 15 scenes...')
    t_bake = time.time()
    total_strokes = 0
    for idx, f in enumerate(keyframes):
        sh = CartoSheet(seed=4417 + f * 13, boil=0.014)
        draw_frame_content(sh, scx, f)
        for lname in LAYER_NAMES:
            sts = sh.layers[lname]
            total_strokes += len(sts)
            write_gp_frame(gp_layers[lname], f, sts, mat_idx)
        if (idx + 1) % 200 == 0 or idx + 1 == len(keyframes):
            print(f'    {idx + 1}/{len(keyframes)} keyframes baked ({total_strokes:,} strokes, {time.time() - t_bake:.1f}s)')

    # 5) Compositor
    build_compositor(sc, scx)

    # 6) Timeline Markers for every section
    for spec in SCENE_SPECS:
        f_m = 1 if spec[0] < 0 else clk.frame_at_bar(spec[0])
        sc.timeline_markers.new(f'{spec[1]} ({spec[0]:.0f})' if spec[0] > 0 else spec[1], frame=f_m)

    # 7) Synced Audio Strip in VSE (+6.0s boot pre-roll -> frame 145)
    if os.path.exists(CP.AUDIO_PATH):
        se = sc.sequence_editor_create()
        se.strips.new_sound('Track2_Session_Audio', CP.AUDIO_PATH, channel=1, frame_start=clk.frame_at_sec(0.0))
        sc.use_audio_scrub = True
        print(f'  linked audio strip at frame {clk.frame_at_sec(0.0)}: {CP.AUDIO_PATH}')

    # Set landing viewport frame to Chorus 1 Full Rose Mandala (shot 0, iconic hero frame!)
    sc.frame_current = clk.frame_at_bar(21.15)

    # Save full self-contained .blend file!
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=True)
    sz_mb = os.path.getsize(OUT_BLEND) / (1024.0 * 1024.0)
    print(f'SAVED FULL BLEND: {OUT_BLEND} ({sz_mb:.2f} MB) in {time.time() - t_start:.1f}s')

    if '--preview' in sys.argv:
        render_previews(sc, scx)


def render_previews(sc, scx):
    """Render a 16-scene 4x4 contact sheet + 6 hero 1920x1080 frames for visual inspection."""
    from PIL import Image
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    clk = scx.clk

    picks = [
        ('01_boot',          clk.frame_at_sec(-1.2)),
        ('02_intro',         clk.frame_at_bar(7.5)),
        ('03_shatter',       clk.frame_at_bar(11.5)),
        ('04_constellation', clk.frame_at_bar(15.5)),
        ('05_prechorus',     clk.frame_at_bar(19.5)),
        ('06_chorus1_rose',  clk.frame_at_bar(21.15)),
        ('07_chorus1_pools', clk.frame_at_bar(21.4)),
        ('08_softmax',       clk.frame_at_bar(28.35)),
        ('09_furnace',       clk.frame_at_bar(29.05)),
        ('10_calm',          clk.frame_at_bar(32.5)),
        ('11_reach',         clk.frame_at_bar(36.5)),
        ('12_chorus2',       clk.frame_at_bar(38.5)),
        ('13_lift',          clk.frame_at_bar(48.02)),
        ('14_lights_on',     clk.frame_at_bar(59.5)),
        ('15_jukebox',       clk.frame_at_bar(66.02)),
        ('16_burst',         clk.frame_at_bar(69.55)),
    ]

    # Fast 960x540 contact sheet across all 16 scenes
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    thumbs = []
    for label, fr in picks:
        sc.frame_set(fr)
        fp = os.path.join(PREVIEW_DIR, f'{label}_f{fr:04d}.png')
        sc.render.filepath = fp
        bpy.ops.render.render(write_still=True)
        thumbs.append(Image.open(fp).convert('RGB'))

    cw, ch = 640, 360
    sheet = Image.new('RGB', (cw * 4, ch * 4), (12, 12, 16))
    for i, im in enumerate(thumbs):
        sheet.paste(im.resize((cw, ch), Image.BICUBIC), ((i % 4) * cw, (i // 4) * ch))
    sheet_path = os.path.join(PREVIEW_DIR, 'contact_sheet_all16.jpg')
    sheet.save(sheet_path, quality=92)
    print('WROTE CONTACT SHEET:', sheet_path)

    # Restore 1920x1080 and render 6 hero full-res stills
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
    for label, fr in (
        ('hero_shatter', clk.frame_at_bar(11.5)),
        ('hero_rose',    clk.frame_at_bar(21.15)),
        ('hero_furnace', clk.frame_at_bar(29.05)),
        ('hero_reach',   clk.frame_at_bar(36.5)),
        ('hero_lift',    clk.frame_at_bar(48.5)),
        ('hero_burst',   clk.frame_at_bar(69.55)),
    ):
        sc.frame_set(fr)
        fp = os.path.join(PREVIEW_DIR, f'{label}_1080p.png')
        sc.render.filepath = fp
        bpy.ops.render.render(write_still=True)
        print('WROTE HERO 1080P:', fp)


if __name__ == '__main__':
    build_all()
