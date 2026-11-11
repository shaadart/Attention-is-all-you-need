"""v6 music: writes V6_*.mid next to the session's other MIDI files. Reads the v4 sources, never changes them.

New timeline (71 bars):
  1-44   as before (drums now grow from almost nothing; one beat of air before chorus 1)
  45-50  the lift: all twelve floors, two floors a bar
  51-56  the 13th floor: eight bars of waltz inside six bars of 4; it ends on C7, the dominant of F
  57-62  final chorus, a semitone up (F major), with the Voice and the violin above the hook
  63-66  TARGET, CONFIRMED, 3-2-1, YES (also in F)
  67-71  the drop: drums and crowd gone at once; Dm, Bm7b5, E7sus4; the Voice starts Track 3's hook twice and never finishes it
usage: python3 v6_music.py [session_dir]"""
import sys, os, random, math, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v5lib import *

SES = sys.argv[1] if len(sys.argv) > 1 else "2/Track2_Ardour"
MD = SES + "/interchange/Track2_Ardour/midifiles/"
random.seed(2468)
LIFT = 44 * BAR; T0 = 50 * BAR; FIN = 56 * BAR; TGT = 62 * BAR; REG = 66 * BAR; END = 71 * BAR
TPS = D * 128 / 60
G = 40 * MS
W = lambda w, beat=0.0: T0 + (3 * w + beat) * D           # waltz bar w (0..7)
FL = lambda f, beat=0.0: LIFT + ((f - 1) * 2 + beat) * D  # floor f (1..12), two beats each
DROP20 = 19 * BAR + 3 * D                                # bar 20, beat 4: one beat of air before chorus 1


def loose(b):
    if b < 9: return 0.6
    if b < 17: return 1.0
    if b < 21: return 0.7
    if b < 29: return 1.0
    if b < 37: return 0.8
    if b < 45: return 1.0
    if b < 51: return 0.8 - 0.5 * (b - 45) / 5
    if b < 57: return 1.0
    if b < 63: return 0.3
    if b < 67: return 0.0
    return 0.7


