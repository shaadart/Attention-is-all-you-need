"""Track 2 'Attention Is All You Need' -- Step B MIDI generator.
E major, 128 BPM, slide to 64. One MIDI file per part + a combined file + a tempo/marker file.
Bar 1 = tick 0. Pre-roll (free time) is not in the MIDI.
"""
import mido, random, os, sys, math, json
from mido import MidiFile, MidiTrack, Message, MetaMessage

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
TPB = 480
random.seed(4417)

# ---------------------------------------------------------------- tempo map
def tempo_map():
    """list of (beat_index, bpm). bars 1-98 128; bars 99-100 sag; 101-116 128; 117-124 slide to 64; 125-126 64."""
    ev = [(0, 128.0)]
    sag = [127, 125, 123, 121, 119, 117, 115, 113]
    for i, b in enumerate(sag):
        ev.append(((98 * 4) + i, float(b)))
    ev.append((100 * 4, 128.0))
    for k in range(32):  # bars 117-124, 32 beats, ease-in curve
        bpm = 128 - 64 * ((k + 1) / 32) ** 1.5
        ev.append(((116 * 4) + k, round(bpm, 2)))
    ev.append((124 * 4, 64.0))
    return ev

TEMPO = tempo_map()
TOTAL_BARS = 126

def beat_to_seconds(beat):
    s = 0.0
    for i, (b0, bpm) in enumerate(TEMPO):
        b1 = TEMPO[i + 1][0] if i + 1 < len(TEMPO) else 1e9
        if beat <= b0:
            break
        s += (min(beat, b1) - b0) * 60.0 / bpm
    return s

def bar_time(bar):  # seconds from bar 1
    return beat_to_seconds((bar - 1) * 4)

# ---------------------------------------------------------------- harmony
# chord symbol -> (bass_pc, rhodes voicing midi list, pad voicing midi list)
N = {'C': 0, 'C#': 1, 'Db': 1, 'D': 2, 'Eb': 3, 'D#': 3, 'E': 4, 'F': 5, 'E#': 5, 'F#': 6, 'G': 7, 'G#': 8, 'Ab': 8, 'A': 9, 'Bb': 10, 'A#': 10, 'B': 11}
def m(name, octv):
    return N[name] + 12 * (octv + 1)

CH = {
    'Emaj9':   ('E',  [m('G#',3), m('B',3), m('D#',4), m('F#',4)],        [m('E',3), m('G#',3), m('B',3), m('D#',4)]),
    'E6/9':    ('E',  [m('G#',3), m('B',3), m('C#',4), m('F#',4)],        [m('E',3), m('G#',3), m('B',3), m('C#',4)]),
    'Emaj7':   ('E',  [m('G#',3), m('B',3), m('D#',4), m('E',4)],         [m('E',3), m('G#',3), m('B',3)]),
    'E':       ('E',  [m('G#',3), m('B',3), m('E',4)],                     [m('E',3), m('G#',3), m('B',3)]),
    'C#7':     ('C#', [m('F',3), m('G#',3), m('B',3), m('C#',4)],         [m('C#',3), m('F',3), m('G#',3), m('B',3)]),
    'C#m7':    ('C#', [m('E',3), m('G#',3), m('B',3), m('C#',4)],         [m('C#',3), m('E',3), m('G#',3), m('B',3)]),
    'F#m9':    ('F#', [m('A',3), m('C#',4), m('E',4), m('G#',4)],         [m('F#',3), m('A',3), m('C#',4), m('E',4)]),
    'F#m7':    ('F#', [m('A',3), m('C#',4), m('E',4), m('F#',4)],         [m('F#',3), m('A',3), m('C#',4), m('E',4)]),
    'G#m7':    ('G#', [m('B',3), m('D#',4), m('F#',4), m('G#',4)],        [m('G#',3), m('B',3), m('D#',4), m('F#',4)]),
    'Amaj9':   ('A',  [m('C#',4), m('E',4), m('G#',4), m('B',4)],         [m('A',3), m('C#',4), m('E',4), m('G#',4)]),
    'Aadd9':   ('A',  [m('C#',4), m('E',4), m('B',4)],                     [m('A',3), m('C#',4), m('E',4)]),
    'A6/9#11': ('A',  [m('E',3), m('G#',3), m('B',3), m('D#',4), m('F#',4)], [m('A',3), m('C#',4), m('F#',4), m('B',4)]),
    'B7sus4':  ('B',  [m('E',3), m('A',3), m('B',3), m('F#',4)],          [m('B',3), m('E',4), m('F#',4), m('A',4)]),
    'B13sus':  ('B',  [m('A',3), m('B',3), m('E',4), m('G#',4)],          [m('B',3), m('E',4), m('A',4)]),
    'Fmaj7':   ('F',  [m('A',3), m('C',4), m('E',4), m('F',4)],           [m('F',3), m('A',3), m('C',4), m('E',4)]),
    'E7sus4':  ('E',  [m('A',3), m('B',3), m('D',4), m('E',4)],           [m('E',3), m('A',3), m('B',3), m('D',4)]),
}
# lift chords: X6/9 for each semitone from E
LIFT_ROOTS = ['E', 'F', 'F#', 'G', 'G#', 'A', 'Bb', 'B', 'C', 'C#', 'D', 'Eb']
for r in LIFT_ROOTS:
    root = N[r]
    base = 52 + ((root - 4) % 12)  # root in octave 3, rising E3..Eb3
    rh = [base + 4, base + 7, base + 9, base + 14]  # 3 5 6 9
    pd = [base, base + 4, base + 7, base + 9]
    CH[r + '6/9'] = (r, rh, pd)
