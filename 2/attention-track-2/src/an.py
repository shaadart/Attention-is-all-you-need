import sys, wave
from song import *
def rd(p):
    with wave.open(p) as f:
        k, ch, sr = f.getnframes(), f.getnchannels(), f.getframerate()
        b = np.frombuffer(f.readframes(k), "u1").reshape(-1, 3)
    x = b[:, 0].astype(np.int32) | (b[:, 1].astype(np.int32) << 8) | (b[:, 2].astype(np.int32) << 16)
    return (np.where(x >= 2 ** 23, x - 2 ** 24, x) / 2 ** 23).reshape(-1, ch)
x = rd(sys.argv[1])
print(f"{len(x)/SR:.1f}s peak {20*np.log10(np.abs(x).max()):.1f}")
BANDS = [(20, 120), (120, 500), (500, 2000), (2000, 6000), (6000, 18000)]
print(f"{'section':13}{'rms':>7}{'crest':>7}" + "".join(f"{a}-{b}".rjust(11) for a, b in BANDS) + "  s/m")
for n, (a, e) in SEC.items():
    i, j = int(T(B(a)) * SR), int(T(B(e)) * SR)
    y = x[i:min(j, int(T(CUT) * SR))]
    if len(y) < 9000:
        print(n, "short"); continue
    m = y.mean(axis=1)
    rms = np.sqrt((m ** 2).mean()) + 1e-12
    P = (np.abs(np.fft.rfft(m[:len(m) // 8192 * 8192].reshape(-1, 8192) * np.hanning(8192), axis=1)) ** 2).mean(axis=0)
    fq = np.fft.rfftfreq(8192, 1 / SR)
    tot = P.sum() + 1e-12
    bb = "".join(f"{10*np.log10(P[(fq>=l)&(fq<h)].sum()/tot+1e-12):11.1f}" for l, h in BANDS)
    sm = 20 * np.log10(np.sqrt(((y[:, 0] - y[:, 1]) ** 2).mean()) / (np.sqrt(((y[:, 0] + y[:, 1]) ** 2).mean()) + 1e-12) + 1e-9)
    print(f"{n:13}{20*np.log10(rms):7.1f}{20*np.log10(np.abs(m).max()/rms):7.1f}{bb}  {sm:.0f}")
print("silences (max abs dBFS inside, skipping 16 ms each side):")
for a, e, total in SILENCE:
    i, j = int(T(a) * SR) + 800, int(T(e) * SR) - 800
    print(f"  {float(T(a)):7.2f}-{float(T(e)):7.2f} total={total}  {20*np.log10(np.abs(x[i:j]).max()+1e-12):.1f}")
i, j = int(T(CUT) * SR) + 800, int(T(TONE) * SR) - 500
print(f"  after cut {float(T(CUT)):.2f}-{float(T(TONE)):.2f}: {20*np.log10(np.abs(x[i:j]).max()+1e-12):.1f}")
i = int(T(TONE) * SR)
print("  tone peak", round(20 * np.log10(np.abs(x[i:i + 96000]).max() + 1e-12), 1), " end rms", round(20 * np.log10(np.sqrt((x[-48000:] ** 2).mean()) + 1e-12), 1))
