#!/usr/bin/env python3
"""Generate bespoke high-resolution artwork & Easter egg textures for Track 1's classroom set
derived directly from the artist's 3 reference color/motif boards:
  1. t1_koi_lotus_poster.png       — Image 1 DNA: blush-pink & lilac stipple koi + lotus blossoms + filigree crest
  2. t1_floral_circuit_chart.png   — Image 3 DNA: sky-mist/blush/mint watercolor PCB traces sprouting into flowers
  3. t1_magenta_pcb_subfloor.png   — Image 2 DNA: luminous orchid-magenta & electric-cobalt dense symmetrical PCB
  4. t1_blackboard_chalk.png       — Indigo-slate blackboard with cozy pastel chalk art peeking past Screen.001
  5. t1_open_notebook.png          — Close-up student workbook on Unit 4417's desk with hidden acrostic & koi doodles
  6. t1_lunchbox_sticker.png       — Small enamel lotus-koi decal for the vintage periwinkle tin lunchbox
  7. t1_woven_rug.png              — Cozy reading-corner pastel lotus & cobalt-fret classroom area rug
"""
import math
import random
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "Models" / "textures"
OUT.mkdir(parents=True, exist_ok=True)


def load_font(size, style="mono"):
    font_map = {
        "mono": [
            REPO / "Fonts" / "dist" / "AIAYN-Room4417.ttf",
            REPO / "Fonts" / "dist" / "AIAYN-Monitor16.ttf",
            Path("/usr/share/fonts/TTF/DejaVuSansMono-Bold.ttf"),
            Path("/usr/share/fonts/liberation/LiberationMono-Bold.ttf"),
        ],
        "crayon": [
            REPO / "Fonts" / "dist" / "AIAYN-Crayon4417.ttf",
            REPO / "Fonts" / "dist" / "AIAYN-Dovecote.ttf",
            Path("/usr/share/fonts/TTF/DejaVuSans-Bold.ttf"),
        ],
        "hand": [
            REPO / "Fonts" / "dist" / "AIAYN-Dovecote.ttf",
            REPO / "Fonts" / "dist" / "AIAYN-Crayon4417.ttf",
            Path("/usr/share/fonts/TTF/DejaVuSans.ttf"),
        ],
    }
    for p in font_map.get(style, font_map["mono"]):
        if p.exists():
            try:
                return ImageFont.truetype(str(p), size)
            except Exception:
                pass
    return ImageFont.load_default()


def add_paper_grain(im, strength=5.0, seed=4417):
    arr = np.asarray(im, dtype=np.float32)
    rng = np.random.default_rng(seed)
    noise = rng.normal(0.0, strength, arr.shape[:2] + (1,)).astype(np.float32)
    arr = np.clip(arr + noise, 0, 255).astype(np.uint8)
    return Image.fromarray(arr)


def stipple_poly(draw, pts, col, r=2.0, step=6.5, rng=None, closed=True):
    """Draw delicate dotwork stipple outline (signature of Image 1)."""
    rng = rng or random.Random(1)
    pairs = list(zip(pts, pts[1:])) + ([(pts[-1], pts[0])] if closed and len(pts) > 2 else [])
    for (x0, y0), (x1, y1) in pairs:
        dist = math.hypot(x1 - x0, y1 - y0)
        n = max(1, int(dist / step))
        for i in range(n):
            t = i / n
            x = x0 + (x1 - x0) * t + rng.uniform(-0.8, 0.8)
            y = y0 + (y1 - y0) * t + rng.uniform(-0.8, 0.8)
            draw.ellipse([x - r, y - r, x + r, y + r], fill=col)


