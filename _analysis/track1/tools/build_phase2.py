#!/usr/bin/env python3
"""Training Data v4, Phase 2: writes a NEW snapshot + NEW MIDI files into the existing v4 session folder.

Nothing that exists is overwritten: Training_Data_v4.ardour and T1_*.mid stay as they are.
Output: 1/Training_Data_v4/Training_Data_v4_phase2.ardour and midifiles/T1p2_*.mid
Re-run safe (it only rewrites its own outputs). Bars: ob() = old v4 bars, nb() = new bars.
"""
import os, sys, struct, copy, xml.etree.ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from smf import read

ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
SESS = os.path.join(ROOT, '1', 'Training_Data_v4')
MIDI = os.path.join(SESS, 'interchange', 'Training_Data_v4', 'midifiles')
SRC_SNAP, OUT_SNAP = 'Training_Data_v4.ardour', 'Training_Data_v4_phase2.ardour'
PPQ, SC = 1920, 282240000
TOTAL = 347                                   # new length in quarters
TRACKS = ['recorder', 'recorder 1', 'recorder 2', 'toy piano', 'toy piano 1', 'sitar (high ovtave)', 'Domra (low)',
          'Glok Highest', 'Glok', 'Glok Low', 'saxophone 1', 'String', 'String 1', 'rhodes']
TOL = 0.15                                    # hand-played notes sit just before the bar they belong to

# pitch names -> MIDI (C4 = 60). Glok tracks transpose +12 in Ardour: their numbers here are FILE pitches.
_N = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def P(name):
    acc = name[1:-1]; return 12 * (int(name[-1]) + 1) + _N[name[0]] + (1 if acc == '#' else -1 if acc == 'b' else 0)

def ob(bar, beat=1.0):                        # old v4 bar -> quarter
    if bar <= 56: q = (bar - 1) * 3
    elif bar == 57: q = 168
    elif bar <= 60: q = 170 + (bar - 58) * 3
    elif bar == 61: q = 179
    elif bar <= 63: q = 181 + (bar - 62) * 3
    elif bar <= 78: q = 187 + (bar - 64) * 2
    elif bar == 79: q = 217
    else: q = 221 + (bar - 80) * 3
    return q + beat - 1

def nb(bar, beat=1.0):                        # new bar -> quarter
    if bar <= 62: q = (bar - 1) * 3
    elif bar == 63: q = 186
    elif bar <= 78: q = 188 + (bar - 64) * 2
    else: q = 218 + (bar - 79) * 3
    return q + beat - 1

# old span -> shift. Feed interior/convergence, crack fragment and Gold Star cycle 3 are written by hand below.
SEGS = [(0, 150, 0), (187, 203, 1), (211, 215, 1), (221, 351, -3)]
def remap(notes):
    out = []
    for s, d, p, v in notes:
        for a, b, sh in SEGS:
            if a - TOL <= s < b - TOL: out.append([s + sh, d, p, v]); break
    return out

def win(notes, a, b): return [n for n in notes if a - TOL <= n[0] < b - TOL]
def drop(notes, a, b, keep=lambda n: False): notes[:] = [n for n in notes if not (a - TOL <= n[0] < b - TOL) or keep(n)]
def one(notes, q, pitch):                     # the single note of `pitch` at quarter q
    hit = [n for n in notes if abs(n[0] - q) < TOL and n[2] == P(pitch)]
    assert len(hit) == 1, ('expected one %s at %.2f, found %d' % (pitch, q, len(hit)))
    return hit[0]
def beat_in_bar(n, bar): return n[0] - ob(bar) + 1
def lin(a, b, i, n): return round(a + (b - a) * i / max(1, n - 1))

RAW = {}
for t in TRACKS:
    div, notes, *_ = read(os.path.join(MIDI, 'T1_%s.mid' % t))
    assert div == PPQ
    RAW[t] = [[s / div, d / div, p, v] for s, d, p, v, ch in notes]
T = {t: copy.deepcopy(RAW[t]) for t in TRACKS}  # edited in OLD time first
NEW = {t: [] for t in TRACKS}                   # material written directly in NEW time
def add(t, q, dur, pitch, vel): NEW[t].append([q, dur, P(pitch) if isinstance(pitch, str) else pitch, vel])

# ---------------- 1 Wind Up: the key "catches" as it unwinds ----------------
ratchet = [n for n in T['toy piano 1'] if ob(2, 1.39) - .01 <= n[0] < 9 and n[1] < .08]
for i, n in enumerate(ratchet):
    if i % 4 == 3: n[2] = P('B5')

