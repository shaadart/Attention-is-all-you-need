#!/usr/bin/env python3
"""Training Data v4, Phase 4: Feed + Crack cut to half, a solo, and three Helm synth tracks that play only there.

Reads  T1p3_*.mid and Training_Data_v4_phase3.pending (the artist's latest mix; falls back to the .ardour),
       plus the Helm LV2 processor XML and state file from the Track 2 session (a known-good template).
Writes T1p4_*.mid, Training_Data_v4_phase4.ardour and plugins/<id>/state1/ for the three Helm instances.
Nothing that exists is overwritten; re-run safe. ob() = Phase 3 quarters, nb() = Phase 4 bars.
Glok tracks transpose +12 in Ardour: their pitches here are FILE pitches. Helm tracks sound as written.
"""
import os, sys, struct, copy, json, base64, re, shutil, xml.etree.ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from smf import read

ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
SESS = os.path.join(ROOT, '1', 'Training_Data_v4')
MIDI = os.path.join(SESS, 'interchange', 'Training_Data_v4', 'midifiles')
T2 = os.path.join(ROOT, '2', 'Track2_Ardour')
SRC_SNAP = 'Training_Data_v4_phase3.pending'
if not os.path.exists(os.path.join(SESS, SRC_SNAP)): SRC_SNAP = 'Training_Data_v4_phase3.ardour'
OUT_SNAP = 'Training_Data_v4_phase4.ardour'
PPQ, SC = 1920, 282240000
OLD_TOTAL, CUT_OLD, SHIFT = 392, 198, -39          # Phase 3: Feed 129-198, Crack 198-203
TOTAL = OLD_TOTAL + SHIFT                          # 353
TRACKS = ['recorder', 'recorder 1', 'recorder 2', 'toy piano', 'toy piano 1', 'sitar (high ovtave)', 'Domra (low)',
          'Glok Highest', 'Glok', 'Glok Low', 'saxophone 1', 'String', 'String 1', 'rhodes']
HELM = ['Helm far voice', 'Helm far choir', 'Helm far stars']
TOL = 0.1

_N = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def P(name):
    acc = name[1:-1]; return 12 * (int(name[-1]) + 1) + _N[name[0]] + (1 if acc == '#' else -1 if acc == 'b' else 0)
def nb(bar, beat=1.0):                             # Phase 4 bar -> quarter
    if bar <= 54: q = (bar - 1) * 3
    elif bar == 55: q = 162
    elif bar <= 85: q = 164 + (bar - 56) * 2
    else: q = 224 + (bar - 86) * 3
    return q + beat - 1
def lin(a, b, i, n): return round(a + (b - a) * i / max(1, n - 1))

RAW = {}
for t in TRACKS:
    div, notes, *_ = read(os.path.join(MIDI, 'T1p3_%s.mid' % t))
    assert div == PPQ
    RAW[t] = [[s / div, d / div, p, v] for s, d, p, v, ch in notes]
FEED0 = 129
OUT = {t: [[s + (SHIFT if s >= CUT_OLD - TOL else 0), d, p, v] for s, d, p, v in RAW[t] if s < FEED0 - TOL or s >= CUT_OLD - TOL] for t in TRACKS}
for t in HELM: OUT[t] = []
def add(t, q, dur, pitch, vel): OUT[t].append([q, dur, P(pitch) if isinstance(pitch, str) else pitch, vel])
def line(t, q0, spec, lag=0.0):
    for o, d, p, v in spec: add(t, q0 + o + lag, d, p, v)

SPIN, SOLO, CUT = nb(44), nb(46), nb(54)            # 129, 135, 159

# ---------------- 5 Feed, spin-up (bars 44-45): the seven-bar wind-up told in two ----------------
q, d = SPIN, .9
for i in range(18):                                 # the click accelerates and stops dead on the solo's first note
    add('toy piano 1', q, .06, 'G5' if i % 2 == 0 else 'C6', lin(58, 104, i, 18)); q += d; d *= .86