CH['E6/9'] = ('E', [m('G#',3), m('B',3), m('C#',4), m('F#',4)], [m('E',3), m('G#',3), m('B',3), m('C#',4)])

# progression: list of (section, [(chord, bars)])  -- bars may be fractional (0.5 = 2 beats)
PROG = [
    ('Intro A (drone+clicks)',     [('-', 4)]),
    ('Intro B (Rhodes)',           [('A6/9#11', 4)]),
    ('Intro C (voice)',            [('A6/9#11', 2), ('Emaj9', 2)]),
    ('Intro D (drums+bass)',       [('E', 2), ('C#7', 1), ('F#m7', 0.5), ('B7sus4', 0.5)]),
    ('Verse 1',                    [('Emaj7', 3), ('G#m7', 1), ('Amaj9', 2), ('F#m9', 2), ('Emaj7', 3), ('C#m7', 1), ('Aadd9', 3), ('B7sus4', 1)]),
    ('Pre-chorus 1',               [('F#m9', 2), ('G#m7', 2), ('Amaj9', 1.5), ('B7sus4', 0.5), ('B13sus', 2)]),
    ('Chorus 1',                   [('E6/9', 3), ('C#7', 1), ('F#m9', 2), ('B13sus', 2), ('E6/9', 3), ('C#7', 1), ('F#m9', 1), ('G#m7', 1), ('Amaj9', 1), ('B7sus4', 1)]),
    ('Verse 2 (furnace)',          [('Emaj7', 3), ('G#m7', 1), ('Amaj9', 2), ('F#m9', 1), ('Amaj9', 1), ('Emaj7', 3), ('C#7', 1), ('Aadd9', 2), ('B7sus4', 2)]),
    ('Pre-chorus 2',               [('F#m9', 1), ('G#m7', 1), ('Amaj9', 1), ('B7sus4', 1)]),
    ('Chorus 2',                   [('E6/9', 3), ('C#7', 1), ('F#m9', 2), ('B13sus', 2)]),
    ('Lift (12 floors)',           [(r + '6/9', 1) for r in LIFT_ROOTS]),
    ('Top of the lift (shadow)',   [('Emaj7', 2), ('Fmaj7', 1), ('B7sus4', 1)]),
    ('Final chorus (jukebox)',     [('E6/9', 3), ('C#7', 1), ('F#m9', 2), ('B13sus', 2), ('E6/9', 3), ('C#7', 1), ('F#m9', 1), ('G#m7', 1), ('E', 2)]),
    ('Outro slide',                [('E', 2), ('A6/9#11', 2), ('E7sus4', 4)]),
    ('Held',                       [('E7sus4', 2)]),
]
# flatten to per-beat chord list
chord_at_beat = []
section_starts = []
b = 0
for sec, chords in PROG:
    section_starts.append((b, sec))
    for c, bars in chords:
        for _ in range(int(round(bars * 4))):
            chord_at_beat.append(c)
            b += 1
assert len(chord_at_beat) == TOTAL_BARS * 4, len(chord_at_beat)

def chord(beat):
    return chord_at_beat[min(beat, len(chord_at_beat) - 1)]

def sec_of_beat(beat):
    s = None
    for b0, name in section_starts:
        if beat >= b0:
            s = name
    return s

def bar_of(beat):
    return beat // 4 + 1

# ---------------------------------------------------------------- note helpers
class Part:
    def __init__(self, name, channel=0, program=None, drums=False):
        self.name, self.ch, self.prog, self.drums = name, channel, program, drums
        self.notes = []  # (start_tick, dur_tick, pitch, vel)
    def add(self, beat, dur_beats, pitch, vel=96, swing=0.0):
        t = beat * TPB
        # swing: push off-16th positions late
        frac = (beat * 4) % 2
        if swing and abs(frac - 1) < 1e-6:
            t += swing * TPB
        self.notes.append((int(round(t)), max(1, int(round(dur_beats * TPB))), int(pitch), int(max(1, min(127, vel)))))
    def to_track(self, with_tempo=False):
        tr = MidiTrack()
        tr.append(MetaMessage('track_name', name=self.name, time=0))
        if self.prog is not None and not self.drums:
            tr.append(Message('program_change', program=self.prog, channel=self.ch, time=0))
        evs = []
        for s, d, p, v in self.notes:
            evs.append((s, 1, Message('note_on', note=p, velocity=v, channel=self.ch)))
            evs.append((s + d, 0, Message('note_off', note=p, velocity=0, channel=self.ch)))
        evs.sort(key=lambda e: (e[0], e[1]))
        t = 0
        for s, _, msg in evs:
            msg.time = s - t
            tr.append(msg)
            t = s
        tr.append(MetaMessage('end_of_track', time=0))
        return tr