# ---------------- 2 Verse One ----------------
vox = T['recorder']
one(vox, ob(7), 'E4')[2] = P('A3')            # E4 is saved for the Question and the chorus
one(vox, ob(11), 'E4')[2] = P('G3')           # bars 11-12: the one phrase that lands and then breathes
n = one(vox, ob(12), 'G3'); n[2] = P('C4')
vox.remove(one(vox, ob(12, 3), 'C4'))
one(vox, ob(15), 'E4')[2] = P('B3')
tp1 = T['toy piano 1']
for bar in (9, 10): one(tp1, ob(bar), 'F4')[2] = P('E4')                      # Fmaj7, once
drop(tp1, ob(21), ob(22))                                                      # cadential 6/4: Am/E -> E
SHAPE = [66, 70, 68, 72, 70, 74, 72, 64]
for bar in range(7, 23):
    v = SHAPE[(bar - 7) % 8] + (2 if bar >= 15 else 0)
    if bar == 21:
        for p in ('A3', 'C4', 'E4'): tp1.append([ob(21), 1.9, P(p), v])
        for p in ('G#3', 'B3', 'E4'): tp1.append([ob(21, 3), .9, P(p), v - 4])
    for n in win(tp1, ob(bar), ob(bar + 1)): n[3] = v if not (bar == 21 and n[0] > ob(21) + 1) else n[3]
sit = T['sitar (high ovtave)']
one(sit, ob(16), 'A2')[2] = P('G2')           # descending bass A G F F D D E E
for bar in range(7, 23):
    for n in win(sit, ob(bar), ob(bar + 1)): n[3] = 78 if bar % 2 else 70

# ---------------- 3 Question: ends open, on E7sus4(b9) ----------------
dom = T['Domra (low)']
n = one(dom, ob(27), 'D3'); n[2] = P('E2'); n[1] = 2.8
drop(sit, ob(27), ob(28))
for beat, vs in ((2, (47, 43, 40)), (3, (44, 40, 42))):
    for p, v in zip(('A3', 'B3', 'D4'), vs): sit.append([ob(27, beat), .55, P(p), v])
one(T['Glok Highest'], ob(27, 3.59), 'G5')[2] = P('F5')

# ---------------- 4 Chorus (and the same edits in Chorus Two) ----------------
def chorus(first, v0, v1):
    for i in range(16):
        bar = first + i; v = lin(v0, v1, i, 16)
        for n in win(tp1, ob(bar), ob(bar + 1)):
            n[3] = v if beat_in_bar(n, bar) < 2 else v - 14
        if i in (0, 1, 8, 9):                 # F bars: open the voicing under the sung E4 (F3 A3 C4)
            for n in win(tp1, ob(bar), ob(bar + 1)): n[2] = {P('F4'): P('F3')}.get(n[2], n[2]) if beat_in_bar(n, bar) < 2 else {P('C4'): P('A3'), P('F4'): P('C4')}[n[2]]
    g = T['Glok']; b = first + 10             # bells double the sung E-C-D | G: the Gold Star call, planted
    drop(g, ob(b), ob(b + 2))
    for q, d, p, v in ((ob(b) - .04, 1.4, 'E5', 84), (ob(b, 2.5) - .04, 1.0, 'C5', 70), (ob(b, 3) - .04, 1.0, 'D5', 78), (ob(b + 1) - .05, 1.4, 'G4', 88)):
        g.append([q, d, P(p), v])
chorus(28, 74, 84)
chorus(80, 80, 90)

# ---------------- 9 Chorus Two: bass walks by step, richer cadence ----------------
BASS2 = ['F3', 'F3', 'E3', 'E3', 'D3', 'D3', 'C3', 'A2', 'F2', 'F2', 'E2', 'E2', 'D3', 'D3', 'E2', 'E2']
for i, p in enumerate(BASS2):
    v = lin(78, 86, i, 16)
    for n in win(sit, ob(80 + i), ob(81 + i)): n[2] = P(p); n[3] = v if beat_in_bar(n, 80 + i) < 2 else v - 16
for bar in (92, 93): tp1.append([ob(bar), 2.6, P('C4'), one(tp1, ob(bar), 'A3')[3]])   # Dm7
for n in win(tp1, ob(94), ob(95)):                                                       # Am/E -> E on the re-strike
    if beat_in_bar(n, 94) < 2: n[1] = 1.45; n[2] = {P('G#3'): P('A3'), P('B3'): P('C4')}.get(n[2], n[2])
tp1.append([ob(94, 2.5), 1.3, P('G#3'), one(tp1, ob(94, 2.5), 'B3')[3]])