assert q < SOLO + .15, q
add('String 1', SPIN, 5.9, 'E2', 60)
for i, p in enumerate('A2 G#2 G2 F#2 F2 D3 B2 E3'.split()): add('Domra (low)', SPIN + i * .75, .7, p, 70 + 5 * i)   # the chromatic floor, kept
for i, cell in enumerate('E5 C5 A4|E5 B4 G#4|E5 C5 G4|F#5 D5 A4|F5 C5 A4|F5 D5 A4|F5 D5 B4|E5 A4 B4'.split('|')):
    for j, p in enumerate(cell.split()): add('Glok Highest', SPIN + i * .75 + j * .25, .23, p, 50 + 4 * i + (9 if j == 0 else 0))
add('Helm far choir', SPIN + .02, 5.9, 'E4', 58); add('Helm far choir', SPIN + .03, 5.9, 'B4', 54)          # the far place opens: a bare fifth

# ---------------- 5b THE SOLO (bars 46-53), Helm far voice ----------------
# F maj7 | G6 | E7/G# | Am | Dm7 | F/G | Am/E | E7.  It opens on the song's cell (E, C, D), then leaves the ground.
SOLO_NOTES = [(0, 1.5, 'E5', 84), (1.5, .25, 'G5', 74), (1.75, .25, 'A5', 80), (2, .75, 'C6', 92), (2.75, .25, 'B5', 78),
              (3, 1.0, 'D6', 96), (4, .5, 'B5', 84), (4.5, .5, 'G5', 78), (5, .5, 'E5', 74), (5.5, .5, 'D5', 70),
              (6, .25, 'E5', 76), (6.25, .25, 'G#5', 82), (6.5, .25, 'B5', 88), (6.75, .25, 'D6', 94), (7, 1.0, 'E6', 104), (8, .5, 'D6', 90), (8.5, .5, 'B5', 84),
              (9, 1.5, 'C6', 96), (10.5, .25, 'B5', 80), (10.75, .25, 'A5', 78), (11, .5, 'E5', 74), (11.5, .5, 'A5', 82),
              (12, .5, 'F5', 84), (12.5, .5, 'A5', 90), (13, .5, 'D6', 96), (13.5, .5, 'C6', 92), (14, 1.0, 'F6', 112),
              (15, .75, 'E6', 104), (15.75, .25, 'D6', 90), (16, .5, 'C6', 92), (16.5, .5, 'A5', 84), (17, .5, 'G5', 80), (17.5, .25, 'A5', 84), (17.75, .25, 'C6', 90),
              (18, 1.0, 'E6', 106), (19, 1.0, 'D6', 102), (20, 1.0, 'C6', 100),
              (21, 2.95, 'B5', 108)]
LEAN = {0: .03, 2: -.02, 7: .04, 9: .03, 14: .05, 18: .02}                       # long notes arrive a hair late, the push into C6 a hair early
for o, d, p, v in SOLO_NOTES: add('Helm far voice', SOLO + o + LEAN.get(o, 0), d + .04, p, v)   # +.04: notes overlap, so the synth glides (legato)

CHO = ['F3 A3 C4 E4', 'G3 B3 D4 E4', 'G#3 B3 D4 E4', 'A3 C4 E4', 'F3 A3 C4 D4', 'G3 A3 C4 F4', 'E3 A3 C4 E4', 'E3 G#3 B3 D4']
for i, ch in enumerate(CHO):
    for j, p in enumerate(ch.split()): add('Helm far choir', SOLO + i * 3 + .01 * j, 2.97, p, 56 + 3 * i - 2 * j)
