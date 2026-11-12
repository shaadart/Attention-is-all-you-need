"""v8 audio: the ghost. One new stereo sound written into the session's audiofiles folder (new files only).

  V8_ghost   your own voice (Take424, the held B3 at 73.6-74.9 s and the held B flat at 72.3-73.2 s), cleaned of room hiss,
             tuned, and frozen by granular synthesis: a cloud of 140-240 ms grains taken from random places inside the
             held note, each a few cents apart and somewhere else in the stereo field. It lasts from bar 51 to bar 54.
             It holds B3 under the synthetic Voice (unison), stays on B when the Voice leaves it, leans to B flat over
             the E flat chord, returns to B, breathes in, and is cut off at the instant the lights come on.
usage: python3 v8_audio.py [session_dir]"""
import sys, struct, subprocess, numpy as np
SES = sys.argv[1] if len(sys.argv) > 1 else "2/Track2_Ardour"
AF = SES + "/interchange/Track2_Ardour/audiofiles/"; SR = 48000
rng = np.random.default_rng(1313)
def wav(path, x):
    x = x.astype("<f4"); n = x.nbytes
    open(path, "wb").write(b"RIFF" + struct.pack("<I", 36 + n) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 3, 1, SR, SR * 4, 4, 32) + b"data" + struct.pack("<I", n) + x.tobytes())
take = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", AF + "Take424_Audio 1-1.wav", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                                    capture_output=True, check=True).stdout, dtype=np.float32).astype(np.float64)

# ---- room hiss out: spectral subtraction against the quietest second of the take
N, H = 2048, 512; win = np.hanning(N)
def stft(x): return np.array([np.fft.rfft(win * x[i:i + N]) for i in range(0, len(x) - N, H)])
def istft(S, n):
    y = np.zeros(n); w = np.zeros(n)
    for k, fr in enumerate(S): y[k * H:k * H + N] += win * np.fft.irfft(fr); w[k * H:k * H + N] += win ** 2
    return y / np.maximum(w, 1e-6)
rms = np.array([np.sqrt((take[i:i + SR] ** 2).mean()) for i in range(0, len(take) - SR, SR // 2)]); q = int(np.argmin(rms)) * (SR // 2)
noise = np.abs(stft(take[q:q + SR])).mean(0)
def clean(seg):
    S = stft(seg); g = np.maximum(1 - (2.2 * noise / np.maximum(np.abs(S), 1e-12)) ** 2, 0.0) ** 0.5
    return istft(S * np.maximum(g, 0.03), len(seg))

def f0(seg):
    seg = seg - seg.mean(); n = len(seg); ac = np.fft.irfft(np.abs(np.fft.rfft(seg * np.hanning(n), 4 * n)) ** 2)
    a, b = int(SR / 330), int(SR / 180); k = a + int(np.argmax(ac[a:b])); y0, y1, y2 = ac[k - 1], ac[k], ac[k + 1]
    return SR / (k + 0.5 * (y0 - y2) / (y0 - 2 * y1 + y2))
def note(t0, t1, hz):                                        # a held note of the take, cleaned and tuned to hz
    seg = clean(take[int((t0 - .2) * SR):int((t1 + .2) * SR)])[int(.2 * SR):-int(.2 * SR)]
    f = float(np.median([f0(seg[i:i + 4096]) for i in range(0, len(seg) - 4096, 1024)])); r = hz / f
    return np.interp(np.arange(0, len(seg) - 1, r), np.arange(len(seg)), seg), f
B3, fB = note(73.6, 74.9, 246.94); Bb3, fBb = note(72.3, 73.2, 233.08)

# ---- the time of each beat after bar 51 (bars 51-52 at 122 BPM, bar 53 at 125)
def T(beat): return beat * 60 / 122 if beat <= 8 else 8 * 60 / 122 + (beat - 8) * 60 / 125
LEN = int(T(12) * SR)

def cloud(src, t0, t1, density=85):                          # grains per second
    L = np.zeros(LEN + SR); R = np.zeros(LEN + SR)
    for _ in range(int((t1 - t0) * density)):
        n = int(rng.uniform(.14, .24) * SR); c = 2 ** (rng.normal(0, 5) / 1200)             # each grain a few cents away
        p = rng.uniform(0, len(src) - n * c - 2); g = np.interp(p + np.arange(n) * c, np.arange(len(src)), src) * np.hanning(n) * rng.uniform(.6, 1)
        at = int(rng.uniform(t0, t1) * SR); pan = rng.uniform(.12, .88)
        L[at:at + n] += g * np.cos(pan * np.pi / 2); R[at:at + n] += g * np.sin(pan * np.pi / 2)
    return np.stack([L[:LEN], R[:LEN]], 1)
def ramp(t, pts): return np.interp(t, [T(b) for b, _ in pts], [v for _, v in pts])
t = np.arange(LEN) / SR
x = cloud(B3, T(.5), T(6.3)) * ramp(t, [(.5, 0), (1.2, 1), (5.7, 1), (6.3, 0)])[:, None]     # B: unison with the Voice, then alone
x += cloud(Bb3, T(5.6), T(9.3)) * ramp(t, [(5.6, 0), (6.3, 1), (8.7, 1), (9.3, 0)])[:, None]  # B flat over E flat major
x += cloud(B3, T(8.6), T(12)) * ramp(t, [(8.6, 0), (9.3, 1), (12, 1)])[:, None]              # B again, an octave under the Voice

# ---- warm, then the breath: out slowly, in quickly, cut at the light
S = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(LEN, 1 / SR)
x = np.fft.irfft(S * (1 / np.sqrt(1 + (f / 3400) ** 6) * (f / 110) ** 2 / (1 + (f / 110) ** 2))[:, None], LEN, axis=0)
x *= ramp(t, [(0, 0), (.5, 0), (3, .42), (6, .5), (9, .5), (10.6, .62), (11.92, 1.0), (12, 1.0)])[:, None]
x[-int(.008 * SR):] *= np.linspace(1, 0, int(.008 * SR))[:, None]
x *= 0.25 / np.abs(x).max()                                                                  # peak -12 dBFS
for i, ch in enumerate("LR"): wav(AF + "V8_ghost%%%s.wav" % ch, x[:, i])
print("wrote V8_ghost | %.2f s | take pitch B3 %+.0f cents, B flat %+.0f cents before tuning | rms %.1f dBFS" %
      (LEN / SR, 1200 * np.log2(fB / 246.94), 1200 * np.log2(fBb / 233.08), 20 * np.log10(np.sqrt((x ** 2).mean()))))