def moved(name, pitched=True, wipe_drop=False):
    """v4 part on the new timeline: old bars 45-58 removed, old 59+ two bars earlier, final chorus up a semitone"""
    out = []
    for s, d, p, v in read_notes(MD + name):
        ob = int((s + G) // BAR) + 1
        if 45 <= ob <= 58: continue
        if ob < 45:
            if DROP20 - G <= s < 20 * BAR - G: continue
            if s < DROP20 and s + d > DROP20: d = DROP20 - s - 0.08 * D
            d = min(d, LIFT - s)
        else:
            if wipe_drop and ob in (69, 70): continue
            s -= 2 * BAR
            if pitched and ob <= 68: p += 1
        out.append([s, d, p, v])
    return out


def late(lo=8, hi=24): return random.uniform(lo, hi) * MS


# ------------------------------------------------------------------ harmony of the 13th floor
FLOOR13 = [
    (41, (57, 60, 64, 71)),      # 0 Fmaj7#11   the hook's B hangs a tritone above the floor
    (40, (55, 59, 60, 64)),      # 1 Cmaj7/E
    (39, (55, 58, 62, 65)),      # 2 Ebmaj9
    (38, (53, 57, 59, 62)),      # 3 Bm7b5/D
    (43, (55, 59, 62, 69)),      # 4 Gadd9      lights on: Track 1's "class is done" G - D - C ...
    (42, (54, 57, 62)),          # 5 D/F#
    (48, (52, 55, 60, 62)),      # 6 Cadd9
    (48, (52, 55, 58, 62)),      # 7 C9         ... but this time C does not fall to B. It is the dominant of F.
]

# ------------------------------------------------------------------ the Voice
# 13th floor: the hook in the minor (B G A E | F), the sigh (B C B), the climb to E.
# Final chorus: E resolves UP to F for the first time, and the Voice stays, above the hook, until TARGET cuts it off.
# The drop: Track 3's own hook (E C# D A), then again, slower, and it stops on D. Track 3's first sound answers it.
VOICE = [  # (tick, beats, pitch, velocity, new breath?)
    (W(0), 3.0, 59, 58, 1), (W(1), 1.0, 55, 62, 0), (W(1, 1), 1.0, 57, 60, 0), (W(1, 2), 1.0, 52, 64, 0), (W(2), 1.8, 53, 62, 0),
    (W(2, 2), 1.0, 57, 72, 1), (W(3), 1.0, 71, 88, 0), (W(3, 1), 1.0, 72, 92, 0), (W(3, 2), 2.0, 71, 90, 0),
    (W(4, 1), 3.0, 74, 102, 0), (W(5, 1), 2.0, 78, 108, 0), (W(6), 2.0, 79, 116, 0), (W(6, 2), 4.0, 76, 110, 0),
    (FIN, 4.0, 77, 104, 0), (FIN + 4 * D, 2.5, 81, 100, 0), (FIN + 6.5 * D, 1.5, 79, 96, 0), (FIN + 8 * D, 2.0, 77, 98, 0), (FIN + 10 * D, 2.0, 72, 94, 0),
    (FIN + 12 * D, 4.0, 78, 104, 0), (FIN + 16 * D, 2.0, 79, 102, 0), (FIN + 18 * D, 2.0, 81, 106, 0), (FIN + 20 * D, 2.0, 79, 102, 0), (FIN + 22 * D, 1.95, 76, 100, 2),
    (REG, 1.5, 64, 56, 1), (REG + 1.5 * D, 0.5, 61, 50, 0), (REG + 2 * D, 1.0, 62, 54, 0), (REG + 3 * D, 3.0, 57, 50, 2),
    (REG + 9 * D, 2.0, 64, 50, 1), (REG + 11 * D, 1.0, 61, 46, 0), (REG + 12 * D, 7.9, 62, 48, 2),
]
voice, bends = [], [(T0 - D, 0.0)]
for i, (s0, ln, p, v, br) in enumerate(VOICE):
    exact = TGT - 3 * D < s0 < TGT                                     # the last note before TARGET ends on the grid
    tired = s0 >= REG
    s = s0 + (0 if exact else random.uniform(14, 34) * MS + (22 * MS if br == 1 else 0) + (30 * MS if tired else 0))
    legato = br != 2 and i + 1 < len(VOICE) and VOICE[i + 1][4] != 1
    d = ln * D + (60 * MS if legato else (-80 * MS if not exact else TGT - s - ln * D))
    if exact: d = TGT - s
    voice.append((s, d, p, v + random.gauss(0, 2)))
    sec = ln * D / TPS * (1.5 if tired else 1.0)
    if br == 1:
        for k in range(9): bends.append((s - 10 * MS + k * 14 * MS, -0.22 * (1 - k / 8) ** 2))
    if sec >= 0.65:
        rate = random.uniform(5.0, 5.7) * (0.8 if tired else 1); depth = random.uniform(0.07, 0.11) * (0.6 if p < 60 else 1.0) * (0.7 if tired else 1)
        t = 0.42; ph = 0.0; span = ln * D / TPS
        while t < span - 0.06:
            bends.append((s + t * TPS, depth * min(1.0, (t - 0.4) / 0.55) * math.sin(ph) + random.gauss(0, 0.004)))
            ph += 2 * math.pi * rate * 0.014; t += 0.014
        bends.append((s + span * TPS, 0.0))
bends.append((END + D, 0.0)); bends.sort(); keep = []
for t, b in bends:
    if not keep or t - keep[-1][0] >= 9 * MS: keep.append((t, b))
write_midi(MD + "V6_16_Voice.mid", voice, keep)

# ------------------------------------------------------------------ the violin: one rising note per floor (as sung), then the Voice's shadow
vln = [(FL(f) - 120 * MS + random.gauss(0, 10) * MS, 2 * D + 160 * MS, 71 + f - 1, 54 + 4 * f) for f in range(1, 13)]
for s0, ln, p, v, br in VOICE:
    if W(3) <= s0 < TGT and ln >= 1.9: vln.append((s0 - 150 * MS + random.gauss(0, 12) * MS, ln * D + 180 * MS, p, max(50, v - 20)))
write_midi(MD + "V6_17_Violin.mid", vln)

# ------------------------------------------------------------------ bass
bass = moved("V3_02_Bass.mid", wipe_drop=True)
for f in range(1, 13):
    r = 40 + f - 1; L = loose(45 + (f - 1) // 2)
    bass.append([FL(f) + late(4, 14) * L, 1.2 * D, r, 92 + f + random.gauss(0, 2)])
    if not 5 <= f <= 8: bass.append([FL(f, 1.5) + late(2, 10) * L, 0.4 * D, r + 12, 78 + f + random.gauss(0, 3)])
for w, (root, _) in enumerate(FLOOR13):
    bass.append([W(w) + late(6, 20), 2.75 * D, root, 58 + 4 * w + random.gauss(0, 2)])
    if w >= 4: bass.append([W(w, 2) + late(4, 14), 0.8 * D, {43: 50, 42: 45, 48: 43}[root] if w < 7 else 36, 72 + 3 * w])
bass.append([REG + late(20, 40), 3.8 * D, 38, 60]); bass.append([REG + 4 * D + late(20, 40), 3.8 * D, 35, 56])     # D, then B: sinking by thirds
write_midi(MD + "V6_02_Bass.mid", bass)

# ------------------------------------------------------------------ Rhodes
rh = moved("V3_03_Rhodes.mid", wipe_drop=True)
for f in (1, 2, 3, 4, 9, 10, 11, 12):
    r = 52 + f - 1; back = late(4, 14); roll = random.uniform(8, 18) * MS
    for i, off in enumerate((4, 7, 9, 14)): rh.append([FL(f) + back + i * roll, 1.85 * D, r + off, 70 + 2 * f + (6 if i == 3 else 0) + random.gauss(0, 3)])
for w, (_, ch) in enumerate(FLOOR13):
    back = late(10, 26); roll = random.uniform(22, 46) * MS
    for i, p in enumerate(ch): rh.append([W(w) + back + i * roll, 2.7 * D - i * roll, p, 44 + 4 * w + (7 if i == len(ch) - 1 else 0) + random.gauss(0, 2.5)])
    if w >= 4:
        for bt in (1, 2):
            b2 = late(6, 18)
            for i, p in enumerate(ch[-2:]): rh.append([W(w, bt) + b2 + i * 9 * MS, 0.55 * D, p, 56 + 4 * w - 6 * (bt == 2) + random.gauss(0, 3)])
for t, ch, v in ((REG, (53, 57, 64), 50), (REG + 4 * D, (57, 59, 62, 65), 44)):            # Dm(add9), Bm7b5
    back = late(30, 60); roll = random.uniform(40, 70) * MS
    for i, p in enumerate(ch): rh.append([t + back + i * roll, 3.7 * D, p, v + 4 * (i == len(ch) - 1) + random.gauss(0, 2)])
write_midi(MD + "V6_03_Rhodes.mid", rh)

# ------------------------------------------------------------------ music box: the wheel tune, twice as fast, then the waltz
P5, M6, P4, M3 = 7, 9, 5, 4
TUNE = {1: [(0, 1.9, P5)], 2: [(0, 1, P5), (1, 1, M6)], 3: [(0, .5, P5), (.5, .5, M6), (1, 1, P5)], 4: [(0, .5, P4), (.5, .5, M3), (1, 1, P4)],
        5: [(0, 1.9, M3)], 6: [(0, 1, M3), (1, 1, P4)], 7: [(0, .5, M3), (.5, .5, P5), (1, .5, M3), (1.5, .5, P4)],
        8: [(0, .5, P5), (.5, .5, M6), (1, .5, P5), (1.5, .5, P4)],
        9: [(i * .25, .22, o) for i, o in enumerate((P5, M6, P5, P4, M3, P4, P5, P4))],
        10: [(i / 3, .3, o) for i, o in enumerate((P5, M6, P5, P4, M3, P4))],                 # threes against the bar
        11: [(i * .25, .22, o) for i, o in enumerate((P5, M6, P5, P4) * 2)],
        12: [(t, .25, M6) for t in (0, .5, .875, 1.125, 1.3125, 1.4375)]}                     # one note, faster and faster, then air
box = moved("V4_14_Music_Box.mid")
for f, notes in TUNE.items():
    for i, (bt, dur, off) in enumerate(notes):
        box.append([FL(f, bt) + random.gauss(0, 4) * loose(45 + (f - 1) // 2) * MS, dur * D, 76 + f - 1 + off, 50 + 5 * f + (6 if bt == int(bt) else 0) + random.gauss(0, 3)])
for w, (a, b) in {1: (79, 83), 2: (79, 82), 3: (77, 81)}.items():
    box.append([W(w, 1) + random.gauss(0, 3) * MS, 0.9 * D, a, 54 + 4 * w + random.gauss(0, 2)]); box.append([W(w, 2) + random.gauss(0, 3) * MS, 0.9 * D, b, 50 + 4 * w + random.gauss(0, 2)])
for w, notes in {4: (79, 83, 86, 83, 86, 91), 5: (78, 81, 86, 81, 86, 90), 6: (76, 79, 84, 79, 84, 88), 7: (76, 79, 82, 86, 82, 88)}.items():
    for i, p in enumerate(notes): box.append([W(w, i * 0.5) + random.gauss(0, 2.5) * MS, 0.45 * D, p, 66 + 4 * (w - 4) + (8 if i % 2 == 0 else 0) + i + random.gauss(0, 2)])
write_midi(MD + "V6_14_Music_Box.mid", box)

# ------------------------------------------------------------------ sitar, toy piano
sit = moved("V4_12_Sitar.mid")
for f in (1, 3, 5, 7, 9, 11):                                          # the 5-4-3 fall, landing on the next floor's third
    nr = 76 + f
    for i, (bt, off) in enumerate(((1.5, 7), (1.75, 5), (2.0, 4))):
        sit.append([FL(f, bt) + random.gauss(0, 4) * MS, (0.22 if i < 2 else 0.8) * D, nr + off, 70 + 2 * f + 6 * i + random.gauss(0, 3)])
for f in (11, 12):
    for k in (1, 3, 5, 7): sit.append([FL(f, k * .25) + random.gauss(0, 3) * MS, D * .2, 76 + f - 1, 54 + 4 * k + 8 * (f - 11)])
t = W(2, 1.5) + late(0, 10)
for i, p in enumerate((82, 81, 79)): sit.append([t + i * 0.25 * D + random.gauss(0, 4) * MS, (0.22 if i < 2 else 1.1) * D, p, 74 + 8 * i])
for i in range(6): sit.append([W(7, i * 0.5) + random.gauss(0, 4) * MS, 0.3 * D, 76, 58 + 8 * i + random.gauss(0, 3)])
toy = moved("V3_13_Toy_Piano.mid")
for i, p in enumerate((80, 81, 83)):                                   # the pickup into chorus 1, alone in the air
    toy.append([DROP20 + i * D / 3 + random.gauss(0, 3) * MS, 0.3 * D, p, 84 + 8 * i]); sit.append([DROP20 + i * D / 3 + late(2, 8), 0.3 * D, p, 80 + 8 * i])
toy.append([W(7) + late(10, 22), 2.6 * D, 82, 74]); toy.append([FIN + late(4, 12), 1.2 * D, 81, 66])     # Bb, the seventh of C, falls to A
write_midi(MD + "V6_12_Sitar.mid", sit); write_midi(MD + "V6_13_Toy_Piano.mid", toy)

# ------------------------------------------------------------------ choir, pad, guitar, chip
def breathe(notes, lo=10, hi=38):
    by = collections.defaultdict(list)
    for n in notes: by[round(n[0] / (D / 8))].append(n)
    out = []
    for _, ch in sorted(by.items()):
        ch.sort(key=lambda n: n[2]); L = max(loose(int(ch[0][0] // BAR) + 1), 0.25)
        for i, (s, d, p, v) in enumerate(ch):
            out.append([s + i * random.uniform(lo, hi) * L * MS, max(d - random.uniform(0, 70) * L * MS, 0.2 * D), p, v + random.gauss(0, 3) + (4 if i == len(ch) - 1 else 0)])
    return out
choir = breathe(moved("08_Robot_Choir.mid"))
for f in (5, 6, 7, 8, 11, 12):
    r = 56 + f - 1
    for i, off in enumerate((0, 4, 7, 9)): choir.append([FL(f) + late(8, 24) + i * 12 * MS, 1.9 * D, r + off, 62 + 3 * f + random.gauss(0, 2)])
for w, ch in {3: (65, 69), 4: (67, 71, 74), 5: (66, 69, 74), 6: (64, 67, 72), 7: (64, 67, 70, 74)}.items():
    for i, p in enumerate(ch): choir.append([W(w) + late(20, 50) + i * 14 * MS, 2.85 * D, p, 44 + 8 * (w - 3) + random.gauss(0, 2)])
write_midi(MD + "V6_08_Robot_Choir.mid", choir)

pad = moved("H_05_Pad.mid", wipe_drop=True)
for f in range(1, 13):
    r = 52 + f - 1
    for i, off in enumerate((0, 4, 7, 9)): pad.append([FL(f) + i * random.uniform(6, 18) * MS, 1.95 * D, r + off, 60 + 3.5 * f + random.gauss(0, 3)])
for w, ch in ((4, (55, 59, 62)), (5, (54, 57, 62)), (6, (55, 60, 64)), (7, (55, 58, 60, 64))):
    for i, p in enumerate(ch): pad.append([W(w) + i * random.uniform(10, 30) * MS, 2.9 * D, p, 62 + 5 * (w - 4) + random.gauss(0, 3)])
write_midi(MD + "V6_05_Pad.mid", pad)

gtr = moved("H_06_Muted_Guitar.mid", wipe_drop=True)
for f in (1, 2, 3, 4, 9, 10, 11, 12):
    r = 52 + f - 1
    for bt in (.5, 1.5):
        t = FL(f, bt) + late(0, 8) * loose(45 + (f - 1) // 2)
        gtr.append([t, 0.2 * D, r + 4, 82 + f + random.gauss(0, 4)]); gtr.append([t + 6 * MS, 0.2 * D, r + 7, 84 + f + random.gauss(0, 4)])
    gtr.append([FL(f, 1) + late(0, 6), 0.1 * D, r, 58 + random.gauss(0, 4)])
for w, (lo, hi) in ((4, (59, 62)), (5, (57, 62)), (6, (55, 60)), (7, (58, 64))):
    for bt in (1, 2):
        t = W(w, bt) + late(2, 12)
        gtr.append([t, 0.2 * D, lo, 70 + 5 * (w - 4) + random.gauss(0, 4)]); gtr.append([t + 7 * MS, 0.2 * D, hi, 72 + 5 * (w - 4) + random.gauss(0, 4)])
write_midi(MD + "V6_06_Guitar.mid", gtr)

chip = moved("04_Chip_Arp.mid", wipe_drop=True)
for f in (1, 2, 3, 4, 9, 10, 11, 12):
    r = 76 + f - 1
    for i in range(8): chip.append([FL(f, i * .25), 0.2 * D, r + (0, 4, 7, 9)[i % 4], 60])
for w, tones in ((6, (84, 88, 91)), (7, (84, 88, 94))):
    for i in range(12): chip.append([W(w, i * 0.25), 0.2 * D, tones[i % 3] + (12 if i % 4 == 3 else 0), 44 + 3 * i + 14 * (w - 6)])
chip.sort(); n16 = collections.Counter()
for n in chip:                                                         # on the grid, but it counts in threes
    b = int(n[0] // BAR) + 1; k = n16[b]; n16[b] += 1
    if not 51 <= b <= 56: n[3] = 52 + (16 if k % 3 == 0 else 0) + 8 * ((n[0] % (2 * BAR)) / (2 * BAR)) + random.gauss(0, 1.5)
write_midi(MD + "V6_04_Chip_Arp.mid", chip)

fx = moved("V3_10_Game_FX.mid", pitched=False)
for f in range(1, 13, 2): fx.append([FL(f), 0.4 * D, 72, 96])
for f in (8, 10, 12): fx.append([FL(f), 0.4 * D, 79, 100])
fx.append([W(7, 2), D, 74, 110])                                       # the level-up into the last chorus
write_midi(MD + "V6_10_Game_FX.mid", fx)
write_midi(MD + "V6_11_Lead_Synth.mid", moved("V3_11_Lead_Synth.mid"))

# ------------------------------------------------------------------ drums: they arrive slowly
K, RIM, SN, HH, PH, OH, TL, TH, CR, RD = 36, 37, 38, 42, 44, 46, 45, 50, 49, 51
ST = D / 4


def pattern(b):
    """written part for NEW bar b: {pitch: {16th step: velocity}}"""
    p = collections.defaultdict(dict)
    def put(pitch, steps, v):
        for s in steps: p[pitch][s] = v
    def hats(v=70, sixteenths=False, opens=()):
        for s in range(0, 16, 1 if sixteenths else 2):
            if s in opens: p[OH][s] = v + 8
            else: p[HH][s] = v + (12 if s % 4 == 0 else 0) - (16 if s % 2 else 0)
    if b < 5: return p
    if b in (5, 6): hats(38 + 4 * (b - 5))
    elif b == 7: hats(46); put(K, (0, 8), 66)
    elif b == 8: hats(50); put(K, (0, 8), 72); p[RIM].update({12: 44, 14: 54})
    elif b < 17:                                             # verse 1: a foot, a stick on the rim, quiet hats
        hats(50 + (b - 9)); put(K, (0, 8), 80); put(RIM, (12,), 62)
        if b >= 11: p[K][10] = 72
        if b >= 13: p[RIM][4] = 56
        if b % 4 == 0: p[K][15] = 66
        if b == 16: p[SN].update({14: 56, 15: 72})
    elif b < 21:                                             # pre: the snare is allowed in
        hats(60 + 2 * (b - 17), opens=(6, 14) if b >= 19 else ()); put(K, (0, 4, 8, 12), 90)
        if b < 19: put(RIM, (4, 12), 66)
        else: put(SN, (4, 12), 86)
        if b == 20:
            p.clear(); hats(64); put(K, (0, 4, 8), 94); p[SN].update({4: 86, 8: 70, 9: 78, 10: 88, 11: 98})
            for q in (HH, OH): [p[q].pop(s, None) for s in (12, 14)]         # beat 4: nobody plays
    elif b < 29:
        if b >= 27: put(K, (0, 8), 84); put(OH, (2, 6, 10, 14), 62)
        else:
            hats(72, opens=(14,) if b % 2 == 0 else ()); put(K, (0, 7, 8) if b % 2 else (0, 8, 11), 102); put(SN, (4, 12), 100)
            if b >= 23: p[SN].update({7: 28} if b % 2 == 0 else {9: 26})
            if b == 21: p[CR][0] = 100
            if b == 26: p[SN].update({14: 80, 15: 94})
    elif b < 37:                                             # verse 2: toms
        if b == 32: return p
        put(K, (0, 3, 8, 11), 102); put(SN, (4, 12), 104)
        g = (b - 29) * 3
        put(TL, (2, 6, 10, 14), 68 + g); p[TH][15] = 64 + g
        if b >= 33: put(HH, range(1, 16, 2), 42 + g); p[SN].update({7: 30, 9: 34})
        if b == 31: p[SN].update({13: 68, 14: 86}); p[K].pop(11, None)
        if b == 34: p[TH][7] = 72; p[TL].pop(6)
        if b == 36: p.clear(); put(K, (0,), 108); p[TH].update({4: 82, 5: 86, 6: 92}); p[TL].update({7: 96, 8: 100, 9: 104, 10: 108, 11: 114})
    elif b < 45:                                             # chorus 2: the whole kit, ghost notes, open hats
        hats(84, opens=(2, 6, 10, 14)); put(K, (0, 7, 8, 14) if b % 2 else (0, 8, 11), 112); put(SN, (4, 12), 114)
        p[SN].update({9: 30} if b % 2 else {7: 28, 15: 26})
        if b in (37, 41): p[CR][0] = 110
        if b == 40: p[SN][14] = 60; p[SN][15] = 44
        if b == 44: p[SN].update({12: 96, 13: 102, 14: 108, 15: 118}); p[TH][10] = 90; p[TL][11] = 94
    elif b < 51:                                             # the lift, two floors a bar
        n = b - 44
        if n <= 2: hats(74 + 4 * n); put(K, (0, 4, 8, 12), 104); put(SN, (4, 12), 104); p[SN][15] = 26 + 6 * n
        elif n <= 4:
            put(K, (0,), 84); put(RIM, (4, 12), 68); hats(46)
            if n == 4: p[K][10] = 62; p[TL].update({12: 70, 13: 78}); p[TH].update({14: 86, 15: 94}); p[RIM].pop(12)
        elif n == 5: hats(84, opens=(2, 6, 10, 14)); put(K, (0, 4, 8, 12), 110); put(SN, (0, 4, 8, 12), 100); p[CR].update({0: 100, 8: 104})
        else:
            put(K, (0, 4, 8, 12), 112); p[CR][0] = 108
            p[SN].update({0: 104, 2: 106, 4: 108, 6: 110, 8: 98, 9: 102, 10: 108, 11: 112, 12: 118, 13: 124})   # ... and the last two sixteenths are air
    elif b < 63:                                             # final chorus: ride and open hats, the biggest the kit gets
        put(OH, (2, 6, 10, 14), 92); put(RD, (0, 4, 8, 12), 88); put(K, (0, 7, 8, 14) if b % 2 else (0, 8, 11), 116); put(SN, (4, 12), 118)
        p[SN].update({9: 32} if b % 2 else {7: 30, 15: 28})
        if b in (57, 61): p[CR][0] = 118
        if b == 60: p[SN][14] = 64; p[K][15] = 96
    elif b == 63: hats(88); put(K, (0, 4, 8, 12), 116); put(SN, (4, 12, 14, 15), 116)
    elif b == 64: put(K, (0,), 120); put(SN, (0,), 120); put(CR, (0,), 120)
    elif b == 65: put(K, (4, 8, 12), 120); put(SN, (4, 8, 12), 120)
    elif b == 66: put(K, (0,), 124); put(SN, (0,), 124); put(CR, (0,), 124)
    return p                                                 # bar 67 on: no drummer


class Walk:
    def __init__(self, step, lim): self.x, self.step, self.lim = 0.0, step, lim
    def __call__(self):
        self.x = max(-self.lim, min(self.lim, self.x * 0.92 + random.gauss(0, self.step))); return self.x
hat_t, hat_v, sn_v, k_v = Walk(1.0, 4.5), Walk(1.6, 6), Walk(1.3, 5), Walk(1.0, 4)


def lay(b):
    if b < 17: return 9
    if b < 21: return 5
    if b < 29: return 4
    if b < 37: return 6
    if b < 45: return 3
    if b < 49: return 5
    if b < 51: return 0 - 2 * (b - 49)                       # he rushes the last floors
    return 3


A = []
for b in range(1, 67):
    if 51 <= b <= 56: continue
    L = loose(b); p = pattern(b); base = (b - 1) * BAR
    two_hands = any(s % 2 for s in p.get(HH, {}))
    loud_sn = {s for s, v in p.get(SN, {}).items() if v > 60}
    fill = sorted(s for s in list(p.get(SN, {})) + list(p.get(TL, {})) + list(p.get(TH, {})) if s >= 8)
    is_fill = b in (16, 20, 26, 31, 36, 44, 48, 50, 63) and len(fill) >= 2
    for pitch, steps in p.items():
        for s, v in steps.items():
            t = base + s * ST; vv = v
            if pitch in (HH, OH, RD):
                if two_hands and s in loud_sn: continue
                if s == 0 and 0 in p.get(CR, {}): continue
                if s == 2 and 0 in p.get(CR, {}): vv -= 10
                t += hat_t() * L * MS + (2.5 * MS * L if s % 4 == 2 else 0)
                vv += hat_v() * max(L, .2) + 3 * math.sin(math.pi * ((b % 2) * 16 + s) / 32)
            elif pitch in (SN, RIM):
                ghost = v < 46
                t += (lay(b) + random.gauss(0, 4 if ghost else 1.5)) * L * MS
                vv += (random.gauss(0, 4) if ghost else sn_v() * max(L, .15) + (3 if s == 12 else 0))
            elif pitch == K:
                t += ((-2 if 21 <= b < 27 or 37 <= b < 45 or 57 <= b < 63 else 0) + random.gauss(0, 1.2)) * L * MS
                vv += k_v() * max(L, .15) + (3 if s == 0 else -2)
            elif pitch == CR: t += 3 * L * MS
            else: t += random.gauss(0, 3) * L * MS; vv += random.gauss(0, 3) * L
            if is_fill and s in fill: t -= 1.3 * fill.index(s) * L * MS
            A.append((t, ST * .8, pitch, vv))
    for s in p.get(OH, {}):
        if s + 2 < 16 and s + 2 not in p.get(HH, {}) and s + 2 not in p.get(OH, {}):
            A.append((base + (s + 2) * ST + random.gauss(0, 3) * L * MS, ST * .5, PH, 38 + random.gauss(0, 4)))
    if is_fill and b in (26, 44, 63) and fill: A.append((base + fill[-1] * ST - 30 * MS, ST * .3, SN, 40))

# the 13th floor: a foot keeping three while the kick keeps four
for w in range(1, 8):
    for bt in (1, 2): A.append((W(w, bt) + random.gauss(0, 5) * MS, ST * .5, PH, 28 + 4 * w + (0 if bt == 1 else -4) + random.gauss(0, 3)))
for beat in (12, 16, 20): A.append((T0 + beat * D + random.gauss(0, 2) * MS, ST, K, 84 + random.gauss(0, 3)))
A.append((W(3, 2) + late(4, 12), ST, RIM, 50))
for w in range(4, 8):
    for bt in range(3): A.append((W(w, bt) + random.gauss(0, 3) * MS, ST, RD, 60 + 5 * (w - 4) + (12 if bt == 0 else 0) + random.gauss(0, 3)))
    if w > 4: A.append((W(w) + random.gauss(0, 2) * MS, ST, K, 72 + 4 * (w - 4)))
    if w < 7: A.append((W(w, 1.75) + late(2, 8), ST * .5, SN, 26 + random.gauss(0, 3))); A.append((W(w, 2) + late(4, 9), ST, SN, 52 + 6 * (w - 4)))
for i, bt in enumerate((0, .5, 1, 1.5, 2, 2.25, 2.5, 2.75)): A.append((W(7, bt) + (6 - 1.4 * i) * MS, ST * .5, SN, 46 + 9.5 * i + random.gauss(0, 2)))
write_midi(MD + "V6_01_Drums_A.mid", A)

B = []                                                                    # crushed parallel kit: kick and snare, from verse 2
for t, d, pitch, v in A:
    b = int((t + 30 * MS) // BAR) + 1
    if pitch in (K, SN) and v > 60 and (29 <= b < 45 or 49 <= b < 51 or 57 <= b < 67) and b != 32: B.append((t - 28 * BAR, d, pitch, v))
write_midi(MD + "V6_01b_Drums_B.mid", B)
print("v6 music written | drums", len(A), "voice", len(voice), "bends", len(keep))
