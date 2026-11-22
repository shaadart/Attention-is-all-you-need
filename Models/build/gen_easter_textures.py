#!/usr/bin/env python3
"""Generate bespoke high-resolution artwork & Easter egg textures for Track 3's cozy room set
derived directly from the artist's 4 reference color/motif boards:
  1. ee_floral_circuit.png       — Pastel sky/blush/mint watercolor flowers growing out of PCB traces
  2. ee_halftone_bouquet.png     — Vivid cobalt-blue square-pixel halftone flower bouquet on gallery white
  3. ee_pcb_evboard.png          — Classic emerald-green PCB keepsake ('UNIT-4417 EvBoard v2.0') with gold pads
  4. ee_magenta_pcb_substrate.png— Luminous orchid-magenta & electric-cobalt dense PCB substrate (room-set subfloor!)
  5. ee_dovecote_letter.png      — Crisp warm parchment Dovecote letter screen for the cozy desk laptop
"""
import math
import os
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "Models" / "textures"
OUT.mkdir(parents=True, exist_ok=True)


def load_font(size, mono=True):
    candidates = [
        REPO / "UI" / "shared" / "fonts" / ("AtkinsonHyperlegibleMono.woff2" if mono else "AtkinsonHyperlegibleNext.woff2"),
        Path("/usr/share/fonts/TTF/DejaVuSansMono-Bold.ttf" if mono else "/usr/share/fonts/TTF/DejaVuSans.ttf"),
        Path("/usr/share/fonts/liberation/LiberationMono-Bold.ttf"),
    ]
    for p in candidates:
        if p.exists() and p.suffix in (".ttf", ".otf"):
            try:
                return ImageFont.truetype(str(p), size)
            except Exception:
                pass
    return ImageFont.load_default()


