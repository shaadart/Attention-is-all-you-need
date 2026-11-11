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


