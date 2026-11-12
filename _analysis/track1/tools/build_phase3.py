#!/usr/bin/env python3
"""Training Data v4, Phase 3: a NEW snapshot + NEW MIDI files built from Phase 2 as the artist last left it.

Reads  T1p2_*.mid and Training_Data_v4_phase2.pending (his latest mix; falls back to the .ardour).
Writes T1p3_*.mid and Training_Data_v4_phase3.ardour. Nothing that exists is overwritten; re-run safe.
ob() = Phase 2 bars, nb() = Phase 3 bars. Glok tracks transpose +12 in Ardour: their pitches here are FILE pitches.
"""
import os, sys, struct, copy, xml.etree.ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from smf import read

ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
SESS = os.path.join(ROOT, '1', 'Training_Data_v4')
MIDI = os.path.join(SESS, 'interchange', 'Training_Data_v4', 'midifiles')
SRC_SNAP = 'Training_Data_v4_phase2.pending'
if not os.path.exists(os.path.join(SESS, SRC_SNAP)): SRC_SNAP = 'Training_Data_v4_phase2.ardour'
OUT_SNAP = 'Training_Data_v4_phase3.ardour'
PPQ, SC = 1920, 282240000
OLD_TOTAL, TOTAL = 347, 392
TRACKS = ['recorder', 'recorder 1', 'recorder 2', 'toy piano', 'toy piano 1', 'sitar (high ovtave)', 'Domra (low)',
          'Glok Highest', 'Glok', 'Glok Low', 'saxophone 1', 'String', 'String 1', 'rhodes']
TOL = 0.15                                    # hand-played notes sit just before the bar they belong to

_N = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def P(name):
    acc = name[1:-1]; return 12 * (int(name[-1]) + 1) + _N[name[0]] + (1 if acc == '#' else -1 if acc == 'b' else 0)

def ob(bar, beat=1.0):                        # Phase 2 bar -> quarter
    if bar <= 62: q = (bar - 1) * 3
    elif bar == 63: q = 186
    elif bar <= 78: q = 188 + (bar - 64) * 2
    else: q = 218 + (bar - 79) * 3
    return q + beat - 1

def nb(bar, beat=1.0):                        # Phase 3 bar -> quarter
    if bar <= 67: q = (bar - 1) * 3
    elif bar == 68: q = 201
    elif bar <= 98: q = 203 + (bar - 69) * 2
    else: q = 263 + (bar - 99) * 3
    return q + beat - 1

def win(notes, a, b): return [n for n in notes if a - TOL <= n[0] < b - TOL]
def drop(notes, a, b, keep=lambda n: False): notes[:] = [n for n in notes if not (a - TOL <= n[0] < b - TOL) or keep(n)]
def lin(a, b, i, n): return round(a + (b - a) * i / max(1, n - 1))

RAW = {}
for t in TRACKS:
    div, notes, *_ = read(os.path.join(MIDI, 'T1p2_%s.mid' % t))
    assert div == PPQ
    RAW[t] = [[s / div, d / div, p, v] for s, d, p, v, ch in notes]
T = {t: copy.deepcopy(RAW[t]) for t in TRACKS}  # edited in OLD (Phase 2) time first
NEW = {t: [] for t in TRACKS}                   # material written directly in NEW time
def add(t, q, dur, pitch, vel): NEW[t].append([q, dur, P(pitch) if isinstance(pitch, str) else pitch, vel])
def line(t, q0, spec, lag=0.0):                 # spec: (offset, dur, pitch, vel)
    for o, d, p, v in spec: add(t, q0 + o + lag, d, p, v)

# ---------------- 2 Verse One: the strum breathes at the end of each two-bar word ----------------
for bar in range(8, 21, 2):
    for n in win(T['toy piano 1'], ob(bar), ob(bar + 1)): n[1] = 2.25
# ---------------- 3 Question: the last two sung notes lean into the unanswered chord ----------------
for n, v in zip(win(T['recorder'], ob(27), ob(28)), (87, 82, 90, 98)): n[3] = v