# far stars: they move while the solo holds and ring while it moves (beats 1-based inside each bar)
STARS = {1: [(1.5, 'A5'), (2, 'C6'), (2.5, 'E6'), (3.5, 'E6')], 2: [(1.5, 'B5'), (2, 'G5'), (3, 'D6'), (3.5, 'E6')], 3: [(1, 'E6', 1.4), (3.5, 'D6')],
         4: [(1.5, 'C6'), (2, 'E6'), (2.5, 'A5'), (3, 'C6')], 5: [(1, 'F6'), (1.5, 'D6'), (2, 'A5'), (3.5, 'D6')], 6: [(1.5, 'C6'), (2, 'A5'), (2.5, 'C6'), (3, 'E6')],
         7: [(1.5, 'A5'), (2.5, 'A5'), (3.5, 'A5')], 8: [(1.5, 'E6'), (2, 'B5'), (2.5, 'G#5'), (3, 'E5')]}
for bar, fig in STARS.items():
    for k, f in enumerate(fig): add('Helm far stars', SOLO + (bar - 1) * 3 + f[0] - 1, f[2] if len(f) > 2 else .5, f[1], 52 + 3 * bar + (6 if k == len(fig) - 1 else 0))

# the room's own instruments underneath, taken from Phase 3's second phrase
line('saxophone 1', SOLO, [(0, 2.9, 'A4', 58), (3, 1.95, 'B4', 60), (5, .95, 'G4', 56), (6, 2.9, 'E5', 66), (9, 2.9, 'C5', 64),
                           (12, 2.9, 'D5', 70), (15, 2.9, 'C5', 68), (18, .95, 'E5', 74), (19, .95, 'D5', 76), (20, .98, 'C5', 78), (21, 2.9, 'G#4', 80)], lag=.03)
line('String', SOLO, [(12.02, 5.9, 'A4', 46), (18.02, .95, 'E5', 82), (19.02, .95, 'D5', 84), (20.02, .98, 'C5', 86), (21.02, 2.9, 'B4', 90)])
CH = ['A3 C4 E4', 'B3 D4 E4', 'B3 D4 E4', 'A3 C4 E4', 'F3 A3 C4', 'F3 A3 C4', 'A3 C4 E4', 'G#3 B3 D4']
for i, ch in enumerate(CH):
    for j, p in enumerate(ch.split()): add('rhodes', SOLO + i * 3 + .01 * (j + 1), 2.9, p, 46 + i - j)
BASS = [[('F2', 2), ('C3', 1)], [('G2', 2), ('D3', 1)], [('G#2', 2), ('E2', 1)], [('A2', 2), ('C3', 1)], [('D3', 2), ('A2', 1)], [('G2', 3)]]
q = SOLO
for i, bs in enumerate(BASS):
    for k, (p, d) in enumerate(bs): add('Domra (low)', q, d - .12, p, (62 if k == 0 else 50) + i); q += d
for i in range(6): add('Glok Low', SOLO + i * 4 - .03, 1.4, 'A3 E3 E3 D3 A3 E3'.split()[i], lin(50, 62, i, 6))   # the toll every 4 beats, kept

# convergence (bars 52-53): E pedal, the pulse and the click return, everything falls E D C | B, hard cut on bar 54
CONV = nb(52)
add('String 1', CONV, 5.9, 'E2', 60)
for i in range(12): add('Domra (low)', CONV + i * .5, .9 if i == 0 else .4, 'E2', lin(40, 78, i, 12) - (5 if i % 2 else 0))
for s, d, p, v in RAW['toy piano 1']:
    if CUT_OLD - 6 - .01 <= s < CUT_OLD - TOL and d < .08: add('toy piano 1', s + SHIFT, d, p, v)
for k, p in enumerate(('E5', 'D5', 'C5')): add('Glok Highest', CONV + k + .01, .95, p, 66 + 3 * k)
RUN = ['B4', None, None, None, 'E5', 'D5', 'C5', 'B4', 'A4', 'G#4', 'E4', 'D4']
for i, p in enumerate(RUN):
    if p: add('Glok Highest', CONV + 3 + i * .25, .9 if i == 0 else .23, p, lin(70, 102, i, 12)); add('Glok', CONV + 3 + i * .25, .9 if i == 0 else .23, P(p) - 12, lin(66, 98, i, 12))

