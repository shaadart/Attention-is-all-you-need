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
S("Bansuri", 73, lag=16, sd=9)
v0, v1 = SEC["Verse"]
c0, c1 = SEC["Chorus"]
xk = SEC["Crack"][0]
br = SEC["Bridge"][0]
bu, bu1 = SEC["Build"]
fc, fe = SEC["Final Chorus"]


def guitar_stabs(bar):
    ch = chord(bar)[2]
    top = [x + 12 if x < 62 else x for x in ch[1:]]
    for s_ in (2, 7, 10, 14):
        for i, n in enumerate(top):
            N("Guitar", bar, s_, .9, n, 84, extra=i * 7)


for bar in range(TOTAL_BARS):
    sec, rel = section(bar)
    if sec == "Verse":
        if rel < 6:
            drums_half(bar, rel < 2)
            bass_bar(bar, "half")
            rhodes_bar(bar, "half")
            piano_bar(bar, "sparse")
        else:
            drums_full(bar, .7)
            bass_bar(bar, "full")
            rhodes_bar(bar, "full")
            piano_bar(bar, "arp")
        if rel >= 2:
            guitar_bar(bar, "verse")
    elif sec in ("Chorus", "Final Chorus"):
        half = sec == "Chorus" and 8 <= rel < 10
        (drums_half(bar, False) if half else drums_full(bar, .75 if (sec == "Chorus" and rel < 8) else 1.0, ride=rel >= 12 or (sec == "Final Chorus" and rel >= 8)))
        bass_bar(bar, "half" if half else "full")
        rhodes_bar(bar, "full")
        if sec == "Chorus" and rel < 8:
            guitar_stabs(bar)          # first pass: room for the tune
        else:
            guitar_bar(bar, "chorus")
        if rel >= 8 or sec == "Final Chorus":
            piano_bar(bar, "chords")
        if sec == "Final Chorus":
            for p, l in ([(0, 1.2), (3, .9), (6, 1.5), (10, .9), (14, 1.6)] if rel % 2 == 0 else [(3, .9), (8, 2), (11, .9), (14, 1.6)]):
                brass_stab(bar, p, l, 110)
        elif rel % 2 == 0:
            for p, l in [(0, 1.2), (6, 1.5)]:
                brass_stab(bar, p, l)
        elif rel % 4 == 3 and rel >= 8:
            for p, l in [(10, .9), (11, .9), (14, 1.6)]:
                brass_stab(bar, p, l, 106)
    elif sec == "Crack" and rel == 0:
        drums_full(bar, ride=True)
        bass_bar(bar, "full")
        rhodes_bar(bar, "full")
        piano_bar(bar, "chords")
        guitar_bar(bar, "chorus")
        brass_stab(bar, 0, 1.2, 108)
    elif sec == "Build":
        N("Kick", bar, 0, 1, KICK, 74 + rel * 5)
        N("Kick", bar, 8, 1, KICK, 64 + rel * 5)
        if rel >= 1:
            bass_bar(bar, "half" if rel < 5 else "full")
        if rel >= 2:
            for p in range(0, 16, 2 if rel < 6 else 1):
                N("Hats", bar, p, .5, CH_, 44 + rel * 4 + (18 if p % 4 == 0 else 0))
            rhodes_bar(bar, "half" if rel < 5 else "full")
        if rel >= 4:
            guitar_bar(bar, "chorus")
            N("Snare", bar, 4, 1, SNARE, 96)
            N("Snare", bar, 12, 1, SNARE, 100)
        if rel >= 5:
            piano_bar(bar, "arp")
            brass_stab(bar, 0, 3, 90 + rel * 2)
            brass_stab(bar, 8, 3, 92 + rel * 2)
        if rel >= 6:
            for p in range(16):
                N("Snare", bar, p, .4, SNARE, 44 + (rel - 6) * 30 + p * 3, sw=False)

for b0 in (c0, c0 + 8, fc, fc + 8):
    N("Hats", b0, 0, 8, CRASH, 112)

# Strings: a swell that the Stop cuts off, then the choruses, then the build.
ramp("Strings", B(v0 + 4), B(v1 - 1, 8), 18, 126, steps=40)
for i in range(4):
    b = v0 + 4 + i
    for n in chord(b)[2][:3]:
        N("Strings", b, 0, 15.5, n + 12, 90)
    N("Strings", b, 0, 15.5, 74 + [0, 1, 3, 5][i], 96)
    N("Strings", b, 0, 15.5, ROOT[chord(b)[0]] + 12, 92)
for a, e, lv, octv in ((c0, c0 + 8, 80, False), (c0 + 8, xk + 1, 92, True), (fc, fe, 118, True)):
    CC("Strings", float(T(B(a))) - .05, 11, lv)
    for b in range(a, e):
        for n in chord(b)[2]:
            N("Strings", b, 0, 15.5, n + 12, 88)
        if octv:
            N("Strings", b, 0, 15.5, chord(b)[2][3] + 24, 88)
ramp("Strings", B(bu + 3), B(bu1) - 1, 16, 127, steps=40)
for b in range(bu + 3, bu1):
    for n in chord(b)[2]:
        N("Strings", b, 0, 15.5, n + 12 + (b - bu - 3), 92)
CC("Strings", float(T(B(fc))) - .02, 11, 118)