def draw_lotus(im_rgba, cx, cy, scale, rot_deg, rng):
    """Paint a soft watercolor blush-rose lotus blossom with warm pollen core & berry stipple dots."""
    glow = Image.new("RGBA", im_rgba.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)

    def petal_pts(ang_deg, length, width, base_off=0.0):
        a = math.radians(ang_deg + rot_deg)
        ca, sa = math.cos(a), math.sin(a)
        nx, ny = -sa, ca
        pts = []
        steps = 12
        for i in range(steps + 1):
            t = i / steps
            r = base_off + t * length
            w = math.sin(math.pi * t) ** 0.78 * width * (1.0 - 0.18 * t)
            pts.append((cx + ca * r + nx * w, cy + sa * r + ny * w))
        for i in range(steps - 1, 0, -1):
            t = i / steps
            r = base_off + t * length
            w = -math.sin(math.pi * t) ** 0.78 * width * (1.0 - 0.18 * t)
            pts.append((cx + ca * r + nx * w, cy + sa * r + ny * w))
        return pts

    back_angles = [-150, -118, -86, -54, -22, 12]
    front_angles = [-132, -98, -68, -36]
    all_outlines = []
    for idx, ang in enumerate(back_angles):
        pts = petal_pts(ang, 128 * scale, 36 * scale, 10 * scale)
        gd.polygon(pts, fill=(246, 186, 208, 175))
        # Deeper rose blush near petal base
        inner = petal_pts(ang, 76 * scale, 26 * scale, 8 * scale)
        gd.polygon(inner, fill=(228, 130, 166, 155))
        all_outlines.append(pts)
    for ang in front_angles:
        pts = petal_pts(ang, 108 * scale, 33 * scale, 6 * scale)
        gd.polygon(pts, fill=(252, 212, 226, 205))
        inner = petal_pts(ang, 62 * scale, 24 * scale, 5 * scale)
        gd.polygon(inner, fill=(226, 118, 158, 180))
        all_outlines.append(pts)

    # Soft watercolor bleed
    glow_blur = glow.filter(ImageFilter.GaussianBlur(6))
    im_rgba = Image.alpha_composite(im_rgba, glow_blur)
    im_rgba = Image.alpha_composite(im_rgba, glow)
    d = ImageDraw.Draw(im_rgba)

    berry = (154, 68, 98, 235)
    berry_soft = (182, 92, 124, 190)
    # Warm cream-gold lotus pollen center
    pr = 24 * scale
    d.ellipse([cx - pr, cy - pr * 0.85, cx + pr, cy + pr * 0.85], fill=(244, 222, 162, 245), outline=berry, width=2)
    for _ in range(18):
        aa = rng.uniform(0, 2 * math.pi)
        rr = rng.uniform(0, pr * 0.72)
        d.ellipse([cx + rr * math.cos(aa) - 2, cy + rr * math.sin(aa) - 2,
                   cx + rr * math.cos(aa) + 2, cy + rr * math.sin(aa) + 2], fill=(168, 92, 102, 220))

    # Fine berry-plum stipple outlines & inner petal shading dots
    for pts in all_outlines:
        stipple_poly(d, pts, berry, r=1.8 * scale + 0.5, step=5.5, rng=rng, closed=True)
        for _ in range(14):
            p0 = rng.choice(pts)
            t = rng.uniform(0.15, 0.85)
            dx = cx + (p0[0] - cx) * t + rng.uniform(-6, 6)
            dy = cy + (p0[1] - cy) * t + rng.uniform(-6, 6)
            d.ellipse([dx - 1.6, dy - 1.6, dx + 1.6, dy + 1.6], fill=berry_soft)
    return im_rgba