for t in OUT:
    for n in OUT[t]:
        if SPIN - TOL <= n[0] < CUT - .001: n[1] = min(n[1], CUT - .03 - n[0])     # nothing is held across the cut (the Helm reverbs ring on)
    OUT[t].sort()

# ---------------- self-check ----------------
for t in OUT:
    for s, d, p, v in OUT[t]:
        assert -.2 <= s < TOTAL and d > 0 and 0 < v < 128 and 0 <= p < 128, (t, s, d, p, v)
for t in HELM: assert all(SPIN <= n[0] < CUT for n in OUT[t]), t          # the Helm instruments exist only in the Feed
for t in TRACKS:                                                           # everything outside the Feed survives note for note
    key = lambda ns, sh, lo, hi: sorted((round(n[0] + sh, 3), n[2], n[3]) for n in ns if lo <= n[0] + sh < hi)
    assert key(RAW[t], 0, -1, 128.8) == key(OUT[t], 0, -1, 128.8), t
    assert key(RAW[t], SHIFT, CUT - TOL, 999) == key(OUT[t], 0, CUT - TOL, 999), t
cs = sorted({round(n[0]) for t in OUT for n in OUT[t] if n[2] % 12 == 1})
assert cs and min(cs) >= nb(126) - 1, 'C# before the ending: %s' % cs
assert not [n for n in OUT['recorder'] if SPIN - TOL <= n[0] < nb(86) - .3], 'vocal guide must rest from the Feed to Chorus Two'
assert nb(56) == 164 and nb(86) == 224 and nb(128) + 3 == TOTAL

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
for t in OUT: smf(os.path.join(MIDI, 'T1p4_%s.mid' % t), OUT[t])

# =====================================================================================
# snapshot
# =====================================================================================
tree = ET.parse(os.path.join(SESS, SRC_SNAP)); r = tree.getroot()
nsrc = 0
for s in r.iter('Source'):
    if s.get('name', '').startswith('T1p3_'): s.set('name', 'T1p4_' + s.get('name')[5:]); nsrc += 1
assert nsrc == 14, nsrc
LEN_OLD, LEN_NEW = 'b%d@b0' % (OLD_TOTAL * PPQ), 'b%d@b0' % (TOTAL * PPQ)
nreg = 0
for g in r.iter('Region'):
    if g.get('type') == 'midi' and g.get('name', '').startswith('T1 '):
        assert g.get('length') == LEN_OLD, g.get('length'); g.set('length', LEN_NEW); nreg += 1
assert nreg == 28, nreg

# tempo map: whatever is in the snapshot now, with the cut span closed up
def shq(q):
    assert not (FEED0 < q < CUT_OLD), 'a tempo/meter change sits inside the old Feed: %s' % q
    return q + SHIFT if q >= CUT_OLD else q
tm = r.find('TempoMap'); te = tm.find('Tempos'); me = tm.find('Meters')
def qof(e): a, b = e.get('quarters').split(':'); assert b == '0'; return int(a)
TEMPI = [(shq(qof(e)), round(float(e.get('npm')))) for e in te]
METERS = [(shq(qof(e)), int(e.get('divisions-per-bar'))) for e in me]
assert METERS == [(0, 3), (nb(55), 2), (nb(86), 3)], METERS
def bbt(q):
    bar = 1
    for i, (mq, n) in enumerate(METERS):
        nxt = METERS[i + 1][0] if i + 1 < len(METERS) else 10 ** 9
        if q < nxt: b = (q - mq) // n; return '%d|%d|0' % (bar + b, q - mq - b * n + 1)
        bar += (nxt - mq) // n
def sclock(q):
    t = 0
    for i, (tq, bpm) in enumerate(TEMPI):
        end = TEMPI[i + 1][0] if i + 1 < len(TEMPI) else 10 ** 9
        t += (min(q, end) - tq) * SC * 60 / bpm
        if q <= end: return round(t)
