"""Short edit: intro, verse, chorus (two passes), crack, bridge, build, last chorus, tone."""
import numpy as np
SR = 48000
OUT = "/home/shaad/Music/attention-track-2-short"
SECTIONS = [("Intro", 8), ("Verse", 8), ("Chorus", 16), ("Crack", 2), ("Bridge", 6), ("Build", 8), ("Final Chorus", 16), ("Outro", 6)]
SEC, b = {}, 0
for n, l in SECTIONS:
    SEC[n] = (b, b + l)
    b += l
TOTAL_BARS = b


def section(bar):
    for n, (a, e) in SEC.items():
        if a <= bar < e:
            return n, bar - a
    return "Outro", 99


def _bpm_curve():
    """Tempo per 1/16 beat. Players push, sag and drift; only the section targets are composed."""
    n = TOTAL_BARS * 4 * 16 + 1
    x = np.arange(n) / 16 / 4
    v = np.full(n, 112.0)
    a, e = SEC["Verse"]
    m = (x >= e - 2) & (x < e)
    v[m] += 1.2 * (x[m] - (e - 2)) / 2                  # rushing into the stop
    a, e = SEC["Chorus"]
    m = (x >= a + 8) & (x < e)
    v[m] = 112 + 3 * np.clip((x[m] - a - 8) / 2, 0, 1)  # the second pass runs slightly too fast
    a, e = SEC["Crack"]
    v[(x >= a) & (x < e)] = 115.0
    a, e = SEC["Build"]
    m = (x >= a) & (x < e)
    v[m] = 112 + 6 * ((x[m] - a) / (e - a)) ** 1.6
    a, e = SEC["Final Chorus"]
    v[x >= a] = 118.0
    r = np.random.default_rng(112)
    d = np.cumsum(r.normal(0, .035, n))
    k = 16 * 4 * 2
    d = np.convolve(np.pad(d, (k, k), "edge"), np.ones(k) / k, "same")[k:-k]
    d -= np.interp(x, x[::k * 8], d[::k * 8])
    return v + np.clip(d, -.7, .7)


BPM = _bpm_curve()
_t = np.concatenate([[0], np.cumsum(60 / BPM / 16)])


def T(beat):
    return np.interp(beat, np.arange(len(_t)) / 16, _t)


def B(bar, pos16=0.0):
    return bar * 4 + pos16 / 4


LEN = float(T(TOTAL_BARS * 4)) + 4.0
ROOT = {"G": 31, "A": 33, "Ab": 32, "Bb": 34, "C": 36, "D": 38, "Eb": 39, "F": 41}
CH = {
    "Gm9": ("G", "m", [58, 62, 65, 69]), "Gm/Bb": ("Bb", "m6", [57, 62, 65, 67]), "Cm9": ("C", "m", [58, 63, 67, 74]),
    "F13": ("F", "d", [57, 63, 67, 74]), "Bbmaj7": ("Bb", "M", [57, 62, 65, 69]), "Ebmaj7": ("Eb", "M", [58, 62, 67, 69]),
    "Am7b5": ("A", "h", [55, 60, 63, 67]), "D7alt": ("D", "d", [54, 60, 65, 70]), "Abmaj7": ("Ab", "M", [55, 60, 63, 67]),
}
CHORUS = ["Ebmaj7", "F13", "Gm/Bb", "Bbmaj7", "Ebmaj7", "F13", "Am7b5", "D7alt"]
PROG = {"Intro": ["Gm9"], "Verse": ["Gm9", "Gm9", "Ebmaj7", ("Am7b5", "D7alt"), "Gm9", "Gm9", "Abmaj7", "D7alt"],
        "Chorus": CHORUS, "Crack": ["Ebmaj7"], "Bridge": ["Gm9"], "Build": ["Ebmaj7", "Ebmaj7", "F13", "F13"],
        "Final Chorus": CHORUS, "Outro": ["Gm9"]}
SCALE = [7, 9, 10, 0, 2, 3, 5]   # G natural minor


def dia(m, steps):
    """Moves a note `steps` scale degrees in G minor (for thirds: steps=+-2)."""
    m = int(round(m))
    while m % 12 not in SCALE:
        m -= 1
    k = 0
    while k != steps:
        m += 1 if steps > 0 else -1
        if m % 12 in SCALE:
            k += 1 if steps > 0 else -1
    return m


def chord(bar, pos=0):
    n, r = section(bar)
    c = PROG[n][r % len(PROG[n])]
    if isinstance(c, tuple):
        c = c[1 if pos >= 8 else 0]
    return CH[c]


_v1 = SEC["Verse"][1]
_c = SEC["Chorus"][0]
_x = SEC["Crack"][0]
_br = SEC["Bridge"][0]
_bu = SEC["Build"][1]
_o = SEC["Outro"][0]
CRACK_A = B(_x, 12)        # the stutter starts on the held "ki"
CRACK_F = B(_x + 1, 8)     # the frozen frame lets go
SILENCE = [
    (B(_v1 - 1, 8), B(_v1), True),             # the Stop: two beats of nothing
    (B(_c + 7, 12), B(_c + 8), True),          # a pause to compute, mid-chorus
    (CRACK_F, B(_br + 1), False),              # after the freeze: only "kuch nahin" is allowed in
    (B(_bu - 1, 12), B(_bu), False),           # the breath before the last chorus
]
CUT = B(_o - 1, 6)
TONE = B(_o + 3)