# ---------------- 5 Feed, gears (old bars 47-50): the fixed bell ostinato becomes a line that follows the falling bass ----------------
drop(T['Glok Highest'], ob(47), ob(51))
GEARS = ['E5 C5 A4 B4 D5 E5', 'E5 B4 G#4 B4 D5 E5', 'E5 C5 G4 C5 D5 E5', 'F#5 D5 A4 C5 D5 F#5',
         'F5 C5 A4 C5 E5 F5', 'F5 D5 A4 D5 E5 F5', 'F5 D5 B4 D5 E5 F5', 'E5 A4 B4 D5 E5']   # top voice: E E E F# F F F E
for i, cell in enumerate(GEARS):
    for j, p in enumerate(cell.split()):
        T['Glok Highest'].append([ob(47) + i * 1.5 + j * .25, .23, P(p), 50 + 4 * i + (9 if j == 0 else -3 if j in (2, 3) else 0)])

# old interior + convergence go; the two bars of returning clicks are kept and moved to the new convergence
CLICKS = [n for n in win(RAW['toy piano 1'], ob(60), ob(62)) if n[1] < .08]
for t in TRACKS: drop(T[t], ob(51), ob(62))
one_e2 = [n for n in T['String 1'] if abs(n[0] - ob(45)) < TOL]; assert len(one_e2) == 1; one_e2[0][1] = 17.9

# ---------------- Gold Star source material (old time) ----------------
def old(t, a, b): return copy.deepcopy(win(RAW[t], a, b))
GS_TR = ('recorder 1', 'recorder 2', 'Domra (low)', 'Glok', 'toy piano')
for t in GS_TR: drop(T[t], ob(68), ob(78))     # cycles 2-3 and the C/E bars are re-placed by hand below

# ---------------- 11 Sleep / 12 End (old time) ----------------
for n in win(T['String 1'], ob(120), ob(121)): n[1] = 5.6        # the low A rings under the last music-box notes, to the click

# ---------------- time map: Phase 2 -> Phase 3 ----------------
SEGS = [(0, 150, 0), (183, 196, 15), (216, 400, 45)]              # head; crack + Gold Star cycle 1; do-re bar and everything after
def remap(notes):
    out = []
    for s, d, p, v in notes:
        for a, b, sh in SEGS:
            if a - TOL <= s < b - TOL: out.append([s + sh, d, p, v]); break
    return out
OUT = {t: remap(T[t]) for t in TRACKS}

# =====================================================================================
# 5b THE FEED: INTERIOR (new bars 51-66). One sixteen-bar waltz tune, sung twice.
# Phrase A: harmonica alone. Phrase B: violins take it, bells double them, harmonica sings a descant.
# F maj7 | G6 | Em7 | Am | Dm9 | F/G | C maj7 | Bb maj7#11 || F maj7 | G6 | E7/G# | Am | Dm7 | F/G | Am/E | E7
# =====================================================================================
F3, CONV, CUT = nb(51), nb(65), nb(67)
THEME_A = [(0, 1.95, 'E5', 72), (2, .95, 'C5', 66),
           (3, 1.95, 'D5', 74), (5, .95, 'B4', 66),
           (6, .95, 'G4', 64), (7, .95, 'B4', 70), (8, .98, 'D5', 77),
           (9, 1.95, 'E5', 83), (11, .48, 'C5', 68), (11.5, .5, 'D5', 73),
           (12, 1.95, 'F5', 86), (14, .95, 'D5', 72),
           (15, 1.95, 'E5', 80), (17, .95, 'C5', 68),
           (18, .95, 'G4', 68), (19, .95, 'C5', 75), (20, .98, 'E5', 82),
           (21, 2.85, 'A5', 88)]
line('saxophone 1', F3, THEME_A, lag=.02)
THEME_B = [(0, 1.95, 'E5', 70), (2, .95, 'C5', 66),
           (3, 1.95, 'D5', 74), (5, .95, 'B4', 68),
           (6, .95, 'G#4', 70), (7, .95, 'B4', 75), (8, .98, 'D5', 80),
           (9, 1.45, 'E5', 84), (10.5, .48, 'F5', 78), (11, .98, 'G5', 86),
           (12, 1.95, 'A5', 94), (14, .95, 'F5', 82),
           (15, 1.95, 'G5', 88), (17, .98, 'E5', 78),
           (18, .95, 'E5', 84), (19, .95, 'D5', 86), (20, .98, 'C5', 88),
           (21, 2.9, 'B4', 92)]