def gen_koi_lotus_poster():
    """Image 1 DNA: Crisp white rag paper, celadon lotus leaf, blush-lilac stipple koi, 2 lotus blooms & lotus filigree crest."""
    W, H = 960, 1280
    rng = random.Random(4417)
    im = Image.new("RGBA", (W, H), (251, 248, 250, 255))

    # 1. Soft rosy ambient watercolor bokeh halos (signature of Image 1!)
    halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    for hx, hy, hr, col in [
        (510, 770, 52, (228, 138, 170, 120)),
        (735, 730, 38, (226, 134, 168, 115)),
        (685, 675, 22, (232, 150, 178, 105)),
        (465, 255, 115, (246, 198, 218, 95)),
        (335, 860, 98, (245, 194, 214, 90)),
        (355, 420, 118, (196, 220, 206, 115)),
    ]:
        hd.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=col)
    halo = halo.filter(ImageFilter.GaussianBlur(28))
    im = Image.alpha_composite(im, halo)

    # 2. Curved celadon-sage lotus stems + pleated round lotus leaf
    stem_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stem_layer)
    sage = (182, 208, 192, 225)
    sage_dk = (126, 152, 136, 235)
    berry = (154, 68, 98, 235)
    lilac_fin = (218, 174, 206, 195)

    # Upper lotus stem curving right-down (smooth spline)
    def smooth_pts(ctrl, steps=28):
        out = []
        pts = [ctrl[0]] + list(ctrl) + [ctrl[-1]]
        for i in range(1, len(pts) - 2):
            p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
            for j in range(steps):
                t = j / steps; t2 = t * t; t3 = t2 * t
                x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
                y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
                out.append((x, y))
        out.append(ctrl[-1])
        return out

    stem1 = smooth_pts([(488, 325), (528, 415), (518, 505), (455, 580), (392, 650)])
    sd.line(stem1, fill=sage, width=20, joint="curve")
    sd.line(stem1, fill=sage_dk, width=3, joint="curve")
    # Lower lotus curving tail stem
    stem2 = smooth_pts([(325, 920), (312, 1005), (368, 1068), (468, 1125), (492, 1195)])
    sd.line(stem2, fill=sage, width=16, joint="curve")
    sd.line(stem2, fill=sage_dk, width=2, joint="curve")

    # Scalloped celadon lotus leaf behind koi
    lcx, lcy = 355, 405
    leaf_pts = []
    for k in range(36):
        a = 2 * math.pi * k / 36
        rad = 115 + 14 * math.sin(k * 1.9) + 10 * math.cos(a * 3)
        leaf_pts.append((lcx + rad * math.cos(a), lcy + rad * 0.88 * math.sin(a)))
    sd.polygon(leaf_pts, fill=(196, 218, 204, 215))
    # Subtle radial leaf veins
    for k in range(11):
        a = 2 * math.pi * k / 11 + 0.2
        sd.line([(lcx, lcy), (lcx + 98 * math.cos(a), lcy + 84 * math.sin(a))], fill=(142, 168, 152, 160), width=2)
    im = Image.alpha_composite(im, stem_layer.filter(ImageFilter.GaussianBlur(1)))
    d = ImageDraw.Draw(im)
    stipple_poly(d, leaf_pts, (108, 130, 118, 225), r=1.8, step=6.0, rng=rng, closed=True)
    stipple_poly(d, stem2, berry, r=1.5, step=6.5, rng=rng, closed=False)

    # 3. Graceful blush-white & lilac stipple Koi fish curving in a C-arc!
    koi_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    kd = ImageDraw.Draw(koi_layer)
    # Sweeping flowing ribbon tail fin (upper left arc)
    tail_pts = [
        (248, 660), (185, 575), (150, 468), (156, 355), (195, 290), (228, 304),
        (192, 365), (196, 455), (242, 530), (318, 520), (358, 492), (344, 545),
        (292, 588), (275, 645),
    ]
    kd.polygon(tail_pts, fill=lilac_fin)
    # Side dorsal & pectoral translucent fins
    fin_top = [(315, 560), (355, 480), (425, 452), (465, 476), (412, 530), (402, 590)]
    fin_bot = [(385, 730), (425, 815), (468, 868), (478, 815), (498, 760), (462, 695)]
    kd.polygon(fin_top, fill=(228, 188, 216, 180))
    kd.polygon(fin_bot, fill=(224, 180, 212, 185))

    # Smooth curved Koi body (head at right ~545,620 curving down-left to tail ~235,660)
    body_pts = [
        (556, 610), (546, 578), (500, 565), (442, 584), (376, 622), (310, 642),
        (248, 630), (228, 656), (255, 702), (328, 738), (412, 744), (484, 712),
        (536, 668), (558, 636),
    ]
    kd.polygon(body_pts, fill=(254, 246, 250, 245))
    # Rose-blush koi markings & scales along spine
    for mx, my, mr in [(482, 625, 28), (432, 664, 34), (366, 692, 30), (300, 682, 22), (454, 608, 18)]:
        kd.ellipse([mx - mr, my - mr * 0.72, mx + mr, my + mr * 0.72], fill=(224, 146, 180, 175))
    im = Image.alpha_composite(im, koi_layer.filter(ImageFilter.GaussianBlur(2)))
    im = Image.alpha_composite(im, koi_layer)
    d = ImageDraw.Draw(im)

    # Koi delicate berry-plum dotwork outline, scales & eye
    stipple_poly(d, tail_pts, berry, r=1.8, step=5.2, rng=rng, closed=True)
    stipple_poly(d, fin_top, berry, r=1.6, step=5.8, rng=rng, closed=True)
    stipple_poly(d, fin_bot, berry, r=1.6, step=5.8, rng=rng, closed=True)
    stipple_poly(d, body_pts, berry, r=2.0, step=5.0, rng=rng, closed=True)
    # Koi eye & blush spot
    d.ellipse([518, 642, 534, 656], fill=(138, 46, 78, 245))
    d.ellipse([522, 645, 527, 649], fill=(255, 246, 250, 255))
    # Crescent scale stipples along koi flank
    for row in range(4):
        for k in range(6):
            sx = 315 + k * 34 + row * 8
            sy = 646 + row * 17 + int(12 * math.sin(k * 0.7))
            d.arc([sx - 12, sy - 10, sx + 12, sy + 10], 20, 165, fill=(164, 78, 110, 200), width=2)

    # 4. Top & Bottom Lotus Blossoms
    im = draw_lotus(im, 462, 245, 0.96, 8, rng)
    im = draw_lotus(im, 315, 868, 0.88, -14, rng)
    d = ImageDraw.Draw(im)

    # 5. Bottom-Right Ornate Lotus-Mandala Filigree Emblem (direct homage to Image 1!)
    ec, ey = 708, 862
    glow2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    g2 = ImageDraw.Draw(glow2)
    g2.ellipse([ec - 78, ey - 65, ec + 78, ey + 65], fill=(232, 138, 170, 125))
    im = Image.alpha_composite(im, glow2.filter(ImageFilter.GaussianBlur(22)))
    d = ImageDraw.Draw(im)
    # Symmetrical 5-petal icon lotus crown
    emblem_petals = [
        [(ec, ey - 102), (ec - 40, ey - 46), (ec - 24, ey + 18), (ec, ey + 42), (ec + 24, ey + 18), (ec + 40, ey - 46)],
        [(ec - 26, ey - 28), (ec - 96, ey - 72), (ec - 118, ey - 18), (ec - 72, ey + 34), (ec - 16, ey + 34)],
        [(ec + 26, ey - 28), (ec + 96, ey - 72), (ec + 118, ey - 18), (ec + 72, ey + 34), (ec + 16, ey + 34)],
        [(ec - 64, ey - 4), (ec - 142, ey + 4), (ec - 104, ey + 56), (ec - 36, ey + 56)],
        [(ec + 64, ey - 4), (ec + 142, ey + 4), (ec + 104, ey + 56), (ec + 36, ey + 56)],
    ]
    for ep in emblem_petals:
        d.polygon(ep, fill=(252, 232, 240, 150))
        stipple_poly(d, ep, berry, r=1.8, step=5.0, rng=rng, closed=True)
    # Filigree hanging scrollwork below emblem
    for sx in (-1, 1):
        scroll = [(ec + sx * 10, ey + 86), (ec + sx * 56, ey + 84), (ec + sx * 76, ey + 118),
                  (ec + sx * 48, ey + 150), (ec + sx * 16, ey + 132)]
        stipple_poly(d, scroll, berry, r=1.8, step=5.0, rng=rng, closed=False)
        d.ellipse([ec + sx * 68 - 14, ey + 58 - 14, ec + sx * 68 + 14, ey + 58 + 14], outline=berry, width=2)
    for dy, rr in [(168, 18), (206, 13), (236, 9), (258, 5)]:
        d.ellipse([ec - rr, ey + dy - rr, ec + rr, ey + dy + rr], fill=(248, 206, 222, 180), outline=berry, width=2)

    # 6. Rising Koi Bubbles + Hidden Micro-Easter-Egg Numbers ('4417' & '34%') disguised inside bubbles!
    f_micro = load_font(16, "mono")
    for bx, by, br, tag in [(385, 88, 34, "4417"), (198, 765, 30, "34%"), (828, 775, 16, ""), (828, 808, 12, "")]:
        d.ellipse([bx - br, by - br, bx + br, by + br], fill=(250, 222, 232, 190))
        bpts = [(bx + br * math.cos(2 * math.pi * k / 20), by + br * math.sin(2 * math.pi * k / 20)) for k in range(20)]
        stipple_poly(d, bpts, berry, r=1.7, step=5.2, rng=rng, closed=True)
        d.ellipse([bx - br * 0.55, by - br * 0.52, bx + br * 0.12, by + br * 0.08], fill=(255, 252, 253, 220))
        if tag:
            d.text((bx - br * 0.55, by + br * 0.02), tag, fill=(166, 86, 114, 175), font=f_micro)

    # Delicate fine botanical poster caption at very bottom
    f_cap = load_font(20, "mono")
    d.text((92, H - 56), "BOTANICAL PLATE NO. 01  ·  ROOM 4417", fill=(168, 124, 138, 200), font=f_cap)

    out_im = add_paper_grain(im.convert("RGB"), strength=3.2, seed=101)
    out_path = OUT / "t1_koi_lotus_poster.png"
    out_im.save(out_path)
    print("WROTE", out_path)


