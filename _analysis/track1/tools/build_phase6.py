#!/usr/bin/env python3
"""Training Data v4, Phase 6: two inner voices. A robot Omnichord and a robot sarangi.

Reads  Training_Data_v4_phase5.pending if present, else Training_Data_v4_phase5.ardour, taken as the artist
       saved it on 2026-11-19 (their Helm far voice 1 / 1 1 / 2 tracks, takes and mix are kept untouched),
       and the Helm route 'Helm far stars' in that session as the instrument template.
Writes T1p6_*.mid (copies of every MIDI source, so one snapshot's save never rewrites another's notes),
       T1p6_Omnichord.mid, T1p6_Robo sarangi.mid, Training_Data_v4_phase6.ardour,
       plugins/<id>/state1/ for the two new Helm instances. Re-run safe; Phase 5 is only read.

Both live in the gap between the voice (G3-E4) and the bells / toy piano top (E5 and up): about G4-A5.
  Omnichord    strum-plate sweeps on a 3+3+2 eighth grid (the bhangra chaal). Over 3/4 the cycle is 4 bars,
               so it floats across the waltz and lands with it on every 4th downbeat. Machine-exact: fixed
               velocities, fixed strum speed. A triangle + 8-step wave (the robot), detuned pair (the chorus).
  Robo sarangi a mono, formant-filtered line in A harmonic minor (G# on E chords: the Kirwani colour).
               It sings while the voice holds and holds while the voice sings. Meend = legato glide
               (Helm portamento, auto mode: only overlapping notes glide), murki = quick turns before a long note.
Bar map is Phase 4/5's: bars 1-54 in 3/4, 55-85 in 2/4, 86-128 in 3/4.
"""
import os, sys, struct, copy, shutil, json, base64, re, xml.etree.ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from smf import read

ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
SESS = os.path.join(ROOT, '1', 'Training_Data_v4')
MIDI = os.path.join(SESS, 'interchange', 'Training_Data_v4', 'midifiles')
SRC_SNAP = 'Training_Data_v4_phase5.pending'
if not os.path.exists(os.path.join(SESS, SRC_SNAP)): SRC_SNAP = 'Training_Data_v4_phase5.ardour'
OUT_SNAP = 'Training_Data_v4_phase6.ardour'
PPQ, TOTAL = 1920, 353
OMNI, SAR = 'Omnichord', 'Robo sarangi'
TEMPLATE = 'Helm far stars'

_N = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def P(name):
    acc = name[1:-1]; return 12 * (int(name[-1]) + 1) + _N[name[0]] + (1 if acc == '#' else -1 if acc == 'b' else 0)
def nb(bar, beat=1.0):                                   # Phase 4/5 bar -> quarter
    if bar <= 54: q = (bar - 1) * 3
    elif bar == 55: q = 162
    elif bar <= 85: q = 164 + (bar - 56) * 2
    else: q = 224 + (bar - 86) * 3
    return q + beat - 1
def blen(bar): return 2 if 55 <= bar <= 85 else 3
def bar_of(q):
    b = 1
    while b < 128 and nb(b + 1) <= q + 1e-9: b += 1
    return b

# ======================================================================================
# HARMONY, read off the session (every part's pitch content per bar, bass lowest). Pitch classes only.
# ======================================================================================
C = dict(Am='A C E', F='F A C', Fmaj7='F A C E', C='C E G', E='E G# B', E7='E G# B D', G='G B D', G7='G B D F',
         Dm='D F A', Dm7='D F A C', Dm6='D F A B', D7='D F# A C', Am7='A C E G', G6='G B D E', Bb='Bb D', E5='E B D', Cmaj7='C E B')
CH = {}
def chart(first, names):
    for i, n in enumerate(names.split()): CH[first + i] = n
chart(7, 'Am Am Fmaj7 Fmaj7 C C E E Am Am F Fmaj7 Dm Dm E E7')               # verse 1
chart(23, 'Fmaj7 E Am G E7')                                                  # the question
chart(28, 'F F C C G G Am Am F F C C Dm Dm E E7')                             # chorus 1
chart(64, 'F C G Am F C Dm G7 C Am Am7 G7 C G7 Am G7')                        # gold star B + A''
chart(86, 'F F C C G G Am Am F F C C Dm Dm E E7')                             # chorus 2
chart(102, 'Am E7 C D7 Fmaj7 Dm7 Dm6 E7 Fmaj7 E7 Am G6 Am Am Bb E7')          # prediction
chart(118, 'Fmaj7 Dm Am Dm E5 E5 Cmaj7 Am')                                   # sleep
PCS = {b: {P(x + '0') % 12 for x in C[n].split()} for b, n in CH.items()}

