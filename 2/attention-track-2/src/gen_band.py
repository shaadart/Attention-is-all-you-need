"""Band parts as one SMF per stem. Times are absolute: the file runs at 1 tick = 1/4800 s, so
drift, lag and hesitation are written directly, then fluidsynth plays the real samples."""
import struct, subprocess, sys
from song import *

r = np.random.default_rng(2)
STEMS = {}


def S(name, program=0, ch=0, bank=0, lag=8.0, sd=4.0):
    return STEMS.setdefault(name, dict(ev=[], program=program, ch=ch, bank=bank, lag=lag, sd=sd, chs={}))


def tt(st, beat, extra=0.0):
    return float(T(beat)) + (st["lag"] + extra + r.normal(0, st["sd"])) / 1000


def swing(pos16, amt=.13):
    return (pos16 + amt) if int(pos16) % 2 == 1 else pos16


def N(name, bar, pos16, len16, pitch, vel, ch=None, extra=0.0, sw=True):
    st = STEMS[name]
    c = st["ch"] if ch is None else ch
    p = swing(pos16) if sw else pos16
    a = B(bar, p)
    t0 = max(0.0, tt(st, a, extra))
    if t0 >= float(T(CUT)):
        return
    t1 = min(float(T(a + len16 / 4)) + r.normal(0, .004), float(T(CUT)) + .02)
    v = int(np.clip(vel + r.normal(0, 4.5), 1, 127))
    st["ev"] += [(t0, 2, bytes([0x90 | c, int(pitch), v])), (max(t0 + .012, t1), 0, bytes([0x80 | c, int(pitch), 0]))]


def CC(name, t, cc, val, ch=None):
    st = STEMS[name]
    c = st["ch"] if ch is None else ch
    st["ev"].append((t, 1, bytes([0xB0 | c, cc, int(np.clip(val, 0, 127))])))


def WH(name, t, semis, rng=2.0, ch=None):
    st = STEMS[name]
    c = st["ch"] if ch is None else ch
    u = int(np.clip(8192 + semis / rng * 8191, 0, 16383))
    st["ev"].append((t, 1, bytes([0xE0 | c, u & 127, u >> 7])))


def ramp(name, a, b, v0, v1, cc=11, steps=24):
    for i in range(steps + 1):
        f = i / steps
        CC(name, float(T(a + (b - a) * f)), cc, v0 + (v1 - v0) * f)


KICK, SNARE, RIM, CH_, PED, OH, RIDE, CRASH, TOML, TOMH = 36, 38, 37, 42, 44, 46, 51, 49, 45, 48
S("Kick", 8, 9, 128, lag=11, sd=3.5)
S("Snare", 8, 9, 128, lag=21, sd=4.5)
S("Hats", 8, 9, 128, lag=7, sd=3.5)
S("Bass", 33, lag=15, sd=5)
S("Rhodes", 4, lag=10, sd=6)
S("Piano", 0, lag=9, sd=6)
S("Guitar", 27, lag=6, sd=4)
STEMS["Guitar"]["chs"] = {1: 28}
S("Strings", 48, lag=24, sd=10)
S("Trumpet", 56, lag=12, sd=6)
S("Tenor", 66, lag=16, sd=6)
S("Trombone", 57, lag=16, sd=6)
S("Sarangi", 110, lag=20, sd=12)
S("Choir", 52, lag=14, sd=8)
S("Applause", 126, lag=0, sd=30)

DEG = {"m": dict(b3=3, f4=5, f5=7, b7=10), "m6": dict(b3=3, f4=5, f5=7, b7=9), "d": dict(b3=4, f4=5, f5=7, b7=10),
       "M": dict(b3=4, f4=5, f5=7, b7=11), "h": dict(b3=3, f4=5, f5=6, b7=10)}


def drums_full(bar, density=1.0, ride=False):
    v = bar % 2
    kicks = [(0, 112), (3, 74), (10, 104)] if not v else [(0, 112), (6, 96), (10, 100), (15, 70)]
    for p, vel in kicks:
        N("Kick", bar, p, 1, KICK, vel)
    for p in (4, 12):
        N("Snare", bar, p, 1, SNARE, 112 + (4 if p == 12 else 0))
    ghosts = [7, 9, 15] if not v else [2, 7, 9, 13, 15]
    for p in ghosts:
        if r.random() < .85 * density:
            N("Snare", bar, p, .5, SNARE, r.integers(22, 44))
    for p in range(16):
        if ride:
            if p % 2 == 0:
                N("Hats", bar, p, 1, RIDE, 84 if p % 4 == 0 else 66)
            elif r.random() < .4:
                N("Hats", bar, p, .5, CH_, 40)
        else:
            if p == 14 and v:
                N("Hats", bar, p, 1.4, OH, 84)
            elif p == 15 and v:
                continue
            else:
                N("Hats", bar, p, .5, CH_, (92 if p % 4 == 0 else 74 if p % 2 == 0 else r.integers(34, 54)))