for e, (q, bpm) in zip(te, TEMPI): e.set('npm', str(bpm)); e.set('enpm', str(bpm)); e.set('sclock', str(sclock(q))); e.set('quarters', '%d:0' % q); e.set('bbt', bbt(q))
for e, (q, n) in zip(me, METERS): e.set('sclock', str(sclock(q))); e.set('quarters', '%d:0' % q); e.set('bbt', bbt(q))

used = {int(e.get('id')) for e in r.iter() if (e.get('id') or '').isdigit()}
idc = [int(r.get('id-counter'))]
def newid():
    idc[0] += 1
    while idc[0] in used: idc[0] += 1
    used.add(idc[0]); return str(idc[0])

locs = next(p for p in r.iter('Locations'))
mk = copy.deepcopy(next(l for l in locs if l.get('flags') == 'IsMark'))
for l in list(locs):
    a, b = int(l.get('start')[1:]) / PPQ, int(l.get('end')[1:]) / PPQ
    if l.get('flags') == 'IsSessionRange': l.set('end', 'b%d' % (TOTAL * PPQ)); continue
    if FEED0 - .01 <= a < CUT_OLD: locs.remove(l); continue                     # old Feed markers
    for k, q in (('start', a), ('end', b)): l.set(k, 'b%d' % round((q + SHIFT if q >= CUT_OLD else q) * PPQ))
for nm, q in (('5 The Feed: spin-up', SPIN), ('5b Feed: THE SOLO (Helm far voice)', SOLO), ('5c Feed: convergence (click: CUT)', CONV)):
    m = copy.deepcopy(mk); m.set('id', newid()); m.set('name', nm); m.set('start', 'b%d' % (q * PPQ)); m.set('end', 'b%d' % (q * PPQ)); locs.append(m)

# ---------------- three Helm tracks: route cloned from 'rhodes', instrument from Track 2's Helm ----------------
# raw value -> LV2 port value is linear: (raw - min) / (max - min). Ranges checked against Track 2's default patch.
RANGE = {'amp_attack': (0, 4), 'amp_decay': (0, 4), 'amp_release': (0, 4), 'amp_sustain': (0, 1), 'fil_attack': (0, 4), 'fil_decay': (0, 4), 'fil_sustain': (0, 1),
         'fil_release': (0, 4), 'fil_env_depth': (-128, 128), 'cutoff': (28, 127), 'resonance': (0, 1), 'filter_on': (0, 1), 'volume': (0, 1.41421356),
         'osc_1_waveform': (0, 10), 'osc_2_waveform': (0, 10), 'osc_1_volume': (0, 1), 'osc_2_volume': (0, 1), 'osc_1_transpose': (-48, 48), 'osc_2_transpose': (-48, 48),
         'osc_1_tune': (-1, 1), 'osc_2_tune': (-1, 1), 'osc_1_unison_voices': (1, 15), 'osc_2_unison_voices': (1, 15), 'osc_1_unison_detune': (0, 100),
         'osc_2_unison_detune': (0, 100), 'cross_modulation': (0, 1), 'polyphony': (1, 32), 'legato': (0, 1), 'portamento': (-9, -1), 'portamento_type': (0, 2),
         'velocity_track': (-1, 1), 'reverb_on': (0, 1), 'reverb_dry_wet': (0, 1), 'reverb_feedback': (.8, 1), 'reverb_damping': (0, 1), 'delay_on': (0, 1),
         'delay_sync': (0, 3), 'delay_frequency': (-2, 5), 'delay_feedback': (-1, 1), 'delay_dry_wet': (0, 1), 'mono_lfo_1_sync': (0, 3), 'mono_lfo_1_frequency': (-7, 6)}