line('String', F3 + 24, THEME_B, lag=.02)
for o, d, p, v in THEME_B[:-4]: add('Glok', F3 + 24 + o - .04, min(d, 1.4), P(p) - 12, v - 16)   # bells give the violin tune its attack (sounding unison)
DESCANT = [(0, 2.9, 'A4', 58), (3, 1.95, 'B4', 60), (5, .95, 'G4', 56), (6, 2.9, 'E5', 66), (9, 2.9, 'C5', 64),
           (12, 2.9, 'D5', 70), (15, 2.9, 'C5', 68), (18, .95, 'E5', 74), (19, .95, 'D5', 76), (20, .98, 'C5', 78), (21, 2.9, 'G#4', 80)]
line('saxophone 1', F3 + 24, DESCANT, lag=.03)
line('String', F3, [(12.02, 5.9, 'A4', 40), (18.02, 2.9, 'G4', 46), (21.02, 2.9, 'A4', 54)])       # the hall getting bigger, under the tune

# music box: it moves while the tune holds and rings while the tune moves (beats are 1-based inside each bar)
BOX = {51: [(1.5, 'A4'), (2, 'C5'), (2.5, 'E5')],
       52: [(1.5, 'E5'), (2, 'D5'), (2.5, 'B4')],
       53: [(1, 'E5', 2.6)],
       54: [(2, 'C5'), (2.5, 'A4'), (3, 'E4', 1.0)],
       55: [(1.5, 'A4'), (2, 'C5'), (2.5, 'D5'), (3.5, 'F5')],
       56: [(1.5, 'E5'), (2, 'C5'), (2.5, 'A4')],
       57: [(1, 'G4', 2.6)],
       58: [(1.5, 'F5'), (2, 'E5'), (2.5, 'D5'), (3, 'C5'), (3.5, 'A4')],
       59: [(1.5, 'A4'), (2, 'C5'), (2.5, 'E5'), (3, 'F5'), (3.5, 'E5')],
       60: [(1, 'D5'), (1.5, 'B4'), (2, 'G4'), (2.5, 'B4'), (3, 'D5'), (3.5, 'E5')],
       61: [(1, 'E5', 2.4), (3.5, 'D5')],
       62: [(1.5, 'C5'), (2, 'E5'), (2.5, 'A4'), (3, 'C5'), (3.5, 'E5')],
       63: [(1, 'F5'), (1.5, 'D5'), (2, 'A4'), (2.5, 'D5'), (3, 'F5'), (3.5, 'D5')],
       64: [(1, 'F5'), (1.5, 'C5'), (2, 'A4'), (2.5, 'C5'), (3, 'E5'), (3.5, 'C5')],
       65: [(1, 'E5', .95), (2, 'D5', .95), (3, 'C5', .95)]}
for bar, fig in BOX.items():
    base = 46 + (bar - 51) if bar < 59 else 54 + 2 * (bar - 59)
    for k, f in enumerate(fig):
        top = max(P(x[1]) for x in fig)
        add('Glok Highest', nb(bar, f[0]) + .01 * (k % 2), f[2] if len(f) > 2 else .45, f[1], base + (8 if P(f[1]) == top else 0) - (4 if k == 0 and len(fig) > 1 else 0))
RUN = ['B4', None, None, None, 'E5', 'D5', 'C5', 'B4', 'A4', 'G#4', 'E4', 'D4']                     # bar 66: the gears lock and fall
for i, p in enumerate(RUN):
    if p: add('Glok Highest', nb(66) + i * .25, .9 if i == 0 else .23, p, lin(70, 102, i, 12)); add('Glok', nb(66) + i * .25, .9 if i == 0 else .23, P(p) - 12, lin(66, 98, i, 12))
for i in range(12): add('Glok Low', F3 + i * 4 - .03, 1.4, 'A3' if i % 2 == 0 else 'D3' if i % 6 == 3 else 'E3', lin(50, 66, i, 12))   # big gear: one toll every 4 beats, against the 3

CH = {51: 'A3 C4 E4', 52: 'B3 D4 E4', 53: 'G3 B3 D4', 54: 'A3 C4 E4', 55: 'F3 A3 C4', 56: 'F3 A3 C4', 57: 'G3 B3 E4', 58: 'F3 A3 D4 E4',
      59: 'A3 C4 E4', 60: 'B3 D4 E4', 61: 'B3 D4 E4', 62: 'A3 C4 E4', 63: 'F3 A3 C4', 64: 'F3 A3 C4', 65: 'A3 C4 E4', 66: 'G#3 B3 D4'}
