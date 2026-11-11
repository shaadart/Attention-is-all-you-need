"""Vocal stems, built from the same voice model with human flaws written in."""
import ctypes, wave, sys
from song import *

lib = ctypes.CDLL("./libklatt.so")
lib.synth.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint64, ctypes.c_double, ctypes.c_double]
HOP = 240
r = np.random.default_rng(7)
VOW = {"IY": (280, 2250, 2950), "IH": (390, 1950, 2550), "EH": (500, 1800, 2500), "AE": (640, 1720, 2410), "AH": (620, 1200, 2450),
       "AA": (720, 1120, 2480), "AO": (580, 880, 2420), "OW": (450, 860, 2400), "UH": (430, 1030, 2300), "UW": (310, 860, 2250), "ER": (480, 1350, 1700)}
DIPH = {"AY": ("AA", "IY"), "EY": ("EH", "IY"), "OY": ("AO", "IY"), "AW": ("AA", "UH")}
# formants, voicing, aspiration, frication, centre, bandwidth, seconds
CON = {"M": ((260, 1050, 2300), .5, 0, 0, 0, 0, .075), "N": ((280, 1650, 2600), .5, 0, 0, 0, 0, .065), "NG": ((280, 2000, 2700), .5, 0, 0, 0, 0, .07),
       "L": ((360, 1250, 2700), .75, 0, 0, 0, 0, .06), "R": ((430, 1400, 1900), .7, 0, 0, 0, 0, .045), "W": ((310, 680, 2200), .7, 0, 0, 0, 0, .06),
       "Y": ((280, 2150, 3000), .7, 0, 0, 0, 0, .05), "S": ((400, 1700, 2600), 0, 0, .07, 6200, 3000, .10), "SH": ((400, 1800, 2500), 0, 0, .09, 3200, 1600, .10),
       "F": ((400, 1200, 2500), 0, 0, .025, 4500, 4000, .075), "HH": ((520, 1400, 2500), .03, .14, 0, 0, 0, .065), "Z": ((300, 1700, 2600), .35, 0, .045, 5800, 2800, .08),
       "P": ((400, 900, 2300), 0, .1, .02, 1100, 1400, .055), "T": ((400, 1700, 2600), 0, .05, .05, 4200, 2600, .05), "K": ((400, 1900, 2500), 0, .12, .05, 2300, 1500, .06),
       "B": ((300, 900, 2300), .3, 0, .01, 900, 1000, .05), "D": ((300, 1700, 2600), .3, 0, .02, 3000, 2000, .05), "G": ((300, 1900, 2500), .3, 0, .02, 2000, 1400, .055),
       "JH": ((300, 1900, 2600), .3, 0, .06, 3000, 1600, .08), "CH": ((350, 1900, 2600), 0, .04, .08, 3100, 1600, .09)}
BW = np.array([70, 90, 140, 220, 280], float)


def split(s):
    ph = s.split()
    i = next((k for k, p in enumerate(ph) if p in VOW or p in DIPH), 0)
    return ph[:i], ph[i], ph[i + 1:]


