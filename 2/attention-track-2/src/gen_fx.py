"""Things no soundfont has: hand drums, the machine, and the room full of people."""
import ctypes, wave
from song import *
import gen_vox_lib as V

r = np.random.default_rng(31)
n = int((LEN + 1) * SR)


def st():
    return np.zeros((n, 2))


def write(path, x):
    m = np.abs(x).max()
    if m > .97:
        x = x * (.97 / m)
    b = (x * 8388607).astype(np.int32).astype("<i4").tobytes()
    with wave.open(path, "wb") as f:
        f.setnchannels(2); f.setsampwidth(3); f.setframerate(SR)
        f.writeframes(np.frombuffer(b, "u1").reshape(-1, 4)[:, :3].tobytes())


def add(stem, y, t, g=1.0, pan=0.0):
    i = int(t * SR)
    e = min(n, i + len(y))
    if i < 0 or e <= i:
        return
    a = (pan + 1) * np.pi / 4
    stem[i:e, 0] += y[:e - i] * g * np.cos(a) * 1.414
    stem[i:e, 1] += y[:e - i] * g * np.sin(a) * 1.414


def modal(f0, ratios, decs, amps, dur, drop=0.0, droptime=.03):
    """A struck skin: inharmonic modes, the pitch settling as tension relaxes."""
    t = np.arange(int(dur * SR)) / SR
    sweep = 1 + drop * np.exp(-t / droptime)
    ph = 2 * np.pi * np.cumsum(f0 * sweep) / SR
    y = np.zeros_like(t)
    for ra, d, a in zip(ratios, decs, amps):
        y += a * np.exp(-t / d) * np.sin(ph * ra + r.uniform(0, .6))
    return y


def burst(dur, lo, hi, dec):
    k = int(dur * SR)
    N_ = np.fft.rfft(r.normal(0, 1, k))
    fq = np.fft.rfftfreq(k, 1 / SR)
    N_[(fq < lo) | (fq > hi)] = 0
    return np.fft.irfft(N_, k) * np.exp(-np.arange(k) / SR / dec)


def pl(y, b, g=1.0):
    """Lays a short noise transient over the start of a tone."""
    k = min(len(y), len(b))
    y = y.copy()
    y[:k] += g * b[:k]
    return y


def hit(name, vel=1.0):
    d = 1 + r.normal(0, .012)
    if name == "na":       # dayan rim: ringing, tuned to D
        y = pl(modal(293.7 * d, [1, 2.0, 3.01, 4.02, 5.03], [.16, .12, .08, .05, .03], [1, .7, .5, .3, .2], .5), burst(.03, 900, 6000, .006), .5)
    elif name == "tin":
        y = pl(modal(293.7 * d, [1, 2.0, 3.0], [.05, .04, .03], [1, .5, .3], .2), burst(.025, 1200, 7000, .005), .7)
    elif name == "ge":     # bayan: the heel presses, the pitch rises
        t = np.arange(int(.5 * SR)) / SR
        f = 92 * d * (1 + .34 * (1 - np.exp(-t / .09)))
        y = np.exp(-t / .17) * np.sin(2 * np.pi * np.cumsum(f) / SR) + .3 * np.exp(-t / .08) * np.sin(4 * np.pi * np.cumsum(f) / SR)
        y = pl(y, burst(.02, 200, 1800, .005), .2)
    elif name == "dha":
        return pl(hit("ge", 1.0), hit("na", 1.0), .7) * vel
    elif name == "dhol_lo":  # big bhangra head: the stick lands, then the boom
        y = pl(modal(78 * d, [1, 1.59, 2.14], [.22, .1, .06], [1, .5, .3], .7, .9, .018), burst(.04, 300, 3000, .007), .55)
    elif name == "dhol_hi":  # the thin stick on the far head
        y = pl(modal(420 * d, [1, 1.51, 2.3], [.05, .04, .02], [1, .6, .3], .25, .1), burst(.05, 900, 6500, .012), 1.1)
    elif name == "tak":      # dholak slap
        y = pl(.7 * modal(340 * d, [1, 1.7], [.04, .02], [1, .5], .18), burst(.05, 700, 3800, .012))
    elif name == "dhum":     # dholak bass with the falling note
        y = pl(modal(116 * d, [1, 2.02], [.2, .1], [1, .25], .55, .5, .05), burst(.03, 300, 1500, .007), .25)
    else:
        raise KeyError(name)
    return y * vel