def drums_half(bar, sparse=True):
    v = bar % 4
    kicks = [(0, 104), (10, 72)] if v in (0, 2) else [(0, 100), (7, 66), (11, 80)]
    for p, vel in kicks:
        N("Kick", bar, p, 1, KICK, vel, extra=6)
    N("Snare", bar, 8, 1, SNARE, 104, extra=10)
    for p in (3, 11, 14, 15):
        if r.random() < (.55 if sparse else .8):
            N("Snare", bar, p, .5, SNARE, r.integers(18, 38), extra=8)
    for p in range(0, 16, 2):
        N("Hats", bar, p, .6, CH_, 70 if p % 4 == 0 else 52, extra=8)
    if not sparse:
        for p in (3, 7, 11, 15):
            N("Hats", bar, p, .4, CH_, r.integers(26, 42), extra=8)


def bass_bar(bar, kind):
    ch = chord(bar)
    rt = ROOT[ch[0]]
    q = DEG[ch[1]]
    if kind == "half":
        pat = [(0, 0, 5.5, 110), (6, q["f5"], 1, 68), (7, q["b7"], 1, 74), (8, 12, 3, 98), (11, 0, 1, 66), (14, q["f5"], 2, 86)]
        if bar % 4 == 3:
            pat = [(0, 0, 3, 110), (4, q["b3"], 2, 80), (6, q["f4"], 1, 76), (8, q["f5"], 3, 98), (12, q["b7"], 1, 90), (13, q["f5"], 1, 80), (14, q["f4"], 1, 82), (15, q["b3"], 1, 84)]
    else:
        A = [(0, 0, 2, 118), (3, 0, 1, 84), (6, 12, 1, 102), (7, q["b7"], 1, 78), (10, 0, 2, 106), (13, q["f5"], 1, 84), (14, 12, 1, 96), (15, q["b7"], 1, 80)]
        C = [(0, 0, 2, 118), (2, q["b3"], 1, 82), (3, q["f4"], 1, 84), (6, q["f5"], 1, 100), (7, q["b7"], 1, 80), (10, 12, 2, 106), (13, q["b7"], 1, 84), (14, q["f5"], 1, 92), (15, q["f4"], 1, 82)]
        pat = C if bar % 2 else A
    for pos, iv, ln, v in pat:
        c2 = chord(bar, pos)
        if c2 is not ch:
            rt2 = ROOT[c2[0]]
            N("Bass", bar, pos, ln * .92, rt2 + (iv if iv in (0, 12, 7) else DEG[c2[1]]["f5"]), v)
        else:
            N("Bass", bar, pos, ln * .92, rt + iv, v)


def roll(notes, spread=.02):
    k = r.choice([1, -1])
    return [(n, i * spread * k if k > 0 else (len(notes) - 1 - i) * spread) for i, n in enumerate(notes)]


def rhodes_bar(bar, mode):
    A = [(0, 7), (10, 4)] if mode == "half" else [(2, 2), (6, 1.5), (11, 3)]
    B_ = [(3, 5), (11, 4)] if mode == "half" else [(0, 1.5), (3, 2), (8, 1), (10, 1), (14, 2)]
    for pos, ln in (A if bar % 2 == 0 else B_):
        v = 66 if mode == "half" else 84
        for n, d in roll(chord(bar, pos)[2]):
            N("Rhodes", bar, pos, ln * .9, n, v + r.integers(-6, 7), extra=d * 1000 + (14 if mode == "half" else 0))


def piano_bar(bar, mode):
    ch = chord(bar)[2]
    if mode == "sparse":
        if bar % 4 == 1:
            N("Piano", bar, 6, 5, ch[3] + 12, 58)
            N("Piano", bar, 10, 5, ch[2] + 12, 50, extra=30)
    elif mode == "arp":
        for i, p in enumerate((0, 3, 6, 8, 11, 14)):
            N("Piano", bar, p, 3, ch[i % 4] + (12 if i % 4 < 2 else 0), 58 + i * 4)
    else:
        for p in (0, 6, 10):
            for n, d in roll(ch):
                N("Piano", bar, p, 3, n + 12, 84, extra=d * 800)
            N("Piano", bar, p, 3, ROOT[chord(bar, p)[0]] + 24, 80)