# ---------------- 10 Prediction: thin the A3-E4 octave, then exhale ----------------
drop(T['saxophone 1'], ob(102), 400)                                   # harmonica keeps only its counter-melody
drop(T['rhodes'], 0, ob(104))                                          # Rhodes enters half-way
for n in win(T['String'], ob(104), ob(108)): n[2] += 12                # violins above the voice
drop(sit, ob(104), ob(108), keep=lambda n: (n[0] - ob(104)) % 3 < .5)  # strum on beat 1 only
for n in win(T['recorder 2'], ob(104), ob(108)): n[3] -= 15
for n in win(T['String'], ob(111), ob(111, 2)): n[1] = 2.6; n[3] = round(n[3] * .68)   # the last stab melts into a held chord
n = one(dom, ob(111), 'E3'); n[1] = 2.6; n[3] = 92

# ---------------- 11 Sleep: every note kept, first four bars a little softer ----------------
for t in TRACKS:
    for n in win(T[t], ob(112), ob(116)): n[3] = max(12, n[3] - 8)

# ---------------- 12 End: Track 3's hook, one note short ----------------
gh = T['Glok Highest']
gh.remove(one(gh, ob(121), 'A4'))
for beat, p, v, d in ((1.02, 'E5', 50, 1.0), (2.03, 'C#5', 46, 1.0), (3.05, 'D5', 42, 2.9)): gh.append([ob(121, beat), d, P(p), v])
for p, v in (('G5', 96), ('C6', 88)): tp1.append([ob(122, 3), .06, P(p), v])          # one dry projector click

# ---------------- 7 Gold Star: oom-pah leaves the vocal-guide track ----------------
oom = win(vox, 187, 203)
drop(vox, 187, 217)
T['recorder 2'] += copy.deepcopy(oom)

# ---------------- 5 Feed: old bars 44-50 stay; String 1 pedal stops at the interior ----------------
one(T['String 1'], ob(45), 'E2')[1] = 17.9

OUT = {t: remap(T[t]) for t in TRACKS}

# ===== new-time material =====
F3, CONV, CUT = nb(51), nb(59), nb(62)        # interior 150, convergence 174, hard cut 183

# Feed interior (bars 51-58): F maj7#11 | Dm9 | C maj7(6) | Bb maj7#11, two bars each
for q, d, p, v in ((F3 + .02, 5.8, 'E5', 70), (F3 + 6.03, 1.9, 'C5', 72), (F3 + 8.02, 3.85, 'D5', 76), (F3 + 12.03, 5.8, 'A4', 72), (F3 + 18.04, 5.7, 'Bb4', 76)):
    add('saxophone 1', q, d, p, v)            # the cell E-C-D-A in augmentation, then Bb
CH = [('A3', 'C4', 'E4', 'B4'), ('F3', 'C4', 'E4', 'A4'), ('G3', 'B3', 'E4', 'A4'), ('F3', 'A3', 'D4', 'E4')]
for i, ch in enumerate(CH):
    for k in range(2):
        for j, p in enumerate(ch): add('rhodes', F3 + i * 6 + k * 3 + .01 * (j + 1), 2.9, p, 44 + 2 * i + (4 if k == 0 else 0) - j)
for i in range(96):                           # small gear: 5-note cycle in 16ths, drifts against the bar
    q = F3 + i * .25; p = ['E5', 'C5', 'D5', 'A4', 'B4'][i % 5]
    add('Glok Highest', q, .23, 'Bb4' if p == 'B4' and q >= F3 + 18 else p, lin(46, 60, i, 96) + (7 if i % 5 == 0 else 0))
for i in range(72):                           # second gear: 6-note cycle, enters with the Dm9, 19 ms ahead as in bars 47-50
    q = F3 + 6 + i * .25; p = ['A3', 'B3', 'C4', 'E4', 'D4', 'C4'][i % 6]
    add('Glok', q - .04, .23, 'Bb3' if p == 'B3' and q >= F3 + 18 else p, lin(40, 56, i, 72) + (7 if i % 6 == 0 else 0))
for i in range(6): add('Glok Low', F3 + i * 4 - .03, 1.4, 'A3' if i % 2 == 0 else 'E3', lin(52, 62, i, 6))   # big gear: one toll every 4 beats
for q, p, v in ((F3 + 6.02, 'A4', 42), (F3 + 12.02, 'E5', 52), (F3 + 18.02, 'F5', 62)): add('String', q, 5.9, p, v)   # the hall getting bigger
def pulse(q0, n, root, v0=30, v1=30, first=56):
    for i in range(n):
        v = lin(v0, v1, i, n) - (6 if i % 2 else 0)
        add('Domra (low)', q0 + i * .5, .9 if i == 0 else .4, root, first if i == 0 and first else v)
