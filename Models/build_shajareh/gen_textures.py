#!/usr/bin/env python3
"""Generate all bespoke high-resolution textures for Shajareh Tayyebeh Primary School,
its iconic hand-painted mural gate, Persian school signboard, classroom chalkboard,
weathered tricolor flag, regional asphalt, and 4K aerospace rocket fuselage stencils & PCBs.

All textures are written to Models/shajareh_textures/ and packed directly into the final .blend.
"""
import math
import os
import random
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, features

HERE = Path(__file__).resolve().parent
MODELS_DIR = HERE.parent
OUT = MODELS_DIR / 'shajareh_textures'
OUT.mkdir(parents=True, exist_ok=True)


def _load_font(size, style='mono'):
    cands = {
        'mono': [
            '/usr/share/fonts/TTF/DejaVuSansMono-Bold.ttf',
            '/usr/share/fonts/liberation/LiberationMono-Bold.ttf',
            '/usr/share/fonts/TTF/DejaVuSans-Bold.ttf',
        ],
        'sans': [
            '/usr/share/fonts/TTF/DejaVuSans-Bold.ttf',
            '/usr/share/fonts/liberation/LiberationSans-Bold.ttf',
        ],
        'fa': [
            '/usr/share/fonts/noto/NotoKufiArabic-Bold.ttf',
            '/usr/share/fonts/noto/NotoNaskhArabic-Medium.ttf',
            '/usr/share/fonts/noto/NotoSansArabicUI-Bold.ttf',
            '/usr/share/fonts/TTF/DejaVuSans-Bold.ttf',
        ],
    }
    for p in cands.get(style, cands['mono']):
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def _add_noise(im, sigma=4.5, seed=42):
    arr = np.asarray(im, dtype=np.float32)
    rng = np.random.default_rng(seed)
    n = rng.normal(0.0, sigma, arr.shape[:2] + (1,)).astype(np.float32)
    arr[:, :, :3] = np.clip(arr[:, :, :3] + n, 0, 255)
    return Image.fromarray(arr.astype(np.uint8))


def _soft_blob(layer, cx, cy, rx, ry, color, blur=0):
    d = ImageDraw.Draw(layer)
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=color)


