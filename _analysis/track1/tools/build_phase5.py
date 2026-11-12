#!/usr/bin/env python3
"""Training Data v4, Phase 5: the bass. The electricity that powers the robot.

Reads  T1p4_*.mid and Training_Data_v4_phase4.pending (the artist's latest state; falls back to the .ardour),
       the album's own bass instrument: the ZynAddSubFX patch from Track 3's 'bass' route (identical in Track 2),
       and ZynDistortion + ACE EQ as Track 2's Bass Bus has them (the cleaner setting: drive 40, not 127).
Writes T1p5_*.mid (copies, so Ardour's save of one snapshot never rewrites another's notes),
       T1p5_Bass (Zyn).mid, Training_Data_v4_phase5.ardour, plugins/<id>/state1/ for the Zyn instance.
Nothing that exists is overwritten; re-run safe. Track 2 and Track 3 are only read.

The story the bass tells (see TRACK1_BUILD_LOG.md section 11):
  off in the Wind-up | a power-on glide into the verse | low current in the verse | the pulse in the choruses |
  surge in the Feed, cut dead at bar 54 | reboot glide in the Crack | regulated current in the Gold Star |
  full current in Chorus 2 and the Prediction | sags in the Sleep | power-off glide on the last A.
Bar map is Phase 4's: bars 1-54 in 3/4, 55-85 in 2/4, 86-128 in 3/4.
"""
import os, sys, struct, copy, shutil, json, xml.etree.ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from smf import read

ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
SESS = os.path.join(ROOT, '1', 'Training_Data_v4')
MIDI = os.path.join(SESS, 'interchange', 'Training_Data_v4', 'midifiles')
SRC_SNAP = 'Training_Data_v4_phase4.pending'
if not os.path.exists(os.path.join(SESS, SRC_SNAP)): SRC_SNAP = 'Training_Data_v4_phase4.ardour'
OUT_SNAP = 'Training_Data_v4_phase5.ardour'
T3 = os.path.join(ROOT, '3', 'test')
T2 = os.path.join(ROOT, '2', 'Track2_Ardour')
PPQ, TOTAL = 1920, 353
NAME = 'Bass (Zyn)'

_N = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def P(name):
    acc = name[1:-1]; return 12 * (int(name[-1]) + 1) + _N[name[0]] + (1 if acc == '#' else -1 if acc == 'b' else 0)
def nb(bar, beat=1.0):                                   # Phase 4/5 bar -> quarter
    if bar <= 54: q = (bar - 1) * 3
    elif bar == 55: q = 162
    elif bar <= 85: q = 164 + (bar - 56) * 2
    else: q = 224 + (bar - 86) * 3
    return q + beat - 1
def lin(a, b, i, n): return round(a + (b - a) * i / max(1, n - 1))

