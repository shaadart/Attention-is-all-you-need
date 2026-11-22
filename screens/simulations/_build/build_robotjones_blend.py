"""Build the complete, self-contained Robot Jones (2002 / 1970s-80s retro educational animation)
Blender 5.2 file copying all 15 scenes / 10 simulations of 2/Simulations on the exact v8 clock
and real GPT-2 small data, packed with rich mid-century & 1970s geometric patterns.

Style DNA (Whatever Happened to... Robot Jones? / Greg Miller / Schoolhouse Rock):
  - Bold, sketchy, wobbly felt-tip marker outlines with broken/overshooting double strokes
  - Authentic off-register print color shifts (flat cel fills slightly offset from black ink)
  - Muted 1970s-80s vintage print & textbook palette: avocado olive, harvest mustard,
    burnt tangerine, brick red, faded teal, dusty grape-plum, warm aged newsprint cream
  - 7 packed 1280x720 retro geometric pattern plates (mid-century starburst wallpaper,
    groovy 70s chevron zig-zags, Op-Art mod concentric petal tiles, schoolhouse diamond argyle,
    70s stylized mod-floral medallions, junior-high cinderblock/locker tile, filmstrip leader)
  - Lively traditional-cel Grease Pencil line boil on 2s + boxy vintage CRT robot styling

Run:
  blender -b --factory-startup --python-exit-code 1 --python 2/Simulations/_build/build_robotjones_blend.py -- --preview
"""
import math
import os
import sys
import time
import bpy
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import carto_plates as CP
import build_cartographic_blend as CB
from carto_plates import (
    CartoSheet, LAYER_NAMES, FPS, PRE_SEC,
    bez_pts, clamp, ease_inout, ease_out, ellipse_pts,
    hex_rgb, lerp, lin_rgba, organic_blob, rrect_pts, seg_pts,
    _fbm, _halftone_dots, _mix_col, _paper_tooth,
)

OUT_BLEND = os.path.join(CP.REPO, 'Models', 'Track2_RobotJones_Simulations.blend')
PREVIEW_DIR = os.path.join(CP.SIM_DIR, 'render', 'robotjones')
STAGE_W, STAGE_H = CB.STAGE_W, CB.STAGE_H

# ------------------------------------------------------------------ Authentic 1970s-80s Robot Jones Palette
# Muted earth tones, aged print ink, flat cel pigments (same key names as carto_plates.PAL)
RJ_PAL = {
    # Bold sketchy felt-tip marker & print inks
    'ink':          ('#1C1715', 1.00),   # chunky warm black-brown felt-tip marker
    'ink_soft':     ('#534B44', 0.90),   # faded textbook graphite
    'ink_navy':     ('#27374D', 0.98),   # vintage blueprint indigo
    'ink_teal':     ('#255E5E', 0.98),   # 70s chalkboard/locker teal
    'ink_emerald':  ('#4B6B35', 0.98),   # deep avocado-olive marker
    'ink_grid':     ('#5C877E', 0.78),   # faded drafting teal line
    'ink_cyan':     ('#357C87', 0.95),   # retro cyan-teal print ink
    'ink_verm':     ('#BE3828', 0.98),   # dull brick / cherry-rust red
    'ink_orange':   ('#D45F24', 0.98),   # burnt tangerine marker
    'ink_sepia':    ('#684627', 0.95),   # warm walnut-rust ink
    'ink_gold':     ('#C98D26', 0.98),   # harvest mustard-ochre ink

    # Flat cel / screen-print fills (drawn on 01_Cel_Flat_Fills REGULAR @ 0.84 with off-register shift!)
    'wash_sage':    ('#9CB062', 0.92),   # classic 70s avocado green cel
    'wash_emerald': ('#718D48', 0.92),   # deeper olive-avocado
    'wash_ochre':   ('#E5B243', 0.94),   # harvest mustard gold
    'wash_taupe':   ('#C9B288', 0.92),   # warm textbook khaki-tan
    'wash_coral':   ('#DF7C5B', 0.92),   # faded retro salmon-coral
    'wash_tanger':  ('#DC652B', 0.95),   # burnt 70s tangerine
    'wash_verm':    ('#C33E2E', 0.95),   # vintage brick red
    'wash_cyan':    ('#63A3A0', 0.92),   # faded mid-century turquoise
    'wash_pond':    ('#3D8E95', 0.96),   # deeper mod teal
    'wash_sepia':   ('#B88D54', 0.90),   # faded cardboard tan
    'wash_smoke':   ('#7E776F', 0.72),   # warm projector-dust grey
    'wash_soot':    ('#48403A', 0.82),   # charred filmstrip umber

    # Opaque foreground cel cutouts (03_Cel_Foreground)
    'paper_cream':  ('#F1E8CE', 1.00),   # aged newsprint cream
    'paper_pure':   ('#FAF4E2', 1.00),   # bright cream highlight / eye sclera
    'paper_tag':    ('#E4D5AE', 1.00),   # manila textbook card
    'win_grey':     ('#BFC2B3', 1.00),   # retro beige-olive computer chrome
    'win_dark':     ('#767A6E', 1.00),   # shadowed chrome bevel
    'win_title':    ('#2E5F69', 1.00),   # retro teal computer title bar
    'fluoro_wall':  ('#C8CCB7', 1.00),   # junior-high hallway olive-beige
    'fluoro_floor': ('#A7AC98', 1.00),   # linoleum floor olive-grey
    'steel':        ('#8F948C', 1.00),   # Robot Jones brushed-tin grey body
    'steel_dk':     ('#545954', 1.00),   # dark metallic trim / lockers
    'wood_chair':   ('#C99A5B', 1.00),   # 70s classroom plywood / desk
    'cuff_sleeve':  ('#354A5F', 1.00),   # faded navy-slate sleeve
    'cuff_skin':    ('#D6A67E', 1.00),   # retro cartoon peach-tan skin
    'gold_bright':  ('#F2C84B', 1.00),   # glowing retro indicator bulb gold
    'verm_solid':   ('#C5392A', 1.00),   # brick red badge / mine / flag
    'black_ink':    ('#141211', 1.00),   # warm filmstrip black
    'cyan_bright':  ('#5EB8B4', 1.00),   # bright retro turquoise accent

    # Atomic starbursts & 70s grape-plum accents (05_Atomic_Starbursts)
    'violet_ink':   ('#6B4478', 0.98),   # 70s dusty grape-plum marker
    'violet_deep':  ('#4B2B57', 1.00),   # deep aubergine ink
    'lavender_wsh': ('#C9B2CE', 0.78),   # muted vintage lilac cel wash
    'lavender_hi':  ('#DFCEE3', 0.68),   # soft pale plum highlight
}


# ------------------------------------------------------------------ 7 Packed 1970s-80s Robot Jones Pattern Plates
def _draw_starburst(draw, cx, cy, r_out, r_in, pts, fill, outline=None):
    poly = []
    for k in range(pts * 2):
        a = k * math.pi / pts - math.pi / 2.0
        r = r_out if k % 2 == 0 else r_in
        poly.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    draw.polygon(poly, fill=fill, outline=outline)