def render(notes, style="close", seed=1, breath=True, tail=True):
    """notes: (time_s, dur_s, syllable, midi, flags). Returns (start_s, mono)."""
    t0 = min(n[0] for n in notes) - .75
    t1 = max(n[0] + n[1] for n in notes) + .7
    fr = int((t1 - t0) * SR / HOP) + 3
    P = np.zeros((fr, 19), np.float32)
    F = np.tile(np.array([500, 1500, 2500, 3500, 4400], float), (fr, 1))
    F[:, 3] += r.normal(0, 40)
    av, ah, af, nc, nb, f0, fry = [np.zeros(fr) for _ in range(7)]
    base_ah, tilt, oq, gain = dict(close=(.05, .34, .66, .85), whisper=(.14, .5, .75, .4), urgent=(.04, .24, .6, 1.0), belt=(.03, .1, .5, 1.1),
                                   spoken=(.035, .38, .66, .7), gang=(.04, .14, .55, 1.0))[style]
    idx = lambda t: int((t - t0) * SR / HOP)
    last_f = None

    def seg(a, b, fa, fb, v, h=0.0, f=0.0, c=0.0, w=0.0):
        i, j = max(0, idx(a)), min(fr, idx(b) + 1)
        if j <= i:
            return
        k = np.linspace(0, 1, j - i)[:, None]
        F[i:j, :3] = np.array(fa) * (1 - k) + np.array(fb) * k
        av[i:j], ah[i:j], af[i:j] = v, h, f * 2.6
        nc[i:j], nb[i:j] = c, w

    pitch = []
    for k, (t, d, syl, midi, fl) in enumerate(notes):
        on, nuc, co = split(syl)
        t = t + r.normal(0, .009)
        d = d * (1 + r.normal(0, .05))
        tc = t - sum(CON[p][6] for p in on)
        first = k == 0
        for p in on:
            fm, v, h, f, c, w, dur = CON[p]
            seg(tc, tc + dur, fm, fm, v, h, f, c, w)
            tc += dur
        code = sum(CON[p][6] for p in co)
        ve = max(t + .05, t + d - code)
        v1 = VOW[DIPH[nuc][0]] if nuc in DIPH else VOW[nuc]
        v2 = VOW[DIPH[nuc][1]] if nuc in DIPH else VOW[nuc]
        st = CON[on[-1]][0] if on else (last_f or v1)
        trans = min(.05, (ve - t) * .35)
        seg(t, t + trans, st, v1, .85)
        seg(t + trans, ve, v1, v2, 1.0)
        last_f = v2
        hz_n = midi + r.normal(0, .07)
        scoop = r.uniform(.25, .7) if not first else r.uniform(.6, 1.3)
        pitch.append((t, ve, hz_n, scoop, fl, k == len(notes) - 1))
        tc = ve
        for p in co:
            fm, v, h, f, c, w, dur = CON[p]
            seg(tc, tc + dur, fm, fm, v, h, f, c, w)
            tc += dur
    # Pitch: scoop into each note, late vibrato on long ones, flat sag at phrase ends, cracks.
    tv = t0 + np.arange(fr) * HOP / SR
    semis = np.full(fr, notes[0][3], float)
    for i, (a, e, m, sc, fl, end) in enumerate(pitch):
        nxt = pitch[i + 1][0] if i + 1 < len(pitch) else e + .5
        mask = (tv >= a - .1) & (tv < nxt - .03)
        x = tv[mask] - a
        c = m - sc * np.exp(-np.maximum(x, 0) / .05)
        L = e - a
        if L > .32:
            c += np.clip((x - .26) / .2, 0, 1) * .16 * np.sin(2 * np.pi * r.uniform(4.9, 5.6) * x)
        c += -.22 * np.clip((x - L * .55) / max(L * .45, .02), 0, 1) ** 2
        if end and "up" not in fl:
            c += -1.0 * np.clip((x - L * .72) / max(L * .28, .02), 0, 1) ** 2
        semis[mask] = c
        if "!" in fl:                                     # the voice breaks and catches itself
            w0 = a + L * r.uniform(.3, .55)
            w1 = w0 + r.uniform(.06, .1)
            m2 = (tv >= w0) & (tv < w1)
            semis[m2] += 7.3 + r.normal(0, .5)
            av[m2] *= .32
            ah[m2] += .16
        if "~" in fl:                                     # creak where air runs out
            m2 = (tv >= a + L * .55) & (tv < e)
            fry[m2] = .55
            av[m2] *= .7
    k = 5
    f0 = 440 * 2 ** ((np.convolve(np.pad(semis, (k, k), "edge"), np.ones(k) / k, "same")[k:-k] - 69) / 12)
    if style == "spoken":
        f0 = 440 * 2 ** ((np.convolve(np.pad(semis, (24, 24), "edge"), np.ones(24) / 24, "same")[24:-24] - 69) / 12)
    # A breath before speaking, an exhale after: both only air.
    a0 = pitch[0][0] - sum(CON[p][6] for p in split(notes[0][2])[0])
    if breath:
        ln = r.uniform(.26, .42)
        m = (tv > a0 - ln - .05) & (tv < a0 - .05)
        x = (tv[m] - (a0 - ln - .05)) / ln
        af[m] += .022 * (1 if style != "belt" else 1.6) * np.sin(np.pi * x ** 1.5) ** 1.3
        nc[m], nb[m] = 1900 + 900 * x, 2200
        F[m, :3] = (450, 1500, 2500)
    if tail:
        e = pitch[-1][1]
        m = (tv > e) & (tv < e + .28)
        x = (tv[m] - e) / .28
        ah[m] += .05 * (1 - x) ** 2
    av = np.convolve(av, np.ones(3) / 3, "same")
    ah = ah + base_ah * (av > .1)
    ah = np.convolve(ah, np.ones(3) / 3, "same")
    af = np.convolve(af, np.ones(2) / 2, "same")
    k = 4
    for i in range(3):
        F[:, i] = np.convolve(np.pad(F[:, i], (k, k), "edge"), np.ones(k) / k, "same")[k:-k]
    P[:, 0] = f0
    P[:, 1] = av
    P[:, 2] = ah
    P[:, 3] = af
    P[:, 4] = oq
    P[:, 5] = tilt
    P[:, 6] = fry
    P[:, 7] = np.maximum(nc, 200)
    P[:, 8] = np.maximum(nb, 200)
    P[:, 9:14] = F
    P[:, 14:19] = BW * (1 + .25 * (ah[:, None] > .08))
    out = np.zeros((fr - 1) * HOP, np.float32)
    lib.synth(fr, HOP, SR, P.ctypes.data, out.ctypes.data, seed, .006, .05)
    y = out.astype(float)
    y -= np.convolve(y, np.ones(1200) / 1200, "same")
    # Lips radiate highs the cascade rolls away; without this the voice is 50 dB down at 6 kHz.
    y = y - .72 * np.concatenate([[0.0], y[:-1]])
    return t0, y * gain * 2.0