# ======================================================================================
# THE LINE.  bar: [(beat, quarters, pitch, velocity[, 'g'])]   'g' = glide into this note (CC65 portamento,
# the patch's own 0.2 s; Zyn only glides leaps of 3+ semitones). On the grid, as Track 3 plays its bass.
# Register: roots E1-D2 (felt more than heard), fills up to E2, octave pulses up to D3.
# ======================================================================================
def pulse(r, v): return [(1, 1.4, r, v), (2.5, 1.4, P(r) + 12, v - 16)]          # the heartbeat: low on 1, octave on 2-and
L = {
    # Wind-up: off. One sub note under the music box, so the verse's first A can rise out of it.
    6: [(3, 1.0, 'A0', 34)],
    # Verse 1: low current. Still while the voice sings (odd bars), answers in its long notes (even bars).
    7: [(1, 2.9, 'A1', 70, 'g')],                                                   # power on: A0 -> A1
    8: [(1, 1.4, 'A1', 58), (3, .45, 'E2', 54), (3.5, .45, 'C2', 52)],
    9: [(1, 2.9, 'F1', 68)],
    10: [(1, 1.45, 'F1', 56), (2.5, .45, 'A1', 52), (3, .45, 'C2', 56), (3.5, .45, 'D2', 54)],   # the lick: F A C D | C
    11: [(1, 2.9, 'C2', 66)],
    12: [(1, 1.9, 'C2', 56), (3, .45, 'G1', 52), (3.5, .45, 'F1', 56)],           # F falls to E: the dark half-step
    13: [(1, 2.9, 'E1', 68)],
    14: [(1, 1.45, 'E1', 56), (2.5, .45, 'G#1', 54), (3, .9, 'B1', 58)],
    15: [(1, 2.9, 'A1', 68)], 16: [(1, 2.9, 'G1', 64)], 17: [(1, 2.9, 'F1', 66)],   # the lament: A G F
    18: [(1, 1.45, 'F1', 56), (2.5, .45, 'A1', 52), (3, .45, 'C2', 56), (3.5, .45, 'E2', 58)],
    19: [(1, 2.9, 'D2', 66)],
    20: [(1, 1.45, 'D2', 56), (2.5, .45, 'C2', 54), (3, .45, 'A1', 54), (3.5, .4, 'F1', 58)],
    21: [(1, 2.9, 'E1', 68)],
    22: [(1, 1.45, 'E1', 58), (2.5, .45, 'G#1', 54), (3, .45, 'B1', 56), (3.5, .45, 'D2', 60)],
    # Question: the dive (D2 slides down to F1), then root and fifth with the Domra; the last bar just hangs.
    23: [(1, 1.9, 'F1', 62, 'g'), (3, .9, 'C2', 54)],
    24: [(1, 1.9, 'E1', 60), (3, .9, 'B1', 52)],
    25: [(1, 1.9, 'A1', 62), (3, .9, 'E2', 54)],
    26: [(1, 1.9, 'G1', 60), (3, .9, 'D2', 54)],
    27: [(1, 2.9, 'E1', 62)],
    # Chorus 1: the pulse locks to the sitar's 1 and 2-and; fills in the voice's long notes.
    28: pulse('F1', 80), 29: [(1, 1.45, 'F1', 74), (2.5, .45, 'A1', 62), (3, .45, 'C2', 64), (3.5, .45, 'D2', 66)],
    30: pulse('C2', 80), 31: [(1, 1.45, 'C2', 74), (2.5, .45, 'E2', 62), (3, .45, 'D2', 64), (3.5, .45, 'A1', 64)],
    32: pulse('G1', 80), 33: [(1, 1.45, 'G1', 74), (2.5, .45, 'D2', 62), (3, .45, 'C2', 64), (3.5, .45, 'B1', 66)],
    34: pulse('A1', 82), 35: [(1, 1.45, 'A1', 74), (2.5, .45, 'E2', 64), (3, .45, 'C2', 62), (3.5, .45, 'G1', 64)],
    36: pulse('F1', 82), 37: [(1, 1.45, 'F1', 76), (2.5, .45, 'A1', 64), (3, .45, 'C2', 66), (3.5, .45, 'G1', 66)],
    38: pulse('C2', 82), 39: [(1, 1.45, 'C2', 76), (2.5, .45, 'G1', 64), (3, .45, 'A1', 66), (3.5, .45, 'C2', 68)],
    40: pulse('D2', 84), 41: [(1, 1.45, 'D2', 78), (2.5, .45, 'C2', 66), (3, .45, 'A1', 66), (3.5, .45, 'F1', 70)],
    42: pulse('E1', 84), 43: [(1, 1.45, 'E1', 78), (2.5, .45, 'G#1', 66), (3, .45, 'B1', 68), (3.5, .45, 'D2', 72)],
    # Feed spin-up: the surge. The Domra's chromatic floor, an octave below.
    44: [(1 + .75 * i, .7, p, 62 + 2 * i) for i, p in enumerate(('A1', 'G#1', 'G1', 'F#1'))],
    45: [(1 + .75 * i, .7, p, 70 + 2 * i) for i, p in enumerate(('F2', 'D2', 'B1', 'E2'))],
    # Feed solo: a floor under the dream. Long notes rising F G G# A, slid into from the spin-up.
    46: [(1, 2.9, 'F1', 66, 'g')], 47: [(1, 2.9, 'G1', 64)], 48: [(1, 1.9, 'G#1', 64), (3, .9, 'E1', 58)],
    49: [(1, 2.9, 'A1', 66)], 50: [(1, 1.9, 'D2', 64), (3, .9, 'A1', 58)], 51: [(1, 2.9, 'G1', 64)],
    # Convergence: the charge builds in 8ths with the Domra, then the power is cut at bar 54 (nothing held across).
    52: [(1 + .5 * i, .4, 'E1', lin(44, 96, i, 12)) + (('g',) if i == 0 else ()) for i in range(6)],
    53: [(1 + .5 * i, .4, 'E1', lin(44, 96, i + 6, 12)) for i in range(6)],
    # Crack: bar 54 is dark. Reboot: a small slide up from the last E into G.
    55: [(1, 1.8, 'G1', 58, 'g')],
    # Gold Star: regulated current. On the grid, staccato, one velocity. A section still (root on 1 only)...
    **{b: [(1, .4, r, 70)] for b, r in zip(range(56, 64), ('C2', 'A1', 'D2', 'G1', 'C2', 'A1', 'D2', 'G1'))},
    # ...then it walks: each second beat leans into the next bar's root.
    **{b: [(1, .4, r, 70), (2, .4, w, 70)] for b, r, w in zip(range(64, 80),
       ('F1 C2 G1 A1 F1 E1 D2 G1 C2 A1 D2 G1 C2 B1 A1 G1'.split()), ('D2 A1 B1 G1 G1 E2 A1 B1 G1 C2 A1 B1 A1 G1 E1 F1'.split()))},
    # Wind-down: the key runs down.
    80: [(1, .9, 'E1', 62), (2, .9, 'E1', 56)], 81: [(1, 1.7, 'E1', 54)], 82: [(1, 3.7, 'E1', 50)],
    85: [(1, .95, 'E1', 52), (2, .45, 'C2', 56), (2.5, .45, 'D2', 60)],
    # Chorus 2: full current. The pulse follows the falling line F E D C A F E D E; the dive opens it.
    86: [(1, 1.4, 'F1', 90, 'g'), (2.5, 1.4, 'F2', 74)],
    87: [(1, 1.45, 'F1', 84), (2.5, .45, 'A1', 70), (3, .45, 'G1', 72), (3.5, .45, 'F1', 74)],
    88: pulse('E1', 90), 89: [(1, 1.45, 'E1', 84), (2.5, .45, 'G1', 70), (3, .45, 'C2', 72), (3.5, .45, 'E2', 74)],
    90: pulse('D2', 90), 91: [(1, 1.45, 'D2', 84), (2.5, .45, 'B1', 72), (3, .45, 'G1', 72), (3.5, .45, 'B1', 74)],
    92: [(1, 1.45, 'E2', 88), (2.5, .45, 'C2', 76), (3, .95, 'D2', 80)],          # the hook E C D | A, under the voice
    93: [(1, 2.4, 'A1', 88), (3.5, .45, 'G1', 72)],
    94: pulse('F1', 92), 95: [(1, 1.45, 'F1', 86), (2.5, .45, 'A1', 72), (3, .45, 'G1', 74), (3.5, .45, 'F1', 76)],
    96: pulse('E1', 92), 97: [(1, 1.45, 'E1', 86), (2.5, .45, 'G1', 72), (3, .45, 'C2', 74), (3.5, .45, 'E2', 76)],
    98: pulse('D2', 92), 99: [(1, 1.45, 'D2', 86), (2.5, .45, 'C2', 74), (3, .45, 'A1', 74), (3.5, .45, 'F1', 78)],
    100: pulse('E1', 94), 101: [(1, 1.45, 'E1', 88), (2.5, .45, 'G#1', 74), (3, .45, 'B1', 76), (3.5, .45, 'D2', 80)],
    # Prediction: the chromatic fall A G# G F# rolls and breathes; Bb1 (Track 3's own low Bb) sags to E.
    102: [(1, 1.4, 'A1', 86), (2.5, .45, 'A1', 72), (3, .45, 'A2', 78), (3.5, .45, 'A1', 74)],
    103: [(1, 1.95, 'G#1', 87), (3, .9, 'E1', 78)],
    104: [(1, 1.4, 'G1', 88), (2.5, .45, 'G1', 74), (3, .45, 'G2', 80), (3.5, .45, 'G1', 76)],
    105: [(1, 1.95, 'F#1', 89), (3, .9, 'D2', 80)],
    106: [(1, 1.95, 'F1', 90), (3, .45, 'A1', 76), (3.5, .45, 'C2', 80)],
    107: [(1, 1.95, 'D2', 90), (3, .9, 'A1', 82)],
    108: [(1, 1.95, 'B1', 88), (3, .9, 'F1', 82)],
    109: [(1, 1.45, 'E1', 90), (2.5, .45, 'B1', 76), (3, .45, 'D2', 78), (3.5, .45, 'E2', 82)],
    110: [(1, 2.9, 'F2', 90)],
    111: [(1, 1.45, 'E2', 88), (2.5, .45, 'D2', 76), (3, .45, 'B1', 78), (3.5, .45, 'G#1', 82)],
    112: [(1, 1.4, 'A1', 94), (2.5, 1.4, 'A2', 78)], 113: [(1, 2.9, 'G1', 90)],
    114: [(1, .45, 'A1', 96)],
    115: [(1, .45, 'A1', 96), (2.5, .45, 'E2', 80), (3, .45, 'D2', 82), (3.5, .45, 'C2', 86)],
    116: [(1, 1.9, 'Bb1', 100)], 117: [(1, 2.9, 'E1', 90, 'g')],
    # Sleep: the current fades and sags.
    118: [(1, 5.8, 'F1', 64)], 120: [(1, 2.9, 'A1', 58)], 121: [(1, 2.9, 'D2', 54)],
    122: [(1, 5.8, 'E1', 52, 'g')], 124: [(1, 2.9, 'C2', 48)], 125: [(1, 2.9, 'A1', 46)],
    126: [(1, 2.9, 'E1', 50, 'g')],
    127: [(1, 4.45, 'A1', 58)],
    128: [(2.5, 1.45, 'A0', 44, 'g')],                                              # power off: A1 -> A0
}
NOTES, GLIDES = [], []
for bar, evs in sorted(L.items()):
    for e in evs:
        q = nb(bar, e[0]); p = P(e[2]) if isinstance(e[2], str) else e[2]
        NOTES.append([q, e[1], p, e[3]])
        if len(e) > 4: GLIDES.append(q)