# Sarangi: tuned by ear, sliding between notes, sagging on the long ones.
RNG = 4.0
CC("Sarangi", 0.001, 101, 0); CC("Sarangi", 0.002, 100, 0); CC("Sarangi", 0.003, 6, int(RNG))


def saran(bar, pos, ln, pitch, sag=0.0, slide=-1.0, v=92, name="Sarangi", rng=RNG, wob_amt=.1):
    a = B(bar, pos)
    t0, t1 = float(T(a)), float(T(a + ln / 4))
    if slide:
        WH(name, t0 - .02, slide, rng)
    N(name, bar, pos, ln, pitch, v, sw=False)
    k = max(6, int((t1 - t0) / .04))
    drift = r.normal(0, .05)
    for i in range(k + 1):
        f = i / k
        into = slide * max(0, 1 - f / min(.35, .14 / (t1 - t0 + 1e-6)))
        wob = wob_amt * np.sin(2 * np.pi * 5.1 * f * (t1 - t0)) * min(1, f * 3)
        WH(name, t0 + f * (t1 - t0), into + drift + sag * f ** 2 + wob, rng)
    CC(name, t0 - .01, 11, 50)
    for i in range(1, 9):
        CC(name, t0 + (t1 - t0) * i / 8, 11, 50 + 60 * np.sin(np.pi * i / 8) ** .7)


def phrase(bar, notes, v=96):
    """A bansuri answer: legato, each note slid into from below, breath swelling."""
    for p, l, n in notes:
        saran(bar, p, l * 1.02, n, 0.0, -.6 if l >= 2 else 0.0, v, "Bansuri", 2.0, .05)


# The bansuri answers the voice in the gaps of the first pass; the sarangi takes the second.
HOOK = {1: [(0, 2, 74), (2, 2, 75), (4, 3, 77), (7, 1, 75), (8, 4, 74), (12, 4, 72)],
        3: [(9, 1, 74), (10, 2, 77), (12, 4, 74)],
        5: [(0, 2, 77), (2, 2, 79), (4, 3, 77), (7, 1, 75), (8, 4, 74), (12, 4, 70)],
        7: [(8, 1, 74), (9, 1, 75), (10, 2, 78)]}
for rel, notes in HOOK.items():
    phrase(c0 + rel, notes)
for rel, notes in HOOK.items():
    if rel != 7:
        phrase(c0 + 8 + rel, [(p, l, n + (0 if rel != 5 else 2)) for p, l, n in notes], 100)
phrase(c0 + 15, [(8, 2, 74), (10, 2, 75), (12, 4, 77)], 100)
for b, p, l, n, sg in [(8, 0, 14, 74, -.5), (10, 0, 14, 75, -.6), (12, 0, 14, 77, .35), (14, 0, 14, 74, -.7)]:
    saran(c0 + b, p, l, n - 12, sg)
# Bridge: the one held note, sagging slowly away from true.
saran(br + 1, 0, 76, 74, -.42, -.3, 96)
# Last chorus: it soars over the top, a little sharp and never settling.
for i in range(0, 16, 2):
    saran(fc + i, 0, 14, 79 + [0, 2, 3, 2, 5, 3, 2, 0][i // 2], .35, -1.4, 100)

# Crowd swells: recorded applause, far back, rising with each pass.
for a, e, lv in ((c0, c0 + 8, 40), (c0 + 8, xk + 1, 100), (fc, fe, 124)):
    CC("Applause", float(T(B(a))) - .3, 11, lv)
    N("Applause", a, 0, (e - a) * 16 - 1, 60, 108, sw=False)
    N("Applause", a, 0, (e - a) * 16 - 1, 67, 108, sw=False)
CC("Applause", 0.1, 91, 0)

# Choir under the gang: sweet thirds in the chorus, the old open voicing in the last chorus.
LINES = [[(0, 3, 62), (3, 3, 62), (6, 2, 65), (8, 2, 63), (10, 6, 62)], [(0, 2, 58), (2, 2, 60), (4, 2, 62), (6, 3, 58), (12, 2, 60), (14, 2, 58), (16, 8, 55)],
         [(0, 3, 62), (3, 3, 62), (6, 2, 65), (8, 2, 63), (10, 6, 62)], [(0, 2, 58), (2, 2, 60), (4, 2, 62), (6, 3, 63), (12, 2, 62), (14, 2, 60), (16, 8, 57)]]
for a, reps, sweet in ((c0, 2, True), (fc, 2, False)):
    for rep in range(reps):
        for i, ln in enumerate(LINES):
            b = a + rep * 8 + i * 2
            for p, l, n in (LINES[0] if (a == fc and rep == 1 and i == 3) else ln):
                outs = [n, dia(n, -2), n - 12] if sweet else [n, n - 5, n - 12]
                for m in outs:
                    N("Choir", b, p, l * .95, m + 12, 84 if sweet else 88)

SF = "/usr/share/soundfonts/FluidR3_GM.sf2"


def vlq(n):
    o = [n & 127]
    n >>= 7
    while n:
        o.insert(0, (n & 127) | 128)
        n >>= 7
    return bytes(o)


import json as _json
_json.dump({k: {"program": v["program"], "ch": v["ch"], "chs": v["chs"], "ev": [(t, o, list(d)) for t, o, d in v["ev"]]} for k, v in STEMS.items()},
           open(f"{OUT}/midi/events.json", "w"))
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