def guitar_bar(bar, mode):
    ch = chord(bar)[2]
    top = [x + 12 if x < 62 else x for x in ch[1:]]
    if mode == "verse":
        if bar % 2 == 1:
            for i, (p, n) in enumerate([(10, top[2]), (11, top[1]), (14, top[2])]):
                N("Guitar", bar, p, 1.5, n, 70)
    else:
        for s in range(16):
            stab = s in (2, 6, 7, 10, 14)
            for n in top:
                N("Guitar", bar, s, .9 if stab else .35, n, 92 if stab else 40, ch=0 if stab else 1, extra=r.normal(0, 2))


def brass_stab(bar, pos, ln, v=100):
    ch = chord(bar, pos)[2]
    N("Trumpet", bar, pos, ln, ch[3] + 12, v)
    N("Tenor", bar, pos, ln, ch[2], v - 6, extra=6)
    N("Trombone", bar, pos, ln, ch[0] - 12, v - 4, extra=4)


def fit(n, lo=52, hi=66):
    while n > hi:
        n -= 12
    while n < lo:
        n += 12
    return n


# ----- Arrangement pass.
for bar in range(TOTAL_BARS):
    sec, rel = section(bar)
    if sec == "Verse 1":
        drums_half(bar, rel < 8)
        bass_bar(bar, "half")
        rhodes_bar(bar, "half")
        piano_bar(bar, "sparse")
        if rel >= 8:
            guitar_bar(bar, "verse")
    elif sec == "Pre-Chorus":
        (drums_half(bar, False) if rel < 4 else drums_full(bar, .6))
        bass_bar(bar, "half" if rel < 4 else "full")
        rhodes_bar(bar, "full")
        piano_bar(bar, "arp")
        guitar_bar(bar, "verse")
    elif sec in ("Chorus 1", "Chorus 2"):
        half = sec == "Chorus 2" and 8 <= rel < 12
        (drums_half(bar, False) if half else drums_full(bar, ride=sec == "Chorus 2" and rel >= 12))
        bass_bar(bar, "half" if half else "full")
        rhodes_bar(bar, "full")
        guitar_bar(bar, "chorus")
        if sec == "Chorus 2":
            piano_bar(bar, "chords")
        if rel % 2 == 0:
            for p, l in [(0, 1.2), (6, 1.5)]:
                brass_stab(bar, p, l)
        elif rel % 4 == 3:
            for p, l in [(10, .9), (11, .9), (14, 1.6)]:
                brass_stab(bar, p, l, 106)
    elif sec == "Verse 2":
        drums_half(bar, False)
        bass_bar(bar, "half")
        rhodes_bar(bar, "half")
        guitar_bar(bar, "verse")
        piano_bar(bar, "sparse")
    elif sec == "Crack":
        if rel <= 1:
            drums_full(bar)
            bass_bar(bar, "full")
            rhodes_bar(bar, "full")
            guitar_bar(bar, "chorus")
        if rel == 3:
            for i, p in enumerate((12, 13, 14, 15)):
                N("Snare", bar, p, .5, SNARE, 74 + i * 12)
    elif sec == "Build":
        if rel >= 0:
            N("Kick", bar, 0, 1, KICK, 70 + rel * 3)
            N("Kick", bar, 8, 1, KICK, 60 + rel * 3)
        if rel >= 2:
            bass_bar(bar, "half" if rel < 10 else "full")
        if rel >= 4:
            for p in range(0, 16, 2 if rel < 12 else 1):
                N("Hats", bar, p, .5, CH_, 40 + rel * 2 + (18 if p % 4 == 0 else 0))
        if rel >= 6:
            rhodes_bar(bar, "half" if rel < 10 else "full")
        if rel >= 10:
            guitar_bar(bar, "chorus")
            N("Snare", bar, 4, 1, SNARE, 96)
            N("Snare", bar, 12, 1, SNARE, 100)
        if rel >= 12:
            piano_bar(bar, "arp")
            brass_stab(bar, 0, 3, 84 + rel)
            brass_stab(bar, 8, 3, 86 + rel)
        if rel >= 14:
            for p in range(16):
                N("Snare", bar, p, .4, SNARE, 40 + (rel - 14) * 16 * 1 + p * 3, sw=False)
    elif sec == "Final Chorus":
        drums_full(bar, ride=rel >= 8)
        bass_bar(bar, "full")
        rhodes_bar(bar, "full")
        piano_bar(bar, "chords")
        guitar_bar(bar, "chorus")
        for p, l in ([(0, 1.2), (3, .9), (6, 1.5), (10, .9), (14, 1.6)] if rel % 2 == 0 else [(3, .9), (8, 2), (11, .9), (14, 1.6)]):
            brass_stab(bar, p, l, 110)