NOTES.sort()

# ---------------- self-check ----------------
CUT = nb(54)
for i, (s, d, p, v) in enumerate(NOTES):
    assert 0 <= s and s + d <= TOTAL and 0 < v < 128 and P('A0') <= p <= P('D3'), (s, d, p, v)
    assert p % 12 != 1, 'C# is saved for the voice at the very end'
    if i + 1 < len(NOTES): assert s + d <= NOTES[i + 1][0] + 1e-6, ('overlap', s, NOTES[i + 1][0])
    assert not (s < CUT < s + d), 'nothing is held across the power cut'
assert not [n for n in NOTES if CUT <= n[0] < nb(55)], 'bar 54 is dark'
assert not [n for n in NOTES if n[0] < nb(6)], 'the Wind-up is unpowered'
for g in GLIDES:                                       # a glide needs a previous note 3+ semitones away (Zyn threshold)
    prev = max((n for n in NOTES if n[0] < g), key=lambda n: n[0]); cur = next(n for n in NOTES if n[0] == g)
    assert abs(prev[2] - cur[2]) >= 3, ('glide too small', g)
    assert not [n for n in NOTES if g < n[0] < g + .3], ('a note inside a glide window', g)
assert [n[2] % 12 for n in NOTES].count(10) == 1, 'Bb once, in the Prediction'

