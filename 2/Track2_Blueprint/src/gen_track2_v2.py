"""Track 2 v2 -- short, game-like. E major, 128 BPM, 73 bars, slide to 64 over bars 69-72, held bar 73.
Bar 1 = tick 0. Pre-roll (~10 s free time) is not in the MIDI.
"""
import mido, random, os, sys
from mido import MidiFile, MidiTrack, Message, MetaMessage

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
TPB = 480
random.seed(4417)
N = {'C': 0, 'C#': 1, 'D': 2, 'Eb': 3, 'D#': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'G#': 8, 'Ab': 8, 'A': 9, 'Bb': 10, 'B': 11}
def m(name, octv): return N[name] + 12 * (octv + 1)
NN = lambda n: ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B'][n % 12] + str(n // 12 - 1)

# ---------------- sections (name, bars)
SECTIONS = [('Intro', 8), ('Verse 1', 8), ('Pre 1', 4), ('Chorus 1', 8), ('Verse 2', 8), ('Chorus 2', 8),
            ('Lift', 12), ('Top', 2), ('Final', 10), ('Slide', 4), ('Held', 1)]
SEC_START = {}
b = 1
for n_, L in SECTIONS:
    SEC_START[n_] = b; b += L
TOTAL_BARS = b - 1  # 73
def sec_of(bar):
    cur = None
    for n_, L in SECTIONS:
        if bar >= SEC_START[n_]: cur = n_
    return cur
def rel(bar): return bar - SEC_START[sec_of(bar)]  # 0-based bar inside section

# ---------------- tempo map
TEMPO = [(0, 128.0)]
sag_start = (SEC_START['Top'] - 1) * 4
for i, bpm in enumerate([127, 125, 123, 121, 119, 117, 115, 113]): TEMPO.append((sag_start + i, float(bpm)))
TEMPO.append((sag_start + 8, 128.0))
sl = (SEC_START['Slide'] - 1) * 4
for k in range(16): TEMPO.append((sl + k, round(128 - 64 * ((k + 1) / 16) ** 1.5, 2)))
TEMPO.append((sl + 16, 64.0))
def beat_to_seconds(beat):
    s = 0.0
    for i, (b0, bpm) in enumerate(TEMPO):
        b1 = TEMPO[i + 1][0] if i + 1 < len(TEMPO) else 1e9
        if beat <= b0: break
        s += (min(beat, b1) - b0) * 60.0 / bpm
    return s