for sn, h in (("Chorus 1", 1), ("Chorus 2", 1), ("Final Chorus", 1)):
    N("Hats", SEC[sn][0], 0, 8, CRASH, 112)

# Strings: swells that climb. Bowed entries lag and bloom.
pc = SEC["Pre-Chorus"][0]
ramp("Strings", B(pc), B(pc + 8) - 1.2, 18, 126, steps=48)
for i in range(8):
    b = pc + i
    v = chord(b)[2]
    for n in v[:3]:
        N("Strings", b, 0, 15.5, n + (i // 2) * 0 + 12, 90)
    N("Strings", b, 0, 15.5, 62 + [0, 0, 1, 3, 5, 7, 8, 10][i] + 12, 96)
    N("Strings", b, 0, 15.5, ROOT[chord(b)[0]] + 12, 92)
for sn in ("Chorus 1", "Chorus 2", "Final Chorus"):
    a, e = SEC[sn]
    CC("Strings", float(T(B(a))) - .05, 11, 92 if sn != "Chorus 1" else 74)
    for b in range(a, e):
        for n in chord(b)[2]:
            N("Strings", b, 0, 15.5, n + 12, 88)
        if sn != "Chorus 1":
            N("Strings", b, 0, 15.5, chord(b)[2][3] + 24, 88)
a, e = SEC["Build"]
ramp("Strings", B(a + 8), B(e) - 1, 16, 127, steps=48)
for b in range(a + 8, e):
    v = chord(b)[2]
    for n in v:
        N("Strings", b, 0, 15.5, n + 12 + (b - a - 8), 92)
CC("Strings", float(T(B(SEC["Final Chorus"][0]))) - .02, 11, 118)

# Sarangi: tuned by ear, sliding between notes, sagging on the long ones.
RNG = 4.0
st = STEMS["Sarangi"]
CC("Sarangi", 0.001, 101, 0); CC("Sarangi", 0.002, 100, 0); CC("Sarangi", 0.003, 6, int(RNG))


def saran(bar, pos, ln, pitch, sag=0.0, slide=-1.0, v=92):
    a = B(bar, pos)
    t0, t1 = float(T(a)), float(T(a + ln / 4))
    if slide:
        WH("Sarangi", t0 - .02, slide, RNG)
    N("Sarangi", bar, pos, ln, pitch, v, sw=False)
    k = max(6, int((t1 - t0) / .04))
    drift = r.normal(0, .05)
    for i in range(k + 1):
        f = i / k
        into = slide * max(0, 1 - f / min(.35, .14 / (t1 - t0 + 1e-6)))
        wob = .1 * np.sin(2 * np.pi * 5.1 * f * (t1 - t0)) * min(1, f * 3)
        WH("Sarangi", t0 + f * (t1 - t0), into + drift + sag * f ** 2 + wob, RNG)
    CC("Sarangi", t0 - .01, 11, 50)
    for i in range(1, 9):
        CC("Sarangi", t0 + (t1 - t0) * i / 8, 11, 50 + 60 * np.sin(np.pi * i / 8) ** .7)


v2 = SEC["Verse 2"][0]
LINE = [(2, 4, 6, 74, -.28), (2, 10, 4, 72, .22), (3, 0, 8, 70, -.45), (5, 8, 6, 74, .3), (6, 0, 4, 75, -.2), (6, 6, 10, 74, -.55),
        (8, 4, 6, 77, .3), (9, 0, 8, 75, -.4), (10, 8, 8, 74, .35), (12, 0, 4, 72, -.3), (12, 6, 6, 70, .4), (13, 0, 10, 69, -.7),
        (14, 8, 4, 70, .5), (15, 0, 12, 67, -.8)]
for b, p, l, n, sg in LINE:
    saran(v2 + b, p, l, n, sg)
c2 = SEC["Chorus 2"][0]
for b, p, l, n, sg in [(8, 0, 12, 74, -.5), (9, 0, 8, 77, .4), (10, 0, 12, 75, -.6), (11, 0, 8, 74, .5)]:
    saran(c2 + b, p, l, n, sg)
# Bridge: the one held note, sagging slowly away from true.
br = SEC["Bridge"][0]
saran(br + 1, 0, 76, 74, -.42, -.3, 96)
# Final chorus: it soars over the top, a little sharp and never settling.
fc = SEC["Final Chorus"][0]
for i in range(0, 24, 2):
    b = fc + i
    saran(b, 0, 14, 79 + [0, 2, 3, 2, 5, 3, 2, 0, 3, 5, 3, 2][i // 2], .35, -1.4, 100)

# Crowd swells: real applause recordings, far back, only at the peaks.
for sn, lv in (("Chorus 1", 40), ("Chorus 2", 100), ("Final Chorus", 124)):
    a, e = SEC[sn]
    CC("Applause", float(T(B(a))) - .3, 11, lv)
    N("Applause", a, 0, (e - a) * 16 - 1, 60, 108, sw=False)
    N("Applause", a, 0, (e - a) * 16 - 1, 67, 108, sw=False)
CC("Applause", 0.1, 91, 0)

# Choir under the gang vocals (melody and a lower fourth).
LINES = [[(0, 3, 62), (3, 3, 62), (6, 2, 65), (8, 2, 63), (10, 6, 62)], [(0, 2, 58), (2, 2, 60), (4, 2, 62), (6, 3, 58), (12, 2, 60), (14, 2, 58), (16, 8, 55)],
         [(0, 3, 62), (3, 3, 62), (6, 2, 65), (8, 2, 63), (10, 6, 62)], [(0, 2, 58), (2, 2, 60), (4, 2, 62), (6, 3, 63), (12, 2, 62), (14, 2, 60), (16, 8, 57)]]
for sn in ("Chorus 1", "Chorus 2", "Final Chorus"):
    a, e = SEC[sn]
    for rep in range((e - a) // 8):
        for i, ln in enumerate(LINES):
            b = a + rep * 8 + i * 2
            for p, l, n in ln:
                for dv in (0, -5, -12) if sn != "Chorus 1" else (0, -12):
                    N("Choir", b, p, l * .95, n + dv + 12, 88)

SF = "/usr/share/soundfonts/FluidR3_GM.sf2"


def vlq(n):
    o = [n & 127]
    n >>= 7
    while n:
        o.insert(0, (n & 127) | 128)
        n >>= 7
    return bytes(o)


TPS = 4800
for name, st in STEMS.items():
    head = []
    bankc = st["ch"]
    if st["ch"] == 9:
        head.append((0.0, -1, bytes([0xB9, 0, 120 & 127])))
        head.append((0.0, -1, bytes([0xC9, st["program"]])))
    else:
        head.append((0.0, -1, bytes([0xC0 | st["ch"], st["program"]])))
        for c, p in st["chs"].items():
            head.append((0.0, -1, bytes([0xC0 | c, p])))
    head += [(0.0, -1, bytes([0xB0 | c, 7, 127])) for c in {st["ch"], *st["chs"].keys()}]
    head += [(0.0, -1, bytes([0xB0 | c, 91, 0])) for c in {st["ch"], *st["chs"].keys()}]
    head += [(0.0, -1, bytes([0xB0 | c, 93, 0])) for c in {st["ch"], *st["chs"].keys()}]
    ev = sorted(head + st["ev"], key=lambda e: (e[0], e[1]))
    out = bytearray(vlq(0) + b"\xff\x51\x03" + struct.pack(">I", 1000000)[1:])
    last = 0
    for t, _, d in ev:
        k = max(last, int(max(0.0, t) * TPS))
        out += vlq(k - last) + d
        last = k
    out += vlq(int(LEN * TPS) - last if int(LEN * TPS) > last else 1) + b"\xff\x2f\x00"
    p = f"{OUT}/midi/{name}.mid"
    with open(p, "wb") as f:
        f.write(b"MThd" + struct.pack(">IHHH", 6, 0, 1, TPS) + b"MTrk" + struct.pack(">I", len(out)) + out)

procs = []
for name in STEMS:
    procs.append(subprocess.Popen(["fluidsynth", "-ni", "-q", "-F", f"{OUT}/raw/{name}.wav", "-r", str(SR), "-O", "s24", "-T", "wav", "-R", "0", "-C", "0",
                                   "-g", "0.9", "-o", "synth.polyphony=1024", SF, f"{OUT}/midi/{name}.mid"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
    if len(procs) >= 8:
        procs.pop(0).wait()
for p in procs:
    p.wait()
print({k: len(v["ev"]) // 2 for k, v in STEMS.items()}, "len", round(LEN, 1), "bars", TOTAL_BARS)