# consonance against everything else that sounds below C4 (and the voice guide): flag semitones / b9s on overlap
def src(t): return os.path.join(MIDI, 'T1p4_%s.mid' % t)
OTHERS = {}
for t in ('Domra (low)', 'sitar (high ovtave)', 'String 1', 'rhodes', 'recorder', 'recorder 2', 'saxophone 1', 'Helm far choir'):
    div, ns, *_ = read(src(t)); OTHERS[t] = [(s / div, d / div, p) for s, d, p, v, ch in ns]
CLASH = []
for s, d, p, v in NOTES:
    for t, ns in OTHERS.items():
        for a, b, q in ns:
            ov = min(s + d, a + b) - max(s, a)
            if ov > .2 and (q - p) % 12 in (1, 11) and abs(q - p) < 36: CLASH.append((round(s, 2), t, p, q, round(ov, 2)))
print('bass: %d notes, %d glides, %d quarter-overlaps a semitone apart (listed):' % (len(NOTES), len(GLIDES), len(CLASH)))
for c in CLASH: print('   q%-7s %-20s bass %d vs %d for %.2f q' % c)

# ---------------- MIDI ----------------
def vlq(n):
    o = [n & 127]; n >>= 7
    while n: o.insert(0, (n & 127) | 128); n >>= 7
    return bytes(o)