def nrm(x, p):
    m = np.abs(x).max()
    return x * (p / m) if m else x


def lay(stem, y, t0, g=1.0, pan=0.0):
    i = int(t0 * SR)
    e = min(stem.shape[0], i + len(y))
    if e <= i:
        return
    a = (pan + 1) * np.pi / 4
    stem[i:e, 0] += y[:e - i] * g * np.cos(a) * 1.414
    stem[i:e, 1] += y[:e - i] * g * np.sin(a) * 1.414


def line(bar, items, lag=.03):
    return [(float(T(B(bar, p))) + lag + r.normal(0, .012), float(T(B(bar, p + l))) - float(T(B(bar, p))), s, m, fl) for p, l, s, m, fl in items]


n = int((LEN + 1) * SR)
lead, close, gang = [np.zeros((n, 2)) for _ in range(3)]


def sing(bar, items, style="close", g=.62, seed=None, lag=.03, stem=None, breath=True):
    s = int(r.integers(1, 1 << 30)) if seed is None else seed
    t0, y = render(line(bar, items, lag), style, s, breath)
    lay(lead if stem is None else stem, nrm(y, 1.0) * g, t0)


def f(*a):
    return [x if len(x) == 5 else (*x, "") for x in a]


v1, pc, c1, v2, xk, c2, br, bu, fc = [SEC[s][0] for s in ("Verse 1", "Pre-Chorus", "Chorus 1", "Verse 2", "Crack", "Chorus 2", "Bridge", "Build", "Final Chorus")]
# Intro: alone with the machine.
sing(3, f((0, 4, "S UH N", 50), (4, 2, "R AH", 50), (6, 2, "HH AA", 48), (8, 7, "HH UW N", 46, "~")), "whisper", .5, lag=.12)
sing(6, f((4, 3, "B OW", 50), (8, 6, "L OW", 46, "~")), "whisper", .46, lag=.05)
# Verse 1.
sing(v1, f((0, 3, "R AA T", 55), (3, 1, "AH", 55), (4, 2, "B IY", 58), (6, 2, "JH AH", 57), (8, 4, "W AA N", 55), (12, 3, "HH EH", 53),
           (16, 2, "D AH R", 50), (18, 2, "W AA", 53), (20, 2, "Z AA", 55), (24, 2, "K UH", 53), (26, 2, "L AA", 50), (28, 4, "HH EH", 50, "~")))