# attack/decay/release are sqrt(seconds); osc and master volume are sqrt(gain); delay/LFO frequency is log2(Hz); portamento is log2(seconds).
FAR = dict(reverb_on=1, reverb_feedback=.955, filter_on=1)                    # "very far away" = long hall, mostly wet, top end rolled off
PATCH = {
    'Helm far voice': dict(FAR, osc_1_waveform=1, osc_1_volume=.7, osc_2_waveform=0, osc_2_transpose=12, osc_2_volume=.35, osc_2_tune=.05,
                           cutoff=94, resonance=.25, fil_env_depth=12, amp_attack=.22, amp_decay=1.5, amp_sustain=.85, amp_release=.9,
                           polyphony=1, legato=1, portamento=-4.3, portamento_type=1, velocity_track=.6, reverb_dry_wet=.55, reverb_damping=.45,
                           delay_on=1, delay_sync=0, delay_frequency=1.507, delay_feedback=.38, delay_dry_wet=.28, mono_lfo_1_sync=0, mono_lfo_1_frequency=2.4, volume=.7),
    'Helm far choir': dict(FAR, osc_1_waveform=4, osc_1_unison_voices=5, osc_1_unison_detune=22, osc_1_volume=.5, osc_2_waveform=3, osc_2_unison_voices=5,
                           osc_2_unison_detune=30, osc_2_tune=.08, osc_2_volume=.45, cutoff=66, resonance=.2, fil_env_depth=14, fil_attack=1.3, fil_sustain=.7,
                           amp_attack=1.25, amp_decay=2, amp_sustain=.9, amp_release=1.4, polyphony=8, velocity_track=.3, reverb_dry_wet=.7, reverb_damping=.6, volume=.5),
    'Helm far stars': dict(FAR, osc_1_waveform=0, osc_1_volume=.7, osc_2_waveform=0, osc_2_transpose=19, osc_2_volume=.3, cross_modulation=.25, cutoff=110,
                           amp_attack=.03, amp_decay=.85, amp_sustain=0, amp_release=.9, polyphony=8, velocity_track=.7, reverb_dry_wet=.6, reverb_damping=.4,
                           delay_on=1, delay_sync=0, delay_frequency=1.507, delay_feedback=.5, delay_dry_wet=.4, volume=.6)}
MODS = {'Helm far voice': [{'source': 'mono_lfo_1', 'destination': 'osc_1_tune', 'amount': .1}, {'source': 'mono_lfo_1', 'destination': 'osc_2_tune', 'amount': .1}]}
MIX = {'Helm far voice': (.50, .5), 'Helm far choir': (.32, .36), 'Helm far stars': (.28, .68)}     # (fader gain, pan): about -6, -10, -11 dB

t2 = ET.parse(os.path.join(T2, 'AIAYN_Track2.ardour')).getroot()
t2route = next(x for x in t2.iter('Route') if 'Helm' in x.get('name'))
HELM_PROC = next(p for p in t2route.findall('Processor') if p.get('name') == 'Helm')
t2state = sorted((d for d in os.listdir(os.path.join(T2, 'plugins', HELM_PROC.get('id')))), key=lambda d: int(d[5:]))[-1]
T2STATE = os.path.join(T2, 'plugins', HELM_PROC.get('id'), t2state)
ttl = open(os.path.join(T2STATE, 'state.ttl')).read()
m = re.search(r'(<urn:juce:stateBinary> """)(.*?)(""")', ttl, re.S)
BASE = json.loads(base64.b64decode(m.group(2)).decode().rstrip('\x00'))