# =============================================================================
# 1. ICONIC HAND-PAINTED SCHOOL GATE MURAL (Reference Image 2!)
# =============================================================================
def gen_mural_gate():
    """2048x2048 hand-painted airbrushed children's school gate mural matching Reference Image 2:
    - Cerulean-blue painted metal sky with soft white clouds & grass floor
    - Joyful girl in white hijab, pink long-sleeve tunic/pants & yellow backpack, outstretched arms
    - Lush stylized round-canopy green trees with dark brown branching trunks on right
    - Smiling cartoon open book running on lower right + cheerful blue eraser character at bottom
    - Subtle steel-door vertical seam, painted weathering, scratches & lower schoolyard dust
    """
    W, H = 2048, 2048
    # Sky gradient (deep cerulean top -> light luminous aqua-sky mid -> meadow green base)
    yy = np.linspace(0.0, 1.0, H)[:, None]
    xx = np.linspace(0.0, 1.0, W)[None, :]
    r = np.where(yy < 0.72, 42 + 88 * (yy / 0.72), 130 - 72 * ((yy - 0.72) / 0.28))
    g = np.where(yy < 0.72, 132 + 78 * (yy / 0.72), 210 - 72 * ((yy - 0.72) / 0.28))
    b = np.where(yy < 0.72, 204 + 28 * (yy / 0.72), 232 - 165 * ((yy - 0.72) / 0.28))
    # Subtle soft sky wash variation
    wash = 12.0 * np.sin(xx * 5.2 + 0.4) * np.cos(yy * 4.1)
    rgb = np.stack([np.clip(r + wash, 0, 255), np.clip(g + wash, 0, 255), np.clip(b + wash * 0.6, 0, 255)], axis=-1).astype(np.uint8)
    base = Image.fromarray(rgb, 'RGB').convert('RGBA')

    # Soft airbrushed white clouds in upper sky
    clouds = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    cd = ImageDraw.Draw(clouds)
    for (cx, cy, rx, ry, a) in [
        (360, 420, 210, 95, 185), (530, 380, 185, 110, 195), (710, 420, 195, 90, 175),
        (1240, 290, 220, 95, 170), (1440, 330, 190, 88, 165), (960, 560, 170, 75, 130),
        (260, 660, 160, 70, 125),
    ]:
        cd.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(238, 246, 252, a))
    clouds = clouds.filter(ImageFilter.GaussianBlur(26))
    base = Image.alpha_composite(base, clouds)

    # Lush stylized green rolling lawn along bottom
    lawn = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lawn)
    ld.ellipse([-260, 1460, 1250, 2220], fill=(74, 152, 72, 245))
    ld.ellipse([780, 1500, 2320, 2240], fill=(64, 142, 66, 245))
    ld.rectangle([0, 1680, W, H], fill=(56, 128, 58, 255))
    lawn = lawn.filter(ImageFilter.GaussianBlur(10))
    base = Image.alpha_composite(base, lawn)

    # Stylized airbrushed round-canopy trees on the RIGHT half (matching Image 2!)
    trees = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(trees)
    # Midground tree behind girl's left arm
    for (cx, cy, rx, ry, col) in [
        (1060, 880, 210, 260, (34, 112, 46, 235)),
        (1040, 760, 175, 185, (46, 134, 54, 235)),
        (1140, 960, 165, 175, (28, 96, 40, 230)),
        # Huge foreground right tree (exact Image 2 right canopy!)
        (1710, 640, 360, 420, (24, 96, 38, 245)),
        (1580, 500, 270, 300, (38, 122, 48, 245)),
        (1840, 820, 310, 340, (22, 88, 36, 245)),
        (1720, 360, 240, 260, (54, 142, 60, 240)),
        (1460, 780, 220, 240, (32, 108, 44, 235)),
    ]:
        td.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=col)
    trees = trees.filter(ImageFilter.GaussianBlur(18))
    base = Image.alpha_composite(base, trees)

    # Tree trunks and curving branches (hand-painted mural brown with dark outlines)
    d = ImageDraw.Draw(base)
    def draw_trunk(x0, y0, x1, y1, w0, w1):
        d.polygon([
            (x0 - w0, y0), (x0 + w0, y0), (x1 + w1, y1), (x1 - w1, y1)
        ], fill=(116, 78, 52, 255), outline=(66, 42, 26, 255))

    # Left-of-right tree trunk & branches
    draw_trunk(1120, 1620, 1105, 1050, 38, 24)
    d.line([(1105, 1220), (1010, 1040)], fill=(96, 62, 40, 255), width=22)
    d.line([(1110, 1180), (1210, 1020)], fill=(96, 62, 40, 255), width=20)
    # Right big tree trunk & forked branches
    draw_trunk(1760, 1740, 1735, 980, 62, 36)
    d.line([(1735, 1220), (1560, 960)], fill=(96, 62, 40, 255), width=32)
    d.line([(1740, 1160), (1890, 920)], fill=(96, 62, 40, 255), width=30)
    d.line([(1735, 1080), (1710, 860)], fill=(96, 62, 40, 255), width=24)

    # Soft flowers & grass blades on lower lawn
    rng = random.Random(4417)
    for _ in range(95):
        gx = rng.randint(40, 2000)
        gy = rng.randint(1680, 2020)
        d.line([(gx, gy), (gx + rng.randint(-18, 18), gy - rng.randint(35, 85))],
               fill=(36, 108, 44, 220), width=rng.randint(4, 9))
    for (fx, fy, fcol) in [
        (220, 1880, (242, 134, 152, 245)), (410, 1930, (248, 156, 174, 245)),
        (610, 1900, (244, 140, 158, 245)), (1080, 1920, (250, 180, 196, 240)),
        (1340, 1940, (246, 136, 156, 245)), (1890, 1890, (248, 166, 182, 245)),
    ]:
        for k in range(6):
            ang = k * math.pi / 3.0
            px = fx + math.cos(ang) * 32
            py = fy + math.sin(ang) * 32
            d.ellipse([px - 22, py - 22, px + 22, py + 22], fill=fcol)
        d.ellipse([fx - 18, fy - 18, fx + 18, fy + 18], fill=(248, 220, 96, 255))

    # =========================================================================
    # JOYFUL LITTLE GIRL IN WHITE HIJAB, PINK OUTFIT & YELLOW BACKPACK (Left-Center)
    # =========================================================================
    ink = (52, 44, 48, 255)
    pink_main = (232, 150, 164, 255)
    pink_hi = (246, 180, 190, 255)
    pink_sh = (198, 114, 132, 255)
    skin = (242, 210, 182, 255)
    hijab_w = (238, 240, 242, 255)
    hijab_sh = (196, 206, 214, 255)
    pack_y = (236, 188, 92, 255)
    pack_sh = (196, 144, 58, 255)

    # Yellow backpack peeking behind right torso
    d.rounded_rectangle([620, 1020, 845, 1310], radius=56, fill=pack_y, outline=ink, width=10)
    d.arc([645, 1060, 825, 1270], start=280, end=80, fill=pack_sh, width=10)

    # Running pink legs + blue/grey shoes
    # Back leg (extending right)
    d.polygon([(645, 1390), (775, 1410), (880, 1560), (790, 1625), (655, 1485)], fill=pink_sh, outline=ink, width=9)
    d.ellipse([800, 1540, 950, 1660], fill=(82, 92, 112, 255), outline=ink, width=9)
    # Front leg (striding forward left)
    d.polygon([(465, 1385), (610, 1405), (560, 1690), (435, 1680)], fill=pink_main, outline=ink, width=9)
    d.ellipse([360, 1645, 555, 1755], fill=(74, 86, 108, 255), outline=ink, width=9)

    # Outstretched pink arms & joyful open hands
    # Left arm (viewer's left, stretching up-left)
    d.polygon([(450, 1110), (410, 1215), (175, 1030), (225, 935)], fill=pink_main, outline=ink, width=9)
    # Right arm (viewer's right, stretching up-right)
    d.polygon([(670, 1115), (710, 1215), (960, 1015), (910, 915)], fill=pink_main, outline=ink, width=9)

    # Hands (cute rounded open 5-finger waving cartoon hands matching Image 2!)
    def draw_hand(cx, cy, flip=1):
        d.ellipse([cx - 44, cy - 40, cx + 44, cy + 40], fill=skin, outline=ink, width=7)
        for ang_deg, ln in [(-62, 54), (-32, 64), (-2, 68), (28, 62), (58, 48)]:
            a = math.radians(ang_deg * flip - 90)
            ex = cx + math.cos(a) * ln * flip
            ey = cy + math.sin(a) * ln
            # Rounded finger capsules
            d.line([(cx, cy), (ex, ey)], fill=ink, width=24)
            d.ellipse([ex - 12, ey - 12, ex + 12, ey + 12], fill=ink)
            d.line([(cx, cy), (ex, ey)], fill=skin, width=13)
            d.ellipse([ex - 7, ey - 7, ex + 7, ey + 7], fill=skin)
        d.ellipse([cx - 34, cy - 30, cx + 34, cy + 30], fill=skin)

    draw_hand(185, 965, flip=-1)
    draw_hand(945, 945, flip=1)

    # Pink school tunic torso + collar + waist seam + buttons
    d.polygon([
        (425, 1075), (695, 1075), (748, 1415), (415, 1415)
    ], fill=pink_main, outline=ink, width=10)
    d.polygon([
        (455, 1100), (620, 1100), (645, 1390), (445, 1390)
    ], fill=pink_hi)
    # Backpack straps across shoulders
    d.line([(475, 1085), (495, 1275)], fill=pack_y, width=26)
    d.line([(655, 1085), (635, 1275)], fill=pack_y, width=26)
    d.line([(475, 1085), (495, 1275)], fill=ink, width=5)
    d.line([(655, 1085), (635, 1275)], fill=ink, width=5)
    # Cute rounded pocket & tunic buttons
    d.rounded_rectangle([475, 1280, 565, 1365], radius=16, fill=pink_sh, outline=ink, width=6)
    for by in (1160, 1225, 1290):
        d.ellipse([575, by, 598, by + 23], fill=(248, 240, 232, 255), outline=ink, width=5)

    # White hijab hood & draped scarf around chin/shoulders (iconic silhouette from Image 2!)
    d.ellipse([330, 585, 760, 1135], fill=hijab_w, outline=ink, width=11)
    d.arc([348, 608, 742, 1110], start=10, end=170, fill=hijab_sh, width=24)
    # Draped lower scarf over shoulders
    d.chord([370, 920, 740, 1165], start=0, end=180, fill=hijab_w, outline=ink, width=10)

    # Warm joyful face inside hijab oval
    d.ellipse([392, 685, 695, 1020], fill=skin, outline=ink, width=9)
    # Soft rosy cheeks
    cheeks = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    chd = ImageDraw.Draw(cheeks)
    chd.ellipse([412, 855, 488, 912], fill=(238, 128, 140, 125))
    chd.ellipse([596, 845, 672, 902], fill=(238, 128, 140, 125))
    cheeks = cheeks.filter(ImageFilter.GaussianBlur(14))
    base = Image.alpha_composite(base, cheeks)
    d = ImageDraw.Draw(base)

    # Big bright cartoon eyes + lashes + arched eyebrows
    for (ex, ey, rx, ry) in [(474, 805, 34, 46), (594, 795, 34, 46)]:
        d.ellipse([ex - rx, ey - ry, ex + rx, ey + ry], fill=(252, 252, 252, 255), outline=ink, width=7)
        d.ellipse([ex - 16, ey - 20, ex + 18, ey + 24], fill=(42, 36, 38, 255))
        d.ellipse([ex - 6, ey - 14, ex + 8, ey], fill=(255, 255, 255, 255))
    d.arc([432, 720, 512, 775], start=190, end=345, fill=ink, width=8)
    d.arc([556, 712, 636, 765], start=195, end=350, fill=ink, width=8)
    # Cute button nose
    d.arc([512, 830, 558, 875], start=35, end=180, fill=ink, width=7)
    # Big radiant open smile with upper teeth tucked cleanly INSIDE the mouth chord!
    d.chord([462, 868, 618, 984], start=4, end=176, fill=(142, 48, 62, 255), outline=ink, width=8)
    d.rectangle([488, 926, 592, 945], fill=(250, 248, 244, 255))
    d.ellipse([506, 950, 574, 980], fill=(228, 114, 130, 255))
    d.chord([462, 868, 618, 984], start=4, end=176, fill=None, outline=ink, width=8)

    # =========================================================================
    # CHEERFUL RUNNING BLUE ERASER CHARACTER (Bottom-Center, matching Image 2!)
    # =========================================================================
    d.rounded_rectangle([830, 1590, 1020, 1930], radius=44, fill=(76, 134, 192, 255), outline=ink, width=9)
    d.rounded_rectangle([830, 1590, 1020, 1745], radius=40, fill=(116, 174, 224, 255), outline=ink, width=9)
    # Cartoon face on eraser
    for (ex, ey) in [(892, 1710), (962, 1705)]:
        d.ellipse([ex - 20, ey - 28, ex + 20, ey + 28], fill=(252, 252, 252, 255), outline=ink, width=6)
        d.ellipse([ex - 9, ey - 10, ex + 10, ey + 14], fill=ink)
    d.arc([886, 1748, 970, 1812], start=10, end=170, fill=ink, width=7)

    # =========================================================================
    # JOYFUL RUNNING CARTOON OPEN BOOK CHARACTER (Lower Right, matching Image 2!)
    # =========================================================================
    bk_red = (188, 92, 68, 255)
    bk_page = (244, 236, 214, 255)
    # Arms & gloved cartoon hands waving
    d.line([(1350, 1560), (1185, 1465)], fill=ink, width=22)
    d.line([(1350, 1560), (1185, 1465)], fill=(246, 244, 238, 255), width=12)
    d.ellipse([1130, 1415, 1225, 1500], fill=(246, 244, 238, 255), outline=ink, width=8)
    d.line([(1810, 1560), (1955, 1460)], fill=ink, width=22)
    d.line([(1810, 1560), (1955, 1460)], fill=(246, 244, 238, 255), width=12)
    # Book cover (left brown-terracotta front cover + thick white pages edge on right)
    d.polygon([(1290, 1345), (1680, 1300), (1860, 1845), (1440, 1930)], fill=bk_red, outline=ink, width=11)
    d.polygon([(1680, 1300), (1795, 1318), (1960, 1825), (1860, 1845)], fill=bk_page, outline=ink, width=10)
    # Page lines along book edge
    for k in range(1, 5):
        t = k / 5.0
        x0 = 1680 + (1795 - 1680) * t
        y0 = 1300 + (1318 - 1300) * t
        x1 = 1860 + (1960 - 1860) * t
        y1 = 1845 + (1825 - 1845) * t
        d.line([(x0, y0), (x1, y1)], fill=(154, 142, 126, 255), width=4)
    # Big expressive cartoon eyes & joyful grin on the book cover
    for (ex, ey) in [(1468, 1520), (1605, 1495)]:
        d.ellipse([ex - 42, ey - 58, ex + 42, ey + 58], fill=(252, 252, 252, 255), outline=ink, width=8)
        d.ellipse([ex - 20, ey - 26, ex + 20, ey + 28], fill=(38, 34, 36, 255))
        d.ellipse([ex - 8, ey - 18, ex + 8, ey - 2], fill=(255, 255, 255, 255))
    d.chord([1455, 1605, 1695, 1765], start=8, end=174, fill=(116, 40, 46, 255), outline=ink, width=9)
    d.rectangle([1494, 1686, 1656, 1708], fill=(250, 248, 244, 255))
    d.ellipse([1530, 1718, 1626, 1758], fill=(216, 98, 110, 255))
    d.chord([1455, 1605, 1695, 1765], start=8, end=174, fill=None, outline=ink, width=9)

    # =========================================================================
    # WEATHERED PAINTED SHEET-METAL GATE DETAILS (vertical door seam, scratches, lower dust)
    # =========================================================================
    # Vertical sheet-metal panel weld/seam down the right-center (exact detail from Image 2!)
    d.line([(1140, 0), (1140, H)], fill=(28, 46, 62, 140), width=8)
    d.line([(1147, 0), (1147, H)], fill=(195, 224, 242, 85), width=4)
    # Subtle dust & chalky splash along bottom 14% of metal gate
    dust = np.zeros((H, W, 4), dtype=np.float32)
    rng_np = np.random.default_rng(707)
    noise_2d = rng_np.uniform(0.6, 1.0, (H, W)).astype(np.float32)
    bot_mask = np.clip((yy - 0.80) / 0.20, 0.0, 1.0) ** 1.7 * 0.48 * noise_2d
    dust[:, :, 0] = 178
    dust[:, :, 1] = 166
    dust[:, :, 2] = 148
    dust[:, :, 3] = bot_mask * 255.0
    base = Image.alpha_composite(base, Image.fromarray(dust.astype(np.uint8), 'RGBA'))

    # Subtle weathered scratches & brush grain
    base = _add_noise(base.convert('RGB'), sigma=4.2, seed=101)
    base.save(OUT / 'shj_mural_gate.png')