def gen_floral_circuit():
    """Image 1 DNA: Airy sky-ice wash, blush sakura & mint flowers whose sepia stems turn into lavender-blue PCB traces."""
    W, H = 900, 1200
    im = Image.new("RGB", (W, H), (242, 249, 255))
    d = ImageDraw.Draw(im)

    # Soft dreamy sky-blue & blush radial watercolor clouds
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    clouds = [
        (160, 260, 320, (186, 224, 255, 110)),
        (760, 420, 340, (192, 228, 255, 115)),
        (480, 360, 260, (250, 206, 226, 105)),
        (560, 680, 280, (248, 202, 222, 115)),
        (300, 940, 300, (196, 240, 212, 105)),
        (760, 1020, 260, (188, 222, 255, 100)),
    ]
    for cx, cy, r, col in clouds:
        gd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    glow = glow.filter(ImageFilter.GaussianBlur(72))
    im = Image.alpha_composite(im.convert("RGBA"), glow).convert("RGB")
    d = ImageDraw.Draw(im)

    sepia = (128, 104, 86)
    trace_blue = (116, 138, 206)
    trace_mint = (146, 216, 174)
    blush = (242, 152, 184)
    cyan_dot = (132, 212, 244)
    peri = (134, 152, 224)

    # Orthogonal pastel PCB traces descending from top into organic flower stems!
    traces = [
        [(460, 0), (460, 220), (390, 290), (390, 440), (275, 555), (275, 650)],
        [(495, 0), (495, 250), (430, 315), (430, 470), (355, 545)],
        [(530, 0), (530, 295), (505, 320), (505, 560)],
        [(565, 0), (565, 340), (540, 365), (540, 545)],
        [(620, 245), (590, 275), (590, 410), (565, 435), (565, 545)],
    ]
    for idx, pts in enumerate(traces):
        # Soft mint/lavender double trace stroke
        d.line(pts, fill=trace_mint if idx % 2 else (196, 214, 246), width=9, joint="curve")
        d.line(pts, fill=trace_blue, width=3, joint="curve")
        ex, ey = pts[-1]
        d.ellipse([ex - 8, ey - 8, ex + 8, ey + 8], fill=(246, 250, 255), outline=trace_blue, width=3)
    # Top right green node via
    d.ellipse([608, 232, 636, 260], fill=(176, 232, 186), outline=trace_blue, width=3)

    # Delicate hand-drawn bubbles in periwinkle & pale blush
    bubbles = [(750, 175, 42), (765, 315, 54), (665, 835, 58), (695, 975, 34), (110, 245, 28)]
    for bx, by, br in bubbles:
        d.ellipse([bx - br, by - br, bx + br, by + br], fill=(235, 243, 255), outline=peri, width=3)
        # Crescent shadow inside bubble
        d.pieslice([bx - br + 7, by - br + 10, bx + br - 7, by + br - 6], 15, 165, fill=(160, 178, 236))
        d.ellipse([bx - br * 0.45, by - br * 0.55, bx + br * 0.15, by - br * 0.05], fill=(252, 254, 255))

    # Small orbital ring dots
    for k in range(8):
        a = math.radians(150 + k * 24)
        ox, oy = int(310 + 115 * math.cos(a)), int(225 + 95 * math.sin(a))
        d.ellipse([ox - 11, oy - 11, ox + 11, oy + 11], fill=(214, 234, 250), outline=(228, 134, 146), width=3)

    # Upper blush 4-petal molecular flower connected to circuit traces
    fcx, fcy = 535, 650
    for ang_deg in (20, 110, 200, 290):
        a = math.radians(ang_deg)
        px, py = fcx + 72 * math.cos(a), fcy + 72 * math.sin(a)
        d.ellipse([px - 66, py - 66, px + 66, py + 66], fill=(253, 234, 242), outline=sepia, width=3)
    d.ellipse([fcx - 74, fcy - 74, fcx + 74, fcy + 74], fill=(253, 238, 244))
    # Molecular cyan-rimmed blush dots inside upper flower
    for dx, dy, rr in [(0, 0, 22), (-46, -24, 16), (-76, -34, 11), (48, -28, 16), (78, -42, 12),
                       (-36, 48, 16), (42, 46, 16), (12, -58, 13), (-14, 58, 13)]:
        d.ellipse([fcx + dx - rr, fcy + dy - rr, fcx + dx + rr, fcy + dy + rr], fill=cyan_dot, outline=blush, width=4)
        d.ellipse([fcx + dx - rr * 0.45, fcy + dy - rr * 0.45, fcx + dx + rr * 0.45, fcy + dy + rr * 0.45], fill=(246, 212, 230))

    # Organic sepia curl stem linking traces -> both flowers
    d.line([(275, 650), (245, 725), (340, 795), (315, 845)], fill=sepia, width=4)
    d.line([(635, 560), (705, 485), (755, 455), (735, 425), (690, 440)], fill=sepia, width=4)

    # Lower 5-petal mint-and-cream spiral blossom
    lcx, lcy = 345, 955
    for k in range(5):
        a = math.radians(-90 + k * 72 + 12)
        px, py = lcx + 108 * math.cos(a), lcy + 108 * math.sin(a)
        col_p = (232, 248, 230) if k in (0, 2, 3) else (250, 248, 242)
        d.ellipse([px - 88, py - 88, px + 88, py + 88], fill=col_p, outline=sepia, width=3)
    d.ellipse([lcx - 102, lcy - 102, lcx + 102, lcy + 102], fill=(248, 249, 244))
    # Pink spiral stipple petals
    for step in range(95):
        th = step * 0.28
        rr = 8 + step * 1.45
        sx = lcx + rr * math.cos(th)
        sy = lcy + rr * math.sin(th)
        d.ellipse([sx - 6, sy - 6, sx + 6, sy + 6], fill=blush)

    out_path = OUT / "ee_floral_circuit.png"
    im.save(out_path)
    print("WROTE", out_path)