routes, playlists, regions, sources = r.find('Routes'), r.find('Playlists'), r.find('Regions'), r.find('Sources')
tmpl = next(x for x in routes if x.get('name') == 'rhodes')
tpl = next(x for x in playlists if x.get('orig-track-id') == tmpl.get('id'))
tsrc = next(x for x in sources if x.get('name') == 'T1p4_rhodes.mid')
order = max(int(x.find('PresentationInfo').get('order')) for x in routes)
for name in HELM:
    assert not any(x.get('name') == name for x in routes), name
    rt = copy.deepcopy(tmpl)
    for pr in list(rt.findall('Processor')):
        if pr.get('type') in ('vst3', 'ladspa'):
            i = list(rt).index(pr); rt.remove(pr)
            if pr.get('type') == 'vst3': rt.insert(i, copy.deepcopy(HELM_PROC))
    for e in rt.iter():
        if e.get('id'): e.set('id', newid())
        for k in ('name', 'output'):
            v = e.get(k)
            if v is None: continue
            if v == 'rhodes': e.set(k, name)
            elif v.startswith('rhodes/'): e.set(k, name + v[6:])
            elif v in ('recorder:rhodes', 'player:rhodes'): e.set(k, v.split(':')[0] + ':' + name)
    order += 1; rt.find('PresentationInfo').set('order', str(order))
    gain, pan = MIX[name]
    rt.find(".//Controllable[@name='gaincontrol']").set('value', repr(gain))
    rt.find(".//Controllable[@name='pan-azimuth']").set('value', repr(pan))
    # the patch: JSON state (with the vibrato modulation) and the same values on the LV2 ports, so neither can undo the other
    hp = next(p for p in rt.findall('Processor') if p.get('name') == 'Helm')
    patch = copy.deepcopy(BASE); patch['patch_name'] = name; patch['settings'].update(PATCH[name]); patch['settings']['modulations'] = MODS.get(name, [])
    norm = {k: (v - RANGE[k][0]) / (RANGE[k][1] - RANGE[k][0]) for k, v in PATCH[name].items()}
    assert all(0 <= v <= 1 for v in norm.values()), norm
    hit = 0
    for c in hp.findall('Controllable'):
        if c.get('symbol') in norm: c.set('value', repr(norm[c.get('symbol')])); hit += 1
    lv = hp.find('lv2')
    for c in lv.findall('Port'):
        if c.get('symbol') in norm: c.set('value', repr(norm[c.get('symbol')])); hit += 1
    assert hit == 2 * len(norm), (hit, len(norm))
    lv.set('state-dir', 'state1')
    sd = os.path.join(SESS, 'plugins', hp.get('id'), 'state1'); os.makedirs(sd, exist_ok=True)
    b64 = base64.b64encode(json.dumps(patch, indent=2).encode() + b'\x00').decode()
    open(os.path.join(sd, 'state.ttl'), 'w').write(ttl[:m.start(2)] + '\n'.join(b64[i:i + 76] for i in range(0, len(b64), 76)) + ttl[m.end(2):])
    shutil.copy(os.path.join(T2STATE, 'manifest.ttl'), sd)
    # playlist, region, source
    sid, gid, pid = newid(), newid(), newid()
    s = copy.deepcopy(tsrc); s.set('id', sid); s.set('name', 'T1p4_%s.mid' % name); s.set('captured-for', name); sources.append(s)
    pl = copy.deepcopy(tpl); pl.set('id', pid); pl.set('name', name); pl.set('orig-track-id', rt.get('id'))
    g = pl.find('Region'); g.set('id', gid); g.set('name', 'T1 ' + name); g.set('source-0', sid); g.set('master-source-0', sid)
    playlists.append(pl); regions.append(copy.deepcopy(g))
    rt.set('midi-playlist', pid); routes.append(rt)
r.set('id-counter', str(idc[0] + 10))
# stale Helm state folders from an earlier run of this script (ids change every run)
live = {p.get('id') for x in routes for p in x.findall('Processor') if p.get('name') == 'Helm'}
for d in os.listdir(os.path.join(SESS, 'plugins')):
    f = os.path.join(SESS, 'plugins', d, 'state1', 'state.ttl')
    if d not in live and os.path.exists(f) and 'tytel.org/helm' in open(f).read(): shutil.rmtree(os.path.join(SESS, 'plugins', d))
tree.write(os.path.join(SESS, OUT_SNAP), encoding='UTF-8', xml_declaration=True)
secs = sclock(TOTAL) / SC
print('written %s from %s: %d quarters, 128 bars, %d:%04.1f; %d notes; Feed %.1f-%.1f s' % (OUT_SNAP, SRC_SNAP, TOTAL, secs // 60, secs % 60, sum(len(v) for v in OUT.values()), sclock(SPIN) / SC, sclock(CUT) / SC))