# ======================================================================================
# 1. OMNICHORD: up-sweeps across the strum plate, G4..A5, on a 3+3+2 eighth grid.
# ======================================================================================
STEP = 1 / 12                                            # one strum string every 1/12 quarter (39 ms at 128)
LOW = [P('G4'), P('B4'), P('D5')]                        # each 3+3+2 group climbs: low, mid, high sweep
TOP = P('A5')
def grid332(first, last, cycle_from=None):
    """Eighth-note onsets (in quarters) of a 3+3+2 grid from bar `first` to the end of bar `last`.
    The grid runs on continuously from `cycle_from` (default first), ignoring bar lines: that is the point."""
    q0 = nb(cycle_from or first); q, k, out = q0, 0, []
    while q < nb(last) + blen(last) - 1e-9:
        if q >= nb(first) - 1e-9: out.append((q, k % 3))
        q += (1.5, 1.5, 1.0)[k % 3]; k += 1
    return out
OMNI_PLAN = [  # (first bar, last bar, sweeps per group-head only?, velocity head, velocity rest)
    (15, 22, 'heads', 46, 0),            # verse 1, second half: one sweep per 8 eighths, floating over the bar line
    (28, 43, 'all', 58, 48),             # chorus 1: the full chaal
    (64, 79, 'all', 52, 44),             # gold star B + A'': 3+3+2 inside two 2/4 bars, the march's own bhangra
    (86, 101, 'all', 62, 52),            # chorus 2
    (102, 117, 'all', 60, 50),           # prediction
    (118, 121, 'heads', 42, 0),          # sleep: last sweeps, slowing strum (the robot running down)
]
OMNI_NOTES = []
for first, last, mode, vh, vr in OMNI_PLAN:
    for q, g in grid332(first, last):
        if mode == 'heads' and g: continue
        b = bar_of(q)
        if q - nb(b) >= blen(b) - .5 - 1e-9 and b + 1 in PCS: b += 1     # last eighth of a bar strums the next chord
        if b not in PCS: continue
        low = LOW[g] if mode == 'all' else LOW[0]
        tones = [p for p in range(low, TOP + 1) if p % 12 in PCS[b]][:4]
        step = STEP * (1 + 2.5 * (q - nb(118)) / 12) if first == 118 else STEP
        for i, p in enumerate(tones):
            OMNI_NOTES.append([round(q + i * step, 4), None, p, vh if g == 0 else vr])
OMNI_NOTES.sort()
for n in OMNI_NOTES:                                     # each string rings until the next sweep starts (max 1.5 q)
    nxt = min((m[0] for m in OMNI_NOTES if m[0] > n[0] + .2), default=TOTAL)
    n[1] = round(min(nxt - n[0] - .02, 1.5), 4)

# ======================================================================================
# 2. ROBO SARANGI: hand-written. bar: [(beat, quarters, pitch, velocity)]. Overlap = meend (glide).
#    It moves in the bar where the voice holds its long note and holds where the voice moves.
# ======================================================================================
def murki(beat, notes, vel, last_len):
    """quick turn (16ths) then a long note; each joined legato so the glide smears them like a voice"""
    out = [(beat + .25 * i, .3, p, vel - 6) for i, p in enumerate(notes[:-1])]
    return out + [(beat + .25 * (len(notes) - 1), last_len, notes[-1], vel)]