sing(v1 + 4, f((0, 2, "T UH M", 55), (2, 1, "N EH", 55), (3, 2, "JH OW", 58), (6, 1, "L IH", 57), (7, 3, "K AA", 55), (12, 2, "M EH", 53), (14, 1, "N EH", 53),
               (16, 2, "P AH", 55), (18, 2, "R AA", 53), (22, 1, "L IH", 51), (23, 2, "Y AA", 50), (26, 6, "HH EH", 50, "~")))
sing(v1 + 8, f((0, 2, "EY K", 58), (3, 2, "EY K", 58), (6, 4, "L AH F Z", 60, "!"), (10, 2, "P EH", 58), (16, 2, "M EH", 57), (18, 2, "R IY", 55), (22, 1, "N AH", 53), (23, 3, "Z AH R", 55), (26, 6, "HH EH", 53)))
sing(v1 + 12, f((0, 2, "T UH M", 55), (3, 2, "B AH S", 55), (6, 1, "B OW", 58), (7, 3, "L OW", 57), (12, 2, "M UH", 55), (14, 1, "JH EH", 53), (16, 2, "K Y AA", 55), (18, 1, "K AH", 53), (19, 2, "B AH R", 51), (22, 8, "HH EH", 50, "~")))
# Pre-chorus: more air, more hurry.
sing(pc, f((0, 2, "S OW CH", 55), (3, 1, "R AH", 55), (4, 1, "HH AA", 58), (5, 3, "HH UW N", 57), (8, 2, "S OW CH", 58), (11, 1, "R AH", 58), (12, 1, "HH AA", 60), (13, 3, "HH UW N", 58)), "urgent")
sing(pc + 2, f((0, 2, "R AA S", 58), (2, 2, "T AA", 60), (4, 4, "D UW N D", 62), (10, 1, "R AH", 60), (11, 1, "HH AA", 58), (12, 4, "HH UW N", 57)), "urgent")
sing(pc + 4, f((0, 1, "T UH M", 60), (1, 1, "JH OW", 60), (2, 2, "CH AA", 62), (4, 2, "HH OW", 63), (8, 1, "T UH M", 62), (9, 1, "JH OW", 62), (10, 2, "CH AA", 63), (12, 3, "HH OW", 65, "!")), "urgent", .7)
sing(pc + 6, f((0, 2, "M EH N", 65), (2, 1, "W AH", 63), (3, 3, "HH IY", 62), (6, 2, "B AH N", 63), (8, 3, "JH AA", 65), (11, 5, "UW N", 62, "up")), "urgent", .72)
# The inhale that survives the one-beat stop.
t0, y = render([(float(T(B(pc + 8))) + .0, .05, "HH AA", 62, "")], "close", 99, True, False)
m = int((float(T(B(pc + 7, 12))) + .02 - t0) * SR)
e = int((float(T(B(pc + 8))) - .01 - t0) * SR)
y = y.copy(); y[:m] = 0; y[e:] = 0
lay(close, nrm(y, 1.0), t0, .11)