def generate_rj_plates(w=1280, h=720):
    """Generate 7 rich 1970s/80s Robot Jones retro geometric pattern plates (linear RGBA float32)."""
    plates = {}
    rng = np.random.default_rng(2002)
    tooth = _paper_tooth(h, w, rng)[..., None]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    vign = np.clip(1.0 - 0.08 * (((xx - w * 0.5) / (w * 0.58)) ** 2 + ((yy - h * 0.5) / (h * 0.58)) ** 2),
                   0.86, 1.02)[..., None]
    # Aged newsprint mottle shared across vintage print plates
    mottle = (_fbm(h, w, [(140, 0.6, 12), (45, 0.4, 4)], np.random.default_rng(77)) - 0.5) * 0.09

    # ---- PLATE A: Mid-Century Starburst & Diamond Wallpaper + Hallway Stripe (Boot, Intro, Pre-Chorus)
    im = Image.new('RGB', (w, h), (239, 229, 198))  # warm aged newsprint cream
    d = ImageDraw.Draw(im, 'RGBA')
    # Subtle repeating avocado & mustard diagonal diamond lattice + off-register atomic starbursts
    tile = 96
    for row in range(-1, h // tile + 2):
        for col in range(-1, w // tile + 2):
            cx = col * tile + (tile // 2 if row % 2 else 0)
            cy = row * tile
            # Offset soft avocado diamond (misregistered!)
            pts_f = [(cx + 4, cy - 26 + 3), (cx + 26 + 4, cy + 3), (cx + 4, cy + 26 + 3), (cx - 26 + 4, cy + 3)]
            d.polygon(pts_f, fill=(163, 181, 108, 72))
            pts_o = [(cx, cy - 26), (cx + 26, cy), (cx, cy + 26), (cx - 26, cy)]
            d.polygon(pts_o, outline=(85, 114, 72, 95))
            # Alternating tiny mustard 4-pt mid-century starburst between diamonds
            _draw_starburst(d, cx + tile // 2, cy, 13, 3.5, 4, fill=(224, 172, 58, 125))
            d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(214, 104, 52, 85))
    # Subtle retro 70s twin horizontal wainscot stripes near bottom/top edges
    d.rectangle([0, h - 54, w, h - 42], fill=(125, 148, 77, 85))
    d.rectangle([0, h - 38, w, h - 34], fill=(212, 95, 36, 95))
    arr = np.asarray(im, dtype=np.float32) * (1.0 + mottle[..., None]) * tooth * vign
    plates['plate_A_airport'] = arr

    # ---- PLATE B: Groovy 1970s Mustard & Burnt-Tangerine Chevron Zig-Zag Wallpaper (Shatter, Furnace)
    im = Image.new('RGB', (w, h), (236, 194, 96))  # harvest mustard base
    d = ImageDraw.Draw(im, 'RGBA')
    step_x, step_y = 64, 54
    palette_bands = [
        (243, 229, 191, 160),  # warm cream
        (220, 115, 48, 115),   # burnt tangerine
        (165, 178, 98, 105),   # avocado olive
        (232, 180, 68, 130),   # golden mustard
    ]
    for ri, y0 in enumerate(range(-step_y, h + step_y * 2, step_y)):
        col_f = palette_bands[ri % len(palette_bands)]
        poly = []
        for xi in range(-1, w // step_x + 3):
            x = xi * step_x
            y = y0 + (22 if xi % 2 == 0 else -22)
            poly.append((x, y))
        poly_bot = [(x, y + step_y * 0.62) for x, y in reversed(poly)]
        d.polygon(poly + poly_bot, fill=col_f)
        # Sketchy off-register dark-brown chevron accent line
        d.line([(x + 3, y - 2) for x, y in poly], fill=(92, 62, 34, 72), width=2)
    arr = np.asarray(im, dtype=np.float32)
    # Soft vintage halftone grain over chevrons so foreground text stays super legible
    dots = _halftone_dots(h, w, pitch=7.5, angle_deg=45.0, density_map=np.full((h, w), 0.34, np.float32))
    arr = _mix_col(arr, '#9C6226', dots * 0.12)
    # Gently lighten middle third so Shatter tokens & Furnace lens pop
    mid_lift = np.exp(-(((xx - w * 0.5) / (w * 0.44)) ** 2 + ((yy - h * 0.5) / (h * 0.44)) ** 2))
    arr = _mix_col(arr, '#F5E7C2', mid_lift * 0.28) * tooth * vign
    plates['plate_B_plateaux'] = arr

    # ---- PLATE C: 1970s Op-Art Mod Concentric Circles & Overlapping Scale Pattern (Chorus 1, Burst)
    im = Image.new('RGB', (w, h), (242, 232, 206))  # warm cream
    d = ImageDraw.Draw(im, 'RGBA')
    rad_c = 64
    cols_mod = [
        (218, 104, 52, 95),   # tangerine
        (82, 146, 140, 90),   # faded teal
        (228, 178, 66, 95),   # mustard
        (194, 68, 56, 85),    # brick red
    ]
    for row in range(-1, h // rad_c + 2):
        for col in range(-1, w // rad_c + 2):
            cx = col * rad_c * 2 + (rad_c if row % 2 else 0)
            cy = row * rad_c
            c_idx = (row + col) % len(cols_mod)
            # Concentric mod scalloped arcs with off-register print fill!
            for r_sub, alpha_k in ((rad_c, 0.8), (rad_c * 0.68, 0.6), (rad_c * 0.36, 0.9)):
                cf = cols_mod[(c_idx + int(r_sub)) % len(cols_mod)]
                d.ellipse([cx - r_sub + 4, cy - r_sub + 3, cx + r_sub + 4, cy + r_sub + 3],
                          fill=(cf[0], cf[1], cf[2], int(cf[3] * alpha_k)))
                d.ellipse([cx - r_sub, cy - r_sub, cx + r_sub, cy + r_sub],
                          outline=(56, 48, 44, 78), width=2)
    arr = np.asarray(im, dtype=np.float32)
    # Vintage comic/textbook Benday dot overlay
    dots_c = _halftone_dots(h, w, pitch=6.8, angle_deg=30.0, density_map=np.full((h, w), 0.36, np.float32))
    arr = _mix_col(arr, '#C85634', dots_c * 0.16)
    center_soft = np.exp(-(((xx - w * 0.5) / (w * 0.42)) ** 2 + ((yy - h * 0.5) / (h * 0.46)) ** 2))
    arr = _mix_col(arr, '#F5ECD4', center_soft * 0.32) * tooth * vign
    plates['plate_C_radiance'] = arr

    # ---- PLATE D: Schoolhouse Atomic Argyle / Diamond-Check Drafting Pattern (Constellation, Softmax, Chorus 2, Slide)
    im = Image.new('RGB', (w, h), (223, 227, 200))  # muted vintage sage-cream
    d = ImageDraw.Draw(im, 'RGBA')
    dx, dy = 88, 76
    for row in range(-1, h // dy + 2):
        for col in range(-1, w // dx + 2):
            cx = col * dx + (dx // 2 if row % 2 else 0)
            cy = row * dy
            # Alternating teal and harvest-ochre argyle diamonds
            fill_d = (86, 142, 138, 72) if (row + col) % 2 == 0 else (222, 174, 68, 72)
            d.polygon([(cx + 3, cy - dy // 2 + 3), (cx + dx // 2 + 3, cy + 3),
                       (cx + 3, cy + dy // 2 + 3), (cx - dx // 2 + 3, cy + 3)], fill=fill_d)
            # Crisp crossing argyle dashed stitch lines
            d.line([(cx - dx // 2, cy - dy // 2), (cx + dx // 2, cy + dy // 2)], fill=(45, 76, 78, 62), width=1)
            d.line([(cx + dx // 2, cy - dy // 2), (cx - dx // 2, cy + dy // 2)], fill=(45, 76, 78, 62), width=1)
            if (row + col) % 3 == 0:
                _draw_starburst(d, cx, cy, 10, 3, 6, fill=(192, 66, 48, 82))
    arr = np.asarray(im, dtype=np.float32) * (1.0 + mottle[..., None]) * tooth * vign
    plates['plate_D_onland'] = arr

    # ---- PLATE E: 1970s Groovy Retro Mod-Floral & Starburst Medallion Wallpaper (The Reach, The Lift)
    im = Image.new('RGB', (w, h), (242, 233, 206))  # warm cream
    d = ImageDraw.Draw(im, 'RGBA')
    sp = 112
    for row in range(-1, h // sp + 2):
        for col in range(-1, w // sp + 2):
            cx = col * sp + (sp // 2 if row % 2 else 0)
            cy = row * sp
            # 6-petal groovy 70s mod flower medallion (muted grape-plum + mustard center + avocado leaves)
            petal_col = (162, 126, 168, 76) if (row + col) % 2 == 0 else (226, 174, 68, 76)
            for k in range(6):
                a = k * math.pi / 3.0 + 0.2
                px, py = cx + math.cos(a) * 19, cy + math.sin(a) * 19
                d.ellipse([px - 11 + 3, py - 11 + 2, px + 11 + 3, py + 11 + 2], fill=petal_col)
                d.ellipse([px - 11, py - 11, px + 11, py + 11], outline=(76, 52, 78, 64), width=1)
            d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(226, 176, 58, 120), outline=(52, 40, 36, 75))
            # Tiny avocado mod leaf accent
            d.ellipse([cx + 38, cy - 6, cx + 56, cy + 6], fill=(134, 158, 82, 85))
    arr = np.asarray(im, dtype=np.float32) * (1.0 + mottle[..., None]) * tooth * vign
    plates['plate_E_intimacy'] = arr

    # ---- PLATE F: Robot Jones Junior High Institutional Cinderblock & Hallway Tile (Calm Bar, Lights On)
    im = Image.new('RGB', (w, h), (202, 206, 184))  # institutional olive-grey classroom wall
    d = ImageDraw.Draw(im, 'RGBA')
    bw_c, bh_c = 72, 34
    for row in range(0, h // bh_c + 2):
        y = row * bh_c
        d.line([(0, y), (w, y)], fill=(96, 102, 88, 68), width=2)
        off = (bw_c // 2) if row % 2 else 0
        for col in range(-1, w // bw_c + 2):
            x = col * bw_c + off
            if (row * 7 + col * 13) % 11 == 0:
                d.rectangle([x + 2, y + 2, x + bw_c - 2, y + bh_c - 2], fill=(184, 190, 166, 90))
            d.line([(x, y), (x, y + bh_c)], fill=(96, 102, 88, 56), width=2)
    # Classic 70s school hallway olive/mustard stripe molding across mid-wall
    d.rectangle([0, int(h * 0.62), w, int(h * 0.65)], fill=(122, 140, 86, 92))
    d.rectangle([0, int(h * 0.65), w, int(h * 0.66)], fill=(214, 164, 54, 110))
    arr = np.asarray(im, dtype=np.float32) * (0.95 + 0.05 * tooth)
    plates['plate_F_fluoro'] = arr

    # ---- PLATE G: 1970s Educational Filmstrip Leader / Dark Slate Chalkboard (Lights Out, Air, Cut)
    im = Image.new('RGB', (w, h), (24, 28, 32))
    d = ImageDraw.Draw(im, 'RGBA')
    # Faint filmstrip sprocket holes along left & right edges + chalky frame borders
    for sy in range(18, h, 46):
        d.rounded_rectangle([14, sy, 36, sy + 24], radius=4, outline=(120, 128, 122, 65), width=2)
        d.rounded_rectangle([w - 36, sy, w - 14, sy + 24], radius=4, outline=(120, 128, 122, 65), width=2)
    arr = np.asarray(im, dtype=np.float32)
    chalk = _fbm(h, w, [(90, 0.6, 12), (26, 0.4, 3)], np.random.default_rng(707))
    arr = _mix_col(arr, '#2C383B', chalk * 0.28) * (0.92 + 0.14 * tooth)
    plates['plate_G_mezzotint'] = arr

    out = {}
    for k, arr in plates.items():
        srgb = np.clip(arr / 255.0, 0.0, 1.0)
        lin = np.where(srgb <= 0.04045, srgb / 12.92, ((srgb + 0.055) / 1.055) ** 2.4)
        rgba = np.concatenate([lin, np.ones((h, w, 1), dtype=np.float32)], axis=-1)
        out[k] = np.ascontiguousarray(rgba[::-1])
    return out


# ------------------------------------------------------------------ Robot Jones Sketchy Off-Register GP Sheet
class RobotJonesSheet(CartoSheet):
    """Transforms every simulation primitive into authentic Robot Jones felt-tip ink,
    off-register flat cel color blocks, and groovy 1970s/80s geometric patterns!"""

    OFF_REG = np.array([0.048, -0.040], dtype=float)  # signature cheap-print color shift!

    def __init__(self, seed, boil=0.024):
        super().__init__(seed, boil=boil)

    def _marker_r(self, r):
        return max(0.014, float(r) * 1.48)

    def _sketch_outline(self, pw, mat, r, layer='04_Freehand_Ink'):
        """Loose double-sketched Robot Jones felt-tip outline with playful corner overshoot."""
        ov = np.r_[pw, pw[:max(2, len(pw) // 7)]]
        mr = self._marker_r(r)
        self.add(layer, self.wob(ov, self.boil * 0.85), mat, r=mr, fill=False, taper=True)
        # Second lighter sketchy pass on prominent strokes (authentic hand-inked roughness!)
        if len(pw) >= 6 and mr >= 0.022:
            self.add(layer, self.wob(pw, self.boil * 1.25), mat, r=mr * 0.52, fill=False, taper=True)

    def wash(self, p, mat, amp=None, outline_mat=None, outline_r=0.016, layer='01_Watercolor_Washes'):
        """Off-register flat cel block + bold sketchy marker outline."""
        pw = self.wob(p, amp if amp is not None else self.boil * 1.1)
        # Shift flat color block slightly off-register from its ink outline!
        self.add(layer, pw + self.OFF_REG * 0.85, mat, r=0.004, fill=True)
        if outline_mat:
            self._sketch_outline(pw, outline_mat, outline_r)

    def cutout(self, p, fill_mat='paper_cream', ink_mat='ink', r=0.020, amp=None, layer='03_Paper_Cutouts'):
        """Off-register opaque cel fill + chunky hand-sketched marker outline."""
        pw = self.wob(p, amp if amp is not None else self.boil * 0.9)
        shift = self.OFF_REG if layer in ('03_Paper_Cutouts', '00_Paper_Cards') else np.zeros(2)
        self.add(layer, pw + shift, fill_mat, r=0.004, fill=True)
        if ink_mat:
            self._sketch_outline(pw, ink_mat, r)

    def line(self, p, mat='ink', r=0.020, amp=None, taper=True, layer='04_Freehand_Ink'):
        self.add(layer, self.wob(p, amp), mat, r=self._marker_r(r) * 0.88, fill=False, taper=taper)

    # ---- Replace cartographic patterns with GORGEOUS 1970s/80s Robot Jones Geometric Patterns! ----
    def river_branch(self, x0, z0, angle, length, depth=3, r0=0.032, mat='ink_emerald', halo_mat='wash_sage'):
        """Groovy 70s geometric ribbon zig-zag & mid-century atomic starburst vine!"""
        if depth <= 0 or length < 0.25:
            return
        n = max(6, int(length * 4.5))
        pts = []
        x, z, a = x0, z0, angle
        step = length / n
        for k in range(n + 1):
            # Playful angular zig-zag / stepped retro circuit-ribbon feel
            zig = 0.22 * (1 if k % 2 == 0 else -1)
            nx = -math.sin(a) * zig
            nz = math.cos(a) * zig
            pts.append((x + nx, z + nz))
            a += self.rng.normal(0.0, 0.16)
            x += math.cos(a) * step
            z += math.sin(a) * step
        arr = np.array(pts, float)
        # Off-register flat retro ribbon strip behind the zig-zag
        if halo_mat and depth >= 2:
            perp = np.array([-math.sin(angle), math.cos(angle)]) * 0.22
            poly = np.r_[arr, (arr[::-1] + perp)]
            self.wash(poly, halo_mat, amp=self.boil * 0.8)
        self.add('04_Freehand_Ink', self.wob(arr, self.boil * 0.9), 'ink', r=0.028 if depth >= 2 else 0.018, fill=False)
        # Retro mid-century polka dots & atomic starburst nodes along ribbon!
        mid_pt = arr[len(arr) // 2]
        self.atomic_starburst(mid_pt[0], mid_pt[1], 0.24 if depth >= 2 else 0.15,
                              mat='gold_bright' if depth % 2 == 0 else 'wash_tanger')
        if depth >= 2:
            tip = arr[-1]
            self.river_branch(tip[0], tip[1], a + self.rng.choice([-0.85, 0.85]),
                              length * 0.56, depth=depth - 1, r0=r0 * 0.7, mat=mat, halo_mat=None)

    def surveyor_track(self, pts, crosshatch=True, hatch_mat='ink_verm', track_mat='ink'):
        """1970s Robot Jones alternating checkerboard & bold zig-zag chevron band!"""
        pts = np.asarray(pts, float)
        if len(pts) < 2:
            return
        d = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
        total = d[-1]
        if total < 0.10:
            return
        def sample(s):
            s = clamp(s, 0.0, total)
            i = min(len(d) - 2, int(np.searchsorted(d, s, side='right') - 1))
            f = (s - d[i]) / max(1e-6, d[i + 1] - d[i])
            return pts[i] * (1 - f) + pts[i + 1] * f

        # Bold alternating retro checkerboard tiles along the curve!
        if crosshatch:
            s = 0.0
            bi = 0
            tile_l = 0.26
            while s < total - 0.08:
                p0, p1 = sample(s), sample(min(total, s + tile_l))
                dv = p1 - p0
                ln = np.linalg.norm(dv)
                if ln > 0.08:
                    u = dv / ln
                    nrm = np.array([-u[1], u[0]]) * 0.24
                    sq = np.array([p0, p1, p1 - nrm, p0 - nrm])
                    c_mat = 'verm_solid' if bi % 2 == 0 else 'gold_bright'
                    self.add('01_Watercolor_Washes', sq + self.OFF_REG * 0.7, c_mat, r=0.004, fill=True)
                    self.add('04_Freehand_Ink', np.r_[sq, sq[:1]], 'ink', r=0.017, fill=False)
                s += tile_l
                bi += 1

        # Thick sketchy felt-tip zig-zag wave riding along the top edge
        zz = []
        s = 0.0
        zi = 0
        while s <= total:
            p = sample(s)
            p_next = sample(min(total, s + 0.05))
            dv = p_next - p
            ln = max(1e-5, np.linalg.norm(dv))
            nrm = np.array([-dv[1], dv[0]]) / ln
            zz.append(p + nrm * (0.12 if zi % 2 == 0 else -0.02))
            s += 0.18
            zi += 1
        if len(zz) >= 2:
            self.add('04_Freehand_Ink', self.wob(np.array(zz), 0.010), track_mat, r=0.030, fill=False)

    def bathymetry_loops(self, cx, cz, rx, rz, rings=4, rot=0.0, mat='ink_cyan', fill_mat='wash_cyan'):
        """Retro 1970s Op-Art concentric mod target medallions with bold alternating rings & polka dots!"""
        ca, sa = math.cos(rot), math.sin(rot)
        ring_cols = [fill_mat or 'wash_cyan', 'paper_cream', 'wash_ochre', 'wash_tanger']
        for k in range(rings):
            sc = 1.0 - k / (rings + 0.35)
            pts = ellipse_pts(0, 0, rx * sc, rz * sc, n=24)
            pts = np.c_[cx + pts[:, 0] * ca - pts[:, 1] * sa, cz + pts[:, 0] * sa + pts[:, 1] * ca]
            self.wash(pts, ring_cols[k % len(ring_cols)], outline_mat='ink', outline_r=0.018 if k == 0 else 0.013)
        # Cute retro inner bullseye dot
        self.dot(cx, cz, rad=min(rx, rz) * 0.14, mat='verm_solid', layer='03_Paper_Cutouts')

    def radiance_pill(self, cx, cz, length, width, angle_rad):
        """Chunky 1970s domino / retro lozenge tile with bold offset marker shadow & dot!"""
        r = width * 0.5
        half = max(0.02, length * 0.5 - r)
        pts = []
        for a in np.linspace(-math.pi / 2, math.pi / 2, 7):
            pts.append((half + r * math.cos(a), r * math.sin(a)))
        for a in np.linspace(math.pi / 2, 3 * math.pi / 2, 7):
            pts.append((-half + r * math.cos(a), r * math.sin(a)))
        arr = np.array(pts, float)
        ca, sa = math.cos(angle_rad), math.sin(angle_rad)
        rot = np.c_[cx + arr[:, 0] * ca - arr[:, 1] * sa, cz + arr[:, 0] * sa + arr[:, 1] * ca]
        # Bold retro black-ink shadow underneath
        self.add('02_Halftone_Patterns', rot + np.array([0.07, -0.07]), 'ink', r=0.004, fill=True)
        self.cutout(rot, fill_mat='paper_cream', ink_mat='ink', r=0.022)

    def atomic_starburst(self, cx, cz, r_outer, points=8, rot=0.0, mat='gold_bright', layer='05_Violet_Intimacy_Ref2'):
        """Iconic 1970s/Robot Jones mid-century atomic starburst medallion!"""
        pts = []
        for k in range(points * 2):
            a = rot + k * math.pi / points
            r = r_outer if k % 2 == 0 else r_outer * 0.34
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
        arr = np.array(pts, float)
        self.add(layer, arr + self.OFF_REG * 0.6, mat, r=0.004, fill=True)
        self._sketch_outline(arr, 'ink', 0.015, layer='02_Halftone_Patterns' if layer == '01_Watercolor_Washes' else '04_Freehand_Ink')

    def lavender_wash(self, pts, ink_outline=False):
        """Place retro lilac cel aura BEHIND foreground ink & text (on 01_Cel_Flat_Fills) so nothing gets occluded!"""
        pw = self.wob(pts, self.boil * 0.85)
        self.add('01_Watercolor_Washes', pw + self.OFF_REG * 0.7, 'lavender_wsh', r=0.004, fill=True)
        if ink_outline:
            self._sketch_outline(pw, 'violet_ink', 0.017)

    def violet_star(self, cx, cz, r_outer, points=4, rot=0.0, filled=True, wash=True):
        """Mid-century Robot Jones atomic starburst in harvest gold & vintage plum behind ink text!"""
        pts_n = 8 if points >= 6 else 4
        # Large 8-pt halo stars go behind foreground ink so words/hands stay 100% legible
        lay = '01_Watercolor_Washes' if r_outer >= 0.45 else '05_Violet_Intimacy_Ref2'
        self.atomic_starburst(cx, cz, r_outer * 1.15, points=pts_n, rot=rot,
                              mat='gold_bright' if pts_n == 8 else 'lavender_wsh', layer=lay)

    def violet_tendril(self, p0, p1, bow=0.22, forks=1, r=0.015):
        """Springy coiled vintage wire / zig-zag spark connecting retro stars (Robot Jones energy!)."""
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
        dv = p1 - p0
        ln = np.linalg.norm(dv)
        if ln < 0.08:
            return
        nrm = np.array([-dv[1], dv[0]]) / ln
        s = np.linspace(0.0, 1.0, 14)
        zig = np.sin(s * math.pi * 5.0) * min(0.14, ln * 0.14) * np.sin(s * math.pi)
        curve = p0 + s[:, None] * dv + zig[:, None] * nrm
        self.add('05_Violet_Intimacy_Ref2', self.wob(curve, self.boil * 0.8), 'violet_ink', r=0.022, fill=False)
        self.add('04_Freehand_Ink', self.wob(curve + np.array([0.02, -0.02]), self.boil * 0.7), 'ink', r=0.012, fill=False)

    def robot_hand(self, x, z, sc, close=0.0, beads=0, violet_aura=False, tilt_deg=22.0):
        """Chunky boxy Robot Jones brushed-tin mechanical hand with accordion conduit arm & 27 indicator bulbs!"""
        ang = math.radians(tilt_deg)
        ca, sa = math.cos(ang), math.sin(ang)
        T = lambda lx, lz: (x + lx * ca - lz * sa, z + lx * sa + lz * ca)
        TP = lambda arr: np.array([T(px, pz) for px, pz in arr], float)

        if violet_aura:
            # Retro Op-Art sunburst aura BEHIND the reaching hand (01_Cel_Flat_Fills) so all 27 bulbs pop crisply!
            self.atomic_starburst(x - sc * 0.15, z + sc * 0.15, sc * 0.85, points=12, rot=0.15,
                                  mat='lavender_wsh', layer='01_Watercolor_Washes')

        # Striped accordion conduit forearm (classic Robot Jones tubular arm!)
        arm = TP([(-sc * 0.17, -sc * 1.48), (sc * 0.17, -sc * 1.48), (sc * 0.16, -sc * 0.44), (-sc * 0.16, -sc * 0.44)])
        self.cutout(arm, fill_mat='steel_dk', ink_mat='ink', r=0.024)
        for kz in np.linspace(-1.38, -0.52, 8):
            self.line(TP([(-sc * 0.17, sc * kz), (sc * 0.17, sc * (kz + 0.05))]), 'gold_bright', r=0.020, amp=0.008)
            self.line(TP([(-sc * 0.17, sc * (kz + 0.03)), (sc * 0.17, sc * (kz + 0.08))]), 'ink', r=0.014, amp=0.006)
        # Chunky mustard-gold cuff collar with rivets
        collar = TP(rrect_pts(-sc * 0.24, -sc * 0.56, sc * 0.24, -sc * 0.40, 0.04, 3))
        self.cutout(collar, fill_mat='gold_bright', ink_mat='ink', r=0.022)

        # Boxy 1970s brushed-tin Robot Jones palm housing with retro dial gauge & bolts
        palm = TP(rrect_pts(-sc * 0.36, -sc * 0.42, sc * 0.36, sc * 0.14, 0.06, 3))
        self.cutout(palm, fill_mat='steel', ink_mat='ink', r=0.026)
        # Retro diagonal vent slits & small indicator dial on palm
        for ky in (-0.28, -0.18, -0.08):
            self.line(TP([(-sc * 0.22, sc * ky), (sc * 0.22, sc * ky)]), 'ink', r=0.016, amp=0.006)
        for bx_r, bz_r in ((-0.26, -0.32), (0.26, -0.32), (-0.26, 0.04), (0.26, 0.04)):
            p_rv = T(bx_r * sc, bz_r * sc)
            self.cutout(ellipse_pts(p_rv[0], p_rv[1], sc * 0.035, sc * 0.035, 8), fill_mat='paper_cream', ink_mat='ink', r=0.012)

        # 4 articulated metal fingers x 6 indicator bulbs + thumb x 3 = 27 beads
        b_idx = 0
        def draw_finger(fx, fz, flen, ang0, nseg):
            nonlocal b_idx
            lx, lz, a = fx * sc, fz * sc, ang0
            for _ in range(nseg):
                seg_l = flen * sc / nseg
                nx, nz = lx + math.sin(a) * seg_l, lz + math.cos(a) * seg_l
                p0, p1 = T(lx, lz), T(nx, nz)
                self.line(seg_pts(p0, p1, 4), 'ink', r=0.034, amp=0.009)
                self.line(seg_pts(p0, p1, 4), 'steel', r=0.016, amp=0.006)
                lit = b_idx < beads
                b_idx += 1
                self.cutout(ellipse_pts(p0[0], p0[1], sc * 0.048, sc * 0.048, 10),
                            fill_mat='gold_bright' if lit else 'paper_cream',
                            ink_mat='ink_verm' if lit else 'ink', r=0.016)
                lx, lz = nx, nz
                a -= close * 0.56
            lit = b_idx < beads
            b_idx += 1
            pt = T(lx, lz)
            self.cutout(ellipse_pts(pt[0], pt[1], sc * 0.050, sc * 0.050, 10),
                        fill_mat='verm_solid' if lit else 'paper_cream',
                        ink_mat='ink', r=0.016)

        for k, (fx, fz, flen) in enumerate(((-0.27, 0.11, 0.54), (-0.09, 0.15, 0.64), (0.09, 0.14, 0.60), (0.27, 0.09, 0.48))):
            draw_finger(fx, fz, flen, (k - 1.5) * 0.09 - close * 0.16, 5)
        draw_finger(-0.35, -0.08, 0.38, -1.05 + close * 0.70, 2)


def draw_rj_boxy_head(sh, cx, cz, sc=0.55, blink=True, antenna_phase=0.0):
    """Charming boxy Robot Jones CRT-head silhouette (spring antenna, twin retro dial eyes, speaker grill)."""
    # Springy coiled wire antenna + glowing red bulb tip
    sway = math.sin(antenna_phase) * 0.12 * sc
    ant = bez_pts((cx, cz + sc * 0.65), (cx + sway * 1.4, cz + sc * 0.95),
                  (cx - sway, cz + sc * 1.15), (cx + sway, cz + sc * 1.32), 10)
    sh.line(ant, 'ink', r=0.022)
    sh.cutout(ellipse_pts(cx + sway, cz + sc * 1.35, sc * 0.12, sc * 0.12, 10),
              fill_mat='verm_solid' if blink else 'gold_bright', ink_mat='ink', r=0.016)
    # Boxy CRT steel head + thick chunky marker border
    sh.cutout(rrect_pts(cx - sc * 0.78, cz - sc * 0.55, cx + sc * 0.78, cz + sc * 0.65, 0.08, 3),
              fill_mat='steel', ink_mat='ink', r=0.026)
    # Recessed faceplate screen
    sh.cutout(rrect_pts(cx - sc * 0.62, cz - sc * 0.35, cx + sc * 0.62, cz + sc * 0.48, 0.05, 3),
              fill_mat='win_title', ink_mat='ink', r=0.018)
    # Twin expressive oval Robot Jones eyes (glowing vintage cream-yellow)
    for ex in (-0.26 * sc, 0.26 * sc):
        sh.cutout(ellipse_pts(cx + ex, cz + sc * 0.14, sc * 0.17, sc * 0.22, 12),
                  fill_mat='gold_bright', ink_mat='ink', r=0.016)
        sh.dot(cx + ex + sway * 0.2, cz + sc * 0.14, rad=sc * 0.06, mat='ink')
    # Retro speaker-grille mouth slits
    for mx in np.linspace(-0.36 * sc, 0.36 * sc, 5):
        sh.line([(cx + mx, cz - sc * 0.24), (cx + mx, cz - sc * 0.08)], 'paper_cream', r=0.016)


def draw_rj_border_patterns(sh, scx, frame):
    """Add authentic Robot Jones retro decorative pattern accents framing each scene cleanly."""
    t = scx.clk.sec_at_frame(frame)
    bar = scx.clk.bar_at_sec(t)
    # Skip pure black air / lights out / after cut
    if (20.75 <= bar < 21.0) or (50.875 <= bar < 54.0) or bar >= 72.0:
        return
    is_43 = (t < 0.0 or bar < 9.0 or bar >= 54.0)
    hw = 5.75 if is_43 else 7.72

    # Crisp retro checkered filmstrip / textbook margin strip at top-right corner (skip full-bleed SWEEP window)!
    if bar < 54.0 or (63.0 <= bar < 67.0):
        for k in range(5):
            bx = hw - 0.35 - k * 0.26
            bz = 4.18
            sq = np.array([(bx - 0.12, bz - 0.12), (bx + 0.12, bz - 0.12),
                           (bx + 0.12, bz + 0.12), (bx - 0.12, bz + 0.12)])
            cm = ('verm_solid' if k % 2 == 0 else 'gold_bright') if bar < 54.0 else ('steel_dk' if k % 2 == 0 else 'paper_cream')
            sh.add('01_Watercolor_Washes', sq + RobotJonesSheet.OFF_REG * 0.5, cm, r=0.004, fill=True)
            sh.add('04_Freehand_Ink', np.r_[sq, sq[:1]], 'ink', r=0.014, fill=False)

    # Boxy Robot Jones CRT head cameo in Intro (bar 1-8) & Lights On (bar 54-60)!
    if 0.0 <= t and bar < 9.0:
        cz_cart = lerp(-2.2, 1.35, ease_out(clamp((bar - 1.0) / 1.6)))
        eye = [0.0, 1.55, -5.4 + max(0.0, bar - 5.0) * 0.06]
        hc = CB.proj3d(eye, [0.0, 0.85, 2.0], [0.0, 1.48, cz_cart])
        draw_rj_boxy_head(sh, hc[0], hc[1], sc=0.42, blink=scx.clk.blink_on(t), antenna_phase=t * 3.5)
    elif 54.0 <= bar < 61.0:
        draw_rj_boxy_head(sh, 0.0, -0.58, sc=0.52, blink=scx.clk.blink_on(t), antenna_phase=t * 2.0)


# ------------------------------------------------------------------ Bold Retro 70s Textbook Typography
def build_rj_typography(col_type, scx):
    """Chunky 1970s Schoolhouse Rock / Robot Jones drop-shadowed bold titles & telemetry."""
    clk = scx.clk
    vf_sans_b = bpy.data.fonts.load(CB.FONT_SANS_BOLD); vf_sans_b.pack()
    vf_sans_r = bpy.data.fonts.load(CB.FONT_SANS_REG); vf_sans_r.pack()
    vf_serif_b = bpy.data.fonts.load(CB.FONT_SERIF_BOLD); vf_serif_b.pack()
    vf_mono_r = bpy.data.fonts.load(CB.FONT_MONO_REG); vf_mono_r.pack()

    mat_ink = CB.make_emissive_mat('Mat_RJ_Ink', lin_rgba('#1C1715', 1.0))
    mat_gold = CB.make_emissive_mat('Mat_RJ_Mustard', lin_rgba('#F2C84B', 1.0))
    mat_brick = CB.make_emissive_mat('Mat_RJ_Brick', lin_rgba('#BE3828', 1.0))
    mat_cream = CB.make_emissive_mat('Mat_RJ_Cream', lin_rgba('#F4EAD0', 1.0))

    def add_txt(name, body, font, size, x, y, z, mat, f0, f1, align='LEFT', space_line=1.12):
        cu = bpy.data.curves.new(name, type='FONT')
        cu.body = body
        cu.font = font
        cu.size = size
        cu.align_x = align
        cu.align_y = 'TOP'
        cu.space_line = space_line
        ob = bpy.data.objects.new(name, cu)
        ob.location = (x, y, z)
        ob.rotation_euler = (math.pi / 2.0, 0.0, 0.0)
        ob.data.materials.append(mat)
        col_type.objects.link(ob)
        for prop in ('hide_viewport', 'hide_render'):
            if f0 > 1:
                setattr(ob, prop, True); ob.keyframe_insert(prop, frame=1)
                setattr(ob, prop, True); ob.keyframe_insert(prop, frame=f0 - 1)
            setattr(ob, prop, False); ob.keyframe_insert(prop, frame=f0)
            if f1 < clk.total_frames:
                setattr(ob, prop, True); ob.keyframe_insert(prop, frame=f1 + 1)
        CB.set_const_fcurve_interp(ob.animation_data)

    for idx, spec in enumerate(CB.SCENE_SPECS):
        b0, title, subtitle, telem, glyph, gpos, _, is_43, dark_ink = spec
        if title in ('AIR', 'AFTER CUT'):
            continue
        f0 = 1 if b0 < 0 else clk.frame_at_bar(b0)
        f1 = (clk.frame_at_bar(CB.SCENE_SPECS[idx + 1][0]) - 1) if idx + 1 < len(CB.SCENE_SPECS) else clk.total_frames
        x_left = -5.52 if is_43 else -7.42
        m_main = mat_ink if dark_ink else mat_cream

        # Chunky Robot Jones bold title with retro offset drop-shadow!
        t_str = f'UNIT {idx + 1:02d} · {title}'
        if dark_ink:
            add_txt(f'RJ_Sh_{idx:02d}', t_str, vf_sans_b, 0.38, x_left + 0.055, -0.20, 4.10, mat_gold, f0, f1)
        add_txt(f'RJ_Hdr_{idx:02d}', t_str, vf_sans_b, 0.38, x_left, -0.24, 4.15, m_main, f0, f1)
        add_txt(f'RJ_Sub_{idx:02d}', f'{subtitle}\nATTENTION IS ALL YOU NEED', vf_sans_r, 0.175,
                x_left, -0.24, 3.72, m_main, f0, f1, space_line=1.18)
        if telem:
            add_txt(f'RJ_Tel_{idx:02d}', telem, vf_mono_r, 0.15, x_left, -0.24, -3.96, m_main, f0, f1)
        if glyph:
            # Oversized retro textbook chapter glyph with brick-red offset drop shadow!
            add_txt(f'RJ_GlS_{idx:02d}', glyph, vf_serif_b, 0.96, gpos[0] + 0.07, -0.20, gpos[1] - 0.06,
                    mat_brick if dark_ink else mat_gold, f0, f1, align='CENTER')
            add_txt(f'RJ_Gl_{idx:02d}', glyph, vf_serif_b, 0.96, gpos[0], -0.24, gpos[1],
                    m_main, f0, f1, align='CENTER')


def build_rj_backdrop(col_bg, scx):
    """Build 16:9 backdrop plane with 7 packed 1280x720 Robot Jones 70s/80s retro geometric pattern plates."""
    t0 = time.time()
    plates_np = generate_rj_plates(1280, 720)
    print(f'  generated 7 Robot Jones retro pattern plates in {time.time() - t0:.1f}s')

    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.0, 1.0, 0.0), rotation=(math.pi / 2.0, 0.0, 0.0))
    plane = bpy.context.active_object
    plane.name = 'Backdrop_RobotJones_Patterns'
    plane.scale = (STAGE_W * 1.02, STAGE_H * 1.02, 1.0)
    bpy.ops.object.transform_apply(scale=True)
    for c in list(plane.users_collection):
        c.objects.unlink(plane)
    col_bg.objects.link(plane)

    mat = bpy.data.materials.new('Mat_RobotJones_Backdrop')
    nt = mat.node_tree
    nt.nodes.clear()
    tc = nt.nodes.new('ShaderNodeTexCoord')
    tc.location = (-1400, 0)

    order = [
        'plate_A_airport', 'plate_B_plateaux', 'plate_C_radiance',
        'plate_D_onland', 'plate_E_intimacy', 'plate_F_fluoro', 'plate_G_mezzotint',
    ]
    pretty = [
        'rj_A_starburst_wallpaper', 'rj_B_chevron_mustard', 'rj_C_mod_circles',
        'rj_D_schoolhouse_argyle', 'rj_E_retro_floral', 'rj_F_cinderblock_hall', 'rj_G_filmstrip_dark',
    ]
    tex_nodes = []
    for idx, (pname, img_name) in enumerate(zip(order, pretty)):
        arr = plates_np[pname]
        h, w, _ = arr.shape
        img = bpy.data.images.new(img_name, w, h, alpha=True, float_buffer=False)
        img.pixels.foreach_set(arr.ravel())
        img.pack()
        tn = nt.nodes.new('ShaderNodeTexImage')
        tn.image = img
        tn.extension = 'EXTEND'
        tn.location = (-1050, 700 - idx * 240)
        nt.links.new(tc.outputs['UV'], tn.inputs['Vector'])
        tex_nodes.append(tn)

    val_nodes = []
    cur_sock = tex_nodes[0].outputs['Color']
    for idx in range(1, len(order)):
        vn = nt.nodes.new('ShaderNodeValue')
        vn.name = f'Weight_{pretty[idx]}'
        vn.label = f'Weight_{pretty[idx]}'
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

    clk = scx.clk
    for s_idx, spec in enumerate(CB.SCENE_SPECS):
        b_start = spec[0]
        weights = spec[6]
        f_start = 1 if b_start < 0 else clk.frame_at_bar(b_start)
        sharp = spec[1] in ('AIR', 'LIGHTS ON', 'AFTER CUT', 'CHORUS 1', 'CALM BAR', 'LIGHTS OUT')
        if s_idx > 0:
            prev_w = CB.SCENE_SPECS[s_idx - 1][6]
            f_hold = max(1, f_start - (1 if sharp else 6))
            for vn, wv in zip(val_nodes, prev_w):
                vn.outputs[0].default_value = float(wv)
                vn.outputs[0].keyframe_insert('default_value', frame=f_hold)
        for vn, wv in zip(val_nodes, weights):
            vn.outputs[0].default_value = float(wv)
            vn.outputs[0].keyframe_insert('default_value', frame=f_start)
    return plane


def build_all():
    t_start = time.time()
    print('Loading real GPT-2 small & Track II v8 data for Robot Jones edition...')
    scx = CB.SimContext()
    clk = scx.clk

    sc = bpy.context.scene
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    sc.render.resolution_x = 1920
    sc.render.resolution_y = 1080
    sc.render.resolution_percentage = 100
    sc.render.fps = FPS
    sc.frame_start = 1
    sc.frame_end = clk.total_frames
    sc.view_settings.view_transform = 'Standard'
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'

    if sc.world and sc.world.node_tree:
        bg_n = next((n for n in sc.world.node_tree.nodes if n.type == 'BACKGROUND'), None)
        if bg_n:
            bg_n.inputs['Color'].default_value = lin_rgba('#141211', 1.0)

    col_bg = bpy.data.collections.new('01_Retro_Pattern_Plates')
    col_gp = bpy.data.collections.new('02_RobotJones_GP')
    col_ty = bpy.data.collections.new('03_Textbook_Typography')
    col_mt = bpy.data.collections.new('04_Format_Mattes')
    for c in (col_bg, col_gp, col_ty, col_mt):
        sc.collection.children.link(c)

    cam_data = bpy.data.cameras.new('Cam_Filmstrip')
    cam_data.type = 'ORTHO'
    cam_data.ortho_scale = STAGE_W
    cam = bpy.data.objects.new('Cam_Filmstrip', cam_data)
    cam.location = (0.0, -15.0, 0.0)
    cam.rotation_euler = (math.pi / 2.0, 0.0, 0.0)
    sc.collection.objects.link(cam)
    sc.camera = cam

    # 1) 7 Packed Robot Jones 70s/80s Geometric Pattern Plates
    build_rj_backdrop(col_bg, scx)

    # 2) Bold 1970s Textbook / Schoolhouse Typography with drop shadows
    build_rj_typography(col_ty, scx)

    # 3) Animated 4:3 <-> 16:9 Curtains
    CB.build_format_mattes(col_mt, scx)

    # 4) Main 7-Layer Robot Jones Grease Pencil v3 Object
    gp = bpy.data.grease_pencils.new('Track2_RobotJones_GP')
    gp.stroke_depth_order = '2D'
    gp_ob = bpy.data.objects.new('Track2_RobotJones_GP', gp)
    col_gp.objects.link(gp_ob)

    mat_idx = {}
    for mname, (hx, alpha) in RJ_PAL.items():
        m = bpy.data.materials.new(f'RJ_{mname}')
        bpy.data.materials.create_gpencil_data(m)
        col = lin_rgba(hx, alpha)
        m.grease_pencil.color = col
        m.grease_pencil.fill_color = col
        gp.materials.append(m)
        mat_idx[mname] = len(gp.materials) - 1

    # Map CartoSheet's 7 internal layer keys to Robot Jones cel/ink GP layers!
    rj_layer_cfg = [
        ('00_Paper_Cards',          '00_Cel_Cards',         'REGULAR',  1.00),
        ('01_Watercolor_Washes',    '01_Cel_Flat_Fills',    'REGULAR',  0.84),
        ('02_Halftone_Patterns',    '02_Retro_Patterns',    'MULTIPLY', 0.90),
        ('03_Paper_Cutouts',        '03_Cel_Foreground',    'REGULAR',  1.00),
        ('04_Freehand_Ink',         '04_Marker_Ink',        'REGULAR',  1.00),
        ('05_Violet_Intimacy_Ref2', '05_Atomic_Starbursts', 'REGULAR',  0.96),
        ('06_Format_Mattes',        '06_Format_Mattes',     'REGULAR',  1.00),
    ]
    gp_layers = {}
    for key_name, disp_name, bmode, opac in rj_layer_cfg:
        L = gp.layers.new(disp_name)
        L.use_lights = False
        L.blend_mode = bmode
        L.opacity = opac
        gp_layers[key_name] = L

    # Authentic chunky Robot Jones traditional-cel line boil on 2s!
    boil_mod = gp_ob.modifiers.new('RobotJones_CelBoil', 'GREASE_PENCIL_NOISE')
    boil_mod.factor = 0.021
    boil_mod.factor_thickness = 0.22
    boil_mod.factor_strength = 0.08
    boil_mod.noise_scale = 0.48
    boil_mod.use_random = True
    boil_mod.step = 2
    boil_mod.seed = 2002
    if hasattr(boil_mod, 'tree_node_filter'):
        boil_mod.tree_node_filter = '06_Format_Mattes'
        boil_mod.invert_layer_filter = True

    # Bake all 1,051 keyframes through RobotJonesSheet + retro pattern accents!
    keyframes = CB.build_keyframe_list(scx)
    print(f'  baking {len(keyframes)} Robot Jones Grease Pencil keyframes across all 15 scenes...')
    t_bake = time.time()
    total_strokes = 0
    for idx, f in enumerate(keyframes):
        sh = RobotJonesSheet(seed=2002 + f * 17, boil=0.022)
        CB.draw_frame_content(sh, scx, f)
        draw_rj_border_patterns(sh, scx, f)
        for lname in LAYER_NAMES:
            sts = sh.layers[lname]
            total_strokes += len(sts)
            CB.write_gp_frame(gp_layers[lname], f, sts, mat_idx)
        if (idx + 1) % 200 == 0 or idx + 1 == len(keyframes):
            print(f'    {idx + 1}/{len(keyframes)} keyframes baked ({total_strokes:,} strokes, {time.time() - t_bake:.1f}s)')

    # 5) Compositor (subtle warm vintage filmstrip bloom, snapping off at bar 54)
    CB.build_compositor(sc, scx)

    # 6) Timeline Markers
    for spec in CB.SCENE_SPECS:
        f_m = 1 if spec[0] < 0 else clk.frame_at_bar(spec[0])
        sc.timeline_markers.new(f'{spec[1]} ({spec[0]:.0f})' if spec[0] > 0 else spec[1], frame=f_m)

    # 7) Synced Audio Strip in VSE (+6.0s -> frame 145)
    if os.path.exists(CP.AUDIO_PATH):
        se = sc.sequence_editor_create()
        se.strips.new_sound('Track2_Session_Audio', CP.AUDIO_PATH, channel=1, frame_start=clk.frame_at_sec(0.0))
        sc.use_audio_scrub = True

    sc.frame_current = clk.frame_at_bar(21.15)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=True)
    sz_mb = os.path.getsize(OUT_BLEND) / (1024.0 * 1024.0)
    print(f'SAVED ROBOT JONES BLEND: {OUT_BLEND} ({sz_mb:.2f} MB) in {time.time() - t_start:.1f}s')

    if '--preview' in sys.argv:
        render_rj_previews(sc, scx)


def render_rj_previews(sc, scx):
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
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    thumbs = []
    for label, fr in picks:
        sc.frame_set(fr)
        fp = os.path.join(PREVIEW_DIR, f'{label}_f{fr:04d}.png')
        sc.render.filepath = fp
        bpy.ops.render.render(write_still=True)
        thumbs.append(Image.open(fp).convert('RGB'))

    cw, ch = 640, 360
    sheet = Image.new('RGB', (cw * 4, ch * 4), (20, 18, 17))
    for i, im in enumerate(thumbs):
        sheet.paste(im.resize((cw, ch), Image.BICUBIC), ((i % 4) * cw, (i // 4) * ch))
    sheet_path = os.path.join(PREVIEW_DIR, 'contact_sheet_robotjones.jpg')
    sheet.save(sheet_path, quality=92)
    print('WROTE CONTACT SHEET:', sheet_path)

    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
    for label, fr in (
        ('hero_rj_intro',   clk.frame_at_bar(7.5)),
        ('hero_rj_shatter', clk.frame_at_bar(11.5)),
        ('hero_rj_rose',    clk.frame_at_bar(21.15)),
        ('hero_rj_furnace', clk.frame_at_bar(29.05)),
        ('hero_rj_reach',   clk.frame_at_bar(36.5)),
        ('hero_rj_burst',   clk.frame_at_bar(69.55)),
    ):
        sc.frame_set(fr)
        fp = os.path.join(PREVIEW_DIR, f'{label}_1080p.png')
        sc.render.filepath = fp
        bpy.ops.render.render(write_still=True)
        print('WROTE HERO 1080P:', fp)


if __name__ == '__main__':
    build_all()