CHORUS = {  # same line both choruses: a hook of its own, under the voice's hook
    0: [(1, 2.9, 'A4', 52)],
    1: murki(2, ['C5', 'D5', 'C5'], 56, .3) +[(2.75, .3, 'A4', 50), (3, 1.05, 'G4', 54)],
    2: [(1, 2.9, 'G4', 50)],
    3: murki(1.5, ['E5', 'D5', 'C5'], 56, .55) + [(2.5, .55, 'D5', 56), (3, 1.05, 'E5', 58)],
    4: [(1, 2.9, 'D5', 54)],
    5: murki(1.5, ['B4', 'D5', 'E5'], 56, .3) + [(2.5, .3, 'D5', 52), (2.75, .3, 'B4', 52), (3, 1.05, 'A4', 54)],
    6: [(1, 2.9, 'C5', 54)],
    7: murki(1.5, ['D5', 'C5', 'B4'], 56, .55) + [(2.5, .55, 'C5', 54), (3, 1.05, 'E5', 60)],
    8: [(1, 2.9, 'E5', 56)],
    9: murki(1.5, ['F5', 'E5', 'D5'], 58, .55) + [(2.5, .55, 'C5', 54), (3, 1.05, 'D5', 56)],
    10: [(1, 2.9, 'E5', 56)],
    11: murki(1.5, ['D5', 'E5', 'C5'], 56, .55) + [(2.5, .3, 'B4', 52), (2.75, .3, 'A4', 52), (3, 1.05, 'G4', 54)],
    12: [(1, 2.9, 'A4', 54)],
    13: murki(1.5, ['C5', 'D5', 'F5'], 58, .8) + [(2.75, .3, 'D5', 54), (3, 1.05, 'C5', 56)],
    14: [(1, 2.9, 'E5', 56)],
    15: murki(1.5, ['E5', 'D5', 'E5', 'D5'], 58, .55) + [(2.75, .3, 'B4', 54), (3, .9, 'G#4', 56)],
}
SL = {
    # verse 1 enters halfway, sighs only
    16: [(2, .55, 'E5', 46), (2.5, .55, 'D5', 44), (3, 1.05, 'C5', 48)], 17: [(1, 1.9, 'C5', 46)],
    18: [(2, .55, 'A4', 46), (2.5, .3, 'C5', 44), (2.75, .3, 'D5', 44), (3, 1.05, 'E5', 50)], 19: [(1, 1.9, 'D5', 48)],
    20: murki(1.5, ['E5', 'F5', 'E5'], 50, .55) + [(2.5, 1.05, 'D5', 48)], 21: [(1, 1.9, 'G#4', 48)],
    22: murki(1.5, ['D5', 'E5', 'D5', 'B4'], 48, .55) + [(2.75, .3, 'G#4', 46), (3, .9, 'B4', 48)],
    # the question: a lament that sinks while the voice's question rises, each note glided into the next
    23: [(1, 3.05, 'C5', 50)], 24: [(1, 3.05, 'D5', 50)], 25: [(1, 3.05, 'C5', 52)], 26: [(1, 3.05, 'B4', 50)],
    27: [(1, 2.9, 'G#4', 52)],
    # prediction: rises while the bass falls chromatically
    102: [(1, 3.05, 'A4', 54)], 103: [(1, 1.55, 'B4', 54)] + murki(2.5, ['D5', 'E5', 'D5'], 54, .55),
    104: [(1, 3.05, 'C5', 56)], 105: [(1, 1.55, 'D5', 56)] + murki(2.5, ['F#5', 'E5', 'D5'], 56, .55),
    106: [(1, 3.05, 'C5', 58)], 107: [(1, 3.05, 'D5', 56)], 108: [(1, 3.05, 'A4', 56)],
    109: murki(1.5, ['E5', 'D5', 'E5'], 58, .55) + [(2.5, .55, 'D5', 54), (3, .9, 'B4', 56)],
    110: [(1, 3.05, 'A4', 56)], 111: [(1, 1.55, 'B4', 56)] + murki(2.5, ['D5', 'E5', 'D5'], 58, .55),
    112: [(1, 3.05, 'C5', 58)], 113: [(1, 3.05, 'D5', 57)],
    114: [(1, 3.05, 'E5', 60)], 115: murki(1.5, ['D5', 'E5', 'D5'], 60, .55) + [(2.5, 1.05, 'B4', 56)],
    116: [(1, 3.05, 'D5', 58)], 117: murki(1.5, ['F5', 'E5', 'D5'], 56, .55) + [(2.5, 1.4, 'B4', 54)],
    # sleep: two last phrases, then it holds the home A under the voice's C# and lets go
    118: [(1, 3.05, 'A4', 50)], 119: [(1, 2.9, 'A4', 46)],
    120: [(1, 3.05, 'C5', 46)], 121: [(1, 1.9, 'D5', 44), (3, 1.05, 'C5', 42)],
    122: [(1, 3.05, 'C5', 42)], 123: [(1, 2.9, 'G#4', 40)],
    125: [(1, 1.9, 'E5', 38), (3, 1.05, 'A4', 38)], 126: [(1, 5.5, 'A4', 36)],
}
for start in (28, 86):
    for i, evs in CHORUS.items(): SL[start + i] = evs