pulse(F3, 12, 'F2'); pulse(F3 + 12, 12, 'C3'); pulse(F3 + 18, 12, 'Bb2')
for s, d, p, v in win(RAW['Domra (low)'], 150, 156): add('Domra (low)', s + 6, d, p, v)            # the original D2 pulse, under the Dm9
for s, d, p, v in win(RAW['sitar (high ovtave)'], 150, 156): add('sitar (high ovtave)', s + 6, d, p, v)   # and its Dm triads

# Feed convergence (bars 59-61): E pedal, the gears lock, hard cut on bar 62
add('String 1', CONV, 8.9, 'E2', 60)
pulse(CONV, 18, 'E2', 30, 72, first=0)
for i in range(36):
    add('Glok Highest', CONV + i * .25, .23, ['E5', 'D5', 'C5', 'B4', 'A4', 'G#4'][i % 6], lin(64, 100, i, 36))
    add('Glok', CONV + i * .25, .23, ['E4', 'D4', 'C4', 'B3', 'A3', 'G#3'][i % 6], lin(60, 96, i, 36))
for i in range(18): add('recorder 1', CONV + i * .5, .45, 'E5', lin(44, 94, i, 18))
add('String', CONV + .02, 5.9, 'E5', 68); add('String', CONV + 6.02, 2.9, 'E5', 78); add('String', CONV + 6.03, 2.9, 'E4', 70)
for k, ch in enumerate([('E3', 'A3', 'B3', 'D4')] * 2 + [('E3', 'G#3', 'B3', 'D4')]):
    for j, p in enumerate(ch): add('rhodes', CONV + k * 3 + .01 * (j + 1), 2.9, p, 48 + 6 * k)
for a, v0, v1 in ((153, 30, 72), (156, 72, 118)):                                                   # the click swells back in over two bars
    cl = [n for n in RAW['toy piano 1'] if a <= n[0] < a + 3 and n[1] < .08]
    for n in cl: add('toy piano 1', n[0] + 24, n[1], n[2], round(v0 + (v1 - v0) * (n[0] - a) / 3))

# 6 Crack: one gesture left (bar 62 in 3/4, bar 63 in 2/4), a 4-3 suspension into the Gold Star
for q, d, p, v in ((CUT + .01, .88, 'A5', 67), (CUT + 1, .94, 'A5', 67), (CUT + 2, .45, 'B5', 76), (CUT + 2.54, .44, 'C6', 57), (CUT + 2.96, .99, 'C6', 52), (CUT + 3.98, .97, 'B5', 57)):
    add('toy piano', q, d, p, v)
add('Domra (low)', CUT, 1.11, 'A2', 67); add('Domra (low)', nb(63), 1.8, 'G2', 62)
for p in ('G3', 'D4', 'F4'): add('toy piano 1', nb(63), 1.8, p, 46)

# 7 Gold Star: cycle 3 (bars 72-75) is cycle 2 again, with the hook in C major on the toy piano
G3_, sh = nb(72), nb(72) - ob(68)
for t in ('recorder 1', 'Domra (low)', 'Glok'):
    for s, d, p, v in win(RAW[t], ob(68), ob(72)): add(t, s + sh, d, p, v)
for s, d, p, v in win(RAW['recorder'], ob(68), ob(72)): add('recorder 2', s + sh, d, p, v)
for q, d, p in ((0, 1.43, 'E6'), (1.5, .47, 'C6'), (2, .95, 'D6'), (3, .95, 'G5'), (4, 1.43, 'E6'), (5.5, .47, 'C6'), (6, 1.9, 'D6')):
    add('toy piano', G3_ + q, d, p, 84)
# bar 78 (was silent): do-re into the chorus's mi
add('Domra (low)', nb(78), 1.7, 'E3', 72)
add('Glok', nb(78) - .03, .95, 'C5', 54); add('Glok', nb(78, 2) - .03, .95, 'D5', 62)

for t in TRACKS:
    for n in NEW[t]:
        if n[0] < CUT - .001: n[1] = min(n[1], CUT - .03 - n[0])     # nothing is held across the cut
    for n in OUT[t]:
        if nb(47) - TOL <= n[0] < CUT: n[1] = min(n[1], CUT - .03 - n[0])
    OUT[t] = sorted(OUT[t] + NEW[t])