C1 = [(0, 3, "D Y AA N", 62), (3, 3, "D Y AA N", 62), (6, 2, "P UW", 65), (8, 2, "R AA", 63), (10, 6, "D Y AA N", 62)]
C2 = [(0, 2, "P AH R", 58), (2, 2, "W AA", 60), (4, 2, "N AA", 62), (6, 3, "HH UW N", 58), (12, 2, "JH AH L", 60), (14, 2, "JH AA", 58), (16, 8, "UW N", 55)]
C4 = [(0, 2, "T UH M", 58), (2, 2, "B OW", 60), (4, 2, "L OW", 62), (6, 3, "M EH N", 63), (12, 2, "K AH R", 62), (14, 2, "JH AA", 60), (16, 8, "UW N", 57, "up")]
CH_LINES = [C1, C2, C1, C4]


def gang_line(bar, items, voices=6, wide=.9, g=.6, up=False):
    for i in range(voices):
        dv = [0, 0, -12, -5, 0, -12, 7, -5][i % 8]
        it = [(p, l, s, m + dv, "") for p, l, s, m, *_ in items]
        t0, y = render(line(bar, it, .03 + r.uniform(-.012, .03)), "gang", int(r.integers(1, 1 << 30)), False, False)
        lay(gang, nrm(y, 1.0), t0 + r.uniform(0, .012), g / np.sqrt(voices) * 1.6, -wide + 2 * wide * i / max(1, voices - 1))


def chorus(b0, nrep, voices):
    for rep in range(nrep):
        for i, ln in enumerate(CH_LINES):
            b = b0 + rep * 8 + i * 2
            items = [(*x, "") if len(x) == 4 else x for x in ln]
            if not (b0 == fc and rep == nrep - 1 and i == 3):
                sing(b, [(p, l, s, m - (12 if rep == 0 and b0 == c1 else 0), "!" if (fl or (s.startswith("P UW") and b0 == fc)) and r.random() < .6 else fl) for p, l, s, m, fl in items], "belt", .72)
                gang_line(b, items, voices)
    return


chorus(c1, 2, 4)
chorus(c2, 2, 6)
chorus(fc, 3, 8)
# The last line is cut off mid-word by the hard cut.
sing(fc + 22, f((0, 3, "D Y AA N", 62), (3, 3, "D Y AA N", 62), (6, 2, "P UW", 65), (8, 2, "R AA", 63), (10, 6, "D Y AA N", 62)), "belt", .8)
gang_line(fc + 22, [(p, l, s, m, "") for p, l, s, m in C1], 8)
sing(fc + 23, f((0, 3, "HH OW", 62), (3, 8, "G AA", 65, "up")), "belt", .85)
gang_line(fc + 23, [(0, 3, "HH OW", 62), (3, 8, "G AA", 65)], 8)
# Verse 2.
sing(v2, f((0, 2, "M EH", 55), (2, 2, "M AA N", 55), (6, 2, "B AH R", 58), (8, 1, "T EH", 57), (9, 2, "JH AA", 55), (12, 1, "R AH", 53), (13, 1, "HH EH", 53), (14, 4, "HH EH N", 55)))
sing(v2 + 4, f((0, 2, "S AH B", 55), (3, 2, "HH AH S", 58), (5, 1, "T EH", 57), (6, 3, "HH EH N", 55), (12, 2, "S AH B", 55), (14, 2, "G AA", 58), (16, 1, "R AH", 57), (17, 1, "HH EH", 55), (18, 4, "HH EH N", 53)))
sing(v2 + 8, f((0, 2, "R OW SH", 55), (2, 1, "N IY", 58), (3, 3, "T EH Z", 60), (8, 1, "AH", 60), (9, 2, "W AA Z", 58), (12, 4, "T EH Z", 55, "!")))
sing(v2 + 15, f((0, 2, "EY K", 55), (2, 2, "P AH L", 58), (5, 1, "K OW", 58), (6, 1, "L AH", 60), (7, 2, "G AA", 60), (12, 16, "K IY", 60, "up")), "urgent", .66)
# Crack: the doubt, and the override. Dry, in the silence.
sing(xk + 2, f((8, 3, "K UH CH", 55), (11, 2, "N AH", 53), (13, 5, "HH IY N", 53, "~")), "spoken", .4, lag=.1, stem=close)
# Bridge: calm, polite, the same voice with nothing behind it.
sp = [(2, 0, 2, "JH IY", 52), (2, 3, 2, "Z AH", 52), (2, 5, 4, "R UW R", 50), (3, 2, 2, "M EH N", 50), (3, 4, 1, "IH S", 51), (3, 5, 2, "M EH N", 50),
      (3, 8, 1, "AA P", 52), (3, 9, 2, "K IY", 51), (3, 11, 1, "M AH", 50), (3, 12, 2, "D AH D", 50), (3, 14, 1, "K AH R", 49), (4, 0, 1, "S AH K", 50), (4, 1, 2, "T AA", 49), (4, 3, 5, "HH UW N", 47)]