# =============================================================================
# 2. GROUND-FLOOR PORCH WALL MURAL (Visible under veranda in Image 2!)
# =============================================================================
def gen_porch_mural():
    W, H = 2048, 512
    yy = np.linspace(0.0, 1.0, H)[:, None]
    r = np.where(yy < 0.62, 62 + 84 * (yy / 0.62), 78 - 20 * ((yy - 0.62) / 0.38))
    g = np.where(yy < 0.62, 168 + 44 * (yy / 0.62), 156 - 35 * ((yy - 0.62) / 0.38))
    b = np.where(yy < 0.62, 212 + 24 * (yy / 0.62), 82 - 22 * ((yy - 0.62) / 0.38))
    arr = np.broadcast_to(np.stack([r, g, b], axis=-1), (H, W, 3)).astype(np.uint8).copy()
    im = Image.fromarray(arr, 'RGB').convert('RGBA')
    d = ImageDraw.Draw(im)
    # Painted sun, clouds, rolling green hills, little stylized school trees & flowers
    d.ellipse([180, 48, 300, 168], fill=(246, 212, 92, 240))
    for cx in (520, 980, 1460, 1820):
        d.ellipse([cx - 95, 55, cx + 95, 135], fill=(238, 246, 250, 185))
        d.ellipse([cx - 50, 35, cx + 65, 120], fill=(244, 250, 252, 195))
    # Rolling hills & colorful flowers
    for hx, hw, col in [(250, 420, (82, 162, 76, 255)), (860, 520, (68, 148, 68, 255)),
                        (1480, 480, (86, 168, 78, 255)), (1920, 380, (64, 142, 64, 255))]:
        d.ellipse([hx - hw, 260, hx + hw, 620], fill=col)
    for tx in (420, 1140, 1680):
        d.rectangle([tx - 16, 245, tx + 16, 395], fill=(116, 78, 52, 255))
        d.ellipse([tx - 78, 130, tx + 78, 275], fill=(42, 128, 56, 245))
    # Subtle rainbow arch
    for i, col in enumerate([(228, 88, 92, 175), (242, 168, 76, 175), (246, 224, 92, 175),
                             (88, 182, 102, 175), (82, 152, 224, 175)]):
        pad = i * 14
        d.arc([620 + pad, 85 + pad, 1060 - pad, 520 - pad], start=195, end=345, fill=col, width=15)
    # Weathering dust near bottom
    im = _add_noise(im.convert('RGB'), sigma=5.5, seed=202)
    im.save(OUT / 'shj_porch_mural.png')