def smf(path, notes, ccs):
    ev = [(round(q * PPQ), 0, bytes([0xB0, c, val])) for q, c, val in ccs]
    for s, d, p, v in notes:
        a = round(s * PPQ); b = round((s + d) * PPQ)
        ev.append((a, 2, bytes([0x90, p, v]))); ev.append((b, 1, bytes([0x80, p, 0])))
    ev.sort(key=lambda e: (e[0], e[1])); out = b''; t = 0
    for tk, _, dd in ev: out += vlq(tk - t) + dd; t = tk
    out += vlq(max(0, TOTAL * PPQ - t)) + b'\xff\x2f\x00'
    open(path, 'wb').write(b'MThd' + struct.pack('>IHHH', 6, 0, 1, PPQ) + b'MTrk' + struct.pack('>I', len(out)) + out)
CC = [(0, 65, 0), (0, 7, 100)]
for g in GLIDES: CC += [(g - .02, 65, 127), (g + .25, 65, 0)]
smf(os.path.join(MIDI, 'T1p5_%s.mid' % NAME), NOTES, CC)
div, back, *_ = read(os.path.join(MIDI, 'T1p5_%s.mid' % NAME))
assert len(back) == len(NOTES) and all(b[2] == n[2] and b[3] == n[3] for b, n in zip(back, NOTES)), 'MIDI round trip'

# =====================================================================================
# snapshot
# =====================================================================================
tree = ET.parse(os.path.join(SESS, SRC_SNAP)); r = tree.getroot()
n = 0
for s in r.iter('Source'):
    nm = s.get('name', '')
    if nm.startswith('T1p4_'):
        new = 'T1p5_' + nm[5:]; shutil.copyfile(os.path.join(MIDI, nm), os.path.join(MIDI, new)); s.set('name', new); n += 1
assert n == 18, n                                     # 14 sampler tracks, 3 Helm, the artist's Domra copy

used = {int(e.get('id')) for e in r.iter() if (e.get('id') or '').isdigit()}
idc = [int(r.get('id-counter'))]
def newid():
    idc[0] += 1
    while idc[0] in used: idc[0] += 1
    used.add(idc[0]); return str(idc[0])

def proc(path, route, pname):
    x = ET.parse(path).getroot(); rt = next(e for e in x.iter('Route') if e.get('name') == route)
    return copy.deepcopy(next(p for p in rt.findall('Processor') if p.get('name') == pname))
ZYN = proc(os.path.join(T3, 'master-2.ardour'), 'bass', 'ZynAddSubFX')
ZYN_STATE = os.path.join(T3, 'plugins', ZYN.get('id'), ZYN.find('lv2').get('state-dir'))
DIST = proc(os.path.join(T2, 'AIAYN_Track2_v8.ardour'), 'Bass Bus', 'ZynDistortion')
EQ = proc(os.path.join(T2, 'AIAYN_Track2_v8.ardour'), 'Bass Bus', 'ACE EQ')
assert {c.get('symbol'): c.get('value') for c in DIST.find('lv2').findall('Port')}['drive'] == '40'