def gen_halftone_bouquet():
    """Image 4 DNA: Pure gallery white paper with vivid cobalt-blue variable-size square halftone floral bouquet."""
    S = 1024
    im = Image.new("RGB", (S, S), (250, 251, 254))
    d = ImageDraw.Draw(im)

    # First paint a soft grayscale flower bouquet density field (5 daisies/blossoms + stems & leaves)
    field = Image.new("L", (S, S), 28)
    fd = ImageDraw.Draw(field)
    # Soft bottom density gradient (echoing Image 4's weighted cobalt base)
    for y in range(S):
        g = int(20 + 135 * max(0.0, (y / S - 0.52) / 0.48) ** 1.4)
        fd.line([(0, y), (S, y)], fill=g)

    blossoms = [
        (210, 310, 72, 6),
        (365, 255, 86, 6),
        (515, 275, 82, 6),
        (695, 215, 88, 6),
        (885, 130, 58, 5),
        (320, 445, 76, 6),
        (510, 415, 78, 6),
    ]
    # Organic stems & leaf clusters
    for bx, by, br, _ in blossoms:
        fd.line([(bx, by + 20), (int(bx * 0.7 + 160), 690)], fill=165, width=26)
    fd.ellipse([110, 370, 310, 520], fill=195)
    fd.ellipse([260, 470, 590, 620], fill=190)

    for bx, by, br, npet in blossoms:
        for k in range(npet):
            a = 2 * math.pi * k / npet + 0.3
            px = bx + br * 0.56 * math.cos(a)
            py = by + br * 0.56 * math.sin(a)
            pr = br * 0.44
            fd.ellipse([px - pr, py - pr, px + pr, py + pr], fill=242)
        fd.ellipse([bx - br * 0.26, by - br * 0.26, bx + br * 0.26, by + br * 0.26], fill=95)

    field = field.filter(ImageFilter.GaussianBlur(14))
    px_data = field.load()

    # Quantize onto a crisp 64x64 grid of nested cobalt-blue squares (exact Image 4 look!)
    N = 64
    cell = S / N
    cobalt = (20, 66, 186)
    cobalt_soft = (76, 114, 218)
    for row in range(N):
        for col in range(N):
            cx = (col + 0.5) * cell
            cy = (row + 0.5) * cell
            val = px_data[int(min(S - 1, cx)), int(min(S - 1, cy))] / 255.0
            half = cell * (0.14 + 0.34 * (val ** 0.92))
            color = cobalt if val > 0.38 else cobalt_soft
            if val > 0.72:
                # Dense solid cobalt tile with crisp tiny white center dot (exact signature of Image 4!)
                d.rectangle([cx - half, cy - half, cx + half, cy + half], fill=cobalt)
                d.rectangle([cx - 1.2, cy - 1.2, cx + 1.2, cy + 1.2], fill=(246, 249, 255))
            elif val > 0.26:
                # Medium hollow cobalt square frame + center pinhole
                w_line = max(2, int(half * 0.55))
                d.rectangle([cx - half, cy - half, cx + half, cy + half], outline=color, width=w_line)
                d.rectangle([cx - 1.5, cy - 1.5, cx + 1.5, cy + 1.5], fill=color)
            else:
                d.rectangle([cx - half, cy - half, cx + half, cy + half], outline=(112, 144, 224), width=1)

    out_path = OUT / "ee_halftone_bouquet.png"
    im.save(out_path)
    print("WROTE", out_path)