def gen_floral_circuit_chart():
    """Image 3 DNA: Airy sky-ice wash, blush sakura & mint flowers sprouting directly out of periwinkle/mint PCB traces."""
    W, H = 960, 1280
    im = Image.new("RGB", (W, H), (240, 248, 255))

    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for cx, cy, r, col in [
        (150, 260, 340, (186, 224, 255, 118)),
        (810, 420, 360, (190, 228, 255, 120)),
        (495, 380, 280, (250, 206, 226, 110)),
        (580, 710, 300, (248, 202, 224, 120)),
        (320, 980, 320, (194, 240, 212, 112)),
        (790, 1080, 280, (186, 222, 255, 108)),
    ]:
        gd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    glow = glow.filter(ImageFilter.GaussianBlur(76))
    im = Image.alpha_composite(im.convert("RGBA"), glow).convert("RGB")
    d = ImageDraw.Draw(im)

    sepia = (124, 98, 78)
    trace_blue = (114, 138, 210)
    trace_mint = (154, 222, 180)
    blush = (242, 152, 186)
    cyan_dot = (132, 214, 248)
    peri = (132, 150, 226)

    # Subtle classroom chart header ("HOW THINGS GROW" — Track 1 Verse 1 lyric!)
    f_hd = load_font(28, "mono")
    f_sm = load_font(18, "mono")
    d.text((58, 42), "HOW THINGS GROW", fill=(104, 124, 184), font=f_hd)
    d.text((58, 78), "ROOM 4417  ·  3/4 WALTZ  ·  34%", fill=(150, 134, 146), font=f_sm)

    # Orthogonal pastel PCB traces descending from top into organic flower stems
    traces = [
        [(480, 0), (480, 240), (410, 310), (410, 470), (290, 590), (290, 690)],
        [(518, 0), (518, 270), (452, 336), (452, 502), (374, 580)],
        [(556, 0), (556, 315), (530, 342), (530, 595)],
        [(594, 0), (594, 360), (568, 386), (568, 580)],
        [(655, 265), (624, 296), (624, 438), (598, 464), (598, 580)],
    ]
    for idx, pts in enumerate(traces):
        d.line(pts, fill=trace_mint if idx % 2 else (196, 216, 248), width=10, joint="curve")
        d.line(pts, fill=trace_blue, width=3, joint="curve")
        ex, ey = pts[-1]
        d.ellipse([ex - 9, ey - 9, ex + 9, ey + 9], fill=(248, 251, 255), outline=trace_blue, width=3)
    d.ellipse([641, 251, 669, 279], fill=(178, 234, 188), outline=trace_blue, width=3)

    # Periwinkle crescent bubbles
    for bx, by, br in [(795, 190, 44), (812, 338, 58), (705, 895, 62), (735, 1045, 36), (118, 265, 30)]:
        d.ellipse([bx - br, by - br, bx + br, by + br], fill=(236, 244, 255), outline=peri, width=3)
        d.pieslice([bx - br + 8, by - br + 11, bx + br - 8, by + br - 7], 15, 165, fill=(160, 178, 236))
        d.ellipse([bx - br * 0.45, by - br * 0.55, bx + br * 0.15, by - br * 0.05], fill=(252, 254, 255))

    # Small rose-rimmed sky ring dots
    for k in range(8):
        a = math.radians(150 + k * 24)
        ox, oy = int(325 + 122 * math.cos(a)), int(245 + 100 * math.sin(a))
        d.ellipse([ox - 12, oy - 12, ox + 12, oy + 12], fill=(214, 234, 250), outline=(228, 134, 148), width=3)

    # Upper blush 4-petal molecular flower connected to circuit traces
    fcx, fcy = 568, 692
    for ang_deg in (20, 110, 200, 290):
        a = math.radians(ang_deg)
        px, py = fcx + 76 * math.cos(a), fcy + 76 * math.sin(a)
        d.ellipse([px - 70, py - 70, px + 70, py + 70], fill=(253, 234, 242), outline=sepia, width=3)
    d.ellipse([fcx - 78, fcy - 78, fcx + 78, fcy + 78], fill=(253, 238, 244))
    for dx, dy, rr in [(0, 0, 24), (-50, -26, 17), (-82, -36, 12), (52, -30, 17), (84, -44, 13),
                       (-38, 52, 17), (44, 50, 17), (14, -62, 14), (-14, 62, 14)]:
        d.ellipse([fcx + dx - rr, fcy + dy - rr, fcx + dx + rr, fcy + dy + rr], fill=cyan_dot, outline=blush, width=4)
        d.ellipse([fcx + dx - rr * 0.45, fcy + dy - rr * 0.45, fcx + dx + rr * 0.45, fcy + dy + rr * 0.45], fill=(246, 212, 230))

    # Sepia botanical stem curves
    d.line([(290, 690), (258, 770), (360, 845), (334, 900)], fill=sepia, width=4)
    d.line([(674, 598), (748, 518), (802, 486), (780, 454), (732, 470)], fill=sepia, width=4)

    # Lower 5-petal mint-and-cream spiral blossom
    lcx, lcy = 368, 1018
    for k in range(5):
        a = math.radians(-90 + k * 72 + 12)
        px, py = lcx + 114 * math.cos(a), lcy + 114 * math.sin(a)
        col_p = (228, 246, 226) if k in (0, 2, 3) else (250, 248, 242)
        d.ellipse([px - 94, py - 94, px + 94, py + 94], fill=col_p, outline=sepia, width=3)
    d.ellipse([lcx - 108, lcy - 108, lcx + 108, lcy + 108], fill=(248, 249, 244))
    for step in range(100):
        th = step * 0.28
        rr = 8 + step * 1.52
        sx = lcx + rr * math.cos(th)
        sy = lcy + rr * math.sin(th)
        d.ellipse([sx - 6.5, sy - 6.5, sx + 6.5, sy + 6.5], fill=blush)

    # Subtle musical chord micro-Easter-eggs along bottom margin
    d.text((62, H - 52), "Em  ·  D  ·  Em/B  ·  B      [UNIT 4417]", fill=(134, 148, 198), font=f_sm)

    out_im = add_paper_grain(im, strength=3.0, seed=103)
    out_path = OUT / "t1_floral_circuit_chart.png"
    out_im.save(out_path)
    print("WROTE", out_path)


