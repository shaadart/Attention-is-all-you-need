"""lk.py name=path ...  -> K-weighted loudness (LUFS-like, ungated) per section of v5"""
import sys, numpy as np
sys.path.insert(0, __import__("os").path.dirname(__file__)); from an import load; from v5time import t
def kw(f, sr=48000):
    z = np.exp(-2j * np.pi * f / sr)
    b1 = (1.53512485958697, -2.69169618940638, 1.19839281085285); a1 = (1, -1.69065929318241, 0.73248077421585)
    b2 = (1.0, -2.0, 1.0); a2 = (1, -1.99004745483398, 0.99007225036621)
    H = lambda b, a: (b[0] + b[1] * z + b[2] * z * z) / (a[0] + a[1] * z + a[2] * z * z)
    return np.abs(H(b1, a1) * H(b2, a2)) ** 2
def lufs(seg, sr):
    if len(seg) < 4096: return -99
    tot = 0
    for c in range(2):
        S = np.abs(np.fft.rfft(seg[:, c])) ** 2; f = np.fft.rfftfreq(len(seg), 1 / sr)
        tot += 2 * np.sum(S * kw(f, sr)) / len(seg) ** 2
    return -0.691 + 10 * np.log10(tot + 1e-12)
S = [("in1", 1, 5), ("in5", 5, 9), ("v1", 9, 17), ("pre", 17, 21), ("ch1", 21, 27), ("sfm", 27, 29), ("v2", 29, 37), ("ch2", 37, 45), ("L1", 45, 49), ("L5", 49, 53), ("L9", 53, 57),
     ("13a", 57, 60), ("13b", 60, 63), ("13c", 63, 66), ("sag", 66, 67), ("fin", 67, 73), ("tgt", 73, 77), ("sld", 77, 82)]
if __name__ == "__main__":
    print("%-9s" % "LUFS" + " ".join("%4s" % x[0] for x in S))
    for it in sys.argv[1:]:
        n, f = it.split("=", 1); x, sr = load(f)
        print("%-9s" % n[:9] + " ".join("%4.0f" % lufs(x[int(t(a) * sr):int(t(b) * sr)], sr) for _, a, b in S))