SAR_NOTES = []
for bar, evs in sorted(SL.items()):
    for beat, d, p, v in evs: SAR_NOTES.append([round(nb(bar, beat), 4), d, P(p), v])
SAR_NOTES.sort()

# ---------------- self-check ----------------
CUT = nb(54)
for name, ns, lo, hi in ((OMNI, OMNI_NOTES, P('G4'), P('A5')), (SAR, SAR_NOTES, P('G4'), P('F#5'))):
    assert ns, name
    for s, d, p, v in ns:
        assert 0 <= s and s + d <= TOTAL and 0 < v < 128 and d > 0 and lo <= p <= hi, (name, s, d, p, v)
        assert p % 12 != 1, 'C# is saved for the voice at the very end'
        assert not (nb(44) <= s < nb(56)), 'the Feed, the Crack and the Gold Star A are left alone'
assert not [n for n in OMNI_NOTES if n[0] >= nb(122)], 'the omnichord is gone before the end'
for a, b in zip(SAR_NOTES, SAR_NOTES[1:]):               # mono line: overlaps only as short glide joins
    assert b[0] > a[0] and a[0] + a[1] - b[0] <= .1, ('sarangi overlap', a, b)
# a meend is a join: the sarangi's long notes must glide between pitches inside one phrase
GLIDES = sum(1 for a, b in zip(SAR_NOTES, SAR_NOTES[1:]) if a[0] + a[1] > b[0] and a[2] != b[2])
assert GLIDES > 40, GLIDES
# 3+3+2 really crosses the bar line: in the choruses most sweeps start off the beat
off = [q for q, g in grid332(28, 43) if abs((q - nb(28)) % 3) > 1e-6]
assert len(off) > len(grid332(28, 43)) / 2

# consonance: a minor 2nd or 9th against a held note of any other part. Omnichord strings that clash are dropped
# (a strum is a chord, a missing string is inaudible); sarangi clashes are only listed, it is a melody.
def src_name(t): return os.path.join(MIDI, t)
OTHERS = []
tree0 = ET.parse(os.path.join(SESS, SRC_SNAP)); r0 = tree0.getroot()
srcmap = {s.get('id'): s.get('name') for s in r0.iter('Source') if s.get('type') == 'midi'}
for pl in r0.find('Playlists'):
    for g in pl.findall('Region'):
        f = srcmap.get(g.get('source-0'))
        if not f: continue
        tr = next((rt for rt in r0.iter('Route') if rt.get('midi-playlist') == pl.get('id')), None)
        if tr is None: continue
        if any(c.get('value') == '1' for c in tr.iter('Controllable') if c.get('name') == 'mute'): continue
        ln, pos = (int(x[1:]) / PPQ for x in g.get('length').split('@'))    # Ardour 9: length 'b<len>@b<position>'
        st = int(g.get('start', 'b0')[1:]) / PPQ
        tp = 12 if tr.get('name', '').startswith('Glok') else 0
        div, ns, *_ = read(src_name(f))
        for s, d, p, v, ch in ns:
            s, d = s / div, d / div
            if st <= s < st + ln: OTHERS.append((pos + s - st, d, p + tp, tr.get('name')))
def clash(s, d, p):
    return [(t, q) for a, b, q, t in OTHERS if min(s + d, a + b) - max(s, a) > .15 and abs(q - p) in (1, 13)]
before = len(OMNI_NOTES)
OMNI_NOTES = [n for n in OMNI_NOTES if not clash(n[0], min(n[1], .6), n[2])]
print('omnichord: %d sweeps, %d strings (%d dropped for a minor 2nd/9th against another part)' % (
    sum(1 for i, n in enumerate(OMNI_NOTES) if i == 0 or n[0] - OMNI_NOTES[i - 1][0] > .3), len(OMNI_NOTES), before - len(OMNI_NOTES)))
SC = [(round(s, 2), p, c) for s, d, p, v in SAR_NOTES for c in clash(s, d, p)]
print('sarangi: %d notes, %d glided joins, %d minor-2nd/9th overlaps (listed):' % (len(SAR_NOTES), GLIDES, len(SC)))
for c in SC: print('   q%-7s sarangi %d vs %s' % c)