# ---------------- self-check ----------------
for t in TRACKS:
    for s, d, p, v in OUT[t]:
        assert 0 <= s < TOTAL and d > 0 and 0 < v < 128 and 0 <= p < 128, (t, s, d, p, v)
assert all(P('C2') <= n[2] <= P('E4') for n in OUT['recorder']), 'vocal guide left C2-E4'
cs = sorted({round(n[0]) for t in TRACKS for n in OUT[t] if n[2] % 12 == 1})
assert cs and min(cs) >= nb(119) - 1, 'C# before the ending: %s' % cs
assert not win(OUT['recorder'], nb(44), nb(79) - .1), 'vocal guide must rest from the Feed to Chorus Two'
assert nb(64) == 188 and nb(79) == 218 and nb(119) == 338 and nb(121) + 3 == TOTAL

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
for t in TRACKS: smf(os.path.join(MIDI, 'T1p2_%s.mid' % t), OUT[t])

# ---------------- snapshot ----------------
tree = ET.parse(os.path.join(SESS, SRC_SNAP)); r = tree.getroot()
for s in r.iter('Source'):
    if s.get('name', '').startswith('T1_'): s.set('name', 'T1p2_' + s.get('name')[3:])
nreg = 0
for g in r.iter('Region'):
    if g.get('type') == 'midi' and g.get('name', '').startswith('T1 '):
        assert g.get('length') == 'b672000@b0'; g.set('length', 'b%d@b0' % (TOTAL * PPQ)); nreg += 1
assert nreg == 28, nreg                        # 14 regions, each listed twice

METERS = [(0, 3), (nb(63), 2), (nb(79), 3)]
def bbt(q):
    bar = 1
    for i, (mq, n) in enumerate(METERS):
        nxt = METERS[i + 1][0] if i + 1 < len(METERS) else 10 ** 9
        if q < nxt: b = (q - mq) // n; return '%d|%d|0' % (bar + b, q - mq - b * n + 1)
        bar += (nxt - mq) // n
RIT = [122, 121, 119, 117, 116, 114, 112, 111, 109, 107, 106, 104]
TEMPI = [(0, 128), (nb(27, 2), 122), (nb(27, 3), 116), (nb(28), 128),      # door 1: the question
         (nb(63, 2), 124), (nb(64), 128),                                  # the lost beat
         (nb(110, 2), 124), (nb(110, 3), 120), (nb(111), 124)] + \
        [(nb(117) + i, bpm) for i, bpm in enumerate(RIT)]                  # Sleep rests at 124, then winds down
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
         ('5b Feed: interior', F3), ('5c Feed: convergence (click: CUT)', CONV), ('6 Crack (one gesture)', CUT), ('7 Gold stars', nb(64)),
         ('9 Chorus 2 (bells)', nb(79)), ('10 The prediction: build + now I know', nb(95)), ('11 Sleep', nb(111)), ('12 End (last Maybe: C#)', nb(119))]
locs = next(p for p in r.iter('Locations'))
mk = copy.deepcopy(next(l for l in locs if l.get('flags') == 'IsMark'))
for l in list(locs):
    if l.get('flags') == 'IsMark': locs.remove(l)
    elif l.get('flags') == 'IsSessionRange': l.set('end', 'b%d' % (TOTAL * PPQ))
for nm, q in MARKS:
    idc += 1; m = copy.deepcopy(mk); m.set('id', str(idc)); m.set('name', nm); m.set('start', 'b%d' % (q * PPQ)); m.set('end', 'b%d' % (q * PPQ)); locs.append(m)
r.set('id-counter', str(idc + 10))

done = set()
for rt in r.iter('Route'):
    if rt.get('name') == 'Domra (low)':        # the bass of six sections was muted
        for c in rt.iter('Controllable'):
            if c.get('name') == 'mute': c.set('value', '0'); done.add('unmute')
        for m in rt.iter('MuteMaster'): m.set('muted', '0')
    if rt.get('name') == 'sitar (high ovtave)':  # the song's floor was in one ear
        for c in rt.iter('Controllable'):
            if c.get('name') == 'pan-azimuth': assert c.get('value') == '1'; c.set('value', '0.5'); done.add('pan')
assert done == {'unmute', 'pan'}, done
tree.write(os.path.join(SESS, OUT_SNAP), encoding='UTF-8', xml_declaration=True)
secs = sclock(TOTAL) / SC
print('written %s: %d quarters, 121 bars, %d:%04.1f; %d notes' % (OUT_SNAP, TOTAL, secs // 60, secs % 60, sum(len(v) for v in OUT.values())))
