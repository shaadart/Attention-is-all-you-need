"""Bakes the crack, the glitches and the silences into the stems, identically for every stem."""
import wave, sys
from song import *

NAMES = "Kick Snare Hats Bass Rhodes Piano Guitar Strings Trumpet Tenor Trombone Sarangi Choir Applause Tabla Dhol Claps Hum Crowd Tone LeadVox GangVox Close".split()
VOICE = {"Close"}   # inhales and the spoken line live inside the stops


def rd(p):
    with wave.open(p) as f:
        k, ch = f.getnframes(), f.getnchannels()
        b = np.frombuffer(f.readframes(k), "u1").reshape(-1, 3)
    x = b[:, 0].astype(np.int32) | (b[:, 1].astype(np.int32) << 8) | (b[:, 2].astype(np.int32) << 16)
    return (np.where(x >= 2 ** 23, x - 2 ** 24, x) / 2 ** 23).reshape(-1, ch)


def wr(p, x):
    x = np.clip(x, -.999, .999)
    b = (x * 8388607).astype(np.int32).astype("<i4").tobytes()
    with wave.open(p, "wb") as f:
        f.setnchannels(2); f.setsampwidth(3); f.setframerate(SR)
        f.writeframes(np.frombuffer(b, "u1").reshape(-1, 4)[:, :3].tobytes())


N = int((LEN + 1) * SR)
S_ = lambda beat: int(float(T(beat)) * SR)
xk = SEC["Crack"][0]
r = np.random.default_rng(404)

# Small glitches in Verse 2: a word of the room skips. They get closer together, then stop.
v0, v1 = SEC["Verse 2"]
GL = []
for bar in (v0 + 3, v0 + 6, v0 + 7, v0 + 9, v0 + 11, v0 + 12, v0 + 13, v0 + 14, v0 + 14.5, v0 + 15):
    GL.append((B(0) + bar * 4 + float(r.choice([2.5, 3, 3.5, 1.5])), float(r.choice([.125, .1875, .25]))))


def crack(x):
    """Buffer repeat, halving; then one grain held like a frozen screen; then nothing."""
    a = S_(B(xk, 8))
    pos, y = a, x.copy()
    for ln16, rep in ((2, 2), (1, 3), (.5, 4), (.25, 6), (.125, 8)):
        L = max(120, int(ln16 * 60 / 112 / 4 * SR))
        g = x[a:a + L].copy()
        f = min(L // 8, 96)
        w = np.ones(L); w[:f] = np.linspace(0, 1, f); w[-f:] = np.linspace(1, 0, f)
        for _ in range(rep):
            y[pos:pos + L] = g * w[:, None]
            pos += L
    grain = x[a:a + 1100].copy()
    e = S_(B(xk + 1, 8))
    while pos < e:
        L = min(1100, e - pos)
        y[pos:pos + L] = grain[:L]
        pos += L
    return y


def glitch(x):
    y = x.copy()
    for beat, ln in GL:
        a = S_(beat)
        L = S_(beat + ln) - a
        g = x[a:a + L].copy()
        for k in range(1, 3):
            y[a + k * L:a + (k + 1) * L] = g
    return y


for name in NAMES:
    x = rd(f"{OUT}/raw/{name}.wav")
    if len(x) < N:
        x = np.vstack([x, np.zeros((N - len(x), 2))])
    x = x[:N]
    if name not in ("Tone", "Close"):
        if name not in ("Hum",):
            x = glitch(x)
        x = crack(x)
    # Hum runs under the whole song except where the song itself goes silent.
    for a, e, total in SILENCE:
        if name in VOICE and not total:
            continue
        i, j = S_(a), S_(e)
        f = 72
        x[i:i + f] *= np.linspace(1, 0, f)[:, None]
        x[i + f:j] = 0
    c = S_(CUT)
    if name != "Tone":
        x[c:c + 48] *= np.linspace(1, 0, 48)[:, None]
        x[c + 48:] = 0
    if np.abs(x).max() < 1e-6:
        print("EMPTY", name)
    wr(f"{OUT}/stems/{name}.wav", x)
print("cut at", round(float(T(CUT)), 2), "tone", round(float(T(TONE)), 2), "len", round(N / SR, 2))