# ---------------- MIDI ----------------
def vlq(n):
    o = [n & 127]; n >>= 7
    while n: o.insert(0, (n & 127) | 128); n >>= 7
    return bytes(o)
def smf(path, notes, ccs=()):
    ev = [(round(q * PPQ), 0, bytes([0xB0, c, val])) for q, c, val in ccs]
    for s, d, p, v in notes:
        a = round(s * PPQ); b = round((s + d) * PPQ)
        ev.append((a, 2, bytes([0x90, p, v]))); ev.append((b, 1, bytes([0x80, p, 0])))
    ev.sort(key=lambda e: (e[0], e[1])); out = b''; t = 0
    for tk, _, dd in ev: out += vlq(tk - t) + dd; t = tk
    out += vlq(max(0, TOTAL * PPQ - t)) + b'\xff\x2f\x00'
    open(path, 'wb').write(b'MThd' + struct.pack('>IHHH', 6, 0, 1, PPQ) + b'MTrk' + struct.pack('>I', len(out)) + out)
NEW = {OMNI: OMNI_NOTES, SAR: SAR_NOTES}
for name, ns in NEW.items():
    smf(os.path.join(MIDI, 'T1p6_%s.mid' % name), ns, [(0, 7, 100)])
    div, back, *_ = read(os.path.join(MIDI, 'T1p6_%s.mid' % name))
    assert len(back) == len(ns), (name, len(back), len(ns))

# =====================================================================================
# snapshot: everything in Phase 5 as saved, plus two routes
# =====================================================================================
tree = ET.parse(os.path.join(SESS, SRC_SNAP)); r = tree.getroot()
n = 0
for s in r.iter('Source'):
    if s.get('type') != 'midi': continue
    nm = s.get('name'); new = 'T1p6_' + (nm[5:] if nm.startswith('T1p5_') else nm)
    shutil.copyfile(os.path.join(MIDI, nm), os.path.join(MIDI, new)); s.set('name', new); n += 1
print('copied %d MIDI sources to T1p6_*' % n)

used = {int(e.get('id')) for e in r.iter() if (e.get('id') or '').isdigit()}
idc = [int(r.get('id-counter'))]
def newid():
    idc[0] += 1
    while idc[0] in used: idc[0] += 1
    used.add(idc[0]); return str(idc[0])

# Helm patches. Raw value -> LV2 port value is linear (raw - min) / (max - min); ranges as in build_phase4.py.
RANGE = {'amp_attack': (0, 4), 'amp_decay': (0, 4), 'amp_release': (0, 4), 'amp_sustain': (0, 1), 'fil_attack': (0, 4), 'fil_decay': (0, 4), 'fil_sustain': (0, 1),
         'fil_release': (0, 4), 'fil_env_depth': (-128, 128), 'cutoff': (28, 127), 'resonance': (0, 1), 'filter_on': (0, 1), 'volume': (0, 1.41421356),
         'osc_1_waveform': (0, 10), 'osc_2_waveform': (0, 10), 'osc_1_volume': (0, 1), 'osc_2_volume': (0, 1), 'osc_1_transpose': (-48, 48), 'osc_2_transpose': (-48, 48),
         'osc_1_tune': (-1, 1), 'osc_2_tune': (-1, 1), 'osc_1_unison_voices': (1, 15), 'osc_2_unison_voices': (1, 15), 'osc_1_unison_detune': (0, 100),
         'osc_2_unison_detune': (0, 100), 'cross_modulation': (0, 1), 'polyphony': (1, 32), 'legato': (0, 1), 'portamento': (-9, -1), 'portamento_type': (0, 2),
         'velocity_track': (-1, 1), 'reverb_on': (0, 1), 'reverb_dry_wet': (0, 1), 'reverb_feedback': (.8, 1), 'reverb_damping': (0, 1), 'delay_on': (0, 1),
         'delay_sync': (0, 3), 'delay_frequency': (-2, 5), 'delay_feedback': (-1, 1), 'delay_dry_wet': (0, 1), 'mono_lfo_1_sync': (0, 3), 'mono_lfo_1_frequency': (-7, 6),
         'formant_on': (0, 1), 'formant_x': (0, 1), 'formant_y': (0, 1)}