hand, dhol, claps, hum, crowd, tone = st(), st(), st(), st(), st(), st()


def pat(stem, bar, items, lag=14, sd=7, g=1.0, pan=0.0):
    for pos, nm, v in items:
        p = pos + (.1 if int(pos) % 2 else 0)
        add(stem, hit(nm, v * (1 + r.normal(0, .1))), float(T(B(bar, p))) + (lag + r.normal(0, sd)) / 1000, g, pan + r.normal(0, .06))


KEHERWA = [(0, "dha", 1), (2, "ge", .5), (4, "na", .7), (6, "tin", .5), (8, "na", .7), (10, "tin", .5), (12, "dha", .8), (14, "na", .6)]
SPARSE = [(6, "tin", .5), (11, "na", .5), (14, "tin", .4), (15, "tin", .3)]
CHAAL = [(0, "dhol_lo", 1), (3, "dhol_hi", .7), (6, "dhol_hi", .8), (8, "dhol_lo", .85), (10, "dhol_hi", .6), (11, "dhol_hi", .5), (12, "dhol_lo", .7), (14, "dhol_hi", .8), (15, "dhol_hi", .55)]
DHOLAK = [(0, "dhum", 1), (3, "tak", .55), (6, "tak", .8), (8, "dhum", .7), (10, "tak", .5), (12, "tak", .9), (14, "dhum", .6), (15, "tak", .45)]
for bar in range(TOTAL_BARS):
    s, rel = section(bar)
    if s == "Verse 1":
        pat(hand, bar, SPARSE, 26, 9, .55, -.22)
    elif s == "Verse 2":
        pat(hand, bar, KEHERWA, 26, 11, .55, -.22)
        pat(hand, bar, SPARSE, 30, 12, .4, .2)
    elif s == "Pre-Chorus":
        pat(hand, bar, KEHERWA, 18, 8, .5 + rel * .05, -.2)
        pat(dhol, bar, DHOLAK, 14, 7, .35 + rel * .07, .2)
    elif s in ("Chorus 1", "Chorus 2", "Final Chorus"):
        half = s == "Chorus 2" and 8 <= rel < 12
        if not half:
            pat(dhol, bar, CHAAL, 12, 6, .8 if s == "Chorus 1" else .95, .12)
        pat(hand, bar, KEHERWA, 18, 8, .5, -.25)
        pat(dhol, bar, DHOLAK, 12, 8, .45, -.15)
    elif s == "Build":
        if rel >= 8:
            pat(hand, bar, KEHERWA, 16, 8, .3 + (rel - 8) * .06, -.2)
        if rel >= 12:
            pat(dhol, bar, CHAAL, 10, 6, .6 + (rel - 12) * .1, .15)
# A tihai on tabla, three times round, landing on the chorus.
for off in (1, 6, 11):
    for i, nm in enumerate(("dha", "tin", "na", "tin", "dha")):
        add(hand, hit(nm, .9), float(T(B(SEC["Chorus 1"][0] - 2, off + i))) + .018, .7, -.2)

# Crowd claps: forty pairs of hands, none quite together, drifting behind the snare.
for sn, count, lv in (("Chorus 1", 12, .25), ("Chorus 2", 40, .5), ("Final Chorus", 70, .7)):
    a, e = SEC[sn]
    for bar in range(a, e):
        for p in (4, 12):
            for _ in range(count):
                add(claps, burst(.05, 700, 5000, .01), float(T(B(bar, p))) + (24 + r.normal(0, 24)) / 1000, lv / np.sqrt(count) * .9, r.uniform(-.85, .85))

# The machine. India runs on 50 Hz: the hum sits almost exactly on G1, the song's tonic.
t = np.arange(n) / SR
mains = sum(a * np.sin(2 * np.pi * 50 * h * t + p) for h, a, p in [(1, 1, 0), (2, .55, .4), (3, .35, 1), (4, .16, 2), (5, .1, .3), (7, .05, 1.2)])
spin = np.clip(t / 9.0, 0, 1) ** 1.5
fan_ph = 2 * np.pi * np.cumsum(38 + 72 * spin) / SR
fan = (np.sin(fan_ph) * .7 + np.sin(2 * fan_ph) * .3)
air = np.convolve(r.normal(0, 1, n), np.ones(24) / 24, "same")
air -= np.convolve(air, np.ones(400) / 400, "same")
sig = .6 * mains * np.clip(t / 2.2, 0, 1) + .2 * fan * spin + .28 * air * spin
for t_on, g in ((.08, 1.0), (.35, .5)):           # the relay catching
    add(hum, burst(.03, 300, 5000, .006), t_on, .55 * g)