for g0 in [(0, 3), (3, 14)]:
    it = [x for x in sp[g0[0]:g0[1]]]
    t0, y = render([(float(T(B(br + b, p))), float(T(B(br + b, p + l))) - float(T(B(br + b, p))), s, m, "") for b, p, l, s, m in it], "spoken", int(r.integers(1, 1 << 30)), True, True)
    lay(lead, nrm(y, 1.0) * .55, t0)
# Build.
sing(bu + 4, f((0, 2, "HH OW", 50), (2, 1, "R AH", 50), (3, 1, "HH AA", 50), (4, 6, "HH EH", 48, "~")), "whisper", .46)
sing(bu + 6, f((0, 2, "HH OW", 53), (2, 1, "R AH", 53), (3, 1, "HH AA", 53), (4, 6, "HH EH", 50, "~")), "whisper", .5)
sing(bu + 8, f((0, 3, "HH AA T", 55), (3, 2, "T UH M", 55), (5, 2, "HH AA", 58), (7, 3, "R AA", 57), (16, 3, "L AH F Z", 58), (19, 2, "T UH M", 58), (21, 2, "HH AA", 60), (23, 5, "R EH", 58)), "close", .6)
sing(bu + 12, f((0, 2, "S UH N", 60), (2, 1, "R AH", 60), (3, 1, "HH AA", 62), (4, 3, "HH UW N", 60), (8, 2, "S UH N", 62), (10, 1, "R AH", 62), (11, 1, "HH AA", 63), (12, 3, "HH UW N", 62)), "urgent", .68)
sing(bu + 14, f((0, 2, "S UH N", 63), (2, 1, "R AH", 63), (3, 1, "HH AA", 65), (4, 3, "HH UW N", 63, "!"), (8, 2, "S UH N", 65), (10, 1, "R AH", 65), (11, 1, "HH AA", 67), (12, 4, "HH UW N", 65, "up")), "belt", .75)
t0, y = render([(float(T(B(bu + 16))), .05, "HH AA", 62, "")], "belt", 98, True, False)
m = int((float(T(B(bu + 15, 12))) + .02 - t0) * SR)
e = int((float(T(B(bu + 16))) - .01 - t0) * SR)
y = y.copy(); y[:m] = 0; y[e:] = 0
lay(close, nrm(y, 1.0), t0, .16)


def write(path, x):
    m = np.abs(x).max()
    if m > .97:
        x = x * (.97 / m)
    b = (x * 8388607).astype(np.int32).astype("<i4").tobytes()
    with wave.open(path, "wb") as f_:
        f_.setnchannels(2); f_.setsampwidth(3); f_.setframerate(SR)
        f_.writeframes(np.frombuffer(b, "u1").reshape(-1, 4)[:, :3].tobytes())


write(f"{OUT}/raw/LeadVox.wav", lead)
write(f"{OUT}/raw/GangVox.wav", gang)
write(f"{OUT}/raw/Close.wav", close)
print("lead", round(float(np.abs(lead).max()), 2), "gang", round(float(np.abs(gang).max()), 2))