# attack/decay/release = sqrt(seconds); osc and master volume = sqrt(gain); delay/LFO frequency = log2(Hz); portamento = log2(seconds).
# Waveforms: 0 sine, 1 triangle, 2 square, 3 saw down, 4 saw up, 5 3-step, 6 4-step, 7 8-step, 8-10 pyramids.
DOTTED8 = 1.507                                          # log2(1 / 0.352 s): a dotted 8th at 128, as the Feed's Helm echoes
PATCH = {
    # sonic strings: plucked triangle with an 8-step (stair-stepped, robot) octave, a detuned pair for the chorus,
    # no sustain, a little echo and room. Constant vibrato, like the plate's built-in one.
    OMNI: dict(osc_1_waveform=1, osc_1_volume=.75, osc_1_unison_voices=2, osc_1_unison_detune=9, osc_2_waveform=7, osc_2_transpose=12,
               osc_2_volume=.3, osc_2_tune=.03, filter_on=1, cutoff=100, resonance=.15, fil_env_depth=10, amp_attack=.05, amp_decay=1.0,
               amp_sustain=0, amp_release=.85, polyphony=16, legato=0, velocity_track=.35, reverb_on=1, reverb_dry_wet=.35, reverb_feedback=.9,
               reverb_damping=.5, delay_on=1, delay_sync=0, delay_frequency=DOTTED8, delay_feedback=.25, delay_dry_wet=.18,
               mono_lfo_1_sync=0, mono_lfo_1_frequency=2.46, volume=.6),
    # a thin nasal saw + square through Helm's formant filter (a vowel), mono, gliding: a sarangi sung by a machine
    SAR: dict(osc_1_waveform=3, osc_1_volume=.65, osc_2_waveform=2, osc_2_volume=.3, osc_2_tune=.06, formant_on=1, formant_x=.35, formant_y=.6,
              filter_on=1, cutoff=86, resonance=.3, fil_env_depth=8, amp_attack=.25, amp_decay=1.5, amp_sustain=.8, amp_release=.5,
              polyphony=1, legato=1, portamento=-3.3, portamento_type=1, velocity_track=.5, reverb_on=1, reverb_dry_wet=.4, reverb_feedback=.93,
              reverb_damping=.55, delay_on=1, delay_sync=0, delay_frequency=DOTTED8, delay_feedback=.3, delay_dry_wet=.16,
              mono_lfo_1_sync=0, mono_lfo_1_frequency=2.38, volume=.3)}
MODS = {OMNI: [{'source': 'mono_lfo_1', 'destination': 'osc_1_tune', 'amount': .04}, {'source': 'mono_lfo_1', 'destination': 'osc_2_tune', 'amount': .04}],
        SAR: [{'source': 'mono_lfo_1', 'destination': 'osc_1_tune', 'amount': .07}, {'source': 'mono_lfo_1', 'destination': 'osc_2_tune', 'amount': .07}]}
MIX = {OMNI: (0.14, 0.36), SAR: (0.28, 0.64)}            # (fader gain, pan): -17 and -11 dB; set from solo renders against the artist's mixdown

routes, playlists, regions, sources = r.find('Routes'), r.find('Playlists'), r.find('Regions'), r.find('Sources')
tmpl = next(x for x in routes if x.get('name') == TEMPLATE)
tpl = next(x for x in playlists if x.get('orig-track-id') == tmpl.get('id'))
tsrc = next(x for x in sources if x.get('name') == 'T1p6_%s.mid' % TEMPLATE)
thp = next(p for p in tmpl.findall('Processor') if p.get('name') == 'Helm')
TSTATE = os.path.join(SESS, 'plugins', thp.get('id'), thp.find('lv2').get('state-dir'))
ttl = open(os.path.join(TSTATE, 'state.ttl')).read()
m = re.search(r'(<urn:juce:stateBinary> """)(.*?)(""")', ttl, re.S)
BASE = json.loads(base64.b64decode(m.group(2)).decode().rstrip('\x00'))
master = next(x for x in routes if x.get('name') == 'Master')
min_ = next(io for io in master.findall('IO') if io.get('direction') == 'Input')
order = max(int(x.find('PresentationInfo').get('order')) for x in routes)
MAN = os.path.join(HERE, '..', 'data', 'phase6_plugin_dirs.json')
for old in (json.load(open(MAN)) if os.path.exists(MAN) else []):    # only dirs an earlier run of this script made
    shutil.rmtree(os.path.join(SESS, 'plugins', old), ignore_errors=True)