def tempo_track():
    tr = MidiTrack()
    tr.append(MetaMessage('track_name', name='Tempo + Markers', time=0))
    tr.append(MetaMessage('time_signature', numerator=4, denominator=4, time=0))
    tr.append(MetaMessage('key_signature', key='E', time=0))
    evs = [(b * TPB, MetaMessage('set_tempo', tempo=mido.bpm2tempo(bpm))) for b, bpm in TEMPO]
    markers = [
        (0, 'INTRO: drone = building hums'), (8, 'clicks -> hats: floor tiles'), (16, 'Rhodes: first chandelier'), (32, 'wordless voice: her silhouette'),
        (48, 'drums+bass: crowd arrives'), (64, 'VERSE 1: words shatter into tiles'), (128, 'PRE: her rhythm, pulse through the stars'),
        (160, 'CHORUS 1: the floor lights up'), (188, 'spotlight narrows (softmax)'), (224, 'VERSE 2: the furnace'), (252, 'layer norm: one bar of calm'),
        (288, 'PRE 2'), (304, 'CHORUS 2: only her'), (336, 'LIFT floor 1'), (356, 'floor 6 (A) / floor 7 (Bb): the drawing'), (384, 'TOP: shadow + sag'),
        (400, 'FINAL CHORUS: jukebox'), (432, 'TARGET'), (440, 'CONFIRMED'), (448, 'EXECUTING'), (452, '3'), (456, '2'), (460, '1'),
        (464, 'SLIDE 128->64: roof'), (472, 'drums out, 4:3'), (480, 'E7sus4: first D natural; satellite'), (496, 'HELD: the hole, classroom'),
        (500, 'projector click'), (504, 'CUT -> ring E6 3s -> silence 2s -> TRACK 3'),
    ]
    for b, txt in markers:
        evs.append((b * TPB, MetaMessage('marker', text=txt)))
    evs.sort(key=lambda e: e[0])
    t = 0
    for s, msg in evs:
        msg.time = s - t
        tr.append(msg)
        t = s
    tr.append(MetaMessage('end_of_track', time=0))
    return tr

SW = 0.07  # swing push for off-16ths (in beats): ~33 ms at 128

# ---------------------------------------------------------------- DRUMS (GM map)
K, S, CLAP, HH, OH, PH, CR, RIDE, TOM_L, TOM_H, RIM, SHK = 36, 38, 39, 42, 46, 44, 49, 51, 45, 50, 37, 70
drums = Part('Drums', channel=9, drums=True)

def drum_bar(bar, kick_steps, snare_steps, clap_steps, hat_mode, extra=None, vel=100):
    b0 = (bar - 1) * 4
    for s in kick_steps:
        drums.add(b0 + s / 4, 0.25, K, vel + (8 if s % 4 == 0 else -6))
    for s in snare_steps:
        drums.add(b0 + s / 4, 0.25, S, vel - 4)
    for s in clap_steps:
        drums.add(b0 + s / 4, 0.25, CLAP, vel - 10)
    if hat_mode == '8ths':
        for s in range(0, 16, 2):
            drums.add(b0 + s / 4, 0.2, HH, 70 if s % 4 else 84)
    elif hat_mode == 'disco':  # closed 16ths, open on the off-beat 8ths
        for s in range(16):
            if s % 4 == 2:
                drums.add(b0 + s / 4, 0.4, OH, 92)
            else:
                drums.add(b0 + s / 4, 0.12, HH, 60 + (18 if s % 4 == 0 else 0) + (8 if s % 2 else 0), swing=SW)
    elif hat_mode == '16ths':
        for s in range(16):
            drums.add(b0 + s / 4, 0.12, HH, 58 + (20 if s % 4 == 0 else 0), swing=SW)
    elif hat_mode == 'waltz3':  # 3-against-4: dotted-eighth grid (every 3 sixteenths)
        for s in range(0, 16, 3):
            drums.add(b0 + s / 4, 0.15, HH, 80)
    if extra:
        for s, note, v in extra:
            drums.add(b0 + s / 4, 0.25, note, v)

for bar in range(1, TOTAL_BARS + 1):
    sec = sec_of_beat((bar - 1) * 4)
    if sec.startswith('Intro A'):
        continue  # clicks only (see Clicks track)
    if sec.startswith('Intro B') or sec.startswith('Intro C'):
        drum_bar(bar, [], [], [], '8ths')
    elif sec.startswith('Intro D'):
        drum_bar(bar, [0, 4, 8, 12], [], [4, 12], 'disco', extra=[(0, CR, 100)] if bar == 13 else None)
    elif sec == 'Verse 1':
        drum_bar(bar, [0, 8, 11], [], [12], '8ths', extra=[(6, RIM, 60)] if bar % 2 == 0 else None)
    elif sec.startswith('Pre-chorus'):
        n = bar - 33 if sec.endswith('1') else bar - 73 + 4
        mode = '8ths' if n < 2 else '16ths'
        drum_bar(bar, [0, 4, 8, 12], [], [4, 12], mode, extra=[(14, S, 70), (15, S, 90)] if n in (7,) else None)
    elif sec.startswith('Chorus') or sec.startswith('Final'):
        extra = [(0, CR, 105)] if bar in (41, 77, 101) else None
        kick = [0, 4, 8, 12]
        snare = [4, 12]
        clap = [4, 12]
        if sec.startswith('Final') and bar >= 113:  # countdown bars 113-116: strip down, 3 - 2 - 1 - yes
            if bar == 113:
                drum_bar(bar, [0, 4, 8, 12], [4, 12], [4, 12], 'disco', extra=[(14, S, 80), (15, S, 100)])
            elif bar in (114, 115):
                drum_bar(bar, [0], [0], [0], None, extra=[(0, CR, 110)])
            else:
                drum_bar(bar, [0], [0], [0], None, extra=[(0, CR, 120), (8, K, 100), (12, K, 100), (14, K, 100)])
            continue
        if sec.startswith('Chorus 1') and bar >= 53:  # softmax: everything else fades, hats only off-beats
            drum_bar(bar, kick, snare, clap, None, extra=[(2, OH, 88), (6, OH, 88), (10, OH, 88), (14, OH, 88)])
        else:
            drum_bar(bar, kick, snare, clap, 'disco', extra=extra)
    elif sec.startswith('Verse 2'):
        if bar == 64:
            drum_bar(bar, [], [], [], None)  # layer norm: silence
            continue
        pressure = (bar - 57) / 15
        kick = [0, 4, 8, 12] + ([15] if bar % 2 == 1 else [])
        snare = [4, 12] + ([7] if pressure > 0.4 else [])
        extra = [(s, TOM_L if s % 8 else TOM_H, 85) for s in ([3, 11] if pressure > 0.5 else [])]
        if bar >= 69:
            extra += [(s, SHK, 70) for s in range(1, 16, 2)]
        drum_bar(bar, kick, snare, [4, 12], '16ths', extra=extra, vel=96 + int(12 * pressure))
    elif sec.startswith('Lift'):
        floor = bar - 85
        extra = [(0, CR, 80 + floor * 3)]
        if floor >= 8:
            extra += [(s, S, 60 + floor * 4) for s in (13, 14, 15)]
        drum_bar(bar, [0, 4, 8, 12], [4, 12], [4, 12], 'disco', extra=extra, vel=92 + floor)
    elif sec.startswith('Top'):
        if bar in (97, 98):
            drum_bar(bar, [0, 8], [], [], 'waltz3')  # the 3/4 ghost
        else:  # 99-100: the sag, kick on 1 and 3 only
            drum_bar(bar, [0, 8], [], [4, 12], None)
    elif sec.startswith('Outro'):
        if bar <= 118:
            drum_bar(bar, [0, 4, 8, 12], [4, 12], [4, 12], '16ths')
        # 119+: drums out (clicks only)
    # Held: nothing. Projector click handled in Clicks track.