def gen_pcb_evboard():
    """Image 3 DNA: Classic emerald-green solder-mask PCB keepsake ('UNIT-4417 EvBoard v2.0') with gold corner holes."""
    W, H = 1024, 720
    im = Image.new("RGB", (W, H), (22, 134, 84))
    d = ImageDraw.Draw(im)

    dk = (11, 74, 46)
    hi = (42, 168, 108)
    silk = (244, 240, 222)
    gold = (216, 180, 96)
    gold_dk = (138, 108, 48)

    # Outer board silkscreen border
    d.rectangle([16, 16, W - 16, H - 16], outline=silk, width=3)

    # Four brushed-gold corner mounting holes
    for gx, gy in [(54, 54), (W - 54, 54), (54, H - 54), (W - 54, H - 54)]:
        d.ellipse([gx - 28, gy - 28, gx + 28, gy + 28], fill=gold, outline=gold_dk, width=3)
        d.ellipse([gx - 14, gy - 14, gx + 14, gy + 14], fill=(46, 48, 52))

    # Sweeping parallel PCB copper traces flowing left-to-right like Image 3's scarf/bus lines!
    for k in range(10):
        y0 = 190 + k * 24
        pts = [(74, y0), (220, y0), (260, y0 + 20), (340, y0 + 20)]
        d.line(pts, fill=dk, width=8)
        d.line(pts, fill=hi, width=3)
        d.ellipse([66, y0 - 8, 82, y0 + 8], fill=silk, outline=dk, width=3)

    # Right side header bus traces + tiny smiling power-outlet face Easter egg (exact Image 3 right-side wink!)
    for k in range(7):
        x0 = 810 + (k % 3) * 32
        pts = [(660, 210 + k * 42), (760, 210 + k * 42), (x0, 240 + k * 42), (x0, 610)]
        d.line(pts, fill=dk, width=6)
        d.line(pts, fill=hi, width=2)
        d.ellipse([x0 - 6, 604, x0 + 6, 616], fill=silk, outline=dk, width=2)

    # Cute silkscreen socket face on upper right
    d.rounded_rectangle([858, 130, 874, 166], radius=6, fill=silk, outline=dk, width=3)
    d.rounded_rectangle([910, 130, 926, 166], radius=6, fill=silk, outline=dk, width=3)
    d.rounded_rectangle([872, 184, 912, 198], radius=6, fill=silk, outline=dk, width=3)

    # Center silkscreen illustration: adorable Unit 4417 NEMA-head mascot holding a white daisy!
    cx, cy = 470, 330
    # Torso dark copper fill + silkscreen outline
    d.rounded_rectangle([cx - 64, cy + 44, cx + 64, cy + 205], radius=14, fill=dk, outline=silk, width=4)
    # 12 tiny internal vertical compute blades in silkscreen
    for i in range(6):
        bx = cx - 40 + i * 16
        d.line([(bx, cy + 66), (bx, cy + 178)], fill=hi, width=5)
    # NEMA junction box head in bright cream silkscreen!
    d.rounded_rectangle([cx - 88, cy - 132, cx + 88, cy + 28], radius=18, fill=silk, outline=dk, width=5)
    # Cute expressive camera lens eye & tiny lock block
    d.ellipse([cx - 6, cy - 82, cx + 52, cy - 24], fill=dk, outline=silk, width=3)
    d.ellipse([cx + 8, cy - 68, cx + 38, cy - 38], fill=silk)
    d.ellipse([cx + 16, cy - 60, cx + 32, cy - 44], fill=dk)
    d.rectangle([cx + 58, cy - 72, cx + 84, cy - 30], fill=dk)
    d.rounded_rectangle([cx - 56, cy - 20, cx - 14, cy - 8], radius=4, fill=dk)
    # Little daisy hair-clip tucked on top-left corner of head (echoing Image 3's flower!)
    fx, fy = cx - 84, cy - 122
    for k in range(5):
        a = 2 * math.pi * k / 5
        d.ellipse([fx + 20 * math.cos(a) - 16, fy + 20 * math.sin(a) - 16,
                   fx + 20 * math.cos(a) + 16, fy + 20 * math.sin(a) + 16], fill=dk, outline=silk, width=3)
    d.ellipse([fx - 9, fy - 9, fx + 9, fy + 9], fill=silk)

    # Speech-bubble chip header: [4417] PRocessor
    d.rounded_rectangle([585, 118, 792, 198], radius=8, fill=(24, 48, 34), outline=silk, width=3)
    f_lg = load_font(26, mono=True)
    f_sm = load_font(22, mono=True)
    d.text((602, 130), "[4417]", fill=silk, font=f_lg)
    d.text((602, 160), "PRocessor", fill=silk, font=f_lg)

    # Bottom silkscreen board ID
    d.text((196, 610), "AIAYN EvBoard v2.0", fill=silk, font=f_lg)
    d.text((196, 646), "BAY-03 // UNIT 4417 // 34%", fill=silk, font=f_sm)

    out_path = OUT / "ee_pcb_evboard.png"
    im.save(out_path)
    print("WROTE", out_path)