for bar, ch in CH.items():
    for j, p in enumerate(ch.split()): add('rhodes', nb(bar) + .01 * (j + 1), 2.9, p, 44 + (bar - 51) - j)
BASS = {51: [('F2', 2), ('C3', 1)], 52: [('G2', 2), ('D3', 1)], 53: [('E2', 2), ('B2', 1)], 54: [('A2', 3)], 55: [('D3', 2), ('A2', 1)], 56: [('G2', 3)],
        57: [('C3', 2), ('G2', 1)], 58: [('Bb2', 3)], 59: [('F2', 2), ('C3', 1)], 60: [('G2', 2), ('D3', 1)], 61: [('G#2', 2), ('E2', 1)], 62: [('A2', 2), ('C3', 1)],
        63: [('D3', 2), ('A2', 1)], 64: [('G2', 3)]}
for bar, bs in BASS.items():
    q = nb(bar)
    for k, (p, d) in enumerate(bs): add('Domra (low)', q, d - .12, p, (62 if k == 0 else 50) + (bar - 51) // 2); q += d

# convergence (new bars 65-66): E pedal, the machine's pulse and the click come back, hard cut on bar 67
add('String 1', CONV, 5.9, 'E2', 60)
for i in range(12): add('Domra (low)', CONV + i * .5, .9 if i == 0 else .4, 'E2', lin(40, 78, i, 12) - (5 if i % 2 else 0))
for n in CLICKS: add('toy piano 1', n[0] + 15, n[1], n[2], n[3])

# =====================================================================================
# 7 GOLD STAR (new bars 69-98, 2/4): A (untouched) | A' + the hook in C | B: the chorus's own chords | A'' + answer | wind-down
# Everything on the grid at fixed velocities: the machine's reward stays deliberately perfect.
# =====================================================================================
G = nb(69)
def gbar(k): return G + (k - 1) * 2                               # k = 1..30 inside the Gold Star
for t in GS_TR:                                                   # A' = old cycle 3 (already carries the hook), A''(1-4) = old cycle 2
    for s, d, p, v in old(t, ob(72), ob(76)): add(t, s - ob(72) + gbar(5), d, p, v)
    if t != 'toy piano':
        for s, d, p, v in old(t, ob(68), ob(72)): add(t, s - ob(68) + gbar(17), d, p, v)
HOOK = [(0, 1.43, 'E6'), (1.5, .47, 'C6'), (2, .95, 'D6'), (3, .95, 'G5'), (4, 1.43, 'E6'), (5.5, .47, 'C6'), (6, 1.9, 'D6')]
for o, d, p in HOOK: add('toy piano', gbar(17) + o, d, p, 90); add('Glok Highest', gbar(17) + o, min(d, .95), P(p) - 12, 70)

def stab(k, ch):
    for p in ch.split(): add('recorder 1', gbar(k) + 1, .40, p, 78)
def bug(k, spec):
    for o, p in spec: add('recorder 1', gbar(k) + o, .23, p, 70)
def oom(k, ps):
    ps = ps.split()
    for i, p in enumerate(ps): add('recorder 2', gbar(k) + i * .5, .81 if i == len(ps) - 1 and len(ps) < 4 else .27, p, 92)
def tune(k, spec):
    for o, d, p in spec: add('toy piano', gbar(k) + o, d, p, 84)
def root(k, p, d=.81, v=100): add('Domra (low)', gbar(k), d, p, v)
def ding(k, p): add('Glok', gbar(k) + 1.46, .45, p, 79)

# B (bars 9-16): F | C | G | Am | F | C/E | Dm | G7 = the chorus's progression, one bar each, with a new tune on top
B_ = [('A3 C4 F4', 'F3 C4 A3 C4', 'F2', [(0, .95, 'A5'), (1, .47, 'C6'), (1.5, .47, 'A5')], None, None),
      ('G3 C4 E4', 'E3 G3 C4 G3', 'C3', [(0, 1.43, 'G5'), (1.5, .47, 'E5')], [(1, 'E5'), (1.5, 'G5')], 'E5'),
      ('B3 D4 G4', 'G3 D4 B3 D4', 'G2', [(0, .95, 'B5'), (1, .47, 'D6'), (1.5, .47, 'B5')], None, None),
      ('A3 C4 E4', 'A3 E4 C4 E4', 'A2', [(0, 1.43, 'A5'), (1.5, .47, 'C6')], [(1, 'C5'), (1.5, 'E5')], 'E5'),
      ('A3 C4 F4', 'F3 C4 A3 C4', 'F2', [(0, .95, 'C6'), (1, .47, 'A5'), (1.5, .47, 'C6')], None, None),
      ('C4 E4 G4', 'E3 G3 C4 G3', 'E3', [(0, 1.43, 'E6'), (1.5, .47, 'C6')], [(1, 'G5'), (1.5, 'E5')], 'E5'),
      ('A3 D4 F4', 'D3 A3 F3 A3', 'D3', [(0, .95, 'D6'), (1, .47, 'C6'), (1.5, .47, 'A5')], None, None),
      ('B3 D4 F4', 'G3 D3 G3 B3', 'G2', [(0, .95, 'B5'), (1, .95, 'D6')], [(0, 'G4'), (.5, 'B4'), (1, 'D5'), (1.5, 'F5')], 'F5')]
for i, (st, om, rt, tn, bg, dg) in enumerate(B_):
    k = 9 + i; stab(k, st); oom(k, om); root(k, rt); tune(k, tn)
    if bg: bug(k, bg)
    if dg: ding(k, dg)

# A'' second half (bars 21-24): C | G/B | Am | G7, bass walking down, the hook's answer on the toy piano
A2 = [('C4 E4 G4', 'G3 E3 C3 G3', 'C3', [(0, 1.43, 'C6'), (1.5, .47, 'E6')], 'G5 E5 C5 G5', None),
      ('B3 D4 G4', 'G3 D3 G3 D3', 'B2', [(0, .95, 'D6'), (1, .95, 'B5')], 'G5 D5 B4 G5', 'F5'),
      ('A3 C4 E4', 'E3 C3 E3 A3', 'A2', [(0, 1.43, 'C6'), (1.5, .47, 'A5')], 'E5 C5 A4 E5', None),
      ('B3 D4 F4', 'G3 D3 G3', 'G2', [(0, .95, 'B5'), (1, .95, 'G5')], 'G5 D5 B4 D5', 'F5')]
for i, (st, om, rt, tn, bg, dg) in enumerate(A2):
    k = 21 + i; stab(k, st); oom(k, om); root(k, rt); tune(k, tn); bug(k, [(j * .5, p) for j, p in enumerate(bg.split())])
    if dg: ding(k, dg)

# wind-down (bars 25-30): the two C/E bars as they were, then the toy runs down, the key catches, do-re into the chorus's mi
for s, d, p, v in old('recorder 1', ob(76), ob(78)): add('recorder 1', s - ob(76) + gbar(25), d, p, v if s < ob(77) - TOL else 60)
root(25, 'E3', 1.71, 90); root(26, 'E3', 1.71, 84); root(27, 'E3', 3.7, 78)
add('recorder 1', gbar(27), .9, 'G4', 54); add('recorder 1', gbar(27) + 1, .9, 'E4', 48); add('recorder 1', gbar(28), 1.8, 'C4', 42)
for i, o in enumerate((0, .2, .42, .68, .98, 1.33, 1.74)):       # the wind-up key from bar 1, running out
    add('toy piano 1', gbar(29) + o, .06, 'B5' if i == 3 else 'C6', 54 - 4 * i)
# bar 30 = Phase 2's do-re bar, moved by the time map (SEGS)

# ---------------- 9 Chorus Two: the reward's oom-pah lingers under the child's song for four bars, then lets go ----------------
C2 = nb(99)
for b, ps in enumerate(('A3 F3 C3', 'A3 F3 C3', 'G3 E3 C3', 'G3 E3 C3')):
    for i, p in enumerate(ps.split()): add('recorder 2', C2 + b * 3 + i, .6, p, 58 - 7 * b - 3 * i)

# ---------------- 10 Prediction: "now I know" = the Feed's tune remembered once (F maj7 | E7) ----------------
line('saxophone 1', nb(123), [(0, 1.95, 'E5', 68), (2, .95, 'C5', 62), (3, 1.95, 'D5', 66), (5, .95, 'B4', 60)], lag=.02)
# ---------------- 11 Sleep: the same tune going under, in the lowest bells, in the two emptiest bars ----------------
line('Glok Low', nb(135), [(0, 1.9, 'E3', 34), (2, .95, 'C3', 28), (3, 1.9, 'D3', 30), (5, .95, 'B2', 24)], lag=-.03)

for t in TRACKS:
    for n in NEW[t]:
        if n[0] < CUT - .001: n[1] = min(n[1], CUT - .03 - n[0])     # nothing is held across the cut
    for n in OUT[t]:
        if nb(47) - TOL <= n[0] < CUT: n[1] = min(n[1], CUT - .03 - n[0])
    OUT[t] = sorted(OUT[t] + NEW[t])

# ---------------- self-check ----------------
for t in TRACKS:
    for s, d, p, v in OUT[t]:
        assert -.2 <= s < TOTAL and d > 0 and 0 < v < 128 and 0 <= p < 128, (t, s, d, p, v)
assert all(P('C2') <= n[2] <= P('E4') for n in OUT['recorder']), 'vocal guide left C2-E4'
cs = sorted({round(n[0]) for t in TRACKS for n in OUT[t] if n[2] % 12 == 1})
assert cs and min(cs) >= nb(139) - 1, 'C# before the ending: %s' % cs
assert not win(OUT['recorder'], nb(44), nb(99) - .1), 'vocal guide must rest from the Feed to Chorus Two'
assert nb(69) == 203 and nb(99) == 263 and nb(139) == 383 and nb(141) + 3 == TOTAL
# everything outside the rewritten span survives note for note
for t in TRACKS:
    head = lambda ns, a, b, sh: sorted((round(n[0] + sh, 3), n[2]) for n in ns if a <= n[0] + sh < b)
    assert head(RAW[t], 0, 137, 0) == head(OUT[t], 0, 137, 0), t
    extra = {'recorder 2': 11, 'saxophone 1': 4, 'Glok Low': 4}.get(t, 0)
    assert len(head(OUT[t], 263.5, 400, 0)) == len(head(RAW[t], 263.5, 400, 45)) + extra, t

# ---------------- write MIDI ----------------
def vlq(n):
    o = [n & 127]; n >>= 7
    while n: o.insert(0, (n & 127) | 128); n >>= 7
    return bytes(o)
def smf(path, notes):
    ev = []
    for s, d, p, v in notes:
        a = max(0, round(s * PPQ)); b = max(a + 20, round((s + d) * PPQ))
        ev.append((a, 1, bytes([0x90, p, v]))); ev.append((b, 0, bytes([0x80, p, 0])))
    ev.sort(key=lambda e: (e[0], e[1])); out = b''; t = 0
    for tk, _, d in ev: out += vlq(tk - t) + d; t = tk
    out += vlq(max(0, TOTAL * PPQ - t)) + b'\xff\x2f\x00'
    open(path, 'wb').write(b'MThd' + struct.pack('>IHHH', 6, 0, 1, PPQ) + b'MTrk' + struct.pack('>I', len(out)) + out)
for t in TRACKS: smf(os.path.join(MIDI, 'T1p3_%s.mid' % t), OUT[t])

# ---------------- snapshot ----------------
tree = ET.parse(os.path.join(SESS, SRC_SNAP)); r = tree.getroot()
nsrc = 0
for s in r.iter('Source'):
    if s.get('name', '').startswith('T1p2_'): s.set('name', 'T1p3_' + s.get('name')[5:]); nsrc += 1
assert nsrc == 14, nsrc
nreg = 0
for g in r.iter('Region'):
    if g.get('type') == 'midi' and g.get('name', '').startswith('T1 '):
        assert g.get('length') == 'b%d@b0' % (OLD_TOTAL * PPQ); g.set('length', 'b%d@b0' % (TOTAL * PPQ)); nreg += 1
assert nreg == 28, nreg                        # 14 regions, each listed twice

METERS = [(0, 3), (nb(68), 2), (nb(99), 3)]
def bbt(q):
    bar = 1
    for i, (mq, n) in enumerate(METERS):
        nxt = METERS[i + 1][0] if i + 1 < len(METERS) else 10 ** 9
        if q < nxt: b = (q - mq) // n; return '%d|%d|0' % (bar + b, q - mq - b * n + 1)
        bar += (nxt - mq) // n
RIT = [119, 118, 116, 115, 113, 112, 110, 109, 107, 106, 104, 102]
TEMPI = [(0, 128), (nb(27, 2), 122), (nb(27, 3), 116), (nb(28), 128),      # door 1: the question
         (nb(68, 2), 124), (nb(69), 128),                                  # the lost beat
         (nb(98), 124), (nb(98, 2), 120), (nb(99), 128),                   # do-re breathes into the chorus
         (nb(130, 2), 124), (nb(130, 3), 120)] + \
        [(nb(137) + i, bpm) for i, bpm in enumerate(RIT)]                  # Sleep stays where the Prediction left it (120), then winds down
def sclock(q):
    t = 0
    for i, (tq, bpm) in enumerate(TEMPI):
        end = TEMPI[i + 1][0] if i + 1 < len(TEMPI) else 10 ** 9
        t += (min(q, end) - tq) * SC * 60 / bpm
        if q <= end: return round(t)
tm = r.find('TempoMap'); te = tm.find('Tempos'); me = tm.find('Meters'); t0, m0 = copy.deepcopy(te[0]), copy.deepcopy(me[0])
for x in list(te): te.remove(x)
for x in list(me): me.remove(x)
for q, bpm in TEMPI:
    e = copy.deepcopy(t0); e.set('npm', str(bpm)); e.set('enpm', str(bpm)); e.set('sclock', str(sclock(q))); e.set('quarters', '%d:0' % q); e.set('bbt', bbt(q)); te.append(e)
for q, n in METERS:
    e = copy.deepcopy(m0); e.set('divisions-per-bar', str(n)); e.set('sclock', str(sclock(q))); e.set('quarters', '%d:0' % q); e.set('bbt', bbt(q)); me.append(e)

idc = int(r.get('id-counter'))
MARKS = [('1 Wind-up', 0), ('2 Verse 1', nb(7)), ('3 The question', nb(23)), ('4 Chorus 1', nb(28)), ('5 The Feed: spin-up', nb(44)),
         ('5a Feed: gears', nb(47)), ('5b Feed: the tune (harmonica)', F3), ('5c Feed: the tune (violins + descant)', nb(59)),
         ('5d Feed: convergence (click: CUT)', CONV), ('6 Crack (one gesture)', CUT), ('7 Gold stars', G), ('7b Gold stars: the chorus chords', gbar(9)),
         ('7c Gold stars: return + answer', gbar(17)), ('7d Gold stars: wind-down', gbar(25)), ('9 Chorus 2 (bells)', nb(99)),
         ('10 The prediction: build + now I know', nb(115)), ('11 Sleep', nb(131)), ('12 End (last Maybe: C#)', nb(139))]
locs = next(p for p in r.iter('Locations'))
mk = copy.deepcopy(next(l for l in locs if l.get('flags') == 'IsMark'))
for l in list(locs):
    if l.get('flags') == 'IsMark': locs.remove(l)
    elif l.get('flags') == 'IsSessionRange': l.set('end', 'b%d' % (TOTAL * PPQ))
for nm, q in MARKS:
    idc += 1; m = copy.deepcopy(mk); m.set('id', str(idc)); m.set('name', nm); m.set('start', 'b%d' % (q * PPQ)); m.set('end', 'b%d' % (q * PPQ)); locs.append(m)
r.set('id-counter', str(idc + 10))

# mix: one move only, nothing can be auditioned from here. The music box now carries the Feed's figures: +6 dB (it sat ~-38 dB before the bus effect).
done = 0
for rt in r.iter('Route'):
    if rt.get('name') == 'Glok Highest':
        c = rt.find(".//Controllable[@name='gaincontrol']"); c.set('value', repr(float(c.get('value')) * 2)); done += 1
assert done == 1
tree.write(os.path.join(SESS, OUT_SNAP), encoding='UTF-8', xml_declaration=True)
secs = sclock(TOTAL) / SC
print('written %s from %s: %d quarters, 141 bars, %d:%04.1f; %d notes' % (OUT_SNAP, SRC_SNAP, TOTAL, secs // 60, secs % 60, sum(len(v) for v in OUT.values())))
