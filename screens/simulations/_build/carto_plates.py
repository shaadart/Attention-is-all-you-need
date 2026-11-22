"""Cartographic lithograph plates, real GPT-2/v8 data loader, and freehand GP drawing kit.

Synthesizes Brian Eno's Ambient 1-4 cartographic offset-lithograph aesthetic (primary, ~85%)
with restrained violet-indigo freehand ink & powdery lavender accents (secondary, ~15%)
for Track II ('Attention Is All You Need') in Blender 5.2 Grease Pencil v3.
"""
import base64
import json
import math
import os
import re
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SIM_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
REPO = os.path.abspath(os.path.join(SIM_DIR, '..', '..'))
DATA_DIR = os.path.join(SIM_DIR, 'data')
AUDIO_PATH = os.path.join(REPO, '2', 'Track2_Ardour', 'export', 'session.wav')

FPS = 24
PRE_SEC = 6.0  # 6.0 s boot pre-roll before bar 1 (t = 0.0 s -> frame 145)

# Exact v8 Ardour tempo map from 2/Simulations/lib/aiayn.js
TEMPO = [
    (0, 128.0), (200, 122.0), (208, 125.0), (216, 128.0), (220, 126.0),
    (221, 122.0), (222, 118.0), (223, 113.0), (224, 128.0),
    (264, 127.0), (265, 125.17), (266, 122.8), (267, 120.0), (268, 116.82),
    (269, 113.3), (270, 109.48), (271, 105.37), (272, 101.0), (273, 96.38),
    (274, 91.52), (275, 86.43), (276, 81.13), (277, 75.62), (278, 69.91), (279, 64.0),
]


class Clock:
    """Exact Track II v8 tempo-map clock matching 2/Simulations/lib/aiayn.js."""

    def __init__(self):
        self.segs = []
        t = 0.0
        for i, (q, bpm) in enumerate(TEMPO):
            q1 = TEMPO[i + 1][0] if i + 1 < len(TEMPO) else 1e9
            self.segs.append((q, q1, bpm, t))
            t += (q1 - q) * 60.0 / bpm
        self.cut_sec = self.sec_at_bar(72.0)
        self.end_sec = self.cut_sec + 5.0
        self.total_frames = int(round((self.end_sec + PRE_SEC) * FPS)) + 1

    def sec_at_q(self, q):
        if q < 0:
            return q * 60.0 / 128.0
        for q0, q1, bpm, t0 in self.segs:
            if q < q1:
                return t0 + (q - q0) * 60.0 / bpm
        return 0.0

    def q_at_sec(self, t):
        if t < 0:
            return t * 128.0 / 60.0
        for q0, q1, bpm, t0 in self.segs:
            t1 = t0 + (q1 - q0) * 60.0 / bpm
            if t < t1:
                return q0 + (t - t0) * bpm / 60.0
        return 0.0

    def sec_at_bar(self, bar):
        return self.sec_at_q((bar - 1.0) * 4.0)

    def bar_at_sec(self, t):
        if t < 0:
            return 0.0
        return self.q_at_sec(t) / 4.0 + 1.0

    def frame_at_sec(self, t):
        return int(round((t + PRE_SEC) * FPS)) + 1

    def frame_at_bar(self, bar):
        return self.frame_at_sec(self.sec_at_bar(bar))

    def sec_at_frame(self, frame):
        return (frame - 1) / float(FPS) - PRE_SEC

    def blink_on(self, t):
        """One blink clock for the album: 0.9375 s (two beats at 128 BPM); misses one blink at 51.125."""
        t_ghost = self.sec_at_bar(51.125)
        if abs(t - t_ghost) < 0.47:
            return False
        return ((t + PRE_SEC) % 0.9375) < 0.46875


def _load_js(filename):
    path = os.path.join(DATA_DIR, filename)
    with open(path, 'r', encoding='utf-8') as f:
        s = f.read()
    m = re.search(r'AIAYN\.\w+\s*=\s*', s)
    if not m:
        raise ValueError(f'No AIAYN assignment in {filename}')
    body = s[m.end():].strip().rstrip(';')
    return json.loads(body)


def load_sim_data():
    """Load all real GPT-2 small internals and v8 musical notes from 2/Simulations/data/."""
    gpt2 = _load_js('gpt2_prompts.js')
    emb = _load_js('gpt2_embeddings.js')
    pos = _load_js('gpt2_positions.js')
    ind = _load_js('gpt2_induction.js')
    juke = _load_js('gpt2_jukebox.js')
    notes_raw = _load_js('track2_notes.js')

    P = gpt2['prompts']['command']
    n = P['n']
    assert n == 23, f'Expected 23 command tokens, got {n}'

    # Decode attention [12, 12, n, n]: stored as u8(sqrt(w)*255)
    u_attn = np.frombuffer(base64.b64decode(P['attn']), dtype=np.uint8).astype(np.float32)
    attn = (u_attn / 255.0) ** 2
    attn = attn.reshape(12, 12, n, n)

    # Decode MLP activations [12, n, 3072]
    u_mlp = np.frombuffer(base64.b64decode(P['mlp']), dtype=np.uint8).astype(np.float32)
    mlp = ((u_mlp / 255.0) ** 2).reshape(12, n, 3072) * np.array(P['mlpMax'], dtype=np.float32)[:, None, None]

    # Decode track2_notes into named channels matching aiayn.js
    tr = notes_raw.get('tracks', {})
    drums = sorted(tr.get('01', []) + tr.get('01b', []), key=lambda x: x[0])
    # GM drum pitch groups used in aiayn.js
    kicks = [ev for ev in drums if ev[1] in (35, 36)]
    snares = [ev for ev in drums if ev[1] in (38, 40)]
    hats = [ev for ev in drums if ev[1] in (42, 44, 46)]
    toms = [ev for ev in drums if ev[1] in (41, 43, 45, 47, 48, 50)]
    notes = {
        'drums': drums,
        'kick': kicks,
        'snare': snares,
        'hats': hats,
        'toms': toms,
        'rhodes': tr.get('03', []),
        'arp': tr.get('04', []),
        'choir': tr.get('08', []),
        'violin': tr.get('17', []),
        'flute': tr.get('18', []),
        'clicks': tr.get('21', []),
    }

    return {
        'gpt2': gpt2,
        'P': P,
        'HP': gpt2['prompts']['hand'],
        'attn': attn,
        'mlp': mlp,
        'emb': emb,
        'pos': pos,
        'ind': ind,
        'juke': juke,
        'notes': notes,
    }


def note_hit(events, t, decay=0.18, lead=0.0):
    """Exponential envelope for the most recent note at t + lead."""
    tt = t + lead
    best = 0.0
    for ev in events:
        dt = tt - ev[0]
        if 0.0 <= dt < decay * 4.5:
            val = (ev[2] / 127.0) * math.exp(-dt / decay)
            if val > best:
                best = val
        elif ev[0] > tt:
            break
    return min(1.0, best)


def last_note(events, t):
    idx = -1
    for i, ev in enumerate(events):
        if ev[0] <= t + 1e-6:
            idx = i
        else:
            break
    if idx < 0:
        return None
    ev = events[idx]
    return {'index': idx, 't': ev[0], 'pitch': ev[1], 'vel': ev[2], 'age': t - ev[0]}


# ------------------------------------------------------------------ Color & Palette helpers
def hex_rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def srgb_to_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def lin_rgba(h, a=1.0):
    r, g, b = hex_rgb(h)
    return (srgb_to_lin(r), srgb_to_lin(g), srgb_to_lin(b), float(a))


