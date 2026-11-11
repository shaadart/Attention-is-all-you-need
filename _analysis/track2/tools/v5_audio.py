"""v5 audio: two small synthesised sounds written into the session's audiofiles folder (new files only).
  V5_wind   the air at the top of the wheel: filtered noise that gusts, different in each ear (24 s)
  V5_ring   the E6 ring after the cut: a sine at 1318.5 Hz with a slow beat, dying over 3 s
usage: python3 v5_audio.py [session_dir]"""
import sys, struct, numpy as np
SES = sys.argv[1] if len(sys.argv) > 1 else "2/Track2_Ardour"
AF = SES + "/interchange/Track2_Ardour/audiofiles/"; SR = 48000
def wav(path, x):
    x = x.astype("<f4"); n = x.nbytes
    open(path, "wb").write(b"RIFF" + struct.pack("<I", 36 + n) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 3, 1, SR, SR * 4, 4, 32) + b"data" + struct.pack("<I", n) + x.tobytes())
def smooth(v, n): return np.convolve(v, np.ones(n) / n, mode="same")
def wind(seed, secs=24.0):
    rng = np.random.default_rng(seed); n = int(secs * SR)
    S = np.fft.rfft(rng.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR)
    out = np.zeros(n)
    for centre, width, rate in ((420, 0.9, 0.11), (900, 0.7, 0.17), (2400, 0.6, 0.07)):      # three bands that swell on their own
        band = np.fft.irfft(S * np.exp(-0.5 * (np.log2(np.maximum(f, 1) / centre) / width) ** 2), n)
        gust = smooth(rng.standard_normal(n // 4800 + 2).repeat(4800)[:n], 9600 * 3)
        gust = 0.55 + 0.45 * np.tanh(3 * gust / (np.abs(gust).max() + 1e-9)) * np.sin(2 * np.pi * rate * np.arange(n) / SR + seed)
        out += band / np.abs(band).max() * gust * (1.0 if centre < 1000 else 0.45)
    return out / np.abs(out).max() * 0.12                                                 # about -30 dBFS RMS
for ch, seed in (("L", 13), ("R", 31)): wav(AF + "V5_wind%%%s.wav" % ch, wind(seed))
t = np.arange(int(3.4 * SR)) / SR
ring = (np.sin(2 * np.pi * 1318.51 * t) + 0.5 * np.sin(2 * np.pi * 1321.3 * t) + 0.08 * np.sin(2 * np.pi * 2637.02 * t)) * np.exp(-t / 0.75) * np.minimum(t / 0.004, 1)
ring = ring / np.abs(ring).max() * 0.1
for ch, k in (("L", 1.0), ("R", 0.92)): wav(AF + "V5_ring%%%s.wav" % ch, ring * k)
print("wrote V5_wind and V5_ring to", AF)
