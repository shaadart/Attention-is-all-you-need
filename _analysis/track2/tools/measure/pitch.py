import sys, numpy as np
sys.path.insert(0, __import__("os").path.dirname(__file__))
from an import load, db
NN=['C','C#','D','Eb','E','F','F#','G','G#','A','Bb','B']
def f0(seg, sr, lo=80, hi=1800):
    seg = seg - seg.mean()
    if np.sqrt((seg**2).mean()) < 1e-4: return 0
    n = len(seg); S = np.fft.rfft(seg * np.hanning(n), 4 * n); ac = np.fft.irfft(np.abs(S) ** 2)
    a, b = int(sr / hi), int(sr / lo); k = a + np.argmax(ac[a:b])
    if 1 < k < len(ac) - 1:
        y0, y1, y2 = ac[k - 1], ac[k], ac[k + 1]; k = k + 0.5 * (y0 - y2) / (y0 - 2 * y1 + y2 + 1e-20)
    return sr / k
def name(f):
    if f <= 0: return "  -   "
    m = 69 + 12 * np.log2(f / 440); r = int(round(m)); return "%s%d%+03d" % (NN[r % 12], r // 12 - 1, round((m - r) * 100))
if __name__ == "__main__":
    x, sr = load(sys.argv[1]); t0 = float(sys.argv[2]); t1 = float(sys.argv[3]); step = float(sys.argv[4]) if len(sys.argv) > 4 else 0.1
    m = x.mean(1); out = []
    t = t0
    while t < t1:
        seg = m[int(t * sr):int((t + 0.05) * sr)]
        if len(seg) < 100: break
        out.append("%.2f:%s/%.0f" % (t, name(f0(seg, sr)), db(np.sqrt((seg ** 2).mean()))))
        t += step
    print("  ".join(out))
    if len(sys.argv) > 5:   # harmonic profile at time
        tt = float(sys.argv[5]); seg = m[int(tt * sr):int((tt + 0.2) * sr)]; f = f0(seg[:2400], sr)
        S = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))); fr = np.fft.rfftfreq(len(seg), 1 / sr)
        print("harmonics of %.0f Hz:" % f, " ".join("%.0f" % (20 * np.log10(S[(fr > f * h * 0.97) & (fr < f * h * 1.03)].max() / S.max() + 1e-9)) for h in range(1, 13)))