# Master Palette: Image 1 (Ambient 1-4 Cartographic Lithograph) + Restrained Image 2 (Violet Ink / Powdery Lavender)
PAL = {
    # Ink & dark structures (drawn on REGULAR or MULTIPLY)
    'ink':          ('#1F2028', 1.00),   # warm lithograph charcoal-espresso
    'ink_soft':     ('#49474E', 0.85),   # graphite / pencil secondary
    'ink_navy':     ('#2C3456', 0.96),   # Ambient 3 indigo-slate outline & stamped asterisks
    'ink_teal':     ('#165466', 0.98),   # Ambient 2/4 crisp Prussian-teal rivers
    'ink_emerald':  ('#2C8D6B', 0.96),   # Ambient 1 viridian-emerald dendritic rivers
    'ink_grid':     ('#4BA094', 0.78),   # Ambient 1 turquoise latitude/longitude gridlines
    'ink_cyan':     ('#197C94', 0.92),   # Ambient 4 concentric marsh/bathymetric rings
    'ink_verm':     ('#D83B28', 0.96),   # Ambient 2 vermilion crosshatch & surveyor marks
    'ink_orange':   ('#DC6124', 0.94),   # Ambient 3 burnt-tangerine outline/heat
    'ink_sepia':    ('#5E4325', 0.90),   # Ambient 4 sepia map serif / stipple
    'ink_gold':     ('#CC8E28', 0.95),   # warm ochre-gold linework

    # Translucent watercolor washes (used on 01_Watercolor_Washes MULTIPLY layer -> keep luminous pastel!)
    'wash_sage':    ('#C1D88E', 0.65),   # Ambient 1 sage-olive valley relief wash
    'wash_emerald': ('#8CC89E', 0.58),   # Ambient 1 deeper emerald basin wash
    'wash_ochre':   ('#F3CA6C', 0.65),   # Ambient 2 sun-baked apricot-ochre plateau
    'wash_taupe':   ('#D8C398', 0.68),   # Ambient 2 sandy-taupe elevation terrace
    'wash_coral':   ('#E98B7E', 0.64),   # Ambient 3 coral-salmon halftone tint
    'wash_tanger':  ('#E8763A', 0.72),   # Ambient 3 burnt-tangerine contour blob
    'wash_verm':    ('#E04A36', 0.74),   # Ambient 2/3 vermilion hot zone / beacon
    'wash_cyan':    ('#79C6D6', 0.62),   # Ambient 4 cyan-turquoise bathymetry wash
    'wash_pond':    ('#29B5D1', 0.80),   # Ambient 4 jewel turquoise pond accent
    'wash_sepia':   ('#C99F5A', 0.60),   # Ambient 4 sepia stipple shadow
    'wash_smoke':   ('#948C86', 0.50),   # charcoal-sepia watercolor smoke
    'wash_soot':    ('#685E58', 0.62),   # scorched sepia-umber ground soot

    # Opaque gouache / cut-paper fills (used on 03_Paper_Cutouts REGULAR layer)
    'paper_cream':  ('#F7F2E2', 1.00),   # Ambient 3 paper-white pill cutouts & window body
    'paper_pure':   ('#FCF9F0', 1.00),   # crisp highlight white / bone beads / cursor
    'paper_tag':    ('#EDE2C4', 1.00),   # manila specimen tag card
    'win_grey':     ('#C4C6BE', 1.00),   # period Win9x chrome
    'win_dark':     ('#7E817A', 1.00),   # period Win9x shadow bevel
    'win_title':    ('#194A7A', 1.00),   # cartographic Prussian-blue titlebar
    'fluoro_wall':  ('#CDD1C8', 1.00),   # Lights On cold office vellum
    'fluoro_floor': ('#B2B6AD', 1.00),   # Lights On office floor
    'steel':        ('#8D9196', 1.00),   # rack / cuffs / iris blade steel
    'steel_dk':     ('#494D54', 1.00),   # dark iris blade / steel shadow
    'wood_chair':   ('#B89A70', 1.00),   # classroom chair / robot housing warm ochre
    'cuff_sleeve':  ('#233258', 1.00),   # uniform sleeve navy
    'cuff_skin':    ('#C99B7A', 1.00),   # hand skin tone
    'gold_bright':  ('#F6CE62', 1.00),   # bright flare / braid / flute beam
    'verm_solid':   ('#D93B2A', 1.00),   # solid vermilion badge / flag / red mine square
    'black_ink':    ('#12141B', 1.00),   # deep mezzotint dark / blackout
    'cyan_bright':  ('#4AC6DA', 1.00),   # bright Track I ice-turquoise star dot

    # Restrained Image 2 accents (ONLY used on 05_Violet_Intimacy_Ref2 layer!)
    'violet_ink':   ('#5237B0', 0.94),   # Image 2 violet-indigo ballpoint / colored pencil
    'violet_deep':  ('#3B248E', 0.96),   # deeper violet-indigo star node
    'lavender_wsh': ('#CEC9F2', 0.72),   # Image 2 whisper-soft powdery lavender wash
    'lavender_hi':  ('#DFDCF7', 0.58),   # Image 2 softest inner halo wash
}

# Categorical Minesweeper digit materials in cartographic ink pigments
MINE_MATS = ['ink_navy', 'ink_emerald', 'ink_verm', 'ink_teal', 'ink_sepia', 'ink_cyan', 'ink', 'ink_soft']


