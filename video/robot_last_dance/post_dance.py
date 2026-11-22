"""Post-pass for UNIT 4417 & Her 13-Second Romantic Jazzy Last Dance (YouTube 1920x1080 16:9 HD):
- Hand-painted 1920x1080 watercolor & crayon background washes matching all 3 reference images across the 13s arc:
  * 0.0s..3.2s: Warm golden-amber & tangerine watercolor cloud wash (Image 2)
  * 3.2s..8.5s: Dreamy violet-orchid radial crayon/pastel wash (Image 1)
  * 8.5s..13.0s: Warm rosy-blush vintage cream wash (Image 3)
- Soft warm dreamy glow/bloom around Her abstract porcelain silhouette and heart filaments
- Cold-press paper tooth + per-2-frame hand-marker streak noise
- Encodes 312 frames @ 24fps (13.00s) in YouTube 1080p HD config (1920x1080, H.264 High@L4.1, yuv420p, +faststart)
"""
import sys, os, glob, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

D = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
OUT_MP4 = sys.argv[2] if len(sys.argv) > 2 else os.path.join(D, 'UNIT4417_last_dance.mp4')
W, H = 1920, 1080
FPS = 24
FRAMES = 312
rng = np.random.default_rng(4417)


def smooth(t, t0, t1):
    u = max(0.0, min(1.0, (t - t0) / max(1e-6, t1 - t0)))
    return u * u * (3.0 - 2.0 * u)