made = []
for name in (OMNI, SAR):
    assert not any(x.get('name') == name for x in routes), name
    rt = copy.deepcopy(tmpl)
    for e in rt.iter():
        if e.get('id'): e.set('id', newid())
        for k in ('name', 'output', 'captured-for'):
            v = e.get(k)
            if v is None: continue
            if v == TEMPLATE: e.set(k, name)
            elif v.startswith(TEMPLATE + '/'): e.set(k, name + v[len(TEMPLATE):])
            elif v in ('recorder:' + TEMPLATE, 'player:' + TEMPLATE): e.set(k, v.split(':')[0] + ':' + name)
    order += 1; rt.find('PresentationInfo').set('order', str(order))
    gain, pan = MIX[name]
    rt.find(".//Controllable[@name='gaincontrol']").set('value', repr(gain))
    rt.find(".//Controllable[@name='pan-azimuth']").set('value', repr(pan))
    for c in rt.iter('Controllable'):
        if c.get('name') in ('mute', 'solo', 'solo-iso', 'solo-safe'): c.set('value', '0')
    hp = next(p for p in rt.findall('Processor') if p.get('name') == 'Helm')
    patch = copy.deepcopy(BASE); patch['patch_name'] = name
    # values not set here fall back to the template (stars: an FM bell), so the bell-specific ones are reset
    patch['settings'].update(dict(cross_modulation=0, osc_1_transpose=0, osc_2_transpose=0, osc_1_tune=0, osc_2_unison_voices=1, distortion_on=0, stutter_on=0, arp_on=0))
    patch['settings'].update(PATCH[name]); patch['settings']['modulations'] = MODS[name]
    full = dict(dict(cross_modulation=0, osc_1_transpose=0, osc_2_transpose=0, osc_1_tune=0, osc_2_unison_voices=1), **PATCH[name])
    norm = {k: (v - RANGE[k][0]) / (RANGE[k][1] - RANGE[k][0]) for k, v in full.items()}
    assert all(0 <= v <= 1 for v in norm.values()), norm
    hit = 0
    for c in hp.findall('Controllable'):
        if c.get('symbol') in norm: c.set('value', repr(norm[c.get('symbol')])); hit += 1
    lv = hp.find('lv2')
    for c in lv.findall('Port'):
        if c.get('symbol') in norm: c.set('value', repr(norm[c.get('symbol')])); hit += 1
    assert hit == 2 * len(norm), (name, hit, len(norm))
    lv.set('state-dir', 'state1')
    sd = os.path.join(SESS, 'plugins', hp.get('id'), 'state1')
    assert not os.path.exists(os.path.join(SESS, 'plugins', hp.get('id'))), 'would overwrite a plugin dir this script did not make'
    os.makedirs(sd)
    b64 = base64.b64encode(json.dumps(patch, indent=2).encode() + b'\x00').decode()
    open(os.path.join(sd, 'state.ttl'), 'w').write(ttl[:m.start(2)] + '\n'.join(b64[i:i + 76] for i in range(0, len(b64), 76)) + ttl[m.end(2):])
    shutil.copy(os.path.join(TSTATE, 'manifest.ttl'), sd); made.append(hp.get('id'))
    # Master input <- the new outputs
    for i, port in enumerate(min_.findall('Port')[:2]):
        ET.SubElement(port, 'Connection', {'other': '%s/audio_out %d' % (name, i + 1)})
    # playlist, region, source
    sid, gid, pid = newid(), newid(), newid()
    s = copy.deepcopy(tsrc); s.set('id', sid); s.set('name', 'T1p6_%s.mid' % name); s.set('captured-for', name); sources.append(s)
    pl = copy.deepcopy(tpl); pl.set('id', pid); pl.set('name', name); pl.set('orig-track-id', rt.get('id'))
    regs = pl.findall('Region'); assert len(regs) == 1
    g = regs[0]; g.set('id', gid); g.set('name', 'T1 ' + name); g.set('source-0', sid); g.set('master-source-0', sid)
    assert g.get('length') == 'b%d@b0' % (TOTAL * PPQ), g.get('length')
    playlists.append(pl); regions.append(copy.deepcopy(g))
    rt.set('midi-playlist', pid); routes.append(rt)
json.dump(made, open(MAN, 'w'))
r.set('id-counter', str(idc[0] + 10))
tree.write(os.path.join(SESS, OUT_SNAP), encoding='UTF-8', xml_declaration=True)
print('written %s from %s; routes %r %r' % (OUT_SNAP, SRC_SNAP, OMNI, SAR))