# =============================================================================
# 3. AUTHENTIC IRANIAN PRIMARY SCHOOL SIGNBOARD (Shajareh Tayyebeh)
# =============================================================================
def gen_school_sign():
    W, H = 1024, 384
    im = Image.new('RGB', (W, H), (236, 234, 224))
    d = ImageDraw.Draw(im)
    # Classic emerald-green and slate-blue Iranian school plaque border
    d.rectangle([12, 12, W - 12, H - 12], outline=(34, 108, 76), width=10)
    d.rectangle([28, 28, W - 28, H - 28], outline=(48, 124, 168), width=4)
    # Top header strip
    d.rectangle([32, 32, W - 32, 104], fill=(32, 102, 74))

    has_raqm = features.check('raqm')
    f_top = _load_font(34, 'fa')
    f_main = _load_font(62, 'fa')
    f_sub = _load_font(26, 'sans')

    top_fa = 'آموزش و پرورش شهرستان میناب'
    main_fa = 'دبستان دخترانه شجره طیبه'
    sub_en = 'SHAJAREH TAYYEBEH PRIMARY SCHOOL'

    kw = {'direction': 'rtl'} if has_raqm else {}
    try:
        d.text((W // 2, 68), top_fa, fill=(242, 244, 238), font=f_top, anchor='mm', **kw)
        d.text((W // 2, 198), main_fa, fill=(24, 58, 92), font=f_main, anchor='mm', **kw)
    except Exception:
        d.text((W // 2, 198), sub_en, fill=(24, 58, 92), font=_load_font(38, 'sans'), anchor='mm')
    d.text((W // 2, 312), sub_en, fill=(64, 96, 84), font=f_sub, anchor='mm')
    # Subtle sun-bleaching & enamel dust
    im = _add_noise(im, sigma=4.0, seed=303)
    im.save(OUT / 'shj_school_sign.png')


# =============================================================================
# 4. 4K AEROSPACE ROCKET HULL LIVERY + ROUGHNESS + PANEL/RIVET BUMP ATLAS
# =============================================================================
def gen_rocket_hull_maps():
    """Generate 4096x1024 Albedo + 2048x512 Roughness & Bump maps for the rocket's cylindrical fuselage.
    UV U runs nose (0.0) -> tail (1.0); UV V runs circumference (0.0 .. 1.0).
    """
    W, H = 4096, 1024
    # Base aerospace low-observability matte slate-olive-grey finish with subtle panel-by-panel tonal shifts
    rng = np.random.default_rng(4417)
    base = np.zeros((H, W, 3), dtype=np.float32)
    base[:, :, 0] = 94
    base[:, :, 1] = 100
    base[:, :, 2] = 96

    rough = np.full((H, W), 124, dtype=np.float32)
    bump = np.full((H, W), 128, dtype=np.float32)

    # Panel station axial joints (matching the 5 structural bays!)
    stations_u = [0.0, 0.13, 0.29, 0.53, 0.77, 0.92, 1.0]
    circum_v = [0.0, 0.25, 0.50, 0.75, 1.0]
    for i in range(len(stations_u) - 1):
        x0, x1 = int(stations_u[i] * W), int(stations_u[i + 1] * W)
        for j in range(len(circum_v) - 1):
            y0, y1 = int(circum_v[j] * H), int(circum_v[j + 1] * H)
            delta = rng.uniform(-7.0, 7.0)
            base[y0:y1, x0:x1, :] += delta
            rough[y0:y1, x0:x1] += rng.uniform(-14.0, 14.0)

    # Subtle airflow weathering streaks along U (nose -> tail)
    streak_1d = rng.normal(0.0, 1.0, (H, 64)).astype(np.float32)
    streak = np.array(Image.fromarray(((streak_1d * 20 + 128).clip(0, 255)).astype(np.uint8)).resize((W, H), Image.BILINEAR), dtype=np.float32) - 128.0
    base += streak[:, :, None] * 0.16
    rough = np.clip(rough + streak * 0.45, 55, 225)

    # Aft heat/soot darkening toward tail nozzle (u > 0.84)
    uu = np.linspace(0.0, 1.0, W)[None, :]
    soot = np.clip((uu - 0.82) / 0.18, 0.0, 1.0) ** 1.8
    base *= (1.0 - 0.42 * soot[:, :, None])
    rough = np.clip(rough + 65.0 * soot, 50, 240)

    im_alb = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), 'RGB')
    im_rgh = Image.fromarray(np.clip(rough, 0, 255).astype(np.uint8), 'L')
    im_bmp = Image.fromarray(np.clip(bump, 0, 255).astype(np.uint8), 'L')

    da = ImageDraw.Draw(im_alb)
    dr = ImageDraw.Draw(im_rgh)
    db = ImageDraw.Draw(im_bmp)

    # Draw recessed panel seams + countersunk flush rivet rows along every bay joint
    for u in stations_u[1:-1]:
        x = int(u * W)
        da.line([(x, 0), (x, H)], fill=(42, 46, 44), width=4)
        db.line([(x, 0), (x, H)], fill=40, width=5)
        dr.line([(x, 0), (x, H)], fill=205, width=5)
        # Double row of flush aerospace rivets flanking each circumferential splice ring
        for dx in (-16, 16):
            for y in range(14, H, 28):
                da.ellipse([x + dx - 3, y - 3, x + dx + 3, y + 3], fill=(64, 68, 66), outline=(128, 134, 130))
                db.ellipse([x + dx - 3, y - 3, x + dx + 3, y + 3], fill=84, outline=162)

    for v in circum_v[1:-1]:
        y = int(v * H)
        da.line([(0, y), (W, y)], fill=(46, 50, 48), width=3)
        db.line([(0, y), (W, y)], fill=48, width=4)
        for x in range(18, W, 38):
            for dy in (-12, 12):
                da.ellipse([x - 2, y + dy - 2, x + 2, y + dy + 2], fill=(68, 72, 70))
                db.ellipse([x - 2, y + dy - 2, x + 2, y + dy + 2], fill=92)

    # Flush rectangular inspection access hatches cleanly placed clear of stencil lines!
    hatches = [
        (0.165, 0.04, 0.255, 0.16), (0.165, 0.54, 0.255, 0.66),
        (0.350, 0.04, 0.470, 0.16), (0.590, 0.54, 0.710, 0.66),
        (0.805, 0.05, 0.885, 0.18),
    ]
    for (u0, v0, u1, v1) in hatches:
        x0, y0, x1, y1 = int(u0 * W), int(v0 * H), int(u1 * W), int(v1 * H)
        da.rectangle([x0, y0, x1, y1], outline=(38, 42, 40), width=4)
        db.rectangle([x0, y0, x1, y1], outline=44, width=5)
        dr.rectangle([x0, y0, x1, y1], outline=196, width=5)
        for fx in range(x0 + 18, x1 - 12, 44):
            for fy in (y0 + 12, y1 - 12):
                da.ellipse([fx - 4, fy - 4, fx + 4, fy + 4], fill=(132, 138, 134), outline=(44, 48, 46))
                db.ellipse([fx - 4, fy - 4, fx + 4, fy + 4], fill=175, outline=72)

    # High-contrast tactical band (muted aerospace ochre-yellow ring behind seeker + crimson safe/arm band)
    bx0, bx1 = int(0.135 * W), int(0.155 * W)
    da.rectangle([bx0, 0, bx1, H], fill=(196, 152, 48))
    dr.rectangle([bx0, 0, bx1, H], fill=110)
    px0, px1 = int(0.302 * W), int(0.314 * W)
    da.rectangle([px0, 0, px1, H], fill=(148, 52, 44))

    # Photometric black/white roll-tracking fiducial target marks
    for (u_f, v_f) in [(0.20, 0.44), (0.20, 0.92), (0.68, 0.44), (0.68, 0.92)]:
        cx, cy = int(u_f * W), int(v_f * H)
        r_f = 28
        da.ellipse([cx - r_f, cy - r_f, cx + r_f, cy + r_f], fill=(224, 224, 218), outline=(28, 30, 32), width=3)
        da.pieslice([cx - r_f, cy - r_f, cx + r_f, cy + r_f], start=0, end=90, fill=(28, 30, 32))
        da.pieslice([cx - r_f, cy - r_f, cx + r_f, cy + r_f], start=180, end=270, fill=(28, 30, 32))

    # Crisp aerospace technical stencils — upper band (starboard, v ~ 0.30) upright,
    # lower band (port, v ~ 0.78) rotated 180 deg so BOTH sides read right-side-up on the 3D cylinder!
    f_lg = _load_font(34, 'mono')
    f_md = _load_font(22, 'mono')
    f_sm = _load_font(16, 'mono')
    st_col = (218, 220, 212)
    st_dk = (32, 36, 34)
    st_warn = (220, 174, 58)

    def _draw_stencil_band(band_im, flip_180=False):
        td = ImageDraw.Draw(band_im)
        yc = band_im.height // 2
        td.text((int(0.175 * W), yc - 32), 'UNIT 4417 // LOT 034-A', fill=st_col, font=f_lg)
        td.text((int(0.175 * W), yc + 12), 'STA 072 — GUIDANCE / SEEKER BAY', fill=st_warn, font=f_sm)
        td.text((int(0.345 * W), yc - 26), 'NO STEP   •   HOIST POINT', fill=st_col, font=f_md)
        td.text((int(0.345 * W), yc + 12), 'SAFE / ARM INTERLOCK — TORQUE 18 N·m', fill=st_dk, font=f_sm)
        td.text((int(0.575 * W), yc - 26), 'FUEL JP-10  //  MAX PRESS 420 PSI', fill=st_col, font=f_md)
        td.text((int(0.575 * W), yc + 12), 'STATIC PORT — DO NOT PAINT OR OBSTRUCT', fill=st_warn, font=f_sm)
        td.text((int(0.805 * W), yc - 20), 'EXHAUST ZONE — KEEP CLEAR 15M', fill=(214, 96, 78), font=f_sm)
        return band_im.rotate(180) if flip_180 else band_im

    b_top = _draw_stencil_band(Image.new('RGBA', (W, 120), (0, 0, 0, 0)), flip_180=True)
    b_bot = _draw_stencil_band(Image.new('RGBA', (W, 120), (0, 0, 0, 0)), flip_180=False)
    im_alb_rgba = im_alb.convert('RGBA')
    im_alb_rgba.alpha_composite(b_top, (0, int(0.24 * H)))
    im_alb_rgba.alpha_composite(b_bot, (0, int(0.73 * H)))
    im_alb = im_alb_rgba.convert('RGB')
    da = ImageDraw.Draw(im_alb)

    # Hoist lug triangular markers
    for u_h in (0.31, 0.72):
        for v_h in (0.25, 0.75):
            cx, cy = int(u_h * W), int(v_h * H)
            da.polygon([(cx, cy - 18), (cx - 14, cy + 12), (cx + 14, cy + 12)], fill=st_warn, outline=st_dk)

    im_alb = _add_noise(im_alb, sigma=3.0, seed=404)
    im_alb.save(OUT / 'shj_rocket_hull_albedo.png')
    im_rgh.resize((2048, 512), Image.BILINEAR).save(OUT / 'shj_rocket_hull_rough.png')
    im_bmp.resize((2048, 512), Image.BILINEAR).save(OUT / 'shj_rocket_hull_bump.png')


# =============================================================================
# 5. INTERNAL AVIONICS PCB TEXTURE (Hidden inside guidance bay!)
# =============================================================================
def gen_rocket_pcb():
    W, H = 1024, 1024
    im = Image.new('RGB', (W, H), (16, 78, 54))
    d = ImageDraw.Draw(im)
    rng = random.Random(4417)
    # Copper/gold ground-plane border & mounting holes
    d.rectangle([18, 18, W - 18, H - 18], outline=(204, 168, 72), width=6)
    for (hx, hy) in [(54, 54), (W - 54, 54), (54, H - 54), (W - 54, H - 54)]:
        d.ellipse([hx - 24, hy - 24, hx + 24, hy + 24], fill=(214, 178, 78), outline=(14, 42, 30), width=4)
        d.ellipse([hx - 12, hy - 12, hx + 12, hy + 12], fill=(12, 16, 18))
    # Dense bus traces
    for i in range(65):
        y = 95 + i * 13
        x0 = rng.randint(60, 260)
        x1 = rng.randint(520, 940)
        col = (34, 134, 88) if i % 3 else (196, 164, 72)
        d.line([(x0, y), (x0 + 90, y), (x0 + 120, y + 18), (x1, y + 18)], fill=col, width=3)
    # BGA processor & FPGA packages + gold edge connector pins
    for (x0, y0, x1, y1, lab) in [
        (180, 180, 440, 440, 'GNC-CPU-4417'),
        (540, 180, 820, 420, 'IMU-DSP-034'),
        (200, 540, 480, 760, 'SEEKER-FPGA'),
        (560, 540, 840, 780, 'ACT-CTRL-4CH'),
    ]:
        d.rectangle([x0, y0, x1, y1], fill=(26, 28, 32), outline=(168, 174, 180), width=4)
        # Gold solder pins along package edges
        for px in range(x0 + 10, x1 - 8, 14):
            d.rectangle([px, y0 - 10, px + 6, y0], fill=(218, 182, 76))
            d.rectangle([px, y1, px + 6, y1 + 10], fill=(218, 182, 76))
        d.text(((x0 + x1) // 2, (y0 + y1) // 2), lab, fill=(212, 214, 206), font=_load_font(20, 'mono'), anchor='mm')
    # Bottom gold card-edge fingers
    for px in range(140, W - 140, 20):
        d.rectangle([px, H - 72, px + 11, H - 20], fill=(220, 184, 78))
    im.save(OUT / 'shj_rocket_pcb.png')


# =============================================================================
# 6. WEATHERED IRANIAN TRICOLOR FLAG (Draped over collapsed school rubble, Image 2!)
# =============================================================================
def gen_iran_flag():
    W, H = 1024, 640
    im = Image.new('RGB', (W, H), (236, 234, 228))
    d = ImageDraw.Draw(im)
    h3 = H // 3
    d.rectangle([0, 0, W, h3], fill=(42, 134, 66))
    d.rectangle([0, h3, W, h3 * 2], fill=(238, 236, 230))
    d.rectangle([0, h3 * 2, W, H], fill=(192, 44, 48))
    # Subtle stylized Kufic border bands along green/white and white/red seams
    for y_band in (h3 - 14, h3 * 2 + 2):
        for x in range(8, W - 8, 24):
            d.rectangle([x, y_band, x + 14, y_band + 10], fill=(232, 230, 224))
    # Central crimson emblem silhouette
    cx, cy = W // 2, H // 2
    em = (182, 38, 42)
    d.ellipse([cx - 52, cy - 52, cx + 52, cy + 52], outline=em, width=10)
    d.arc([cx - 34, cy - 48, cx + 34, cy + 48], start=10, end=170, fill=em, width=9)
    d.line([(cx, cy - 60), (cx, cy + 56)], fill=em, width=9)
    # Realistic dust & blast-ash weathering across fabric
    arr = np.asarray(im, dtype=np.float32)
    rng = np.random.default_rng(606)
    dust_y = np.linspace(0.05, 0.36, H)[:, None]
    grain = rng.normal(0.0, 9.0, (H, W, 1)).astype(np.float32)
    arr = arr * (1.0 - dust_y[:, :, None]) + np.array([156, 148, 138], dtype=np.float32) * dust_y[:, :, None] + grain
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).save(OUT / 'shj_iran_flag.png')


# =============================================================================
# 7. CLASSROOM CHALKBOARD (Visible inside intact & ruined classrooms!)
# =============================================================================
def gen_chalkboard():
    W, H = 1024, 512
    im = Image.new('RGB', (W, H), (32, 58, 46))
    d = ImageDraw.Draw(im)
    # Soft chalk dust smudges
    smudge = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(smudge)
    rng = random.Random(707)
    for _ in range(28):
        x = rng.randint(60, W - 60)
        y = rng.randint(50, H - 50)
        sd.ellipse([x - 110, y - 45, x + 110, y + 45], fill=(215, 224, 214, rng.randint(8, 22)))
    smudge = smudge.filter(ImageFilter.GaussianBlur(24))
    im = Image.alpha_composite(im.convert('RGBA'), smudge).convert('RGB')
    d = ImageDraw.Draw(im)
    chalk = (224, 226, 216)
    f_num = _load_font(44, 'sans')
    d.text((120, 90), '2 + 3 = 5', fill=chalk, font=f_num)
    d.text((120, 170), '4 + 5 = 9', fill=chalk, font=f_num)
    d.text((120, 250), '7 + 2 = 9', fill=(238, 214, 152), font=f_num)
    # Simple chalk sun & flower drawing on right side
    d.ellipse([760, 80, 845, 165], outline=(242, 224, 136), width=5)
    for k in range(8):
        a = k * math.pi / 4.0
        d.line([(802 + math.cos(a) * 52, 122 + math.sin(a) * 52),
                (802 + math.cos(a) * 78, 122 + math.sin(a) * 78)], fill=(242, 224, 136), width=4)
    # Chalk flower
    d.line([(650, 410), (650, 285)], fill=(154, 214, 154), width=5)
    for k in range(6):
        a = k * math.pi / 3.0
        d.ellipse([650 + math.cos(a) * 26 - 16, 265 + math.sin(a) * 26 - 16,
                   650 + math.cos(a) * 26 + 16, 265 + math.sin(a) * 26 + 16], outline=(242, 178, 196), width=4)
    im = _add_noise(im, sigma=4.5, seed=707)
    im.save(OUT / 'shj_chalkboard.png')


# =============================================================================
# 8. REGIONAL SUN-BAKED DUSTY ASPHALT TEXTURE
# =============================================================================
def gen_asphalt():
    W, H = 1024, 1024
    rng = np.random.default_rng(808)
    base = np.full((H, W, 3), [74, 73, 71], dtype=np.float32)
    fine = rng.normal(0.0, 11.0, (H, W, 1)).astype(np.float32)
    # Coarse sun-faded aggregate patches
    coarse = rng.normal(0.0, 14.0, (64, 64)).astype(np.float32)
    coarse_up = np.array(Image.fromarray(np.clip(coarse + 128, 0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), dtype=np.float32) - 128.0
    # Warm Hormozgan curb sand drifting in from edges (v near 0 or 1)
    vv = np.linspace(0.0, 1.0, H)[:, None]
    sand_edge = (np.exp(-((vv / 0.11) ** 2)) + np.exp(-(((1.0 - vv) / 0.11) ** 2))) * 0.42
    arr = base + fine + coarse_up[:, :, None] * 0.45
    arr = arr * (1.0 - sand_edge[:, :, None]) + np.array([174, 156, 132], dtype=np.float32) * sand_edge[:, :, None]
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGB')
    d = ImageDraw.Draw(im)
    # Dashed white center lane divider
    for x in range(40, W, 220):
        d.rectangle([x, H // 2 - 9, x + 115, H // 2 + 9], fill=(214, 210, 198))
    # Subtle faded shoulder lines
    d.line([(0, 74), (W, 74)], fill=(198, 192, 178), width=7)
    d.line([(0, H - 74), (W, H - 74)], fill=(198, 192, 178), width=7)
    im.save(OUT / 'shj_asphalt_road.png')


def generate_all():
    gen_mural_gate()
    gen_porch_mural()
    gen_school_sign()
    gen_rocket_hull_maps()
    gen_rocket_pcb()
    gen_iran_flag()
    gen_chalkboard()
    gen_asphalt()
    print('GENERATED textures in', OUT)


if __name__ == '__main__':
    generate_all()