def tooth(scale, seed, blur=0.6):
    n = np.random.default_rng(seed).random((H // scale, W // scale)).astype(np.float32)
    im = Image.fromarray((n * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
    if blur > 0:
        im = im.filter(ImageFilter.GaussianBlur(blur))
    return np.asarray(im, np.float32) / 255.0


def build_amber_watercolor_bg():
    """Reference Image 2: Warm golden-amber center bleeding into rich tangerine-orange watercolor edges (1920x1080)."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx = (xx - W * 0.48) / (W * 0.52)
    ny = (yy - H * 0.45) / (H * 0.55)
    cloud = tooth(18, 11, blur=14.0) * 0.55 + tooth(6, 12, blur=4.0) * 0.35
    r = np.sqrt(nx * nx + ny * ny) + (cloud - 0.45) * 0.55
    r = np.clip(r, 0.0, 1.4) / 1.4
    c_center = np.array([247, 206, 114], np.float32)
    c_mid = np.array([239, 148, 46], np.float32)
    c_edge = np.array([204, 88, 22], np.float32)
    w1 = np.clip(r * 1.6, 0, 1)[..., None]
    w2 = np.clip((r - 0.45) * 1.8, 0, 1)[..., None]
    col = c_center * (1 - w1) + c_mid * w1
    col = col * (1 - w2) + c_edge * w2
    t = tooth(1, 21)[..., None]
    return np.clip(col * (0.86 + 0.26 * t), 0, 255)


def build_violet_crayon_bg():
    """Reference Image 1: Violet-orchid field with radial purple, pink, and golden-ochre crayon strokes (1920x1080)."""
    base = np.array([170, 108, 188], np.float32)
    img = Image.new('RGB', (W, H), tuple(base.astype(int)))
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for _ in range(1350):
        a = rng.uniform(0, 2 * np.pi)
        r0 = rng.uniform(40, 1050)
        ln = rng.uniform(90, 360)
        c = [(216, 158, 228), (124, 72, 156), (186, 120, 204), (222, 182, 118)][rng.integers(0, 4)]
        x0, y0 = W / 2 + r0 * np.cos(a), H / 2 + r0 * np.sin(a)
        d.line([(x0, y0), (x0 + ln * np.cos(a), y0 + ln * np.sin(a))],
               fill=c + (int(rng.uniform(28, 76)),), width=int(rng.uniform(6, 22)))
    img.paste(lay, (0, 0), lay)
    a = np.asarray(img, np.float32)
    t = tooth(1, 1)[..., None]
    return np.clip(a * (0.83 + 0.28 * t), 0, 255)


def build_rosy_heart_bg():
    """Reference Image 3: Warm rosy-blush vintage cream wash with soft watercolor mottling (1920x1080)."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx = (xx - W * 0.5) / (W * 0.55)
    ny = (yy - H * 0.5) / (H * 0.58)
    cloud = tooth(14, 31, blur=10.0)
    r = np.clip(np.sqrt(nx * nx + ny * ny) * 0.8 + (cloud - 0.5) * 0.35, 0, 1)[..., None]
    c_in = np.array([235, 206, 198], np.float32)
    c_out = np.array([208, 168, 164], np.float32)
    col = c_in * (1 - r) + c_out * r
    t = tooth(1, 33)[..., None]
    return np.clip(col * (0.88 + 0.22 * t), 0, 255)


bg_amber = build_amber_watercolor_bg()
bg_violet = build_violet_crayon_bg()
bg_rosy = build_rosy_heart_bg()
grain = (0.91 + 0.12 * tooth(2, 3))[..., None]

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
dist_c = np.sqrt(((xx - W * 0.5) / (W * 0.52)) ** 2 + ((yy - H * 0.5) / (H * 0.55)) ** 2)
vignette = np.clip(1.06 - 0.22 * (dist_c ** 1.6), 0.78, 1.06)[..., None]

gp_files = sorted(glob.glob(os.path.join(D, 'frames_gp', '*.png')))
assert len(gp_files) > 0, 'No rendered GP frames found in frames_gp/'
od = os.path.join(D, 'frames_final')
os.makedirs(od, exist_ok=True)

out_idx = 0
sheet_picks = []
pick_set = {0, 30, 62, 92, 122, 150}

for k, fp in enumerate(gp_files):
    t = (k * 2) / float(FPS)
    w_v = smooth(t, 2.2, 4.2) * (1.0 - smooth(t, 8.0, 10.2))
    w_r = smooth(t, 7.8, 10.2)
    w_a = max(0.0, 1.0 - w_v - w_r)
    bg = bg_amber * w_a + bg_violet * w_v + bg_rosy * w_r

    im_rgba = Image.open(fp).convert('RGBA')
    fg = np.asarray(im_rgba, np.float32)
    al = fg[..., 3:4] / 255.0

    # Soft dreamy golden-rose halo around Her abstract porcelain silhouette and UNIT 4417
    blur_a = np.asarray(im_rgba.getchannel('A').filter(ImageFilter.GaussianBlur(28)), np.float32)[..., None] / 255.0
    halo_col = np.array([255, 218, 160], np.float32) * (1.0 - 0.4 * w_r) + np.array([255, 190, 200], np.float32) * (0.4 * w_r)
    bg_lit = np.clip(bg * vignette + halo_col * blur_a * 0.25, 0, 255)

    streak = 0.96 + 0.05 * tooth(3, 200 + k)[..., None]
    comp = bg_lit * (1.0 - al) + fg[..., :3] * streak * al
    final_rgb = np.clip(comp * grain, 0, 255).astype(np.uint8)
    final_im = Image.fromarray(final_rgb)

    if k in pick_set:
        sheet_picks.append(final_im.copy())

    for sub in range(2):
        if out_idx < FRAMES:
            final_im.save(os.path.join(od, f'f_{out_idx:04d}.png'))
            out_idx += 1

if sheet_picks:
    cw, ch = 640, 360
    sheet = Image.new('RGB', (cw * 3, ch * 2))
    for idx, pim in enumerate(sheet_picks[:6]):
        sheet.paste(pim.resize((cw, ch), Image.BICUBIC), ((idx % 3) * cw, (idx // 3) * ch))
    sheet_path = os.path.join(D, 'contact_sheet.jpg')
    sheet.save(sheet_path, quality=92)
    print('wrote contact sheet:', sheet_path)

# YouTube 1080p HD recommended encoding settings (1920x1080, 24fps, H.264 High@L4.1, yuv420p, +faststart)
subprocess.run([
    'ffmpeg', '-y', '-loglevel', 'error',
    '-framerate', str(FPS),
    '-i', os.path.join(od, 'f_%04d.png'),
    '-c:v', 'libx264', '-profile:v', 'high', '-level:v', '4.1',
    '-crf', '16', '-bf', '2', '-g', '12',
    '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
    OUT_MP4,
], check=True)
print('wrote', OUT_MP4, out_idx, 'frames (1920x1080 16:9 YouTube HD, 13.0s @ 24fps)')
