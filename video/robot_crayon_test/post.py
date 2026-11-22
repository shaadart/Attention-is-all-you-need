"""Crayon background + paper grain under/over the GP render, then mp4.
Run: python3 post.py <dir_with_frames_gp> [out.mp4]"""
import sys, os, glob, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

D = sys.argv[1]
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(D, 'UNIT4417_crayon_test.mp4')
S = 1080
rng = np.random.default_rng(7)


def tooth(scale, seed):
    """Paper tooth: crayon catches only the peaks, so grain is high-freq noise, slightly streaked."""
    n = np.random.default_rng(seed).random((S // scale, S // scale)).astype(np.float32)
    im = Image.fromarray((n * 255).astype(np.uint8)).resize((S, S), Image.BICUBIC)
    return np.asarray(im.filter(ImageFilter.GaussianBlur(0.6)), np.float32) / 255


def crayon_bg():
    base = np.array([152, 98, 178], np.float32)
    img = Image.new('RGB', (S, S), tuple(base.astype(int)))
    lay = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for _ in range(900):                                   # radial crayon strokes
        a = rng.uniform(0, 2 * np.pi); r0 = rng.uniform(0, 700); ln = rng.uniform(60, 260)
        c = [(206, 150, 222), (118, 70, 150), (172, 112, 196), (214, 176, 120)][rng.integers(0, 4)]
        x0, y0 = S / 2 + r0 * np.cos(a), S / 2 + r0 * np.sin(a)
        d.line([(x0, y0), (x0 + ln * np.cos(a), y0 + ln * np.sin(a))], fill=c + (int(rng.uniform(25, 70)),),
               width=int(rng.uniform(6, 22)))
    img.paste(lay, (0, 0), lay)
    a = np.asarray(img, np.float32)
    t = tooth(1, 1)[..., None]
    return np.clip(a * (0.82 + 0.3 * t), 0, 255)


bg = crayon_bg()
grain = (0.9 + 0.12 * tooth(2, 3))[..., None]           # static paper, multiplied over all
frames = sorted(glob.glob(os.path.join(D, 'frames_gp', '*.png')))
od = os.path.join(D, 'frames_final'); os.makedirs(od, exist_ok=True)
for i, fp in enumerate(frames):
    fg = np.asarray(Image.open(fp).convert('RGBA'), np.float32)
    al = fg[..., 3:4] / 255
    # marker fills: light per-frame streak noise so flat colour reads as hand-coloured
    streak = 0.96 + 0.05 * tooth(3, 100 + i // 2)[..., None]
    comp = bg * (1 - al) + fg[..., :3] * streak * al
    Image.fromarray(np.clip(comp * grain, 0, 255).astype(np.uint8)).save(os.path.join(od, f'f_{i:04d}.png'))

subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '24', '-i', os.path.join(od, 'f_%04d.png'),
                '-vf', 'loop=2:72:0', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', OUT], check=True)
print('wrote', OUT, len(frames), 'frames')