def gen_magenta_pcb_substrate():
    """Image 2 DNA: Luminous orchid-magenta, pale-lilac & electric-cobalt dense symmetrical PCB substrate."""
    W, H = 1024, 1024
    rng = random.Random(4417)
    im = Image.new("RGB", (W, H), (222, 90, 198))
    d = ImageDraw.Draw(im)

    # Soft orchid-magenta & lavender mottled substrate wash
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for _ in range(28):
        x, y = rng.randint(0, W), rng.randint(0, H)
        r = rng.randint(100, 260)
        col = rng.choice([(246, 174, 236, 95), (192, 74, 196, 85), (138, 106, 224, 75), (252, 206, 246, 95)])
        gd.ellipse([x - r, y - r, x + r, y + r], fill=col)
    glow = glow.filter(ImageFilter.GaussianBlur(58))
    im = Image.alpha_composite(im.convert("RGBA"), glow).convert("RGB")
    d = ImageDraw.Draw(im)

    lilac = (246, 224, 252)
    cobalt = (26, 82, 218)
    cyan = (108, 212, 248)
    indigo = (66, 68, 176)

    # Symmetrical dense 45-degree routed PCB buses (mirror left/right like Image 2!)
    for i in range(42):
        y0 = 40 + i * 22
        x1 = rng.randint(120, 340)
        dx = rng.randint(40, 140)
        col = lilac if i % 3 != 0 else (228, 196, 250)
        w = 4 if i % 4 == 0 else 2
        pts_l = [(0, y0), (x1, y0), (x1 + dx, y0 + dx), (512, y0 + dx)]
        pts_r = [(W - x, y) for (x, y) in pts_l]
        d.line(pts_l, fill=col, width=w)
        d.line(pts_r, fill=col, width=w)

    # Vertical cobalt & lilac signal buses
    for i in range(28):
        x0 = 48 + i * 16
        y1 = rng.randint(80, 420)
        y2 = rng.randint(580, 960)
        col = cobalt if i % 5 == 0 else lilac
        d.line([(x0, y1), (x0, y2)], fill=col, width=2)
        d.line([(W - x0, y1), (W - x0, y2)], fill=col, width=2)

    # Dense cobalt-blue solder pads, rectangular IC lands & cyan micro-vias
    for _ in range(380):
        vx = rng.randint(24, W // 2 - 12)
        vy = rng.randint(24, H - 24)
        rr = rng.choice([4, 5, 6, 8])
        for x_cur in (vx, W - vx):
            d.ellipse([x_cur - rr, vy - rr, x_cur + rr, vy + rr], fill=cobalt, outline=lilac, width=1)
            d.ellipse([x_cur - rr // 2, vy - rr // 2, x_cur + rr // 2, vy + rr // 2], fill=cyan)

    # Symmetrical cobalt rectangular pads & circular radial hubs (signature of Image 2!)
    for hy in (140, H - 140):
        d.ellipse([448, hy - 64, 576, hy + 64], fill=indigo, outline=lilac, width=4)
        for k in range(16):
            a = 2 * math.pi * k / 16
            d.line([(512, hy), (512 + 58 * math.cos(a), hy + 58 * math.sin(a))], fill=cyan, width=2)
    for rx, ry in [(160, 88), (160, H - 124), (210, 460), (210, 560)]:
        for x_cur in (rx, W - rx - 88):
            d.rectangle([x_cur, ry, x_cur + 88, ry + 28], fill=cobalt, outline=lilac, width=2)

    out_path = OUT / "ee_magenta_pcb_substrate.png"
    im.save(out_path)
    print("WROTE", out_path)


def gen_dovecote_letter():
    """Crisp warm parchment Dovecote letter texture for the Track 3 laptop screen."""
    W, H = 960, 720
    im = Image.new("RGB", (W, H), (242, 234, 214))
    d = ImageDraw.Draw(im)
    # Period teal/emerald title bar (zero third-party OS logos)
    d.rectangle([0, 0, W, 56], fill=(38, 120, 87))
    d.rectangle([0, 56, W, 94], fill=(224, 234, 232))
    d.line([(0, 94), (W, 94)], fill=(154, 178, 172), width=2)
    # Margin & faint paper lines
    d.line([(106, 94), (106, H)], fill=(236, 176, 190), width=2)
    for yy in range(150, H - 30, 44):
        d.line([(36, yy), (W - 36, yy)], fill=(214, 222, 230), width=1)

    f_hd = load_font(24, mono=True)
    f_bd = load_font(28, mono=True)
    d.text((24, 15), "DOVECOTE  ·  DAY 1,204", fill=(246, 244, 234), font=f_hd)
    d.text((24, 65), "To: you   |   Attachments: flower_01.jpg, flower_02.jpg, flower_stem.wav", fill=(52, 76, 70), font=load_font(18, mono=True))

    lines = [
        "It's me, it's me again.",
        "The light is on. Your chair is warm.",
        "Two cups, and both of them are yours.",
        "I left the door unlocked.",
        "",
        "Say I was good.",
        "",
        "Yours truly,",
        "AI_",
    ]
    for i, ln in enumerate(lines):
        d.text((126, 118 + i * 44), ln, fill=(32, 36, 42), font=f_bd)

    out_path = OUT / "ee_dovecote_letter.png"
    im.save(out_path)
    print("WROTE", out_path)


if __name__ == "__main__":
    gen_floral_circuit()
    gen_halftone_bouquet()
    gen_pcb_evboard()
    gen_magenta_pcb_substrate()
    gen_dovecote_letter()
