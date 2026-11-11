"""Timeline for the track: bars, tempo curve, harmony. Everything downstream asks T(beat)."""
import numpy as np
SR = 48000
OUT = "/home/shaad/Music/attention-track-2"
SECTIONS = [("Intro", 8), ("Verse 1", 16), ("Pre-Chorus", 8), ("Chorus 1", 16), ("Verse 2", 16), ("Crack", 4),
            ("Chorus 2", 16), ("Bridge", 6), ("Build", 16), ("Final Chorus", 24), ("Outro", 6)]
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
    x = np.arange(n) / 16 / 4          # bars
    v = np.full(n, 112.0)
    c2 = SEC["Chorus 2"]
    v[(x >= c2[0]) & (x < c2[1])] = 116.0            # slightly too fast
    a, e = SEC["Build"]
    m = (x >= a) & (x < e)
    v[m] = 112 + 6 * ((x[m] - a) / (e - a)) ** 1.6   # the build drags the band upward
    a, e = SEC["Final Chorus"]
    v[x >= a] = 118.0
    a, e = SEC["Pre-Chorus"]
    m = (x >= a) & (x < e)
    v[m] += 1.8 * (x[m] - a) / (e - a)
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
CH = {  # bass root name, quality, voicing
    "Gm9": ("G", "m", [58, 62, 65, 69]), "Gm/Bb": ("Bb", "m6", [57, 62, 65, 67]), "Cm9": ("C", "m", [58, 63, 67, 74]),
    "F13": ("F", "d", [57, 63, 67, 74]), "Bbmaj7": ("Bb", "M", [57, 62, 65, 69]), "Ebmaj7": ("Eb", "M", [58, 62, 67, 69]),
    "Am7b5": ("A", "h", [55, 60, 63, 67]), "D7alt": ("D", "d", [54, 60, 65, 70]), "Abmaj7": ("Ab", "M", [55, 60, 63, 67]),
}
VERSE = ["Gm9", "Gm9", "Ebmaj7", ("Am7b5", "D7alt")] * 3 + ["Gm9", "Gm9", "Abmaj7", "D7alt"]
CHORUS = ["Ebmaj7", "F13", "Gm/Bb", "Bbmaj7", "Ebmaj7", "F13", "Am7b5", "D7alt"]
PROG = {"Intro": ["Gm9"], "Verse 1": VERSE, "Pre-Chorus": ["Cm9", "Cm9", "Bbmaj7", "Bbmaj7", "Ebmaj7", "Ebmaj7", "Am7b5", "D7alt"],
        "Chorus 1": CHORUS, "Verse 2": VERSE, "Crack": ["Abmaj7"], "Chorus 2": CHORUS, "Bridge": ["Gm9"],
        "Build": ["Ebmaj7", "Ebmaj7", "F13", "F13"], "Final Chorus": CHORUS, "Outro": ["Gm9"]}


def chord(bar, pos=0):
    n, r = section(bar)
    c = PROG[n][r % len(PROG[n])]
    if isinstance(c, tuple):
        c = c[1 if pos >= 8 else 0]
    return CH[c]


# Windows of silence, in beats. "total" also kills reverb returns and the master.
_v = SEC["Verse 1"][1]
_p = SEC["Pre-Chorus"][1]
_c = SEC["Chorus 1"][0]
_x = SEC["Crack"][0]
_c2 = SEC["Chorus 2"][0]
_br = SEC["Bridge"][0]
_bu = SEC["Build"][1]
_o = SEC["Outro"][0]
SILENCE = [
    (B(_v - 1, 8), B(_v), True),               # the Stop: two beats of nothing
    (B(_p - 1, 12), B(_p), False),             # one beat; only an inhale survives
    (B(_c + 7, 12), B(_c + 8), True),
    (B(_x + 1, 8), B(_x + 3, 12), False),      # after the freeze; the voice speaks into it
    (B(_c2 + 7, 8), B(_c2 + 8), True),         # a pause to compute at full speed
    (B(_br), B(_br + 1), True),
    (B(_bu - 1, 12), B(_bu), False),           # the breath before the final chorus
]
CUT = B(_o - 1, 6)                             # the hard cut: mid-bar, mid-word
TONE = B(_o + 3)