routes, playlists, regions, sources = r.find('Routes'), r.find('Playlists'), r.find('Regions'), r.find('Sources')
assert not any(x.get('name') == NAME for x in routes)
tmpl = next(x for x in routes if x.get('name') == 'rhodes')
tpl = next(x for x in playlists if x.get('orig-track-id') == tmpl.get('id'))
tsrc = next(x for x in sources if x.get('name') == 'T1p5_rhodes.mid')
rt = copy.deepcopy(tmpl)
for pr in list(rt.findall('Processor')):                  # Surge XT -> the album's Zyn bass; the Dyson slot -> distortion + EQ
    if pr.get('type') == 'vst3':
        i = list(rt).index(pr); rt.remove(pr); rt.insert(i, ZYN)
    elif pr.get('type') == 'ladspa':
        i = list(rt).index(pr); rt.remove(pr); rt.insert(i, EQ); rt.insert(i, DIST)
for e in rt.iter():
    if e.get('id'): e.set('id', newid())
    for k in ('name', 'output'):
        v = e.get(k)
        if v is None: continue
        if v == 'rhodes': e.set(k, NAME)
        elif v.startswith('rhodes/'): e.set(k, NAME + v[6:])
        elif v in ('recorder:rhodes', 'player:rhodes'): e.set(k, v.split(':')[0] + ':' + NAME)
assert [p.get('name') for p in rt.findall('Processor') if p.get('type') == 'lv2'] == ['ZynAddSubFX', 'ZynDistortion', 'ACE EQ']
rt.find('PresentationInfo').set('order', str(max(int(x.find('PresentationInfo').get('order')) for x in routes) + 1))
GAIN = 0.5                                                # about -6 dB; set from a solo render, see the build log
rt.find(".//Controllable[@name='gaincontrol']").set('value', repr(GAIN))
rt.find(".//Controllable[@name='pan-azimuth']").set('value', '0.5')     # Track 3 keeps its bass in the middle
for c in rt.iter('Controllable'):
    if c.get('name') == 'mute': c.set('value', '0')
zp = next(p for p in rt.findall('Processor') if p.get('name') == 'ZynAddSubFX')
zp.find('lv2').set('state-dir', 'state1')
sd = os.path.join(SESS, 'plugins', zp.get('id'), 'state1')
# a re-run makes the same ids from the same input; anything a different earlier run left is listed and removed
MAN = os.path.join(HERE, '..', 'data', 'phase5_plugin_dirs.json')
for old in (json.load(open(MAN)) if os.path.exists(MAN) else []):
    if isinstance(old, str) and old.isdecimal() and old != zp.get('id'):
        shutil.rmtree(os.path.join(SESS, 'plugins', old), ignore_errors=True)
os.makedirs(sd, exist_ok=True)
for f in os.listdir(ZYN_STATE): shutil.copy(os.path.join(ZYN_STATE, f), sd)
json.dump([zp.get('id')], open(MAN, 'w'))
sid, gid, pid = newid(), newid(), newid()
s = copy.deepcopy(tsrc); s.set('id', sid); s.set('name', 'T1p5_%s.mid' % NAME); s.set('captured-for', NAME); sources.append(s)
pl = copy.deepcopy(tpl); pl.set('id', pid); pl.set('name', NAME); pl.set('orig-track-id', rt.get('id'))
g = pl.find('Region'); g.set('id', gid); g.set('name', 'T1 ' + NAME); g.set('source-0', sid); g.set('master-source-0', sid)
assert g.get('length') == 'b%d@b0' % (TOTAL * PPQ), g.get('length')
playlists.append(pl); regions.append(copy.deepcopy(g))
rt.set('midi-playlist', pid); routes.append(rt)
r.set('id-counter', str(idc[0] + 10))
tree.write(os.path.join(SESS, OUT_SNAP), encoding='UTF-8', xml_declaration=True)
print('written %s from %s; route %r (Zyn state from %s)' % (OUT_SNAP, SRC_SNAP, NAME, os.path.relpath(ZYN_STATE, ROOT)))
