"""MIDI version against the short edit it must reproduce."""
import sys
from an_lib import rd
from song import *
a = rd("/home/shaad/Music/attention-track-2-short/attention-is-all-you-need-short.wav")
b = rd(sys.argv[1])
n = min(len(a), len(b))
print(f"lengths {len(a)/SR:.2f}s vs {len(b)/SR:.2f}s")
edges = [(20, 250), (250, 1000), (1000, 4000), (4000, 18000)]


def bands(x):
    m = x.mean(axis=1)
    H = 8192
    P = (np.abs(np.fft.rfft(m[:len(m) // H * H].reshape(-1, H) * np.hanning(H), axis=1)) ** 2).sum(0)
    fq = np.fft.rfftfreq(H, 1 / SR)
    return np.array([P[(fq >= l) & (fq < h)].sum() for l, h in edges])


print(f"{'section':13}{'short':>7}{'midi':>7}{'diff':>6}   band diffs dB" + "".join(f"{l}-{h}".rjust(11) for l, h in edges) + "   env corr")
for nm, (s, e) in SEC.items():
    i, j = int(T(B(s)) * SR), min(int(T(B(e)) * SR), int(T(CUT) * SR), n)
    if j - i < 20000:
        continue
    x, y = a[i:j], b[i:j]
    ra, rb = [20 * np.log10(np.sqrt((z ** 2).mean()) + 1e-12) for z in (x, y)]
    bd = 10 * np.log10(bands(y) / bands(x)) - (rb - ra)
    h = 4800
    ex = 20 * np.log10(np.sqrt((x[:len(x) // h * h].mean(1).reshape(-1, h) ** 2).mean(1)) + 1e-7)
    ey = 20 * np.log10(np.sqrt((y[:len(y) // h * h].mean(1).reshape(-1, h) ** 2).mean(1)) + 1e-7)
    print(f"{nm:13}{ra:7.1f}{rb:7.1f}{rb-ra:6.2f}   " + "".join(f"{v:11.2f}" for v in bd) + f"   {np.corrcoef(ex, ey)[0,1]:.3f}")
print("silences in the MIDI version (max dBFS inside, 16 ms in from each edge):")
for s, e, tot in SILENCE + [(CUT, TONE, True)]:
    i, j = int(T(s) * SR) + 768, int(T(e) * SR) - 768
    print(f"   {float(T(s)):7.2f}-{float(T(e)):7.2f} total={tot}: short {20*np.log10(np.abs(a[i:j]).max()+1e-12):7.1f}  midi {20*np.log10(np.abs(b[i:j]).max()+1e-12):7.1f}")
i, j = int(T(CRACK_A) * SR), int(T(CRACK_F) * SR)
print(f"crack window rms: short {20*np.log10(np.sqrt((a[i:j]**2).mean())):.1f}  midi {20*np.log10(np.sqrt((b[i:j]**2).mean())):.1f}")
t0 = int((float(T(TONE)) + 1.6) * SR)
print("toy piano tail: rms dB per 0.5 s from its first note:", [round(20 * np.log10(np.sqrt((b[t0 + k * 24000:t0 + (k + 1) * 24000] ** 2).mean()) + 1e-12), 1) for k in range(13)])
print("tone peak midi", round(20 * np.log10(np.abs(b[int(T(TONE) * SR):int(T(TONE) * SR) + 72000]).max()), 1))