def mmss(s): return "%d:%05.2f" % (int(s // 60), s % 60)

# ---------------- chords
CH = {
    'Emaj9':   ('E',  [m('G#',3), m('B',3), m('D#',4), m('F#',4)], [m('E',3), m('G#',3), m('B',3), m('D#',4)]),
    'E6/9':    ('E',  [m('G#',3), m('B',3), m('C#',4), m('F#',4)], [m('E',3), m('G#',3), m('B',3), m('C#',4)]),
    'Emaj7':   ('E',  [m('G#',3), m('B',3), m('D#',4), m('E',4)],  [m('E',3), m('G#',3), m('B',3)]),
    'E':       ('E',  [m('G#',3), m('B',3), m('E',4)],              [m('E',3), m('G#',3), m('B',3)]),
    'C#7':     ('C#', [m('F',3), m('G#',3), m('B',3), m('C#',4)],  [m('C#',3), m('F',3), m('G#',3), m('B',3)]),
    'F#m9':    ('F#', [m('A',3), m('C#',4), m('E',4), m('G#',4)],  [m('F#',3), m('A',3), m('C#',4), m('E',4)]),
    'G#m7':    ('G#', [m('B',3), m('D#',4), m('F#',4), m('G#',4)], [m('G#',3), m('B',3), m('D#',4), m('F#',4)]),
    'Amaj9':   ('A',  [m('C#',4), m('E',4), m('G#',4), m('B',4)],  [m('A',3), m('C#',4), m('E',4), m('G#',4)]),
    'A6/9#11': ('A',  [m('E',3), m('G#',3), m('B',3), m('D#',4), m('F#',4)], [m('A',3), m('C#',4), m('F#',4), m('B',4)]),
    'B7sus4':  ('B',  [m('E',3), m('A',3), m('B',3), m('F#',4)],   [m('B',3), m('E',4), m('F#',4), m('A',4)]),
    'B13sus':  ('B',  [m('A',3), m('B',3), m('E',4), m('G#',4)],   [m('B',3), m('E',4), m('A',4)]),
    'Fmaj7':   ('F',  [m('A',3), m('C',4), m('E',4), m('F',4)],    [m('F',3), m('A',3), m('C',4), m('E',4)]),
    'E7sus4':  ('E',  [m('A',3), m('B',3), m('D',4), m('E',4)],    [m('E',3), m('A',3), m('B',3), m('D',4)]),
}
LIFT_ROOTS = ['E', 'F', 'F#', 'G', 'G#', 'A', 'Bb', 'B', 'C', 'C#', 'D', 'Eb']
for r in LIFT_ROOTS:
    base = 52 + ((N[r] - 4) % 12)
    CH[r + '6/9'] = (r, [base + 4, base + 7, base + 9, base + 14], [base, base + 4, base + 7, base + 9])
CH['E6/9'] = ('E', [m('G#',3), m('B',3), m('C#',4), m('F#',4)], [m('E',3), m('G#',3), m('B',3), m('C#',4)])

PROG = {
    'Intro':    [('-', 4), ('A6/9#11', 2), ('Emaj9', 1), ('E', 0.5), ('C#7', 0.5)],
    'Verse 1':  [('Emaj7', 3), ('G#m7', 1), ('Amaj9', 2), ('F#m9', 1), ('B7sus4', 1)],
    'Pre 1':    [('F#m9', 1), ('G#m7', 1), ('Amaj9', 1), ('B7sus4', 1)],
    'Chorus 1': [('E6/9', 3), ('C#7', 1), ('F#m9', 2), ('B13sus', 2)],
    'Verse 2':  [('Emaj7', 3), ('Amaj9', 1), ('F#m9', 1), ('G#m7', 1), ('Amaj9', 1), ('B7sus4', 1)],   # bar 4 of section (=bar 32) is the calm bar, Amaj9 alone
    'Chorus 2': [('E6/9', 3), ('C#7', 1), ('F#m9', 1), ('G#m7', 1), ('Amaj9', 1), ('B13sus', 1)],
    'Lift':     [(r + '6/9', 1) for r in LIFT_ROOTS],
    'Top':      [('Fmaj7', 1), ('B7sus4', 1)],
    'Final':    [('E6/9', 3), ('C#7', 1), ('F#m9', 1), ('G#m7', 1), ('Amaj9', 1), ('B7sus4', 1), ('B13sus', 1), ('E', 1)],
    'Slide':    [('E', 1), ('A6/9#11', 1), ('E7sus4', 2)],
    'Held':     [('E7sus4', 1)],
}
chord_at_beat = []
for n_, L in SECTIONS:
    for c, bars in PROG[n_]:
        chord_at_beat += [c] * int(round(bars * 4))
assert len(chord_at_beat) == TOTAL_BARS * 4, (len(chord_at_beat), TOTAL_BARS * 4)
def chord(beat): return chord_at_beat[min(beat, len(chord_at_beat) - 1)]
def root_midi(c, octv=1):
    r = N[CH[c][0]] + 12 * (octv + 1)
    return r
def bass_root(c):
    r = root_midi(c, 1)
    if r < 40: r += 12  # E1=40 .. D#2=51
    if r > 51: r -= 12
    return r

# ---------------- part container
class Part:
    def __init__(self, name, channel=0, program=None, drums=False):
        self.name, self.ch, self.prog, self.drums, self.notes = name, channel, program, drums, []
    def add(self, beat, dur, pitch, vel=96, swing=0.0):
        t = beat * TPB
        if swing and abs(((beat * 4) % 2) - 1) < 1e-6: t += swing * TPB
        self.notes.append((int(round(t)), max(1, int(round(dur * TPB))), int(pitch), int(max(1, min(127, vel)))))
    def to_track(self):
        tr = MidiTrack(); tr.append(MetaMessage('track_name', name=self.name, time=0))
        if self.prog is not None and not self.drums: tr.append(Message('program_change', program=self.prog, channel=self.ch, time=0))
        evs = []
        for s, d, p, v in self.notes:
            evs.append((s, 1, Message('note_on', note=p, velocity=v, channel=self.ch)))
            evs.append((s + d, 0, Message('note_off', note=p, velocity=0, channel=self.ch)))
        evs.sort(key=lambda e: (e[0], e[1])); t = 0
        for s, _, msg in evs:
            msg.time = s - t; tr.append(msg); t = s
        tr.append(MetaMessage('end_of_track', time=0)); return tr

MARKERS = [
    (1, 1, 'INTRO: drone = building hums (Enter key)'), (3, 1, 'clicks -> hats: floor tiles'), (5, 1, 'chip arp + Rhodes: chandelier'),
    (7, 1, 'robot choir: her silhouette'), (8, 1, 'drums + bass: crowd arrives'), (9, 1, 'VERSE 1: words shatter into tiles'),
    (17, 1, 'PRE: her rhythm (counting)'), (21, 1, 'CHORUS 1: the floor lights up'), (27, 1, 'softmax: spotlight narrows'),
    (29, 1, 'VERSE 2: the furnace'), (32, 1, 'layer norm: one bar of calm'), (37, 1, 'CHORUS 2: only her, crowd cheers'),
    (45, 1, 'LIFT floor 1 (E)'), (50, 1, 'floor 6 (A)'), (51, 1, 'floor 7 (Bb): the drawing'), (53, 1, 'floor 9: jukebox lights'),
    (57, 1, 'TOP: 13th floor (Fmaj7), 3/4 ghost'), (58, 1, 'sag 128->113'), (59, 1, 'FINAL: jukebox, word by word'),
    (65, 1, 'TARGET'), (66, 1, 'CONFIRMED'), (67, 1, 'EXECUTING 3-2-1'), (68, 1, 'YES'),
    (69, 1, 'SLIDE 128->64: roof, 4:3'), (70, 1, 'chandelier returns'), (71, 1, 'E7sus4: first D natural; satellite'),
    (73, 1, 'HELD 64: classroom; projector click'), (74, 1, 'CUT -> E6 ring 3 s -> silence 2 s -> TRACK 3'),
]
def tempo_track():
    tr = MidiTrack(); tr.append(MetaMessage('track_name', name='Tempo + Markers', time=0))
    tr.append(MetaMessage('time_signature', numerator=4, denominator=4, time=0)); tr.append(MetaMessage('key_signature', key='E', time=0))
    evs = [(bt * TPB, MetaMessage('set_tempo', tempo=mido.bpm2tempo(bpm))) for bt, bpm in TEMPO]
    for bar, beat, txt in MARKERS: evs.append((((bar - 1) * 4 + beat - 1) * TPB, MetaMessage('marker', text=txt)))
    evs.sort(key=lambda e: e[0]); t = 0
    for s, msg in evs:
        msg.time = s - t; tr.append(msg); t = s
    tr.append(MetaMessage('end_of_track', time=0)); return tr

SW = 0.07
K, S, CLAP, HH, OH, CR, RIDE, TOM_L, TOM_H, RIM, SHK = 36, 38, 39, 42, 46, 49, 51, 45, 50, 37, 70

# ================= DRUMS
drums = Part('Drums', channel=9, drums=True)
def dbar(bar, kick=(), snare=(), clap=(), hats=None, extra=(), vel=100):
    b0 = (bar - 1) * 4
    for s in kick: drums.add(b0 + s / 4, 0.25, K, vel + (8 if s % 4 == 0 else -6))
    for s in snare: drums.add(b0 + s / 4, 0.25, S, vel - 4)
    for s in clap: drums.add(b0 + s / 4, 0.25, CLAP, vel - 10)
    if hats == '8ths':
        for s in range(0, 16, 2): drums.add(b0 + s / 4, 0.2, HH, 70 if s % 4 else 84)
    elif hats == 'disco':
        for s in range(16):
            if s % 4 == 2: drums.add(b0 + s / 4, 0.4, OH, 92)
            else: drums.add(b0 + s / 4, 0.12, HH, 60 + (18 if s % 4 == 0 else 0) + (8 if s % 2 else 0), swing=SW)
    elif hats == '16ths':
        for s in range(16): drums.add(b0 + s / 4, 0.12, HH, 58 + (20 if s % 4 == 0 else 0), swing=SW)
    elif hats == 'open':
        for s in (2, 6, 10, 14): drums.add(b0 + s / 4, 0.4, OH, 88)
    elif hats == 'waltz3':
        for s in range(0, 16, 3): drums.add(b0 + s / 4, 0.15, HH, 80)
    for s, note, v in extra: drums.add(b0 + s / 4, 0.25, note, v)

FOUR = (0, 4, 8, 12); BACK = (4, 12)
for bar in range(1, TOTAL_BARS + 1):
    sec, r = sec_of(bar), rel(bar)
    if sec == 'Intro':
        if r in (4, 5, 6): dbar(bar, hats='8ths')          # the clicks double as hats; these are the "real" hat ghost
        if r == 7: dbar(bar, FOUR, (), BACK, 'disco', extra=[(0, CR, 100)])
    elif sec == 'Verse 1':
        dbar(bar, (0, 8, 11), (), (12,), '8ths', extra=[(6, RIM, 60)] if r % 2 else ())
    elif sec == 'Pre 1':
        dbar(bar, FOUR, (), BACK, '8ths' if r < 2 else '16ths', extra=[(14, S, 70), (15, S, 90)] if r == 3 else ())
    elif sec in ('Chorus 1', 'Chorus 2'):
        if sec == 'Chorus 1' and r >= 6: dbar(bar, FOUR, BACK, BACK, 'open')          # softmax
        else: dbar(bar, FOUR, BACK, BACK, 'disco', extra=[(0, CR, 105)] if r == 0 else (), vel=100 + (6 if sec == 'Chorus 2' else 0))
    elif sec == 'Verse 2':
        if r == 3: continue                                                             # layer norm: silence
        p = r / 7
        kick = FOUR + ((15,) if r % 2 else ())
        snare = BACK + ((7,) if r >= 4 else ())
        extra = [(3, TOM_H, 85), (11, TOM_L, 85)] if r >= 4 else []
        if r >= 5: extra += [(s, SHK, 70) for s in range(1, 16, 2)]
        dbar(bar, kick, snare, BACK, '16ths', extra=extra, vel=96 + int(14 * p))
    elif sec == 'Lift':
        extra = [(0, CR, 78 + r * 4)]
        if r >= 8: extra += [(s, S, 60 + r * 4) for s in (13, 14, 15)]
        if r in (4, 5, 6, 7): dbar(bar, (0, 8), (), (), 'open', extra=extra, vel=90)   # floors 5-8: he looks down, floor thins
        else: dbar(bar, FOUR, BACK, BACK, 'disco', extra=extra, vel=92 + r)
    elif sec == 'Top':
        if r == 0: dbar(bar, (0, 8), (), (), 'waltz3')
        else: dbar(bar, (0, 8), (), BACK)
    elif sec == 'Final':
        if r < 6: dbar(bar, FOUR, BACK, BACK, 'disco', extra=[(0, CR, 110)] if r == 0 else (), vel=106)
        elif r == 6: dbar(bar, FOUR, BACK, BACK, 'disco', extra=[(14, S, 80), (15, S, 100)], vel=106)   # TARGET
        elif r == 7: dbar(bar, (0,), (0,), (0,), None, extra=[(0, CR, 110), (8, K, 100), (8, CLAP, 100)])  # CONFIRMED
        elif r == 8: dbar(bar, (0, 4, 8, 12), (4, 8, 12), (4, 8, 12), None, extra=[(0, CR, 112)])       # EXECUTING 3-2-1 on beats 2,3,4
        else: dbar(bar, (0,), (0,), (0,), None, extra=[(0, CR, 120)])                                     # YES
    elif sec == 'Slide':
        if r == 0: dbar(bar, FOUR, BACK, BACK, '16ths')
        # r>=1: drums out

# ================= BASS
bass = Part('Bass', channel=1, program=38)
for bar in range(1, TOTAL_BARS + 1):
    b0 = (bar - 1) * 4; sec, r = sec_of(bar), rel(bar); c = chord(b0)
    if c == '-' or (sec == 'Intro' and r < 7): continue
    rt = bass_root(c)
    if sec == 'Verse 1':
        bass.add(b0, 1.5, rt, 96); bass.add(b0 + 2.5, 0.5, rt + 12, 80)
        c2 = chord(b0 + 2)
        if c2 != c: bass.add(b0 + 2, 1.0, bass_root(c2), 92)
    elif sec == 'Pre 1':
        for k, iv in enumerate([0, 7, 12, 7]): bass.add(b0 + k, 0.9, bass_root(chord(b0 + k)) + iv, 96 + 4 * k)
    elif sec in ('Chorus 1', 'Chorus 2', 'Intro') or (sec == 'Final' and r < 7) or (sec == 'Slide' and r == 0):
        for s, iv, v in [(0, 0, 104), (3, 12, 86), (6, 0, 92), (8, 0, 100), (11, 12, 86), (14, 7, 84)]:
            bass.add(b0 + s / 4, 0.22, bass_root(chord(b0 + s // 4)) + iv, v)
    elif sec == 'Verse 2':
        if r == 3: continue
        for s, iv, v in [(0, 0, 100), (2, 0, 80), (3, 12, 90), (8, 0, 100), (10, 0, 80), (11, 12, 90), (14, 0, 70), (15, 0, 90)]:
            bass.add(b0 + s / 4, 0.22, bass_root(chord(b0 + s // 4)) + iv, v)
    elif sec == 'Lift':
        nxt = rt + 1
        bass.add(b0, 1.75, rt, 100); bass.add(b0 + 2, 0.75, rt, 90); bass.add(b0 + 3, 0.5, rt + 12, 84)
        bass.add(b0 + 3.5, 0.5, nxt - 12 if nxt - 12 >= 36 else nxt, 92)
    elif sec == 'Top': bass.add(b0, 4, rt, 90)
    elif sec == 'Final':
        bass.add(b0, 2 if r < 9 else 4, rt, 100)
        if r == 8:
            for k in (1, 2, 3): bass.add(b0 + k, 0.5, rt, 100)
    elif sec == 'Slide': bass.add(b0, 2, rt, 92); bass.add(b0 + 2, 2, rt, 80)
    elif sec == 'Held': bass.add(b0, 4, rt - 12 if rt - 12 >= 28 else rt, 96)

# ================= RHODES
rhodes = Part('Rhodes', channel=2, program=4)
ARP = [m('E',3), m('G#',3), m('B',3), m('D#',4), m('F#',4), m('D#',4), m('B',3), m('G#',3)]
for bar in range(1, TOTAL_BARS + 1):
    b0 = (bar - 1) * 4; sec, r = sec_of(bar), rel(bar); c = chord(b0)
    if c == '-': continue
    rh = CH[c][1]
    if sec == 'Intro' and r in (4, 5):
        for k in range(8): rhodes.add(b0 + k / 2, 0.5, ARP[k], 78 + (10 if k % 2 == 0 else 0))
    elif sec == 'Intro' and r == 6:
        for p in rh: rhodes.add(b0, 4, p, 72)
    elif sec in ('Verse 1', 'Verse 2'):
        if sec == 'Verse 2' and r == 3:
            for p in CH['Amaj9'][1]: rhodes.add(b0, 4, p, 70)
            continue
        for s in (6, 12):
            for p in CH[chord(b0 + s // 4)][1]: rhodes.add(b0 + s / 4, 0.4, p, 74, swing=SW)
    elif sec == 'Pre 1':
        for s in (0, 6, 8, 14):
            for p in CH[chord(b0 + s // 4)][1]: rhodes.add(b0 + s / 4, 0.35, p, 80, swing=SW)
    elif sec in ('Chorus 1', 'Chorus 2', 'Intro') or (sec == 'Final' and r < 7):
        if sec == 'Chorus 1' and r >= 6: continue  # softmax: Rhodes gone
        for s in (2, 6, 10, 14):
            for p in CH[chord(b0 + s // 4)][1]: rhodes.add(b0 + s / 4, 0.3, p, 86)
    elif sec == 'Lift':
        if r in (0, 1, 2, 3, 8, 9, 10, 11):
            for p in rh: rhodes.add(b0, 3.5, p, 80 + r)
    elif sec == 'Top' or (sec == 'Final' and r >= 7):
        for p in rh: rhodes.add(b0, 4, p, 78)
    elif sec == 'Slide':
        if c == 'A6/9#11':
            for k in range(8): rhodes.add(b0 + k / 2, 0.5, ARP[k], 74)
        else:
            for p in rh: rhodes.add(b0, 4, p, 78)
    elif sec == 'Held':
        for p in rh: rhodes.add(b0, 4, p, 80)

# ================= CHIP ARP (square wave, game-like)  16ths over chord tones
chip = Part('Chip Arp (square)', channel=3, program=80)
for bar in range(1, TOTAL_BARS + 1):
    b0 = (bar - 1) * 4; sec, r = sec_of(bar), rel(bar); c = chord(b0)
    if c == '-' or sec in ('Verse 1', 'Top', 'Held') or (sec == 'Verse 2' and r == 3) or (sec == 'Slide' and r >= 2): continue
    if sec == 'Intro' and r < 4: continue
    if sec == 'Lift' and r in (4, 5, 6, 7): continue
    if sec == 'Final' and r >= 7: continue
    rate = 2 if (sec in ('Intro', 'Verse 2') or (sec == 'Lift' and r < 4)) else 4   # 8ths early, 16ths later: resolution increases
    for s in range(0, 16, 16 // (4 * rate // 2) if rate == 2 else 1):
        cc = chord(b0 + s // 4); tones = CH[cc][2]
        p = tones[s % len(tones)] + 24
        v = 60 + (20 if s % 4 == 0 else 0)
        if sec == 'Chorus 1' and r >= 6: v -= 20
        chip.add(b0 + s / 4, 0.18 if rate == 4 else 0.35, p, v)

# ================= PAD
pad = Part('Pad', channel=4, program=89)
for bar in range(1, TOTAL_BARS + 1):
    b0 = (bar - 1) * 4; sec, r = sec_of(bar), rel(bar); c = chord(b0)
    if c == '-' or sec == 'Verse 1' or (sec == 'Verse 2' and r == 3) or (sec == 'Intro' and r < 6): continue
    k = 0
    while k < 4:
        cc = chord(b0 + k); kk = k
        while kk < 4 and chord(b0 + kk) == cc: kk += 1
        v = 70
        if sec in ('Chorus 1', 'Chorus 2', 'Final'): v = 84
        if sec == 'Lift': v = 70 + r * 2
        for p in CH[cc][2]: pad.add(b0 + k, kk - k, p, v)
        k = kk

# ================= MUTED GUITAR
gtr = Part('Muted Guitar', channel=5, program=28)
for bar in range(1, TOTAL_BARS + 1):
    b0 = (bar - 1) * 4; sec, r = sec_of(bar), rel(bar); c = chord(b0)
    if c == '-' or sec in ('Intro', 'Top', 'Held') or (sec == 'Slide' and r >= 1) or (sec == 'Verse 2' and r == 3) or (sec == 'Final' and r >= 6): continue
    if sec == 'Lift' and r in (4, 5, 6, 7): continue
    if sec in ('Verse 1', 'Verse 2'):
        for s in (1, 4, 7, 9, 12, 14):
            rr = root_midi(chord(b0 + s // 4), 3); gtr.add(b0 + s / 4, 0.15, rr + (7 if s in (7, 14) else 0), 72, swing=SW)
    elif sec == 'Pre 1':
        for s in range(16):
            rr = root_midi(chord(b0 + s // 4), 3); gtr.add(b0 + s / 4, 0.12, rr + (12 if s % 4 == 2 else 0), 66 + (14 if s % 4 == 0 else 0), swing=SW)
    else:
        for s in range(16):
            cc = chord(b0 + s // 4); rr = root_midi(cc, 3); third = 3 if ('m' in cc.replace('maj', '')) else 4
            if s % 4 == 2: gtr.add(b0 + s / 4, 0.2, rr + third, 90); gtr.add(b0 + s / 4, 0.2, rr + 7, 90)
            elif s % 2 == 1: gtr.add(b0 + s / 4, 0.1, rr, 60, swing=SW)

# ================= VOCAL (singer E2-E4)
voc = Part('Vocal Melody (guide)', channel=6, program=53)
voc_alt = Part('Vocal Melody ALT (guide)', channel=6, program=53)
HOOK = [(0, 1.5, m('B',3)), (1.5, 0.5, m('G#',3)), (2, 0.75, m('A',3)), (3, 0.75, m('E',3)), (4, 2, m('F#',3)), (6.5, 0.25, m('F#',3)), (7, 0.25, m('F#',3)), (7.5, 0.5, m('G#',3))]
HOOK_ALT = [(0, 1, m('E',3)), (1, 1, m('B',3)), (2, 0.75, m('A',3)), (3, 1, m('G#',3)), (4, 2, m('F#',3)), (7, 0.5, m('E',3)), (7.5, 0.5, m('F#',3))]
VERSE = [[(1.5, 0.25, m('G#',3)), (2, 0.25, m('G#',3)), (2.5, 0.25, m('F#',3)), (3, 0.75, m('E',3))],
         [(4.5, 0.25, m('B',3)), (5, 0.25, m('C#',4)), (5.5, 0.25, m('B',3)), (6, 1.0, m('G#',3))],
         [(0.5, 0.25, m('E',3)), (1, 0.25, m('F#',3)), (1.5, 0.25, m('G#',3)), (2, 1.5, m('B',3))],
         [(4.5, 0.25, m('C#',4)), (5, 0.25, m('B',3)), (5.5, 0.25, m('G#',3)), (6, 0.5, m('E',3)), (7, 0.75, m('E',2))]]
VERSE_ALT = [[(1, 0.25, m('E',3)), (1.5, 0.25, m('F#',3)), (2, 0.25, m('G#',3)), (2.5, 0.25, m('B',3)), (3, 0.75, m('C#',4))],
             [(5, 0.25, m('B',3)), (5.5, 0.25, m('G#',3)), (6, 1.0, m('F#',3))],
             [(1, 0.25, m('G#',3)), (1.5, 0.25, m('G#',3)), (2, 0.25, m('A',3)), (2.5, 0.25, m('G#',3)), (3, 0.75, m('E',3))],
             [(5, 0.25, m('E',3)), (5.5, 0.25, m('F#',3)), (6, 0.5, m('G#',3)), (7, 0.75, m('B',2))]]
def put(part, b0, phrase, vel=96, stacc=None):
    for off, dur, p in phrase: part.add(b0 + off, dur if stacc is None else min(dur, stacc), p, vel)
for n_, L in SECTIONS:
    s0 = (SEC_START[n_] - 1) * 4
    if n_ == 'Intro':   # robot choir silhouette bars 7: wordless 5-4-3-1 (also doubled by the choir track)
        for part in (voc, voc_alt):
            part.add(s0 + 24, 1.5, m('B',3), 80); part.add(s0 + 25.5, 0.5, m('A',3), 80); part.add(s0 + 26, 1, m('G#',3), 84); part.add(s0 + 27, 1, m('E',3), 82)
    if n_ in ('Verse 1', 'Verse 2'):
        # 8 bars = two stanzas of four phrases; each pair of phrases fills 2 bars
        for rep in range(2):
            for i in range(4):
                b0 = s0 + rep * 16 + (i // 2) * 8
                if n_ == 'Verse 2' and rep == 0 and i == 3: continue   # bar 32 = layer norm: the line breaks off, silence
                put(voc, b0, VERSE[i], 92 + (8 if n_ == 'Verse 2' else 0))
                put(voc_alt, b0, VERSE_ALT[i], 92)
    if n_ == 'Pre 1':
        for part in (voc, voc_alt):
            for k in range(4): part.add(s0 + k, 0.8, m('B',3), 88)
            for k in range(8): part.add(s0 + 4 + k / 2, 0.4, m('B',3), 90)
            for k in range(0, 16, 3): part.add(s0 + 8 + k / 4, 0.2, m('B',3), 92)
            part.add(s0 + 12, 1.5, m('B',3), 96); part.add(s0 + 13.5, 0.5, m('A',3), 94); part.add(s0 + 14, 1, m('G#',3), 94)
    if n_ in ('Chorus 1', 'Chorus 2', 'Final'):
        reps = 4 if n_ != 'Final' else 3
        for rep in range(reps):
            put(voc, s0 + rep * 8, HOOK, 100, 0.3 if n_ == 'Final' else None)
            put(voc_alt, s0 + rep * 8, HOOK_ALT, 100, 0.3 if n_ == 'Final' else None)
        if n_ == 'Final':
            for part in (voc, voc_alt):
                part.add(s0 + 24, 1, m('B',3), 104)                     # bar 65 TARGET  (sung "3"? no: the word)
                part.add(s0 + 28, 1, m('G#',3), 104)                    # bar 66 CONFIRMED
                part.add(s0 + 33, 0.5, m('A',3), 104); part.add(s0 + 34, 0.5, m('A',3), 104); part.add(s0 + 35, 0.5, m('A',3), 104)  # bar 67: 3 2 1
                part.add(s0 + 36, 3, m('E',3), 110)                     # bar 68 YES
    if n_ == 'Lift':
        for fl in range(12):
            b0 = s0 + fl * 4; root = 40 + fl
            for part in (voc, voc_alt):
                part.add(b0, 1, root, 84 + fl * 2); part.add(b0 + 1, 1, root + 2, 86 + fl * 2); part.add(b0 + 2, 1.5, root + 4, 90 + fl * 2)
    if n_ == 'Slide':
        for part in (voc, voc_alt): part.add(s0 + 8, 8, m('E',3), 70)   # optional whispered E over E7sus4

# ================= ROBOT CHOIR (vocoder/formant stack, chord tones, "ah"), answers the hook
choir = Part('Robot Choir (vocoder)', channel=7, program=91)
for bar in range(1, TOTAL_BARS + 1):
    b0 = (bar - 1) * 4; sec, r = sec_of(bar), rel(bar); c = chord(b0)
    if c == '-': continue
    if sec == 'Intro' and r == 6:   # her silhouette: 3 octaves of one voice on the 5-4-3-1
        for p, off, d in [(m('B',3), 0, 1.5), (m('A',3), 1.5, 0.5), (m('G#',3), 2, 1), (m('E',3), 3, 1)]:
            for o in (-12, 0, 12): choir.add(b0 + off, d, p + o, 70)
    if sec == 'Pre 1':  # robotic counting: chord tones on beats, staccato
        for k in range(4):
            for p in CH[chord(b0 + k)][2][:3]: choir.add(b0 + k, 0.3, p + 12, 72)
    if sec in ('Chorus 1', 'Chorus 2', 'Final') and not (sec == 'Final' and r >= 6):
        if sec == 'Chorus 1' and r < 4: continue   # choir only from the second half of chorus 1: the song opens up
        if r % 2 == 1:  # answer in bar 2 of each hook: hold the F# chord of the moment (bars 2,4,6,8 of chorus)
            for p in CH[c][1]: choir.add(b0 + 0.5, 1.5, p, 78 + (10 if sec == 'Final' else 0))
            choir.add(b0 + 2, 1.5, m('B',4), 76); choir.add(b0 + 3.5, 0.5, m('G#',4), 76)   # the hook head, high, as an echo
    if sec == 'Lift' and r in (4, 5, 6, 7):   # floors 5-8: the choir carries the phrase alone (he looks down)
        root = 52 + r
        choir.add(b0, 1, root, 80); choir.add(b0 + 1, 1, root + 2, 82); choir.add(b0 + 2, 1.5, root + 4, 86)
        for p in CH[c][2]: choir.add(b0, 4, p, 60)
    if sec == 'Final' and r >= 6:   # TARGET / CONFIRMED / EXECUTING / YES: full stack
        for p in CH[c][1] + [CH[c][2][0] - 12]: choir.add(b0, 4 if r != 8 else 1, p, 90)
        if r == 8:
            for k in (1, 2, 3):
                for p in CH[c][1]: choir.add(b0 + k, 0.5, p, 95)
    if sec == 'Slide' and r >= 2 or sec == 'Held':   # E7sus4 held by the choir alone with the drone
        for p in CH[c][1]: choir.add(b0, 4, p, 66)

# ================= CROWD / CHEERS trigger (sample slots: C4 = short cheer, D4 = big roar, E4 = applause swell, F4 = gasp)
crowd = Part('Crowd Cheers trigger (sampler)', channel=8, program=126)
CHEER, ROAR, APPL, GASP = 60, 62, 64, 65
crowd.add((SEC_START['Intro'] - 1) * 4 + 28, 2, CHEER, 70)          # bar 8: crowd arrives
crowd.add((SEC_START['Chorus 1'] - 1) * 4, 4, CHEER, 84)             # chorus 1 start
crowd.add((SEC_START['Chorus 1'] - 1) * 4 + 28, 2, GASP, 60)         # softmax tail: the room holds its breath
crowd.add((SEC_START['Chorus 2'] - 1) * 4, 8, ROAR, 100)             # chorus 2: full roar
crowd.add((SEC_START['Chorus 2'] - 1) * 4 + 24, 4, APPL, 80)
for fl in (8, 9, 10, 11): crowd.add((SEC_START['Lift'] - 1) * 4 + fl * 4, 2, CHEER, 70 + fl * 3)   # jukebox lights: each one a small cheer
crowd.add((SEC_START['Final'] - 1) * 4, 16, ROAR, 110)
crowd.add((SEC_START['Final'] - 1) * 4 + 24, 1, CHEER, 100)          # TARGET
crowd.add((SEC_START['Final'] - 1) * 4 + 28, 1, CHEER, 104)          # CONFIRMED
crowd.add((SEC_START['Final'] - 1) * 4 + 36, 8, ROAR, 120)           # YES: the biggest cheer of the song, cut by the slide
crowd.add((SEC_START['Slide'] - 1) * 4 + 4, 8, APPL, 60)             # applause thinning as the roof opens, dies by bar 71

# ================= GAME FX trigger (sampler/Surge: coin, level-up, 1-up, powerdown)
fx = Part('Game FX (coin/levelup/1up)', channel=10, program=112)
COIN, LVL, ONEUP, PWRDN, SELECT = 72, 74, 76, 77, 79
for bar in (3, 5, 7, 8): fx.add((bar - 1) * 4, 0.5, COIN, 90)        # each intro layer entering = a coin
fx.add((SEC_START['Pre 1'] - 1) * 4 + 15, 1, LVL, 100)               # level-up fanfare into chorus 1 (lead plays 3-4-5)
fx.add((SEC_START['Chorus 2'] - 1) * 4 - 1, 1, LVL, 100)
for fl in range(12): fx.add((SEC_START['Lift'] - 1) * 4 + fl * 4, 0.4, COIN, 80 + fl * 3)   # a coin per floor
for fl in (8, 9, 10, 11): fx.add((SEC_START['Lift'] - 1) * 4 + fl * 4 + 2, 0.4, SELECT, 90) # jukebox keys lighting
fx.add((SEC_START['Final'] - 1) * 4 - 1, 1, LVL, 110)
for k, bt in enumerate((24, 28, 33, 34, 35)): fx.add((SEC_START['Final'] - 1) * 4 + bt, 0.4, SELECT, 100)  # TARGET CONFIRMED 3 2 1
fx.add((SEC_START['Final'] - 1) * 4 + 36, 2, ONEUP, 120)             # YES = 1-up
fx.add((SEC_START['Slide'] - 1) * 4 + 4, 8, PWRDN, 100)              # power-down glide as the tempo falls

# ================= LEAD SYNTH (3-4-5 level-up pickup + answers + slow 5-4-3 in the sag)
lead = Part('Lead Synth', channel=11, program=81)
for n_ in ('Pre 1',):
    e = (SEC_START['Chorus 1'] - 1) * 4 - 1
    for k, p in enumerate([m('G#',4), m('A',4), m('B',4)]): lead.add(e + k / 3, 0.33, p, 100)      # 3-4-5 rising: level up
e = (SEC_START['Chorus 2'] - 1) * 4 - 1
for k, p in enumerate([m('B',4), m('A',4), m('G#',4)]): lead.add(e + k / 3, 0.33, p, 100)          # 5-4-3 (Track 3's sitar)
e = (SEC_START['Final'] - 1) * 4 - 1
for k, p in enumerate([m('G#',4), m('A',4), m('B',4), m('E',5)]): lead.add(e + k / 4, 0.25, p, 104)
for n_ in ('Chorus 1', 'Chorus 2', 'Final'):
    s0 = (SEC_START[n_] - 1) * 4
    for rep in range(3 if n_ == 'Final' else 4):
        if n_ == 'Chorus 1' and rep < 2: continue
        b0 = s0 + rep * 8
        lead.add(b0 + 5.5, 0.5, m('B',4), 84); lead.add(b0 + 6, 0.5, m('G#',4), 84); lead.add(b0 + 6.5, 1, m('A',4), 86)
t0 = (SEC_START['Top'] - 1) * 4 + 4
lead.add(t0, 1, m('B',4), 80); lead.add(t0 + 1, 1, m('A',4), 80); lead.add(t0 + 2, 2, m('G#',4), 84)

# ================= SITAR (floor tops) / TOY PIANO (Dexed mirror) / MUSIC BOX seed
sitar = Part('Sitar (DecentSampler from T3)', channel=12, program=104)
for fl in range(12):
    b0 = (SEC_START['Lift'] - 1) * 4 + fl * 4; top = 76 + fl
    sitar.add(b0 + 3.0, 0.3, top + 7, 90); sitar.add(b0 + 3.33, 0.3, top + 5, 88); sitar.add(b0 + 3.66, 0.34, top + 4, 92)
toy = Part('Toy Piano (Dexed from T3)', channel=13, program=8)
s0 = (SEC_START['Final'] - 1) * 4
for rep in (0, 2):
    for off, dur, p in HOOK[:5]: toy.add(s0 + rep * 8 + off, dur, p + 24, 62)
b0 = s0 + 32   # bar 67 EXECUTING: the exact Track 3 shape, clear
toy.add(b0, 1.5, m('B',5), 72); toy.add(b0 + 1.5, 0.5, m('G#',5), 72); toy.add(b0 + 2, 1, m('A',5), 72); toy.add(b0 + 3, 1, m('E',5), 72); toy.add(b0 + 4, 3, m('F#',5), 76)
mbox = Part('Music Box seed (celesta)', channel=14, program=8)
for k in range(6):  # bar 57 (Top r=0) and into 58: dotted-quarter grid, 3 against 4
    bt = (SEC_START['Top'] - 1) * 4 + k * 1.5
    mbox.add(bt, 1.4, [m('B',5), m('G#',5), m('E',5)][k % 3], 60)
mbox.add(8, 1.5, m('B',5), 30); mbox.add(9.5, 1.5, m('G#',5), 30); mbox.add(11, 2, m('E',5), 30)   # bars 3-4, almost inaudible

# ================= KEY CLICKS trigger
clicks = Part('Key Clicks trigger (sampler)', channel=15, program=115)
PROJ = 61
for bar in range(1, TOTAL_BARS + 1):
    b0 = (bar - 1) * 4; sec, r = sec_of(bar), rel(bar); dens = 0.0
    if sec == 'Intro': dens = [0, 0, 0.45, 0.6, 0.8, 0.8, 0.8, 0.35][r]
    elif sec == 'Pre 1': dens = 0.35
    elif sec == 'Verse 2': dens = 0.3 + 0.5 * r / 7
    elif sec == 'Lift': dens = 0.2 if r < 8 else 0.5
    elif sec == 'Final' and r >= 6: dens = 0.9
    elif sec == 'Slide': dens = 1.0 if r < 3 else 0.0
    for s in range(16):
        if random.random() < dens: clicks.add(b0 + s / 4, 0.1, 60, 50 + random.randint(0, 40) + (15 if s % 4 == 0 else 0))
    if sec == 'Held': clicks.add(b0, 0.5, PROJ, 110)

# ================= write
parts = [drums, bass, rhodes, chip, pad, gtr, voc, voc_alt, choir, crowd, fx, lead, sitar, toy, mbox, clicks]
names = ['01_Drums', '02_Bass', '03_Rhodes', '04_ChipArp', '05_Pad', '06_MutedGuitar', '07_Vocal_Melody_guide', '07b_Vocal_Melody_ALT_guide',
         '08_RobotChoir', '09_Crowd_trigger', '10_GameFX_trigger', '11_LeadSynth', '12_Sitar_floors', '13_ToyPiano_Dexed_mirror', '14_MusicBox_seed', '15_KeyClicks_trigger']
for p, nm in zip(parts, names):
    mf = MidiFile(ticks_per_beat=TPB); mf.tracks.append(tempo_track()); mf.tracks.append(p.to_track()); mf.save(os.path.join(OUT, nm + '.mid'))
mf = MidiFile(ticks_per_beat=TPB); mf.tracks.append(tempo_track())
for p in parts: mf.tracks.append(p.to_track())
mf.save(os.path.join(OUT, '00_ALL_PARTS.mid'))
mf = MidiFile(ticks_per_beat=TPB); mf.tracks.append(tempo_track()); mf.save(os.path.join(OUT, '00_TempoMap_Markers.mid'))

lines = ["TRACK 2 v2 CHORD CHART (E major, 128 BPM). Song time from bar 1 = 0:00; video time = song time + 0:10 pre-roll.\n"]
for n_, L in SECTIONS:
    b0 = (SEC_START[n_] - 1) * 4; b1 = b0 + L * 4
    lines.append("== %-9s bars %2d-%2d  %s - %s" % (n_, SEC_START[n_], SEC_START[n_] + L - 1, mmss(beat_to_seconds(b0)), mmss(beat_to_seconds(b1))))
    k = b0; row = []
    while k < b1:
        c = chord(k); kk = k
        while kk < b1 and chord(kk) == c: kk += 1
        n = kk - k; row.append("%s (%s)" % (c, ("%d" % (n // 4)) if n % 4 == 0 else ("%g" % (n / 4)))); k = kk
    lines.append("   | " + " | ".join(row) + " |   (numbers = bars)")
end = beat_to_seconds(TOTAL_BARS * 4)
lines.append("\nCut at %s; + E6 ring 3 s + silence 2 s -> Track 3 at %s song time (%s video time)." % (mmss(end), mmss(end + 5), mmss(end + 15)))
lines.append("Bar -> time: " + "  ".join("%d:%s" % (bar, mmss(beat_to_seconds((bar - 1) * 4))) for bar in range(1, TOTAL_BARS + 1, 4)))
lines.append("Tempo map (beat:bpm): " + ", ".join("%d:%g" % (bt, t) for bt, t in TEMPO))
open(os.path.join(OUT, 'CHORD_CHART_and_TIMES.txt'), 'w').write("\n".join(lines)); print("\n".join(lines))