tics = np.cumsum(r.exponential(.7, 900))         # disk seeks, restless
y = burst(.012, 900, 6000, .002)
hum[:, 0] += sig; hum[:, 1] += sig * .97
for x in tics:
    if 2.5 < x < LEN:
        add(hum, y, x, .1, r.uniform(-.3, .3))

# The party: walla from many mouths, no words anyone could catch.
def walla(voices, secs, seed):
    out = np.zeros((int(secs * SR), 2))
    g = np.random.default_rng(seed)
    SY = ["K AH", "M AA", "HH AA", "T IY", "N AH", "JH AA", "L OW", "S AH", "B EH", "R AA", "D UW", "P IH"]
    for v in range(voices):
        tv, notes = .0, []
        base = g.choice([48, 50, 53, 55, 57, 60, 62, 64])
        pan = g.uniform(-1, 1)
        while tv < secs - 1:
            ln = g.integers(3, 9)
            ph = [(tv + i * .16 + g.normal(0, .02), .13 + g.uniform(0, .08), str(g.choice(SY)), base + g.normal(0, 2.5) + (5 if i == 0 else 0), "") for i in range(ln)]
            t0, y = V.render(ph, "gang", int(g.integers(1, 1 << 30)), False, False)
            i = max(0, int(t0 * SR))
            e = min(len(out), i + len(y))
            a = (pan + 1) * np.pi / 4
            lv = g.uniform(.2, 1)
            out[i:e, 0] += y[:e - i] * np.cos(a) * lv
            out[i:e, 1] += y[:e - i] * np.sin(a) * lv
            tv += ln * .16 + g.exponential(.9)
    return out


W = walla(26, 36.0, 5)
W /= np.abs(W).max()
# Laughter: the same voice model, short bright syllables falling in pitch.
def laugh(g):
    base = g.uniform(55, 70)
    k = g.integers(4, 9)
    ph = [(i * .135, .09, "HH AA", base - i * .35, "") for i in range(k)]
    t0, y = V.render(ph, "gang", int(g.integers(1, 1 << 30)), False, False)
    return y / (np.abs(y).max() + 1e-9)


g = np.random.default_rng(9)
base = np.interp(t, [float(T(B(SEC["Verse 1"][0]))), float(T(B(SEC["Pre-Chorus"][0]))), float(T(B(SEC["Chorus 1"][0]))), float(T(B(SEC["Verse 2"][0]))),
                     float(T(B(SEC["Crack"][0]))), float(T(B(SEC["Chorus 2"][0]))), float(T(B(SEC["Chorus 2"][1]))), float(T(B(SEC["Bridge"][0]))) + .02,
                     float(T(B(SEC["Build"][0]))), float(T(B(SEC["Build"][1]))), float(T(CUT))],
                 [.12, .2, .5, .34, .46, 1.0, 1.15, 0, 0, .9, 1.4])
base[t < float(T(B(SEC["Verse 1"][0])))] = 0
base[t > float(T(CUT))] = 0
Wl = np.tile(W, (n // len(W) + 1, 1))[:n]
crowd[:] = Wl * base[:, None] * .7
for x in np.cumsum(g.exponential(5.0, 120)) + float(T(B(SEC["Verse 1"][0]))):
    if x < float(T(CUT)) - 1:
        lv = float(np.interp(x, t[::4800], base[::4800]))
        if lv > .05:
            add(crowd, laugh(g), x, .55 * lv ** .6, g.uniform(-.9, .9))

# The last sound: one soft sine with a slow breath of its own.
tt_ = float(T(TONE))
k = int(3.2 * SR)
ti = np.arange(k) / SR
env = np.minimum(ti / .02, 1) * np.exp(-ti / .9)
add(tone, env * (np.sin(2 * np.pi * 587.33 * ti) + .08 * np.sin(4 * np.pi * 587.33 * ti)), tt_, .5)

for nm, x in (("Tabla", hand), ("Dhol", dhol), ("Claps", claps), ("Hum", hum), ("Crowd", crowd), ("Tone", tone)):
    write(f"{OUT}/raw/{nm}.wav", x)
    print(nm, round(float(np.abs(x).max()), 2))