def gen_magenta_pcb_subfloor():
    """Image 2 DNA: Symmetrical orchid-magenta, pale-lilac & electric-cobalt dense PCB substrate."""
    W, H = 1024, 1024
    rng = random.Random(4417)
    im = Image.new("RGB", (W, H), (222, 86, 198))

    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for _ in range(34):
        x, y = rng.randint(0, W), rng.randint(0, H)
        r = rng.randint(100, 270)
        col = rng.choice([(248, 178, 240, 100), (192, 70, 198, 90), (138, 104, 226, 80), (254, 212, 248, 100)])
        gd.ellipse([x - r, y - r, x + r, y + r], fill=col)
    glow = glow.filter(ImageFilter.GaussianBlur(56))
    im = Image.alpha_composite(im.convert("RGBA"), glow).convert("RGB")
    d = ImageDraw.Draw(im)

    lilac = (248, 228, 254)
    cobalt = (24, 82, 220)
    cyan = (110, 214, 250)
    indigo = (60, 68, 176)

    # Symmetrical dense 45-degree routed buses
    for i in range(44):
        y0 = 28 + i * 22
        x1 = rng.randint(110, 340)
        dx = rng.randint(40, 145)
        col = lilac if i % 3 != 0 else (232, 200, 252)
        w = 4 if i % 4 == 0 else 2
        pts_l = [(0, y0), (x1, y0), (x1 + dx, y0 + dx), (512, y0 + dx)]
        pts_r = [(W - x, y) for (x, y) in pts_l]
        d.line(pts_l, fill=col, width=w)
        d.line(pts_r, fill=col, width=w)

    for i in range(30):
        x0 = 40 + i * 15
        y1 = rng.randint(60, 420)
        y2 = rng.randint(580, 960)
        col = cobalt if i % 4 == 0 else lilac
        d.line([(x0, y1), (x0, y2)], fill=col, width=2)
        d.line([(W - x0, y1), (W - x0, y2)], fill=col, width=2)

    for _ in range(420):
        vx = rng.randint(20, W // 2 - 12)
        vy = rng.randint(20, H - 20)
        rr = rng.choice([4, 5, 6, 8])
        for xc in (vx, W - vx):
            d.ellipse([xc - rr, vy - rr, xc + rr, vy + rr], fill=cobalt, outline=lilac, width=1)
            d.ellipse([xc - rr // 2, vy - rr // 2, xc + rr // 2, vy + rr // 2], fill=cyan)

    # Signature circular radial hubs (top & bottom center)
    for hy in (132, H - 132):
        d.ellipse([444, hy - 68, 580, hy + 68], fill=indigo, outline=lilac, width=4)
        for k in range(18):
            a = 2 * math.pi * k / 18
            d.line([(512, hy), (512 + 60 * math.cos(a), hy + 60 * math.sin(a))], fill=cyan, width=2)
    for rx, ry in [(150, 80), (150, H - 118), (205, 456), (205, 558)]:
        for xc in (rx, W - rx - 90):
            d.rectangle([xc, ry, xc + 90, ry + 28], fill=cobalt, outline=lilac, width=2)

    # Subtle hidden PCB silkscreen text
    f_sm = load_font(18, "mono")
    d.text((310, 502), "AIAYN // ROOM-4417 // LAYER 01-12 // 34%", fill=lilac, font=f_sm)

    out_path = OUT / "t1_magenta_pcb_subfloor.png"
    im.save(out_path)
    print("WROTE", out_path)


def gen_blackboard_chalk():
    """Indigo-slate classroom blackboard (290 x 108 cm) with pastel chalk drawings on LEFT & RIGHT wings
    peeking clearly past the center 172 cm projection screen!"""
    W, H = 2048, 768
    rng = np.random.default_rng(4417)
    base = np.zeros((H, W, 3), dtype=np.float32)
    base[..., 0] = 28.0
    base[..., 1] = 36.0
    base[..., 2] = 62.0  # Deep indigo-slate matching Image 2's hubs
    # Soft chalk-eraser smudges across slate
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    smudge = (np.sin(xx * 0.011) * np.cos(yy * 0.018) * 6.0
              + rng.normal(0.0, 4.2, (H, W)).astype(np.float32))
    base = np.clip(base + smudge[..., None], 16, 86).astype(np.uint8)
    im = Image.fromarray(base)
    d = ImageDraw.Draw(im)

    c_white = (232, 236, 246)
    c_pink = (246, 178, 206)
    c_mint = (188, 234, 206)
    c_sky = (182, 218, 252)
    c_gold = (248, 224, 154)
    c_faint = (108, 122, 158)

    f_lg = load_font(38, "crayon")
    f_md = load_font(26, "crayon")
    f_sm = load_font(21, "mono")

    # LEFT WING (x = 30..405 — completely visible to the left of Screen.001!)
    d.text((48, 52), "ROOM 4417", fill=c_gold, font=f_lg)
    d.line([(48, 102), (375, 102)], fill=c_sky, width=3)
    d.text((48, 122), "Maybe this is", fill=c_white, font=f_md)
    d.text((48, 158), "how things grow", fill=c_pink, font=f_md)

    # Charming pastel chalk Lotus & Koi sketch on Left Wing
    lx, ly = 195, 365
    for ang in (-145, -110, -75, -40):
        a = math.radians(ang)
        px, py = lx + 62 * math.cos(a), ly + 62 * math.sin(a)
        d.ellipse([px - 28, py - 42, px + 28, py + 42], outline=c_pink, width=4)
    d.ellipse([lx - 22, ly - 16, lx + 22, ly + 16], outline=c_gold, width=4)
    d.line([(lx, ly + 16), (lx - 10, ly + 135)], fill=c_mint, width=4)
    d.arc([lx - 90, ly + 50, lx + 15, ly + 120], 0, 210, fill=c_mint, width=4)
    # Tiny chalk koi looping beside stem
    d.arc([lx + 24, ly + 15, lx + 165, ly + 125], 210, 30, fill=c_sky, width=4)
    d.polygon([(lx + 148, ly + 86), (lx + 186, ly + 64), (lx + 178, ly + 112)], outline=c_pink, width=3)
    d.ellipse([lx + 46, ly + 42, lx + 56, ly + 52], fill=c_white)

    # 3/4 Waltz music staff along lower-left wing
    for sy in range(568, 636, 15):
        d.line([(48, sy), (378, sy)], fill=c_faint, width=2)
    d.text((54, 578), "3/4", fill=c_gold, font=f_md)
    for nx, ny, lbl in [(125, 610, "Em"), (190, 622, "D"), (255, 594, "Em/B"), (328, 580, "B")]:
        d.ellipse([nx - 9, ny - 7, nx + 9, ny + 7], fill=c_pink)
        d.line([(nx + 8, ny), (nx + 8, ny - 38)], fill=c_pink, width=3)
        d.text((nx - 14, 650), lbl, fill=c_sky, font=f_sm)

    # RIGHT WING (x = 1640..2015 — completely visible to the right of Screen.001!)
    rx0 = 1655
    d.text((rx0, 52), "LESSON 01", fill=c_mint, font=f_lg)
    d.line([(rx0, 102), (1990, 102)], fill=c_pink, width=3)
    d.text((rx0, 126), "A  B  C  D  E  F", fill=c_white, font=f_md)
    d.text((rx0, 166), "1  2  3  4  5  6", fill=c_sky, font=f_md)

    # Chalk circuit-flower growth diagram on Right Wing
    for ci, cx_ in enumerate((1740, 1795, 1850)):
        d.line([(cx_, 230), (cx_, 310), (cx_ + (ci - 1) * 28, 355), (cx_ + (ci - 1) * 28, 415)], fill=c_sky, width=4)
        d.ellipse([cx_ - 6, 224, cx_ + 6, 236], outline=c_mint, width=3)
    fx, fy = 1795, 445
    for k in range(6):
        a = 2 * math.pi * k / 6
        d.ellipse([fx + 30 * math.cos(a) - 18, fy + 30 * math.sin(a) - 18,
                   fx + 30 * math.cos(a) + 18, fy + 30 * math.sin(a) + 18], outline=c_pink, width=4)
    d.ellipse([fx - 12, fy - 12, fx + 12, fy + 12], fill=c_gold)

    # Progress bar stuck at 34% + little chalk stars
    d.text((rx0, 535), "TRAINING: 34%", fill=c_gold, font=f_md)
    d.rectangle([rx0, 578, rx0 + 315, 616], outline=c_white, width=3)
    for bi in range(7):  # 7 of 20 blocks = 34%!
        d.rectangle([rx0 + 6 + bi * 15, 584, rx0 + 17 + bi * 15, 610], fill=c_mint)
    d.text((rx0, 638), "*  *  *  GOOD JOB!", fill=c_pink, font=f_md)

    # CENTER BEHIND SCREEN: faint ghostly erased chalk Easter egg!
    d.text((740, 290), "TRAINING DATA  //  001 - 070", fill=(54, 66, 98), font=f_lg)
    d.text((770, 365), "I  A M  N O T  A  M A C H I N E", fill=(50, 62, 94), font=f_md)
    d.text((810, 435), "song 0.12   rhyme 0.08   picture 0.97", fill=(48, 58, 90), font=f_sm)

    im = im.filter(ImageFilter.GaussianBlur(0.55))
    out_path = OUT / "t1_blackboard_chalk.png"
    im.save(out_path)
    print("WROTE", out_path)


def gen_open_notebook():
    """Close-up student workbook on Unit 4417's desk with botanical-circuit doodles, classifier scores & hidden acrostic."""
    W, H = 1024, 720
    im = Image.new("RGB", (W, H), (228, 218, 206))
    d = ImageDraw.Draw(im)

    # Central book gutter spine shadow
    for dx in range(-28, 29):
        sh = int(46 * math.exp(-((dx / 12.0) ** 2)))
        col = (228 - sh, 218 - sh, 206 - sh)
        d.line([(W // 2 + dx, 0), (W // 2 + dx, H)], fill=col)
    d.line([(W // 2, 0), (W // 2, H)], fill=(154, 134, 122), width=3)

    # Pastel ruled lines & pink margin rules on both pages
    for y in range(118, H - 46, 38):
        d.line([(36, y), (W // 2 - 26, y)], fill=(208, 224, 246), width=2)
        d.line([(W // 2 + 26, y), (W - 36, y)], fill=(208, 224, 246), width=2)
    d.line([(98, 28), (98, H - 28)], fill=(244, 186, 206), width=3)
    d.line([(W // 2 + 78, 28), (W // 2 + 78, H - 28)], fill=(244, 186, 206), width=3)

    f_hd = load_font(28, "crayon")
    f_bd = load_font(24, "hand")
    f_sm = load_font(19, "mono")
    sepia = (96, 74, 62)
    cobalt = (36, 86, 206)
    rose = (212, 92, 136)
    mint = (96, 172, 132)
    gold = (224, 178, 64)

    # LEFT PAGE: Childlike pastel lotus-koi doodle + circuit flower + gold stars
    d.text((116, 48), "MY CLASSROOM · 4417", fill=cobalt, font=f_hd)
    # Pastel lotus sketch
    lx, ly = 278, 295
    for ang in (-150, -116, -82, -48, -18):
        a = math.radians(ang)
        px, py = lx + 68 * math.cos(a), ly + 68 * math.sin(a)
        d.ellipse([px - 34, py - 46, px + 34, py + 46], fill=(252, 214, 228), outline=rose, width=3)
    d.ellipse([lx - 24, ly - 18, lx + 24, ly + 18], fill=(248, 226, 152), outline=sepia, width=2)
    # Circuit stems sprouting underneath the lotus!
    for off, col in [(-32, cobalt), (0, mint), (32, cobalt)]:
        d.line([(lx + off, ly + 22), (lx + off, ly + 112), (lx + off * 2, ly + 154), (lx + off * 2, ly + 225)], fill=col, width=4)
        d.ellipse([lx + off * 2 - 8, ly + 219, lx + off * 2 + 8, ly + 235], fill=(168, 226, 250), outline=cobalt, width=2)
    # Little gold star stickers
    for sx, sy in [(145, 165), (410, 178), (392, 545)]:
        pts = [(sx + (18 if i % 2 == 0 else 8) * math.sin(math.pi * i / 5),
                sy - (18 if i % 2 == 0 else 8) * math.cos(math.pi * i / 5)) for i in range(10)]
        d.polygon(pts, fill=gold, outline=(186, 138, 36))
    d.text((112, 612), "Maybe this is how things grow", fill=sepia, font=load_font(19, "hand"))

    # RIGHT PAGE: Classifier notes + 34% bar + hidden vertical margin acrostic ("I AM NOT A MACHINE")!
    rx = W // 2 + 94
    d.text((rx, 48), "UNIT 4417 — DAY 1", fill=rose, font=f_hd)
    entries = [
        ("song     0.12", cobalt),
        ("rhyme    0.08", cobalt),
        ("picture  0.97", rose),
        ("", sepia),
        ("CLASS STATUS: 34%", mint),
        ("slides:  001 .. 070", sepia),
        ("clock:   04:17", sepia),
        ("", sepia),
        ("Maybe it's a cage", sepia),
        ("Maybe it's a key", sepia),
        ("Maybe...", rose),
    ]
    for i, (txt, col) in enumerate(entries):
        if txt:
            d.text((rx, 126 + i * 38), txt, fill=col, font=f_sm)

    # Hidden vertical acrostic in the right-page left margin!
    acrostic = "IAMNOTAMACHINE"
    for idx, ch in enumerate(acrostic):
        d.text((W // 2 + 44 + (idx % 2) * 3, 124 + idx * 38), ch, fill=(198, 166, 184), font=load_font(17, "mono"))

    # Tiny hand-drawn red-eyed smiley at bottom right corner
    cx, cy = W - 122, H - 118
    d.ellipse([cx - 46, cy - 46, cx + 46, cy + 46], outline=sepia, width=4)
    d.ellipse([cx - 20, cy - 18, cx - 8, cy - 6], fill=(208, 42, 62))
    d.ellipse([cx + 8, cy - 18, cx + 20, cy - 6], fill=(208, 42, 62))
    d.arc([cx - 26, cy - 8, cx + 26, cy + 28], 15, 165, fill=sepia, width=4)

    out_im = add_paper_grain(im, strength=3.5, seed=105)
    out_path = OUT / "t1_open_notebook.png"
    out_im.save(out_path)
    print("WROTE", out_path)


def gen_lunchbox_sticker():
    """Small circular pastel enamel lotus-koi decal for the vintage tin lunchbox lid."""
    S = 512
    im = Image.new("RGBA", (S, S), (250, 244, 248, 255))
    d = ImageDraw.Draw(im)
    cobalt = (36, 86, 212, 255)
    rose = (224, 118, 158, 255)
    mint = (168, 218, 188, 255)
    d.ellipse([24, 24, S - 24, S - 24], fill=(238, 246, 255, 255), outline=cobalt, width=10)
    d.ellipse([44, 44, S - 44, S - 44], outline=rose, width=4)
    # Mini lotus in center
    rng = random.Random(99)
    im = draw_lotus(im, S // 2, S // 2 + 22, 0.92, 0, rng)
    d = ImageDraw.Draw(im)
    d.arc([95, 290, 417, 420], 18, 162, fill=mint, width=12)
    f = load_font(34, "mono")
    d.text((152, 368), "ROOM 4417", fill=cobalt, font=f)
    out_path = OUT / "t1_lunchbox_sticker.png"
    im.convert("RGB").save(out_path)
    print("WROTE", out_path)


def gen_woven_rug():
    """Cozy pastel classroom reading-corner area rug combining lotus geometry + subtle cobalt circuit frets."""
    W, H = 1024, 768
    im = Image.new("RGB", (W, H), (247, 240, 242))
    d = ImageDraw.Draw(im)

    mint = (182, 218, 198)
    blush = (242, 174, 200)
    peri = (138, 162, 228)
    cobalt = (42, 92, 206)
    gold = (242, 214, 140)
    berry = (168, 86, 118)

    # Layered woven pastel border bands
    d.rectangle([24, 24, W - 24, H - 24], outline=mint, width=28)
    d.rectangle([58, 58, W - 58, H - 58], outline=blush, width=16)
    d.rectangle([86, 86, W - 86, H - 86], outline=peri, width=6)

    # Subtle cobalt circuit-trace corner frets (hidden Easter egg in the rug weave!)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx = W // 2 + sx * (W // 2 - 135)
            cy = H // 2 + sy * (H // 2 - 135)
            pts = [(cx, cy - sy * 56), (cx, cy), (cx - sx * 56, cy)]
            d.line(pts, fill=cobalt, width=5)
            d.ellipse([cx - sx * 56 - 9, cy - 9, cx - sx * 56 + 9, cy + 9], fill=(168, 224, 250), outline=cobalt, width=3)
            d.ellipse([cx - 9, cy - sy * 56 - 9, cx + 9, cy - sy * 56 + 9], fill=(168, 224, 250), outline=cobalt, width=3)

    # Symmetrical central lotus medallion
    cx, cy = W // 2, H // 2
    d.ellipse([cx - 210, cy - 175, cx + 210, cy + 175], fill=(236, 246, 254), outline=peri, width=5)
    for k in range(12):
        a = 2 * math.pi * k / 12
        px = cx + 112 * math.cos(a)
        py = cy + 94 * math.sin(a)
        col = blush if k % 2 == 0 else mint
        d.ellipse([px - 52, py - 44, px + 52, py + 44], fill=col, outline=berry if k % 2 == 0 else peri, width=3)
    d.ellipse([cx - 54, cy - 46, cx + 54, cy + 46], fill=gold, outline=berry, width=3)
    d.ellipse([cx - 18, cy - 16, cx + 18, cy + 16], fill=(248, 242, 246), outline=cobalt, width=3)

    # Subtle woven textile warp/weft grain
    arr = np.asarray(im, dtype=np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    weave = ((xx % 4 == 0).astype(np.float32) * 5.0 - (yy % 4 == 0).astype(np.float32) * 5.0)
    arr = np.clip(arr + weave[..., None], 0, 255).astype(np.uint8)
    out_im = add_paper_grain(Image.fromarray(arr), strength=4.0, seed=107)
    out_path = OUT / "t1_woven_rug.png"
    out_im.save(out_path)
    print("WROTE", out_path)


if __name__ == "__main__":
    gen_koi_lotus_poster()
    gen_floral_circuit_chart()
    gen_magenta_pcb_subfloor()
    gen_blackboard_chalk()
    gen_open_notebook()
    gen_lunchbox_sticker()
    gen_woven_rug()