# ------------------------------------------------------------------ Packed 1920x1080 Vintage Lithograph Backdrop Plates
def _fbm(h, w, scales, rng):
    """Fast multi-octave smooth noise in [0, 1] using PIL bicubic upsampling."""
    acc = np.zeros((h, w), dtype=np.float32)
    wsum = 0.0
    for sc, wt, blur in scales:
        gh, gw = max(4, h // sc), max(4, w // sc)
        n = rng.random((gh, gw), dtype=np.float32)
        im = Image.fromarray((n * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        if blur > 0:
            im = im.filter(ImageFilter.GaussianBlur(blur))
        acc += (np.asarray(im, dtype=np.float32) / 255.0) * wt
        wsum += wt
    return acc / max(1e-6, wsum)


def _halftone_dots(h, w, pitch=11.0, angle_deg=45.0, density_map=None, softness=0.22):
    """Authentic 45-deg offset lithograph halftone dot screen mask in [0, 1]."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    a = math.radians(angle_deg)
    ca, sa = math.cos(a), math.sin(a)
    u = (xx * ca + yy * sa) / pitch
    v = (-xx * sa + yy * ca) / pitch
    du = u - np.round(u)
    dv = v - np.round(v)
    dist = np.sqrt(du * du + dv * dv)  # 0 at dot center, ~0.707 at cell corner
    if density_map is None:
        rad = 0.34
    else:
        rad = np.clip(density_map, 0.0, 1.0) * 0.58
    mask = np.clip((rad - dist) / (softness * 0.5 + 1e-4) + 0.5, 0.0, 1.0)
    return mask


def _paper_tooth(h, w, rng):
    """Subtle cold-press cotton rag paper grain with horizontal/vertical fiber warmth."""
    fine = rng.normal(0.0, 0.018, (h, w)).astype(np.float32)
    med = (_fbm(h, w, [(6, 0.6, 1.2), (24, 0.4, 3.0)], rng) - 0.5) * 0.055
    # subtle cotton fiber streaks
    fib_x = rng.normal(0.0, 0.012, (h // 3, w // 40)).astype(np.float32)
    fib_im = Image.fromarray(np.clip((fib_x + 0.5) * 255, 0, 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)
    fib = (np.asarray(fib_im, dtype=np.float32) / 255.0 - 0.5) * 0.025
    return 1.0 + fine + med + fib


def _mix_col(base, col_hex, mask):
    c = np.array(hex_rgb(col_hex), dtype=np.float32) * 255.0
    m = np.clip(mask, 0.0, 1.0)[..., None]
    return base * (1.0 - m) + c * m


def generate_plates(w=1280, h=720):
    """Generate 7 rich vintage lithograph backdrop plates (RGBA float32 arrays, bottom-up for Blender).

    1280x720 packs cleanly (~5-7 MB total inside .blend) while keeping crisp halftone dots and cotton tooth.
    """
    plates = {}
    rng = np.random.default_rng(4417)
    tooth = _paper_tooth(h, w, rng)[..., None]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    vign = 1.0 - 0.07 * (((xx - w * 0.5) / (w * 0.58)) ** 2 + ((yy - h * 0.5) / (h * 0.58)) ** 2)
    vign = np.clip(vign, 0.88, 1.02)[..., None]

    # ---- PLATE A: Ambient 1 (Music for Airports) — luminous warm cream parchment, soft sage-olive valleys, turquoise grid
    n1 = _fbm(h, w, [(160, 0.55, 16), (60, 0.30, 7), (22, 0.15, 2.5)], np.random.default_rng(101))
    n2 = _fbm(h, w, [(120, 0.6, 12), (40, 0.4, 5)], np.random.default_rng(102))
    img = np.full((h, w, 3), np.array(hex_rgb('#F6EFD0')) * 255.0, dtype=np.float32)
    edge_bias = np.clip(0.30 + 0.58 * np.hypot((xx - w * 0.46) / (w * 0.55), (yy - h * 0.48) / (h * 0.55)), 0, 1)
    valley = np.clip((n1 * edge_bias - 0.35) * 3.4, 0, 1)
    deep_v = np.clip((n1 * n2 * edge_bias - 0.27) * 4.5, 0, 1)
    img = _mix_col(img, '#C7DC92', valley * 0.52)
    img = _mix_col(img, '#8EBD78', deep_v * 0.40)
    ridge = np.exp(-((n1 * edge_bias - 0.43) / 0.022) ** 2) * 0.22
    img = _mix_col(img, '#459B78', ridge)
    g_im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    gd = ImageDraw.Draw(g_im, 'RGBA')
    for gx in (int(w * 0.18), int(w * 0.52), int(w * 0.84)):
        gd.line([(gx, 0), (gx + 4, h)], fill=(72, 162, 150, 92), width=1)
    for gy in (int(h * 0.26), int(h * 0.69)):
        gd.line([(0, gy), (w, gy - 3)], fill=(72, 162, 150, 92), width=1)
    img = np.asarray(g_im, dtype=np.float32) * tooth * vign
    plates['plate_A_airport'] = img

    # ---- PLATE B: Ambient 2 (The Plateaux of Mirror) — sunny butter-apricot ochre & crisp flat terraced plateaus
    n3 = _fbm(h, w, [(155, 0.58, 12), (55, 0.28, 4), (20, 0.14, 1.8)], np.random.default_rng(201))
    img = np.full((h, w, 3), np.array(hex_rgb('#F8D580')) * 255.0, dtype=np.float32)
    # Distinct crisp lithograph plateau terraces (matching Image 1 top-right!)
    t_high = np.clip((n3 - 0.58) * 16.0, 0, 1)
    t_mid = np.clip((n3 - 0.46) * 14.0, 0, 1) * (1.0 - t_high * 0.7)
    t_cream = np.clip((0.37 - n3) * 14.0, 0, 1)
    img = _mix_col(img, '#E6CE9D', t_mid * 0.78)
    img = _mix_col(img, '#D3BC8E', t_high * 0.72)
    img = _mix_col(img, '#FAF1D6', t_cream * 0.86)
    grad = np.clip((yy / h) * 0.30 + (xx / w) * 0.12, 0, 1)
    img = _mix_col(img, '#F2B65A', grad * 0.20)
    img = img * tooth * vign
    plates['plate_B_plateaux'] = img

    # ---- PLATE C: Ambient 3 (Day of Radiance) — authentic finer 45-deg coral-salmon Benday halftone + edge islands
    n4 = _fbm(h, w, [(145, 0.56, 12), (48, 0.30, 4.5), (18, 0.14, 1.8)], np.random.default_rng(301))
    img = np.full((h, w, 3), np.array(hex_rgb('#FAF4E8')) * 255.0, dtype=np.float32)
    # Finer, gentler authentic offset Benday dots (pitch 6.2 so it reads like vintage lithography, not polka dots!)
    dens_salmon = np.clip(0.36 + 0.34 * n4, 0.18, 0.72)
    dots_salmon = _halftone_dots(h, w, pitch=6.2, angle_deg=45.0, density_map=dens_salmon, softness=0.28)
    img = _mix_col(img, '#E4847A', dots_salmon * 0.62)
    dots_ghost = _halftone_dots(h, w, pitch=6.2, angle_deg=15.0, density_map=np.clip(n4 - 0.40, 0, 1) * 0.38, softness=0.30)
    img = _mix_col(img, '#6D73A0', dots_ghost * 0.20)
    # Burnt-tangerine topographic islands pushed toward outer frame edges so center mandala/pools shine cleanly!
    corner_d = np.clip(np.hypot((xx - w * 0.5) / (w * 0.52), (yy - h * 0.5) / (h * 0.52)) - 0.68, 0, 1)
    island = np.clip((n4 * 0.65 + corner_d * 0.95 - 0.68) * 11.0, 0, 1)
    img = _mix_col(img, '#E0682A', island * 0.78)
    rim = np.exp(-((n4 * 0.65 + corner_d * 0.95 - 0.68) / 0.012) ** 2) * 0.42
    img = _mix_col(img, '#373E64', rim)
    img = img * tooth * vign
    plates['plate_C_radiance'] = img

    # ---- PLATE D: Ambient 4 (On Land) — luminous magnified sepia-ochre & cyan 45-deg vintage atlas halftone
    n5 = _fbm(h, w, [(130, 0.5, 12), (46, 0.32, 4.5), (16, 0.18, 1.8)], np.random.default_rng(401))
    n6 = _fbm(h, w, [(90, 0.6, 10), (32, 0.4, 3.5)], np.random.default_rng(402))
    img = np.full((h, w, 3), np.array(hex_rgb('#F8F2DE')) * 255.0, dtype=np.float32)
    img = _mix_col(img, '#EECA74', np.clip(n5 * 0.88, 0, 1) * 0.55)
    # Keep center slightly airier so foreground ink & bathymetry read effortlessly
    c_clear = 0.55 + 0.45 * np.clip(np.hypot((xx - w * 0.5) / (w * 0.5), (yy - h * 0.5) / (h * 0.5)), 0, 1)
    dens_sepia = np.clip((n5 - 0.28) * 1.05 * c_clear, 0.06, 0.76)
    dots_sep = _halftone_dots(h, w, pitch=7.4, angle_deg=45.0, density_map=dens_sepia, softness=0.26)
    img = _mix_col(img, '#735629', dots_sep * 0.44)
    dots_dk = _halftone_dots(h, w, pitch=7.4, angle_deg=45.0, density_map=np.clip((n5 - 0.58) * 1.8 * c_clear, 0, 0.68), softness=0.24)
    img = _mix_col(img, '#2B251F', dots_dk * 0.48)
    dots_cy = _halftone_dots(h, w, pitch=6.8, angle_deg=75.0, density_map=np.clip((n6 - 0.48) * 1.35, 0, 0.68), softness=0.26)
    img = _mix_col(img, '#1E859A', dots_cy * 0.42)
    img = img * tooth * vign
    plates['plate_D_onland'] = img

    # ---- PLATE E: Restrained Image 2 Sketchbook Parchment — warm ivory cotton + subtle sage edges + whisper lavender center
    n7 = _fbm(h, w, [(160, 0.6, 18), (50, 0.4, 6)], np.random.default_rng(501))
    img = np.full((h, w, 3), np.array(hex_rgb('#F5F1E2')) * 255.0, dtype=np.float32)
    # Keep warm parchment richness on outer border so it NEVER feels bare/minimal
    outer = np.clip(np.hypot((xx - w * 0.5) / (w * 0.52), (yy - h * 0.5) / (h * 0.52)) - 0.35, 0, 1)
    img = _mix_col(img, '#E5D8AE', outer * n7 * 0.55)
    # Gentle powdery lavender aura ONLY in soft core (Image 2 touch)
    center_glow = np.exp(-(((xx - w * 0.5) / (w * 0.34)) ** 2 + ((yy - h * 0.5) / (h * 0.38)) ** 2))
    img = _mix_col(img, '#D8D3F2', center_glow * (0.22 + 0.16 * n7))
    # Subtle fine cartographic border hairs
    g_im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    gd = ImageDraw.Draw(g_im, 'RGBA')
    gd.rectangle([int(w * 0.03), int(h * 0.05), int(w * 0.97), int(h * 0.95)], outline=(120, 112, 140, 52), width=1)
    img = np.asarray(g_im, dtype=np.float32) * tooth * vign
    plates['plate_E_intimacy'] = img

    # ---- PLATE F: Lights On — Cold Bureaucratic Drafting Vellum (sharp contrast to warm dream!)
    img = np.full((h, w, 3), np.array(hex_rgb('#CFD3CA')) * 255.0, dtype=np.float32)
    # Subtle cold fluorescent top-down falloff
    fl_grad = np.clip(1.0 - (yy / h) * 0.16, 0.84, 1.0)[..., None]
    img = img * fl_grad * (0.96 + 0.04 * tooth)
    g_im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    gd = ImageDraw.Draw(g_im, 'RGBA')
    for gx in range(0, w, 32):
        gd.line([(gx, 0), (gx, h)], fill=(70, 76, 72, 22), width=1)
    for gy in range(0, h, 32):
        gd.line([(0, gy), (w, gy)], fill=(70, 76, 72, 22), width=1)
    plates['plate_F_fluoro'] = np.asarray(g_im, dtype=np.float32)

    # ---- PLATE G: Lights Out & Cut — Deep Charcoal-Indigo Mezzotint Print Plate
    n8 = _fbm(h, w, [(100, 0.6, 12), (24, 0.4, 3)], np.random.default_rng(701))
    img = np.full((h, w, 3), np.array(hex_rgb('#0E121D')) * 255.0, dtype=np.float32)
    img = _mix_col(img, '#192238', n8 * 0.32) * (0.92 + 0.16 * tooth)
    plates['plate_G_mezzotint'] = img

    # Convert to Blender RGBA float32 (bottom-up, linear sRGB for exact color match under Standard view)
    out = {}
    for k, arr in plates.items():
        srgb = np.clip(arr / 255.0, 0.0, 1.0)
        lin = np.where(srgb <= 0.04045, srgb / 12.92, ((srgb + 0.055) / 1.055) ** 2.4)
        rgba = np.concatenate([lin, np.ones((h, w, 1), dtype=np.float32)], axis=-1)
        out[k] = np.ascontiguousarray(rgba[::-1])  # flip Y for Blender bottom-left image origin
    return out


# ------------------------------------------------------------------ Freehand Hand-Lettering Stroke Font
# Clean single-stroke architectural/cartographic uppercase+lowercase+digits glyph strokes in [0..1]x[0..1]
GLYPHS = {
    'A': [[(0.0, 0.0), (0.35, 1.0), (0.7, 0.0)], [(0.14, 0.36), (0.56, 0.36)]],
    'B': [[(0.0, 0.0), (0.0, 1.0), (0.48, 1.0), (0.62, 0.84), (0.52, 0.54), (0.0, 0.54)],
          [(0.48, 0.54), (0.66, 0.36), (0.54, 0.0), (0.0, 0.0)]],
    'C': [[(0.64, 0.84), (0.44, 1.0), (0.14, 0.86), (0.02, 0.5), (0.14, 0.14), (0.44, 0.0), (0.64, 0.16)]],
    'D': [[(0.0, 0.0), (0.0, 1.0), (0.42, 1.0), (0.66, 0.72), (0.66, 0.28), (0.42, 0.0), (0.0, 0.0)]],
    'E': [[(0.6, 1.0), (0.0, 1.0), (0.0, 0.0), (0.62, 0.0)], [(0.0, 0.52), (0.48, 0.52)]],
    'F': [[(0.6, 1.0), (0.0, 1.0), (0.0, 0.0)], [(0.0, 0.52), (0.46, 0.52)]],
    'G': [[(0.64, 0.84), (0.44, 1.0), (0.14, 0.86), (0.02, 0.5), (0.14, 0.14), (0.48, 0.0), (0.66, 0.2), (0.66, 0.48), (0.36, 0.48)]],
    'H': [[(0.0, 0.0), (0.0, 1.0)], [(0.64, 0.0), (0.64, 1.0)], [(0.0, 0.52), (0.64, 0.52)]],
    'I': [[(0.12, 1.0), (0.52, 1.0)], [(0.32, 1.0), (0.32, 0.0)], [(0.12, 0.0), (0.52, 0.0)]],
    'J': [[(0.56, 1.0), (0.56, 0.22), (0.38, 0.0), (0.14, 0.06), (0.04, 0.26)]],
    'K': [[(0.0, 0.0), (0.0, 1.0)], [(0.62, 1.0), (0.02, 0.46), (0.64, 0.0)]],
    'L': [[(0.0, 1.0), (0.0, 0.0), (0.58, 0.0)]],
    'M': [[(0.0, 0.0), (0.0, 1.0), (0.36, 0.36), (0.72, 1.0), (0.72, 0.0)]],
    'N': [[(0.0, 0.0), (0.0, 1.0), (0.64, 0.0), (0.64, 1.0)]],
    'O': [[(0.32, 1.0), (0.06, 0.8), (0.02, 0.5), (0.08, 0.18), (0.32, 0.0), (0.58, 0.18), (0.64, 0.5), (0.58, 0.82), (0.32, 1.0)]],
    'P': [[(0.0, 0.0), (0.0, 1.0), (0.48, 1.0), (0.64, 0.8), (0.52, 0.5), (0.0, 0.5)]],
    'Q': [[(0.32, 1.0), (0.06, 0.8), (0.02, 0.5), (0.08, 0.18), (0.32, 0.0), (0.58, 0.18), (0.64, 0.5), (0.58, 0.82), (0.32, 1.0)], [(0.42, 0.24), (0.68, -0.04)]],
    'R': [[(0.0, 0.0), (0.0, 1.0), (0.48, 1.0), (0.64, 0.8), (0.52, 0.52), (0.0, 0.52)], [(0.34, 0.52), (0.64, 0.0)]],
    'S': [[(0.6, 0.86), (0.4, 1.0), (0.12, 0.9), (0.04, 0.68), (0.28, 0.52), (0.56, 0.38), (0.62, 0.16), (0.38, 0.0), (0.08, 0.12)]],
    'T': [[(0.0, 1.0), (0.68, 1.0)], [(0.34, 1.0), (0.34, 0.0)]],
    'U': [[(0.0, 1.0), (0.0, 0.24), (0.2, 0.0), (0.46, 0.0), (0.64, 0.24), (0.64, 1.0)]],
    'V': [[(0.0, 1.0), (0.34, 0.0), (0.68, 1.0)]],
    'W': [[(0.0, 1.0), (0.16, 0.0), (0.38, 0.58), (0.6, 0.0), (0.76, 1.0)]],
    'X': [[(0.0, 1.0), (0.64, 0.0)], [(0.64, 1.0), (0.0, 0.0)]],
    'Y': [[(0.0, 1.0), (0.34, 0.48), (0.68, 1.0)], [(0.34, 0.48), (0.34, 0.0)]],
    'Z': [[(0.0, 1.0), (0.64, 1.0), (0.0, 0.0), (0.64, 0.0)]],
    '0': [[(0.32, 1.0), (0.08, 0.78), (0.04, 0.5), (0.08, 0.22), (0.32, 0.0), (0.56, 0.22), (0.6, 0.5), (0.56, 0.78), (0.32, 1.0)], [(0.14, 0.22), (0.5, 0.78)]],
    '1': [[(0.14, 0.8), (0.36, 1.0), (0.36, 0.0)], [(0.14, 0.0), (0.56, 0.0)]],
    '2': [[(0.06, 0.8), (0.26, 1.0), (0.52, 0.94), (0.6, 0.72), (0.42, 0.44), (0.04, 0.0), (0.62, 0.0)]],
    '3': [[(0.08, 0.88), (0.34, 1.0), (0.58, 0.84), (0.52, 0.58), (0.26, 0.52), (0.56, 0.42), (0.6, 0.16), (0.36, 0.0), (0.08, 0.12)]],
    '4': [[(0.46, 0.0), (0.46, 1.0), (0.04, 0.34), (0.64, 0.34)]],
    '5': [[(0.58, 1.0), (0.1, 1.0), (0.06, 0.56), (0.38, 0.62), (0.6, 0.42), (0.56, 0.14), (0.32, 0.0), (0.06, 0.12)]],
    '6': [[(0.54, 0.92), (0.28, 1.0), (0.06, 0.72), (0.04, 0.24), (0.28, 0.0), (0.56, 0.16), (0.58, 0.44), (0.34, 0.56), (0.08, 0.44)]],
    '7': [[(0.04, 1.0), (0.62, 1.0), (0.22, 0.0)]],
    '8': [[(0.32, 0.54), (0.1, 0.7), (0.14, 0.94), (0.34, 1.0), (0.54, 0.92), (0.54, 0.68), (0.32, 0.54), (0.06, 0.36), (0.1, 0.08), (0.34, 0.0), (0.58, 0.1), (0.58, 0.36), (0.32, 0.54)]],
    '9': [[(0.56, 0.58), (0.32, 0.46), (0.08, 0.6), (0.1, 0.88), (0.34, 1.0), (0.58, 0.84), (0.56, 0.24), (0.32, 0.0), (0.1, 0.08)]],
    '>': [[(0.06, 0.88), (0.56, 0.5), (0.06, 0.12)]],
    '.': [[(0.24, 0.06), (0.32, 0.06), (0.32, 0.14), (0.24, 0.14), (0.24, 0.06)]],
    ',': [[(0.3, 0.14), (0.24, -0.06)]],
    ':': [[(0.26, 0.66), (0.32, 0.66)], [(0.26, 0.16), (0.32, 0.16)]],
    "'": [[(0.26, 1.0), (0.2, 0.72)]],
    '-': [[(0.08, 0.5), (0.54, 0.5)]],
    '_': [[(0.04, 0.0), (0.62, 0.0)]],
    '/': [[(0.08, 0.0), (0.56, 1.0)]],
    '!': [[(0.3, 1.0), (0.3, 0.3)], [(0.3, 0.1), (0.3, 0.04)]],
    '?': [[(0.08, 0.8), (0.28, 1.0), (0.54, 0.88), (0.52, 0.64), (0.32, 0.46), (0.32, 0.28)], [(0.32, 0.1), (0.32, 0.04)]],
    '[': [[(0.46, 1.0), (0.16, 1.0), (0.16, 0.0), (0.46, 0.0)]],
    ']': [[(0.16, 1.0), (0.46, 1.0), (0.46, 0.0), (0.16, 0.0)]],
    '(': [[(0.44, 1.0), (0.2, 0.72), (0.18, 0.28), (0.44, 0.0)]],
    ')': [[(0.18, 1.0), (0.42, 0.72), (0.44, 0.28), (0.18, 0.0)]],
    '%': [[(0.06, 0.0), (0.6, 1.0)], [(0.16, 0.86), (0.08, 0.78), (0.16, 0.7), (0.24, 0.78), (0.16, 0.86)],
          [(0.5, 0.26), (0.42, 0.18), (0.5, 0.1), (0.58, 0.18), (0.5, 0.26)]],
    '#': [[(0.18, 0.0), (0.26, 1.0)], [(0.48, 0.0), (0.56, 1.0)], [(0.04, 0.68), (0.64, 0.68)], [(0.02, 0.32), (0.62, 0.32)]],
    '=': [[(0.06, 0.64), (0.58, 0.64)], [(0.06, 0.36), (0.58, 0.36)]],
    '+': [[(0.32, 0.8), (0.32, 0.2)], [(0.04, 0.5), (0.6, 0.5)]],
    '*': [[(0.32, 0.86), (0.32, 0.14)], [(0.04, 0.68), (0.6, 0.32)], [(0.6, 0.68), (0.04, 0.32)]],
    '·': [[(0.26, 0.48), (0.34, 0.52), (0.26, 0.54)]],
}


# ------------------------------------------------------------------ 5-Layer Hand-Drawn Cartographic Sheet
LAYER_NAMES = (
    '00_Paper_Cards',
    '01_Watercolor_Washes',
    '02_Halftone_Patterns',
    '03_Paper_Cutouts',
    '04_Freehand_Ink',
    '05_Violet_Intimacy_Ref2',
    '06_Format_Mattes',
)


def lerp(a, b, t):
    t = max(0.0, min(1.0, float(t)))
    return a + (b - a) * t


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, float(x)))


def ease_out(t):
    t = clamp(t)
    return 1.0 - (1.0 - t) ** 3


def ease_inout(t):
    t = clamp(t)
    return 4 * t * t * t if t < 0.5 else 1 - ((-2 * t + 2) ** 3) / 2


def ease_back(t):
    t = clamp(t)
    return 1.0 + 2.70158 * (t - 1.0) ** 3 + 1.70158 * (t - 1.0) ** 2


def ellipse_pts(cx, cz, rx, rz, n=32, a0=0.0):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False) + a0
    return np.c_[cx + rx * np.cos(a), cz + rz * np.sin(a)]


def rrect_pts(x0, z0, x1, z1, r=0.12, n=5):
    if x0 > x1:
        x0, x1 = x1, x0
    if z0 > z1:
        z0, z1 = z1, z0
    r = min(r, (x1 - x0) * 0.45, (z1 - z0) * 0.45)
    pts = []
    for cx, cz, a in ((x1 - r, z1 - r, 0), (x0 + r, z1 - r, 90), (x0 + r, z0 + r, 180), (x1 - r, z0 + r, 270)):
        for ang in np.linspace(a, a + 90, n, endpoint=False):
            pts.append((cx + r * math.cos(math.radians(ang)), cz + r * math.sin(math.radians(ang))))
    return np.array(pts, dtype=float)


def bez_pts(p0, p1, p2, p3, n=18):
    t = np.linspace(0, 1, n)[:, None]
    p0, p1, p2, p3 = (np.asarray(p, float) for p in (p0, p1, p2, p3))
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3


def seg_pts(a, b, n=8):
    return np.linspace(np.asarray(a, float), np.asarray(b, float), n)


def organic_blob(cx, cz, rx, rz, rng, n=28, rough=0.18, seed_ang=0.0):
    """Organic hand-painted cartographic contour island / watercolor wash polygon."""
    a = np.linspace(0, 2 * np.pi, n, endpoint=False) + seed_ang
    p1, p2, p3 = rng.uniform(0, 6.28, 3)
    mod = 1.0 + rough * (0.55 * np.sin(2 * a + p1) + 0.30 * np.sin(3 * a + p2) + 0.15 * np.cos(5 * a + p3))
    return np.c_[cx + rx * mod * np.cos(a), cz + rz * mod * np.sin(a)]


def concave_star_pts(cx, cz, r_outer, r_inner, points=6, rot=0.0, n_edge=5):
    """Image 2 signature hand-drawn concave star with delicate curved inward edges."""
    pts = []
    for k in range(points):
        a0 = rot + k * 2 * math.pi / points
        am = rot + (k + 0.5) * 2 * math.pi / points
        a1 = rot + (k + 1) * 2 * math.pi / points
        p0 = np.array([cx + r_outer * math.cos(a0), cz + r_outer * math.sin(a0)])
        pm = np.array([cx + r_inner * math.cos(am), cz + r_inner * math.sin(am)])
        p1 = np.array([cx + r_outer * math.cos(a1), cz + r_outer * math.sin(a1)])
        # Slight inward concave quadratic bow via cubic bezier
        c1 = p0 * 0.35 + pm * 0.65
        c2 = p1 * 0.35 + pm * 0.65
        curve = bez_pts(p0, c1, c2, p1, n=n_edge)
        pts.extend(curve[:-1].tolist())
    return np.array(pts, dtype=float)


class CartoSheet:
    """Multi-layer hand-drawn cartographic sheet for one animated frame.

    Automatically adds organic hand wobble, variable nib pressure, pen overshoot,
    and routes strokes to the 5 Grease Pencil layers (Washes, Halftones, Cutouts, Ink, Violet Ref2).
    """

    def __init__(self, seed, boil=0.015):
        self.rng = np.random.default_rng(seed)
        self.boil = float(boil)
        self.layers = {name: [] for name in LAYER_NAMES}

    def wob(self, p, amp=None):
        p = np.asarray(p, dtype=float)
        a = self.boil if amp is None else float(amp)
        if len(p) < 2 or a <= 1e-6:
            return p.copy()
        d = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
        off = np.zeros_like(p)
        for ax in (0, 1):
            ph1, ph2 = self.rng.uniform(0, 6.283, 2)
            off[:, ax] = a * (0.65 * np.sin(d * 1.6 + ph1) + 0.35 * np.sin(d * 3.8 + ph2))
        return p + off + self.rng.normal(0.0, a * 0.18, p.shape)

    def add(self, layer, p, mat, r=0.018, fill=False, taper=True):
        p = np.asarray(p, dtype=float)
        if len(p) < 2 or not np.all(np.isfinite(p)):
            return
        if np.ndim(r) == 0:
            t = np.linspace(0.0, 1.0, len(p))
            if taper and not fill:
                r_arr = float(r) * (0.42 + 0.58 * (np.sin(np.pi * t) ** 0.55))
                r_arr *= 1.0 + 0.14 * np.sin(t * 8.5 + self.rng.uniform(0, 6.28))
            else:
                r_arr = np.full(len(p), float(r))
        else:
            r_arr = np.asarray(r, dtype=float)
        self.layers[layer].append((p, mat, r_arr, bool(fill)))

    def wash(self, p, mat, amp=None, outline_mat=None, outline_r=0.015, layer='01_Watercolor_Washes'):
        """Translucent watercolor polygon wash (multiplies onto lithograph paper)."""
        pw = self.wob(p, amp if amp is not None else self.boil * 1.1)
        self.add(layer, pw, mat, r=0.004, fill=True)
        if outline_mat:
            ov = np.r_[pw, pw[:max(2, len(pw) // 10)]]
            self.add('04_Freehand_Ink', self.wob(ov, self.boil * 0.65), outline_mat, r=outline_r, fill=False)

    def cutout(self, p, fill_mat='paper_cream', ink_mat='ink', r=0.018, amp=None, layer='03_Paper_Cutouts'):
        """Opaque gouache/cut-paper shape + hand-inked outline with natural pen overshoot."""
        pw = self.wob(p, amp if amp is not None else self.boil * 0.75)
        self.add(layer, pw, fill_mat, r=0.004, fill=True)
        if ink_mat:
            ov = np.r_[pw, pw[:max(2, len(pw) // 10)]]
            self.add('04_Freehand_Ink', self.wob(ov, self.boil * 0.55), ink_mat, r=r, fill=False)

    def line(self, p, mat='ink', r=0.018, amp=None, taper=True, layer='04_Freehand_Ink'):
        self.add(layer, self.wob(p, amp), mat, r=r, fill=False, taper=taper)

    def dot(self, x, z, rad=0.04, mat='ink', layer='04_Freehand_Ink'):
        """Small hand-inked dot / bead / stipple point."""
        pts = ellipse_pts(x, z, rad, rad, n=10)
        self.add(layer, self.wob(pts, rad * 0.12), mat, r=0.003, fill=True)

    # -------- Image 1 signature cartographic pattern generators --------
    def river_branch(self, x0, z0, angle, length, depth=3, r0=0.032, mat='ink_emerald', halo_mat='wash_sage'):
        """Ambient 1 / Ambient 2 dendritic branching river system with side watercolor relief wash."""
        if depth <= 0 or length < 0.14:
            return
        n = max(6, int(length * 6))
        pts = [(x0, z0)]
        x, z, a = x0, z0, angle
        step = length / n
        for _ in range(n):
            a += self.rng.normal(0.0, 0.24)
            x += math.cos(a) * step
            z += math.sin(a) * step
            pts.append((x, z))
        arr = np.array(pts, float)
        # Soft side relief watercolor halo (Ambient 1 sage wash along one river bank)
        if halo_mat and depth >= 2:
            perp = np.array([-math.sin(angle), math.cos(angle)]) * (r0 * 7.5)
            poly = np.r_[arr, (arr[::-1] + perp * (0.7 + 0.4 * self.rng.random()))]
            self.wash(poly, halo_mat, amp=self.boil * 0.8)
        rad = np.linspace(r0, r0 * 0.45, len(arr))
        self.add('04_Freehand_Ink', self.wob(arr, self.boil * 0.7), mat, r=rad, fill=False, taper=False)
        # Recursive tributaries
        for frac in (0.42, 0.76, 1.0):
            if depth <= 1 and frac < 0.9:
                continue
            idx = min(len(arr) - 1, int(frac * (len(arr) - 1)))
            bx, bz = arr[idx]
            side = 1 if self.rng.random() < 0.5 else -1
            b_ang = a + side * self.rng.uniform(0.45, 1.05)
            self.river_branch(bx, bz, b_ang, length * self.rng.uniform(0.48, 0.68),
                              depth=depth - 1, r0=r0 * 0.62, mat=mat, halo_mat=halo_mat if depth > 2 else None)

    def surveyor_track(self, pts, crosshatch=True, hatch_mat='ink_verm', track_mat='ink'):
        """Ambient 2 signature: broken hand-inked black dash-dot ridge backed by vermilion crosshatch blocks."""
        pts = np.asarray(pts, float)
        if len(pts) < 2:
            return
        d = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
        total = d[-1]
        if total < 0.08:
            return
        def sample(s):
            s = clamp(s, 0.0, total)
            i = min(len(d) - 2, int(np.searchsorted(d, s, side='right') - 1))
            f = (s - d[i]) / max(1e-6, d[i + 1] - d[i])
            return pts[i] * (1 - f) + pts[i + 1] * f

        # Staggered vermilion crosshatch stipple blocks hugging the ridge
        if crosshatch:
            s = 0.08
            while s < total - 0.18:
                blk = self.rng.uniform(0.42, 0.72)
                p0 = sample(s)
                p1 = sample(min(total, s + blk))
                dv = p1 - p0
                ln = np.linalg.norm(dv)
                if ln > 0.15:
                    u = dv / ln
                    nrm = np.array([-u[1], u[0]]) * 0.24
                    # Diagonal crosshatch grid (Ambient 2 red halftone strip!)
                    steps = max(3, int(ln / 0.095))
                    for k in range(steps + 1):
                        f = k / steps
                        base = p0 + dv * f
                        self.line(seg_pts(base - nrm * 0.15, base - nrm * 1.15 + u * 0.12, 4),
                                  hatch_mat, r=0.013, amp=0.004, taper=False, layer='02_Halftone_Patterns')
                        self.line(seg_pts(base - nrm * 1.15, base - nrm * 0.15 + u * 0.12, 4),
                                  hatch_mat, r=0.013, amp=0.004, taper=False, layer='02_Halftone_Patterns')
                s += blk + self.rng.uniform(0.18, 0.34)

        # Broken black dash-dot surveyor line on top
        s = 0.0
        idx = 0
        while s < total:
            if idx % 3 == 0:
                p0, p1 = sample(s), sample(min(total, s + 0.26))
                self.line(seg_pts(p0, p1, 5), track_mat, r=0.030, amp=0.005, taper=False)
                s += 0.38
            else:
                p0 = sample(s)
                self.dot(p0[0], p0[1], rad=0.038, mat=track_mat)
                s += 0.17
            idx += 1

    def radiance_pill(self, cx, cz, length, width, angle_rad):
        """Ambient 3 signature: elongated paper-white drumlin/pill cutout outlined in wobbly navy ink."""
        r = width * 0.5
        half = max(0.02, length * 0.5 - r)
        pts = []
        for a in np.linspace(-math.pi / 2, math.pi / 2, 9):
            pts.append((half + r * math.cos(a), r * math.sin(a)))
        for a in np.linspace(math.pi / 2, 3 * math.pi / 2, 9):
            pts.append((-half + r * math.cos(a), r * math.sin(a)))
        arr = np.array(pts, float)
        ca, sa = math.cos(angle_rad), math.sin(angle_rad)
        rot = np.c_[cx + arr[:, 0] * ca - arr[:, 1] * sa, cz + arr[:, 0] * sa + arr[:, 1] * ca]
        self.cutout(rot, fill_mat='paper_cream', ink_mat='ink_navy', r=0.017, amp=self.boil * 0.8)

    def stamped_star(self, cx, cz, size=0.09, mat='ink_navy', layer='02_Halftone_Patterns'):
        """Ambient 3 tiny hand-stamped navy asterisk/star mark."""
        for k in range(3):
            a = k * math.pi / 3.0 + self.rng.uniform(-0.15, 0.15)
            dx, dz = math.cos(a) * size, math.sin(a) * size
            self.line(seg_pts((cx - dx, cz - dz), (cx + dx, cz + dz), 4), mat, r=0.014, amp=0.003, layer=layer)

    def bathymetry_loops(self, cx, cz, rx, rz, rings=4, rot=0.0, mat='ink_cyan', fill_mat='wash_cyan'):
        """Ambient 4 signature: nested concentric hand-drawn cyan bathymetric/marsh loops."""
        ca, sa = math.cos(rot), math.sin(rot)
        for k in range(rings):
            sc = 1.0 - k / (rings + 0.5)
            pts = organic_blob(0, 0, rx * sc, rz * sc, self.rng, n=24, rough=0.14)
            pts = np.c_[cx + pts[:, 0] * ca - pts[:, 1] * sa, cz + pts[:, 0] * sa + pts[:, 1] * ca]
            if k == 0 and fill_mat:
                self.wash(pts, fill_mat, amp=self.boil * 0.8)
            ov = np.r_[pts, pts[:3]]
            self.line(ov, mat, r=0.016 - k * 0.0015, amp=self.boil * 0.7, layer='02_Halftone_Patterns')

    def halftone_stipple_patch(self, cx, cz, rx, rz, mat='ink_sepia', step=0.18, density=0.65):
        """Hand-stippled halftone dot cluster (rotated 45 deg like offset print screen)."""
        a = math.radians(45.0)
        ca, sa = math.cos(a), math.sin(a)
        for u in np.arange(-rx, rx + 1e-4, step):
            for v in np.arange(-rz, rz + 1e-4, step):
                r2 = (u / max(1e-4, rx)) ** 2 + (v / max(1e-4, rz)) ** 2
                if r2 > 1.0 or self.rng.random() > density * (1.0 - 0.35 * r2):
                    continue
                x = cx + u * ca - v * sa + self.rng.normal(0, 0.015)
                z = cz + u * sa + v * ca + self.rng.normal(0, 0.015)
                self.dot(x, z, rad=step * 0.20 * (1.0 - 0.25 * r2), mat=mat, layer='02_Halftone_Patterns')

    def hatch_box(self, x0, z0, x1, z1, step=0.15, mat='ink_soft', r=0.010, angle_deg=45.0, layer='02_Halftone_Patterns'):
        """Crisp hand-drawn diagonal pen hatching inside a rectangle."""
        w, h = x1 - x0, z1 - z0
        if w <= 0.02 or h <= 0.02:
            return
        slope = math.tan(math.radians(angle_deg))
        span = w + abs(h / max(0.2, slope))
        for off in np.arange(-abs(h / max(0.2, slope)), span, step):
            xa, za = x0 + off, z0
            xb, zb = x0 + off + h / slope, z1
            # Clip segment against [x0, x1]
            t0, t1 = 0.0, 1.0
            dx = xb - xa
            if abs(dx) > 1e-6:
                for lim, sign in ((x0, 1), (x1, -1)):
                    val_a = sign * (xa - lim)
                    val_b = sign * (xb - lim)
                    if val_a < 0 and val_b < 0:
                        t0, t1 = 1.0, 0.0
                        break
                    if val_a < 0:
                        t0 = max(t0, -val_a / (val_b - val_a))
                    elif val_b < 0:
                        t1 = min(t1, val_a / (val_a - val_b))
            if t1 - t0 > 0.05:
                p0 = (xa + dx * t0, za + (zb - za) * t0)
                p1 = (xa + dx * t1, za + (zb - za) * t1)
                self.line(seg_pts(p0, p1, 4), mat, r=r, amp=self.boil * 0.4, layer=layer)

    # -------- Restrained Image 2 Intimate Accent Primitives (ONLY on 05_Violet_Intimacy_Ref2!) --------
    def violet_star(self, cx, cz, r_outer, points=4, rot=0.0, filled=True, wash=True):
        """Image 2 delicate hand-drawn concave star with optional powdery lavender glow."""
        r_in = r_outer * (0.42 if points >= 6 else 0.28)
        pts = concave_star_pts(cx, cz, r_outer, r_in, points=points, rot=rot, n_edge=4)
        if wash:
            self.add('05_Violet_Intimacy_Ref2', self.wob(pts, self.boil * 0.5),
                     'lavender_wsh' if points >= 6 else 'violet_ink', r=0.004, fill=True)
        if filled and points == 4:
            self.add('05_Violet_Intimacy_Ref2', self.wob(pts, self.boil * 0.4), 'violet_ink', r=0.004, fill=True)
        ov = np.r_[pts, pts[:2]]
        self.line(ov, 'violet_ink', r=0.014 if points >= 6 else 0.011,
                  amp=self.boil * 0.45, layer='05_Violet_Intimacy_Ref2')

    def violet_tendril(self, p0, p1, bow=0.22, forks=1, r=0.015):
        """Image 2 nervous variable-pressure violet-indigo organic botanical/nerve ink branch."""
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
        dv = p1 - p0
        ln = np.linalg.norm(dv)
        if ln < 0.05:
            return
        nrm = np.array([-dv[1], dv[0]]) / ln
        s1 = self.rng.uniform(-bow, bow) * ln
        s2 = self.rng.uniform(-bow, bow) * ln
        c1 = p0 + dv * 0.33 + nrm * s1
        c2 = p0 + dv * 0.67 + nrm * s2
        curve = bez_pts(p0, c1, c2, p1, n=16)
        self.line(curve, 'violet_ink', r=r, amp=self.boil * 0.75, taper=True, layer='05_Violet_Intimacy_Ref2')
        if forks > 0:
            for k in range(forks):
                idx = int(len(curve) * self.rng.uniform(0.35, 0.75))
                anchor = curve[idx]
                ang = math.atan2(dv[1], dv[0]) + (1 if k % 2 == 0 else -1) * self.rng.uniform(0.4, 0.95)
                tip = anchor + np.array([math.cos(ang), math.sin(ang)]) * ln * self.rng.uniform(0.22, 0.42)
                self.violet_tendril(anchor, tip, bow=bow * 0.8, forks=forks - 1, r=r * 0.72)

    def lavender_wash(self, pts, ink_outline=False):
        """Image 2 whisper-soft powdery lavender wash (sparingly used on emotional focal silhouettes)."""
        pw = self.wob(pts, self.boil * 0.7)
        self.add('05_Violet_Intimacy_Ref2', pw, 'lavender_wsh', r=0.004, fill=True)
        if ink_outline:
            ov = np.r_[pw, pw[:3]]
            self.line(ov, 'violet_ink', r=0.017, amp=self.boil * 0.55, layer='05_Violet_Intimacy_Ref2')

    # -------- Freehand Vector Hand-Lettering inside Grease Pencil --------
    def text(self, s, x, z, size=0.22, mat='ink', align='left', r=None, jitter=0.0, layer='04_Freehand_Ink'):
        """Crisp hand-lettered ink text using single-stroke cartographic glyphs."""
        s_up = str(s).upper()
        adv = size * 0.80
        total_w = len(s_up) * adv
        if align == 'center':
            x0 = x - total_w * 0.5
        elif align == 'right':
            x0 = x - total_w
        else:
            x0 = x
        rad = r if r is not None else max(0.008, size * 0.068)
        cx = x0
        for idx, ch in enumerate(s_up):
            strokes = GLYPHS.get(ch)
            jy = (((idx * 7 + len(s_up) * 3) % 5) - 2) * jitter * size if jitter > 0 else 0.0
            if strokes:
                for st in strokes:
                    pts = [(cx + u * size, z + jy + v * size) for u, v in st]
                    # Subdivide short segments slightly so boil looks hand-inked
                    if len(pts) == 2:
                        pts = seg_pts(pts[0], pts[1], 4)
                    self.line(pts, mat=mat, r=rad, amp=min(self.boil * 0.38, size * 0.03),
                              taper=False, layer=layer)
            cx += adv

    # -------- Period Hand-Inked Dialog Window & Anatomical Props --------
    def win_card(self, x, z_top, w, h, title, body_mat='paper_cream', title_mat='win_title', shadow=True, base_layer='03_Paper_Cutouts'):
        """Hand-inked Win9x / archival specification dialog card (base on 00_Paper_Cards so washes multiply onto it!)."""
        z0, z1 = z_top - h, z_top
        if shadow:
            sh = rrect_pts(x + 0.14, z0 - 0.14, x + w + 0.14, z1 - 0.14, 0.04, n=3)
            self.wash(sh, 'wash_smoke', amp=self.boil * 0.5)
        # Outer bevel grey card
        self.cutout(rrect_pts(x, z0, x + w, z1, 0.03, n=3), fill_mat='win_grey', ink_mat='ink', r=0.020, layer=base_layer)
        # Title bar
        th = min(0.36, h * 0.22)
        self.cutout(rrect_pts(x + 0.06, z1 - th - 0.06, x + w - 0.06, z1 - 0.06, 0.02, n=2),
                    fill_mat=title_mat, ink_mat='ink', r=0.013, layer=base_layer)
        self.text(title, x + 0.16, z1 - th * 0.72 - 0.06, size=th * 0.44, mat='paper_pure', r=0.012)
        # Close [X] box
        xb = x + w - th - 0.04
        self.cutout(rrect_pts(xb, z1 - th - 0.03, x + w - 0.10, z1 - 0.09, 0.01, n=2),
                    fill_mat='win_grey', ink_mat='ink', r=0.011, layer=base_layer)
        self.text('X', xb + th * 0.18, z1 - th * 0.72 - 0.05, size=th * 0.36, mat='ink', r=0.010)
        # Inner body paper sheet
        bx0, bz0, bx1, bz1 = x + 0.10, z0 + 0.10, x + w - 0.10, z1 - th - 0.12
        self.cutout(rrect_pts(bx0, bz0, bx1, bz1, 0.02, n=2), fill_mat=body_mat, ink_mat='ink_soft', r=0.012, layer=base_layer)
        return (bx0, bz0, bx1 - bx0, bz1 - bz0)

    def pointer_arrow(self, x, z, sc=0.35):
        """Hand-drawn period mouse pointer arrow."""
        pts = np.array([
            (0.0, 0.0), (0.0, -1.0), (0.26, -0.76), (0.44, -1.16),
            (0.58, -1.10), (0.40, -0.70), (0.72, -0.70),
        ], float) * sc
        pts[:, 0] += x
        pts[:, 1] += z
        self.cutout(pts, fill_mat='paper_pure', ink_mat='ink', r=0.016, amp=0.004)

    def cursor_slot(self, x, z, s=0.16, on=True, dark_bg=False):
        """Blinking cursor slot (one clock across the album)."""
        pts = rrect_pts(x - s * 0.38, z - s, x + s * 0.38, z + s, 0.02, n=2)
        if on:
            if dark_bg:
                self.wash(ellipse_pts(x, z, s * 1.4, s * 1.8, 16), 'wash_ochre', amp=0.008)
            self.cutout(pts, fill_mat='paper_pure' if dark_bg else 'ink', ink_mat='ink' if not dark_bg else 'gold_bright', r=0.014)
        else:
            self.line(np.r_[pts, pts[:1]], 'ink_soft', r=0.010, amp=0.004)

    def robot_hand(self, x, z, sc, close=0.0, beads=0, violet_aura=False, tilt_deg=22.0):
        """Sculpted anatomical hand-drawn robot hand (angled gracefully from lower-right) with 27 tactile bone beads."""
        ang = math.radians(tilt_deg)
        ca, sa = math.cos(ang), math.sin(ang)
        T = lambda lx, lz: (x + lx * ca - lz * sa, z + lx * sa + lz * ca)
        TP = lambda arr: np.array([T(px, pz) for px, pz in arr], float)

        if violet_aura:
            self.lavender_wash(organic_blob(x - sc * 0.15, z + sc * 0.12, sc * 0.62, sc * 0.68, self.rng, n=24, rough=0.15))

        # Tapered forearm & ribbed accordion wrist conduit
        arm = TP([(-sc * 0.15, -sc * 1.45), (sc * 0.17, -sc * 1.45), (sc * 0.14, -sc * 0.48), (-sc * 0.14, -sc * 0.48)])
        self.cutout(arm, fill_mat='paper_tag', ink_mat='ink', r=0.020)
        for kz in np.linspace(-1.35, -0.56, 7):
            self.line(TP([(-sc * 0.14, sc * kz), (sc * 0.14, sc * (kz + 0.04))]), 'ink_soft', r=0.012, amp=0.006)
        # Brass-ochre wrist collar ring
        collar = TP(rrect_pts(-sc * 0.21, -sc * 0.56, sc * 0.21, -sc * 0.42, 0.04, 3))
        self.cutout(collar, fill_mat='gold_bright', ink_mat='ink', r=0.018)

        # Sculpted anatomical trapezoid palm (narrower at wrist, gracefully bowed across knuckles)
        palm_local = np.array([
            (-sc * 0.24, -sc * 0.44), (sc * 0.24, -sc * 0.44),
            (sc * 0.36, -sc * 0.12), (sc * 0.34, sc * 0.10),
            (sc * 0.12, sc * 0.16), (-sc * 0.14, sc * 0.15),
            (-sc * 0.34, sc * 0.06), (-sc * 0.32, -sc * 0.20),
        ])
        self.cutout(TP(palm_local), fill_mat='wood_chair', ink_mat='ink', r=0.022)
        # Hand-drawn anatomical cross-hatch shading along lower-right flank of palm
        for kh in range(6):
            u = kh / 5.0
            self.line(TP([(sc * (0.08 + u * 0.22), -sc * (0.38 - u * 0.08)),
                          (sc * (0.16 + u * 0.16), -sc * (0.04 - u * 0.04))]), 'ink_sepia', r=0.010, amp=0.005)
        # Subtle crimson muscle/tendon guide curves radiating from wrist to knuckles
        for kx in (-0.22, -0.07, 0.08, 0.22):
            self.line(TP(bez_pts((kx * sc * 0.55, -sc * 0.40), (kx * sc * 0.8, -sc * 0.20),
                                 (kx * sc, -sc * 0.02), (kx * sc, sc * 0.10), 8)),
                      'ink_verm', r=0.011, amp=0.005)

        # 4 fingers x 6 beads = 24, thumb x 3 beads = 27
        b_idx = 0
        def draw_finger(fx, fz, flen, ang0, nseg):
            nonlocal b_idx
            lx, lz, a = fx * sc, fz * sc, ang0
            for _ in range(nseg):
                seg_l = flen * sc / nseg
                nx = lx + math.sin(a) * seg_l
                nz = lz + math.cos(a) * seg_l
                p0, p1 = T(lx, lz), T(nx, nz)
                self.line(seg_pts(p0, p1, 5), 'ink', r=0.024, amp=0.007)
                self.line(seg_pts((p0[0] + 0.025, p0[1]), (p1[0] + 0.025, p1[1]), 4), 'ink_verm', r=0.008, amp=0.004)
                lit = b_idx < beads
                b_idx += 1
                self.cutout(ellipse_pts(p0[0], p0[1], sc * 0.042, sc * 0.042, 10),
                            fill_mat='gold_bright' if lit else 'paper_cream',
                            ink_mat='ink_verm' if lit else 'ink', r=0.012)
                if lit and violet_aura and b_idx % 5 == 0:
                    self.violet_star(p0[0], p0[1], sc * 0.085, points=4, rot=0.25)
                lx, lz = nx, nz
                a -= close * 0.56
            lit = b_idx < beads
            b_idx += 1
            pt = T(lx, lz)
            self.cutout(ellipse_pts(pt[0], pt[1], sc * 0.044, sc * 0.044, 10),
                        fill_mat='gold_bright' if lit else 'paper_cream',
                        ink_mat='ink_verm' if lit else 'ink', r=0.012)

        for k, (fx, fz, flen) in enumerate(((-0.26, 0.08, 0.54), (-0.09, 0.14, 0.64), (0.09, 0.13, 0.60), (0.26, 0.07, 0.48))):
            draw_finger(fx, fz, flen, (k - 1.5) * 0.09 - close * 0.16, 5)
        draw_finger(-0.32, -0.10, 0.38, -1.05 + close * 0.70, 2)

    def cuff_hand(self, x, z, sc=1.0, flip=False):
        """Hand-drawn uniformed human hand in navy sleeve with gold braid."""
        sgn = -1.0 if flip else 1.0
        # Hand silhouette
        pts = np.array([
            (0.0, 0.02), (-0.05, 0.14), (0.08, 0.17), (0.36, 0.24),
            (0.56, 0.20), (0.56, -0.18), (0.30, -0.24), (0.10, -0.10),
        ], float) * sc
        pts[:, 0] = x + pts[:, 0] * sgn
        pts[:, 1] = z + pts[:, 1]
        self.cutout(pts, fill_mat='cuff_skin', ink_mat='ink', r=0.020)
        # Uniform cuff sleeve extending to frame edge
        sx0 = x + 0.52 * sc * sgn
        sx1 = x + 6.5 * sgn
        slv = np.array([(sx0, z + 0.25 * sc), (sx1, z + 0.30 * sc), (sx1, z - 0.32 * sc), (sx0, z - 0.25 * sc)])
        self.cutout(slv, fill_mat='cuff_sleeve', ink_mat='ink', r=0.022)
        # Gold officer braid stripes
        for k in range(5):
            bx = sx0 + (0.14 + k * 0.09) * sc * sgn
            self.line(seg_pts((bx, z - 0.24 * sc), (bx + 0.04 * sc * sgn, z + 0.24 * sc), 5),
                      'gold_bright', r=0.017, amp=0.005)

    def handcuffs(self, x, z, sc=0.36):
        """Pair of hand-inked steel handcuffs lying on the table (Lights On)."""
        for dx, rot in ((-sc * 0.56, -0.22), (sc * 0.56, 0.26)):
            ring = ellipse_pts(0, 0, sc * 0.42, sc * 0.30, 20)
            ca, sa = math.cos(rot), math.sin(rot)
            rr = np.c_[x + dx + ring[:, 0] * ca - ring[:, 1] * sa, z + ring[:, 0] * sa + ring[:, 1] * ca]
            self.line(np.r_[rr, rr[:2]], 'steel_dk', r=sc * 0.14, amp=0.005, taper=False)
            self.line(np.r_[rr, rr[:2]], 'ink', r=0.014, amp=0.005, taper=False)
        for k in (-1, 0, 1):
            lk = ellipse_pts(x + k * sc * 0.13, z, sc * 0.08, sc * 0.05, 10)
            self.line(np.r_[lk, lk[:1]], 'ink', r=0.014, amp=0.003)

    def crayon_smiley(self, cx, cz, r=0.35):
        """Floor 7 (bar 48, 4 exact frames): Track I child's crayon smiley with red eyes."""
        self.cutout(ellipse_pts(cx, cz, r, r, 24), fill_mat='paper_cream', ink_mat='ink_gold', r=0.028)
        self.dot(cx - r * 0.32, cz + r * 0.22, rad=r * 0.14, mat='ink_verm')
        self.dot(cx + r * 0.32, cz + r * 0.22, rad=r * 0.14, mat='ink_verm')
        a = np.linspace(-2.5, -0.6, 14)
        self.line(np.c_[cx + r * 0.52 * np.cos(a), cz + r * 0.05 + r * 0.46 * np.sin(a)], 'ink_gold', r=0.026)

    def her_column(self, x, z_bot, h, t, words, glow=1.0, sparse_violet=True):
        """Her rotating vertical column of words — anchored in cartographic ink with sparing Image 2 violet grace."""
        n = len(words)
        if n == 0:
            return
        step = h / max(1, n)
        # Soft whisper-lavender vertical aura (Image 2 accent!)
        if sparse_violet:
            aura = organic_blob(x, z_bot + h * 0.5, step * 1.45, h * 0.56, self.rng, n=22, rough=0.14)
            self.lavender_wash(aura)
            # 2-3 tiny delicate 4-point violet sparkles hovering near Her
            for k in range(3):
                sx = x + math.sin(t * 0.8 + k * 2.1) * step * 1.25
                sz = z_bot + h * (0.22 + k * 0.30) + math.cos(t * 0.6 + k) * 0.12
                self.violet_star(sx, sz, 0.09 + 0.04 * glow, points=4, rot=t * 0.2 + k)
        for k, w in enumerate(words):
            sz_y = z_bot + h - (k + 0.7) * step
            # Slow cylinder orbit phase
            ang = t * 0.42 + k * 0.55
            dx = math.sin(ang) * step * 0.55
            front = math.cos(ang) > -0.15
            mat = 'violet_ink' if (sparse_violet and front) else ('ink_verm' if front else 'ink_soft')
            layer = '05_Violet_Intimacy_Ref2' if (sparse_violet and front) else '04_Freehand_Ink'
            self.text(w[:9], x + dx, sz_y, size=min(0.24, step * 0.64), mat=mat, align='center',
                      r=0.015 if front else 0.009, layer=layer)