# ---------------------------------------------------------------- BASS
bass = Part('Bass', channel=1, program=38)
def root_midi(c, octave=1):
    return N[CH[c][0]] + 12 * (octave + 1)

for bar in range(1, TOTAL_BARS + 1):
    b0 = (bar - 1) * 4
    sec = sec_of_beat(b0)
    c = chord(b0)
    if c == '-':
        continue
    if sec.startswith('Intro B') or sec.startswith('Intro C'):
        continue  # no bass until bar 13
    r = root_midi(c, 1)
    if r < 36:
        r += 12  # keep E1..D#2 range (MIDI 40..51); A1=45
    if r > 51:
        r -= 12
    if sec.startswith('Verse 1'):
        bass.add(b0, 1.5, r, 96)
        bass.add(b0 + 2.5, 0.5, r + 12, 80)
        c2 = chord(b0 + 2)
        if c2 != c:
            bass.add(b0 + 2, 1.0, root_midi(c2, 1) + (12 if root_midi(c2, 1) < 36 else 0), 92)
    elif sec.startswith('Pre-chorus'):
        # walking quarters: root, 5th, octave, 5th -- the groove locks to the grid
        for k, iv in enumerate([0, 7, 12, 7]):
            cc = chord(b0 + k)
            rr = root_midi(cc, 1) + (12 if root_midi(cc, 1) < 36 else 0)
            bass.add(b0 + k, 0.9, rr + iv, 96 + 4 * k)
    elif sec.startswith('Chorus') or sec.startswith('Final') or sec.startswith('Intro D'):
        # disco octave: R . . O . . R . R . . O . . 5 .
        for s, iv, v in [(0, 0, 104), (3, 12, 86), (6, 0, 92), (8, 0, 100), (11, 12, 86), (14, 7, 84)]:
            cc = chord(b0 + s // 4)
            rr = root_midi(cc, 1) + (12 if root_midi(cc, 1) < 36 else 0)
            if sec.startswith('Final') and bar >= 114:
                break
            bass.add(b0 + s / 4, 0.22, rr + iv, v)
        if sec.startswith('Final') and bar >= 114:
            bass.add(b0, 2.0 if bar < 116 else 4.0, r, 100)
    elif sec.startswith('Verse 2'):
        if bar == 64:
            continue
        for s, iv, v in [(0, 0, 100), (2, 0, 80), (3, 12, 90), (8, 0, 100), (10, 0, 80), (11, 12, 90), (14, 0, 70), (15, 0, 90)]:
            bass.add(b0 + s / 4, 0.22, r + iv, v)
    elif sec.startswith('Lift'):
        floor = bar - 85
        nxt = r + 1
        bass.add(b0, 1.75, r, 100)
        bass.add(b0 + 2, 0.75, r, 90)
        bass.add(b0 + 3, 0.5, r + 12, 84)
        bass.add(b0 + 3.5, 0.5, nxt - 12 if nxt - 12 >= 28 else nxt, 92)  # chromatic approach to the next floor
    elif sec.startswith('Top'):
        bass.add(b0, 4, r, 90)
    elif sec.startswith('Outro'):
        if bar <= 118:
            for s, iv, v in [(0, 0, 100), (3, 12, 84), (8, 0, 96), (11, 12, 80)]:
                bass.add(b0 + s / 4, 0.22, r + iv, v)
        else:  # half time, roots only
            bass.add(b0, 2, r, 92)
            bass.add(b0 + 2, 2, r, 80)
    elif sec == 'Held':
        if bar == 125:
            bass.add(b0, 8, r - 12 if r - 12 >= 28 else r, 96)  # E1 for the whole hold

# ---------------------------------------------------------------- RHODES
rhodes = Part('Rhodes', channel=2, program=4)
for bar in range(1, TOTAL_BARS + 1):
    b0 = (bar - 1) * 4
    sec = sec_of_beat(b0)
    c = chord(b0)
    if c == '-':
        continue
    rh = CH[c][1]
    if sec.startswith('Intro B'):  # one note per beat arpeggio (the chandelier), Lydian over the drone
        arp = [m('E',3), m('G#',3), m('B',3), m('D#',4), m('F#',4), m('D#',4), m('B',3), m('G#',3)]
        for k in range(8):
            rhodes.add(b0 + k / 2, 0.5, arp[k], 78 + (10 if k % 2 == 0 else 0))
    elif sec.startswith('Intro C'):
        for p in rh:
            rhodes.add(b0, 4, p, 72)
    elif sec.startswith('Verse'):
        if bar == 64:  # layer norm: one clean chord alone
            for p in CH['Amaj9'][1]:
                rhodes.add(b0, 4, p, 70)
            continue
        # comping: and-of-2 and 4 (steps 6 and 12), short
        for s in (6, 12):
            cc = chord(b0 + s // 4)
            for p in CH[cc][1]:
                rhodes.add(b0 + s / 4, 0.4, p, 74, swing=SW)
    elif sec.startswith('Pre-chorus'):
        for s in (0, 6, 8, 14):
            cc = chord(b0 + s // 4)
            for p in CH[cc][1]:
                rhodes.add(b0 + s / 4, 0.35, p, 80, swing=SW)
    elif sec.startswith('Chorus') or sec.startswith('Final') or sec.startswith('Intro D'):
        if sec.startswith('Final') and bar >= 114:
            for p in rh:
                rhodes.add(b0, 4, p, 84)
            continue
        for s in (2, 6, 10, 14):  # stabs on the off-8ths (answering the hook)
            cc = chord(b0 + s // 4)
            for p in CH[cc][1]:
                rhodes.add(b0 + s / 4, 0.3, p, 86)
    elif sec.startswith('Lift'):
        for p in rh:
            rhodes.add(b0, 3.5, p, 80 + (bar - 85))
    elif sec.startswith('Top'):
        for p in rh:
            rhodes.add(b0, 4, p, 76)
    elif sec.startswith('Outro'):
        if c == 'A6/9#11':  # the intro arpeggio comes back, slowing with the tempo
            arp = [m('E',3), m('G#',3), m('B',3), m('D#',4), m('F#',4), m('D#',4), m('B',3), m('G#',3)]
            for k in range(8):
                rhodes.add(b0 + k / 2, 0.5, arp[k], 74)
        else:
            for p in rh:
                rhodes.add(b0, 4, p, 78)
    elif sec == 'Held':
        if bar == 125:
            for p in rh:
                rhodes.add(b0, 8, p, 80)

# ---------------------------------------------------------------- PAD (Surge saw)
pad = Part('Pad', channel=3, program=89)
for bar in range(1, TOTAL_BARS + 1):
    b0 = (bar - 1) * 4
    sec = sec_of_beat(b0)
    c = chord(b0)
    if c == '-' or sec.startswith('Intro B') or sec.startswith('Verse 1') or (sec.startswith('Verse 2') and bar == 64):
        continue
    pd = CH[c][2]
    dur = 4
    # follow chord changes inside the bar
    k = 0
    while k < 4:
        cc = chord(b0 + k)
        kk = k
        while kk < 4 and chord(b0 + kk) == cc:
            kk += 1
        v = 70
        if sec.startswith('Chorus') or sec.startswith('Final'):
            v = 84
        if sec.startswith('Lift'):
            v = 72 + (bar - 85) * 2
        if sec.startswith('Top') and bar in (97, 98):
            v = 60  # detuned layer is a separate instance; keep pad soft
        for p in CH[cc][2]:
            pad.add(b0 + k, kk - k, p, v)
        k = kk
    if sec == 'Held' and bar == 126:
        pass

# ---------------------------------------------------------------- MUTED GUITAR (single-note 16ths + chank)
gtr = Part('Muted Guitar', channel=4, program=28)
for bar in range(1, TOTAL_BARS + 1):
    b0 = (bar - 1) * 4
    sec = sec_of_beat(b0)
    c = chord(b0)
    if c == '-' or sec.startswith('Intro') or sec.startswith('Top') or sec == 'Held' or (sec.startswith('Outro') and bar > 118):
        continue
    if sec.startswith('Verse 2') and bar == 64:
        continue
    r = root_midi(c, 3)
    if sec.startswith('Verse'):
        # clipped: muted root 16ths on 1e 2 2a 3e 4 (words breaking)
        for s in (1, 4, 7, 9, 12, 14):
            cc = chord(b0 + s // 4)
            rr = root_midi(cc, 3)
            gtr.add(b0 + s / 4, 0.15, rr + (7 if s in (7, 14) else 0), 72, swing=SW)
    elif sec.startswith('Pre-chorus'):
        for s in range(16):
            cc = chord(b0 + s // 4)
            rr = root_midi(cc, 3)
            gtr.add(b0 + s / 4, 0.12, rr + (12 if s % 4 == 2 else 0), 66 + (14 if s % 4 == 0 else 0), swing=SW)
    elif sec.startswith('Chorus') or sec.startswith('Final') or sec.startswith('Lift') or sec.startswith('Outro'):
        if sec.startswith('Final') and bar >= 113:
            continue
        # chank on the off-8ths (steps 2,6,10,14): 3rd + 5th double stop; muted root on 16ths between
        for s in range(16):
            cc = chord(b0 + s // 4)
            rr = root_midi(cc, 3)
            third = 4 if 'm' not in cc.replace('maj', '') else 3
            if s % 4 == 2:
                gtr.add(b0 + s / 4, 0.2, rr + third, 90)
                gtr.add(b0 + s / 4, 0.2, rr + 7, 90)
            elif s % 2 == 1:
                gtr.add(b0 + s / 4, 0.1, rr, 60, swing=SW)

# ---------------------------------------------------------------- VOCAL MELODY (guide)  singer D2-E4
voc = Part('Vocal Melody (guide)', channel=5, program=53)
voc_alt = Part('Vocal Melody ALT (guide)', channel=5, program=53)
HOOK = [(0, 1.5, m('B',3)), (1.5, 0.5, m('G#',3)), (2, 0.75, m('A',3)), (3, 0.75, m('E',3)), (4, 2, m('F#',3)), (6.5, 0.25, m('F#',3)), (7, 0.25, m('F#',3)), (7.5, 0.5, m('G#',3))]
HOOK_ALT = [(0, 1, m('E',3)), (1, 1, m('B',3)), (2, 0.75, m('A',3)), (3, 1, m('G#',3)), (4, 2, m('F#',3)), (7, 0.5, m('E',3)), (7.5, 0.5, m('F#',3))]
VERSE = [  # four 2-bar phrases (beat offsets within 8 beats)
    [(1.5, 0.25, m('G#',3)), (2, 0.25, m('G#',3)), (2.5, 0.25, m('F#',3)), (3, 0.75, m('E',3))],
    [(4.5, 0.25, m('B',3)), (5, 0.25, m('C#',4)), (5.5, 0.25, m('B',3)), (6, 1.0, m('G#',3))],
    [(0.5, 0.25, m('E',3)), (1, 0.25, m('F#',3)), (1.5, 0.25, m('G#',3)), (2, 1.5, m('B',3))],
    [(4.5, 0.25, m('C#',4)), (5, 0.25, m('B',3)), (5.5, 0.25, m('G#',3)), (6, 0.5, m('E',3)), (7, 0.75, m('E',2))],  # the word splits: octave drop
]
VERSE_ALT = [
    [(1, 0.25, m('E',3)), (1.5, 0.25, m('F#',3)), (2, 0.25, m('G#',3)), (2.5, 0.25, m('B',3)), (3, 0.75, m('C#',4))],
    [(5, 0.25, m('B',3)), (5.5, 0.25, m('G#',3)), (6, 1.0, m('F#',3))],
    [(1, 0.25, m('G#',3)), (1.5, 0.25, m('G#',3)), (2, 0.25, m('A',3)), (2.5, 0.25, m('G#',3)), (3, 0.75, m('E',3))],
    [(5, 0.25, m('E',3)), (5.5, 0.25, m('F#',3)), (6, 0.5, m('G#',3)), (7, 0.75, m('B',2))],
]
def put(part, b0, phrase, vel=96, stacc=None):
    for off, dur, p in phrase:
        part.add(b0 + off, dur if stacc is None else min(dur, stacc), p, vel)

for sec_start, name in section_starts:
    if name.startswith('Intro C'):  # wordless voice: 5-4-3 long (B A G#) then E
        for part in (voc, voc_alt):
            part.add(sec_start, 3, m('B',3), 80); part.add(sec_start + 3, 1, m('A',3), 80)
            part.add(sec_start + 4, 3, m('G#',3), 84); part.add(sec_start + 8, 6, m('E',3), 82); part.add(sec_start + 14, 2, m('F#',3), 78)
    if name.startswith('Verse'):
        for rep in range(2):
            for i, phr in enumerate(VERSE):
                b0 = sec_start + rep * 8 + (i // 2) * 8
                if name.startswith('Verse 2') and bar_of(b0 + (i % 2) * 4) == 64:
                    continue
                put(voc, b0 if i % 2 == 0 else b0, phr, 92 + (8 if name.startswith('Verse 2') else 0))
            for i, phr in enumerate(VERSE_ALT):
                b0 = sec_start + rep * 8 + (i // 2) * 8
                put(voc_alt, b0, phr, 92)
    if name.startswith('Pre-chorus'):
        L = 8 if name.endswith('1') else 4
        for part in (voc, voc_alt):
            if L == 8:
                for k in range(8): part.add(sec_start + k, 0.8, m('B',3), 88)                       # quarters, bars 1-2
                for k in range(16): part.add(sec_start + 8 + k / 2, 0.4, m('B',3), 90)            # 8ths, bars 3-4
                for k in range(0, 32, 3): part.add(sec_start + 16 + k / 4, 0.2, m('B',3), 92)     # 16ths in threes, bars 5-6 (counting)
                for k, p in enumerate([m('A',3), m('B',3), m('C#',4), m('D#',4)]): part.add(sec_start + 24 + k, 1, p, 94)  # bar 7 rising
                part.add(sec_start + 28, 1.5, m('B',3), 96); part.add(sec_start + 29.5, 0.5, m('A',3), 94); part.add(sec_start + 30, 1, m('G#',3), 94)  # 5-4-3 pickup
            else:
                for k in range(8): part.add(sec_start + k / 2, 0.4, m('B',3), 90)
                for k in range(0, 16, 3): part.add(sec_start + 4 + k / 4, 0.2, m('B',3), 92)
                part.add(sec_start + 12, 1.5, m('B',3), 96); part.add(sec_start + 13.5, 0.5, m('A',3), 94); part.add(sec_start + 14, 1, m('G#',3), 94)
    if name.startswith('Chorus') or name.startswith('Final'):
        L = 16 if (name.startswith('Chorus 1') or name.startswith('Final')) else 8
        for rep in range(L // 2):
            b0 = sec_start + rep * 8
            if name.startswith('Final') and rep >= 6:  # bars 113-116: one word per bar
                break
            stacc = 0.3 if name.startswith('Final') else None  # jukebox: word by word
            put(voc, b0, HOOK, 100, stacc)
            put(voc_alt, b0, HOOK_ALT, 100, stacc)
        if name.startswith('Final'):
            for part in (voc, voc_alt):
                part.add(sec_start + 48, 1, m('B',3), 104)   # bar 113 "3"
                part.add(sec_start + 52, 1, m('G#',3), 104)  # bar 114 "2"
                part.add(sec_start + 56, 1, m('A',3), 104)   # bar 115 "1"
                part.add(sec_start + 60, 3, m('E',3), 110)   # bar 116: yes
    if name.startswith('Lift'):
        for floor in range(12):
            b0 = sec_start + floor * 4
            root = 40 + floor  # E2 upward
            for part in (voc, voc_alt):
                part.add(b0, 1, root, 84 + floor * 2); part.add(b0 + 1, 1, root + 2, 86 + floor * 2); part.add(b0 + 2, 1.5, root + 4, 90 + floor * 2)
    if name.startswith('Outro'):
        for part in (voc, voc_alt):
            part.add(sec_start + 16, 16, m('E',3), 70)  # optional held "yes" on E over E7sus4 (bars 121-124)

# ---------------------------------------------------------------- VOCAL CHOP (+12 double, stutters)
chop = Part('Vocal Chop +12 (render from hook)', channel=6, program=54)
for sec_start, name in section_starts:
    if name.startswith('Chorus') or name.startswith('Final'):
        L = 16 if (name.startswith('Chorus 1') or name.startswith('Final')) else 8
        for rep in range(L // 2):
            b0 = sec_start + rep * 8
            if name.startswith('Final') and rep >= 6:
                break
            # stutter the first hook note on 16ths for the first beat, then the tail note chopped
            for k in range(4):
                chop.add(b0 + k / 4, 0.12, m('B',4), 90 - k * 8)
            for k in (18, 20, 22, 23):
                chop.add(b0 + k / 4, 0.12, m('F#',4), 84)
    if name.startswith('Verse 1'):  # call-and-response: recorder cell (1 up a 6th) as "oh / ah" chops
        for bar in range(0, 16, 2):
            b0 = sec_start + bar * 4
            chop.add(b0 + 3, 0.5, m('E',4), 72); chop.add(b0 + 3.5, 0.5, m('C#',5), 72)

# ---------------------------------------------------------------- LEAD SYNTH (5-4-3 pickups, chorus answers)
lead = Part('Lead Synth', channel=7, program=81)
for sec_start, name in section_starts:
    if name.startswith('Pre-chorus'):
        L = 8 if name.endswith('1') else 4
        b0 = sec_start + L * 4 - 1  # last beat before the chorus
        lead.add(b0, 0.33, m('B',4), 100); lead.add(b0 + 0.33, 0.33, m('A',4), 100); lead.add(b0 + 0.66, 0.34, m('G#',4), 104)
    if name.startswith('Chorus') or name.startswith('Final'):
        L = 16 if (name.startswith('Chorus 1') or name.startswith('Final')) else 8
        for rep in range(L // 2):
            b0 = sec_start + rep * 8
            if name.startswith('Final') and rep >= 6:
                break
            # answer: the hook's first three notes an octave up, after the voice (beats 5.5-7)
            lead.add(b0 + 5.5, 0.5, m('B',4), 84); lead.add(b0 + 6, 0.5, m('G#',4), 84); lead.add(b0 + 6.5, 1, m('A',4), 86)
    if name.startswith('Top'):  # the sag: the 5-4-3 slow, detuned (bars 99-100)
        lead.add(sec_start + 8, 2, m('B',4), 80); lead.add(sec_start + 10, 2, m('A',4), 80); lead.add(sec_start + 12, 4, m('G#',4), 84)

# ---------------------------------------------------------------- SITAR (top of each floor) + DEXED TOY PIANO (final chorus mirror)
sitar = Part('Sitar (DecentSampler from T3)', channel=8, program=104)
for sec_start, name in section_starts:
    if name.startswith('Lift'):
        for floor in range(12):
            b0 = sec_start + floor * 4
            top = 76 + floor  # E5 upward
            sitar.add(b0 + 3.0, 0.3, top + 7, 90); sitar.add(b0 + 3.33, 0.3, top + 5, 88); sitar.add(b0 + 3.66, 0.34, top + 4, 92)  # 5-4-3 into the next floor
toy = Part('Toy Piano (Dexed from T3)', channel=10, program=8)
for sec_start, name in section_starts:
    if name.startswith('Final'):
        for rep in (0, 2, 4):
            b0 = sec_start + rep * 8
            for off, dur, p in HOOK[:5]:
                toy.add(b0 + off, dur, p + 24, 64)  # two octaves up, buried far right
        # the Track 3 ending shape, one time, bar 113: B G# A E then F# -> the thing Track 3 bends down to F
        b0 = sec_start + 48
        toy.add(b0, 1.5, m('B',5), 70); toy.add(b0 + 1.5, 0.5, m('G#',5), 70); toy.add(b0 + 2, 1, m('A',5), 70); toy.add(b0 + 3, 1, m('E',5), 70); toy.add(b0 + 4, 3, m('F#',5), 74)

# ---------------------------------------------------------------- MUSIC BOX SEED (Track 1 seed): 3/4 figure in the shadow
mbox = Part('Music Box seed (celesta)', channel=11, program=8)
for sec_start, name in section_starts:
    if name.startswith('Top'):
        for k in range(0, 8):  # dotted-quarter grid over bars 97-98: 3 against 4
            b = sec_start + k * 1.5
            if b >= sec_start + 8:
                break
            mbox.add(b, 1.4, [m('B',5), m('G#',5), m('E',5)][k % 3], 60)
    if name.startswith('Intro A'):  # almost inaudible, under the clicks: the same three notes once
        mbox.add(sec_start + 8, 1.5, m('B',5), 30); mbox.add(sec_start + 9.5, 1.5, m('G#',5), 30); mbox.add(sec_start + 11, 2, m('E',5), 30)

# ---------------------------------------------------------------- CLICKS trigger (key-click sample on a 16th grid)
clicks = Part('Key Clicks trigger (sampler)', channel=12, program=115)
PROJ = 61  # projector click sample on C#4
for bar in range(1, TOTAL_BARS + 1):
    b0 = (bar - 1) * 4
    sec = sec_of_beat(b0)
    dens = 0.0
    if sec.startswith('Intro A'):
        dens = 0.0 if bar <= 2 else 0.45
    elif sec.startswith('Intro B') or sec.startswith('Intro C'):
        dens = 0.75
    elif sec.startswith('Intro D') or sec.startswith('Pre-chorus'):
        dens = 0.35
    elif sec.startswith('Verse 2'):
        dens = 0.3 + 0.4 * (bar - 57) / 15
    elif sec.startswith('Final') and bar >= 109:
        dens = 0.9
    elif sec.startswith('Outro'):
        dens = 1.0 if bar <= 122 else 0.0
    elif sec.startswith('Lift'):
        dens = 0.2
    for s in range(16):
        if random.random() < dens:
            clicks.add(b0 + s / 4, 0.1, 60, 50 + random.randint(0, 40) + (15 if s % 4 == 0 else 0))
    if sec == 'Held' and bar == 126:
        clicks.add(b0, 0.5, PROJ, 110)  # projector click on the downbeat of bar 126

# ---------------------------------------------------------------- write files
parts = [drums, bass, rhodes, pad, gtr, voc, voc_alt, chop, lead, sitar, toy, mbox, clicks]
names = ['01_Drums', '02_Bass', '03_Rhodes', '04_Pad', '05_MutedGuitar', '06_Vocal_Melody_guide', '06b_Vocal_Melody_ALT_guide', '07_Vocal_Chop_plus12',
         '08_Lead_Synth', '09_Sitar_floors', '10_ToyPiano_Dexed_mirror', '11_MusicBox_seed', '12_KeyClicks_trigger']
for p, nm in zip(parts, names):
    mf = MidiFile(ticks_per_beat=TPB)
    mf.tracks.append(tempo_track())
    mf.tracks.append(p.to_track())
    mf.save(os.path.join(OUT, nm + '.mid'))
mf = MidiFile(ticks_per_beat=TPB)
mf.tracks.append(tempo_track())
for p in parts:
    mf.tracks.append(p.to_track())
mf.save(os.path.join(OUT, '00_ALL_PARTS.mid'))
mf = MidiFile(ticks_per_beat=TPB); mf.tracks.append(tempo_track()); mf.save(os.path.join(OUT, '00_TempoMap_Markers.mid'))

# ---------------------------------------------------------------- chord chart + timing text
def mmss(s):
    return "%d:%05.2f" % (int(s // 60), s % 60)
lines = []
lines.append("TRACK 2 CHORD CHART  (E major, 128 BPM; times from bar 1 = 0:00, add the pre-roll length (~24 s) for video time)\n")
for i, (b0, sec) in enumerate(section_starts):
    b1 = section_starts[i + 1][0] if i + 1 < len(section_starts) else TOTAL_BARS * 4
    lines.append("== %s   bars %d-%d   %s - %s" % (sec, bar_of(b0), bar_of(b1 - 1), mmss(beat_to_seconds(b0)), mmss(beat_to_seconds(b1))))
    # run-length chords with beats
    k = b0
    row = []
    while k < b1:
        c = chord(k); kk = k
        while kk < b1 and chord(kk) == c:
            kk += 1
        n = kk - k
        row.append("%s (%s)" % (c, ("%d bars" % (n // 4)) if n % 4 == 0 else ("%g bars" % (n / 4))))
        k = kk
    lines.append("   | " + " | ".join(row) + " |")
lines.append("\nBAR -> TIME (from bar 1):")
for bar in range(1, TOTAL_BARS + 1, 4):
    lines.append("   bar %3d  %s" % (bar, mmss(bar_time(bar))))
lines.append("   end of bar 126 (cut): %s ; + ring 3 s + silence 2 s -> Track 3 at %s (from bar 1)" % (mmss(beat_to_seconds(TOTAL_BARS * 4)), mmss(beat_to_seconds(TOTAL_BARS * 4) + 5)))
lines.append("\nTEMPO MAP (beat index from bar 1, bpm):")
lines.append("   " + ", ".join("%d:%g" % (b, t) for b, t in TEMPO))
open(os.path.join(OUT, 'CHORD_CHART_and_TIMES.txt'), 'w').write("\n".join(lines))
print("\n".join(lines))
print("\nVOICINGS:")
for k, (bs, rh, pd) in CH.items():
    nn = lambda n: ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B'][n % 12] + str(n // 12 - 1)
    print("   %-9s bass %-2s | Rhodes %-28s | Pad %s" % (k, bs, " ".join(nn(x) for x in rh), " ".join(nn(x) for x in pd)))
