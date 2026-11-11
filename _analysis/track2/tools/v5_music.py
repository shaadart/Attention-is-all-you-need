"""v5 music: writes V5_*.mid next to the session's other MIDI files. Reads the v4 sources, never changes them.

What it does
  1. Inserts 8 bars after bar 57. Bars 57-65 become "the 13th floor": 12 bars of waltz (3) inside 9 bars of 4.
     Old bar 58 (the sag) is now bar 66, the final chorus starts at bar 67, the song is 81 bars.
  2. Writes the 13th floor for every player (new lead: the Voice; its shadow: a violin).
  3. Re-performs the drums bar by bar as one drummer (hands, lay-back, ghost notes, fills that rush).
  4. Gives the chip arp a 3-against-4 accent and the robot choir staggered breaths.
usage: python3 v5_music.py [session_dir]"""
import sys, os, random, math, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v5lib import *

SES = sys.argv[1] if len(sys.argv) > 1 else "2/Track2_Ardour"
MD = SES + "/interchange/Track2_Ardour/midifiles/"
random.seed(1357)
INS = 8                       # bars inserted
T0 = 56 * BAR                 # bar 57, beat 1: the 13th floor begins
CUT = 57 * BAR                # old bar 58: everything from here moves 8 bars later
SAG = 65 * BAR                # bar 66: the sag (old bar 58)
TPS = D * 128 / 60            # ticks per second at 128
W = lambda w, beat=0.0: T0 + (3 * w + beat) * D      # waltz bar w (0..11), beat 0..3


def loose(b):
    """how free the players are in (new) bar b: 1 = freest, 0 = locked to the grid (the machine)"""
    if 57 <= b <= 65: return 1.0
    if b == 66: return 0.5
    if b > 66: b -= INS
    if b < 9: return 0.6
    if b < 17: return 1.0
    if b < 21: return 0.7
    if b < 29: return 1.0
    if b < 37: return 0.8
    if b < 45: return 1.0
    if b < 57: return 0.8 - 0.6 * (b - 45) / 11
    if b < 59: return 0.5
    if b < 65: return 0.15
    if b < 69: return 0.0
    return 0.6


def moved(name, guard=40 * MS):
    """v4 part with bar 57 emptied, sustains stopped at the top, and bar 58 onward moved 8 bars later"""
    out = []
    for s, d, p, v in read_notes(MD + name):
        if s >= CUT - guard: out.append([s + INS * BAR, d, p, v])
        elif s >= T0 - guard: continue
        else: out.append([s, min(d, T0 - s), p, v])
    return out


def late(lo=8, hi=24): return random.uniform(lo, hi) * MS


# ------------------------------------------------------------------ the 13th floor: harmony
# waltz bar: (bass note, rhodes voicing)   F F E Eb D C# C B | G F# C C  -> B7sus4 (bar 66) -> E (bar 67)
FLOOR13 = [
    (41, (57, 60, 64, 71)),      # 0  Fmaj7#11      the floor that is not there; the hook's B hangs a tritone above it
    (41, None),                  # 1
    (40, (55, 59, 60, 64)),      # 2  Cmaj7/E
    (39, (55, 58, 62, 65)),      # 3  Ebmaj9        the b2 of E in the tune, Track 3's last note of the cell
    (38, (53, 57, 59, 62)),      # 4  Bm7b5/D
    (37, (52, 57, 61, 64)),      # 5  A/C#          Track 3's key, for one bar
    (36, (52, 55, 58, 60)),      # 6  C7 = German sixth of E minor: Bb wants B
    (35, (52, 55, 59)),          # 7  Em/B          Track 1's unstable chord
    (43, (55, 59, 62, 69)),      # 8  Gadd9         lights on: Track 1's "class is done" G - D - C ...
    (42, (54, 57, 62)),          # 9  D/F#
    (48, (52, 55, 60, 62)),      # 10 Cadd9
    (48, (52, 55, 60, 66)),      # 11 C(#11)        ... - B: the trapdoor, one bar later
]

# ------------------------------------------------------------------ the Voice (new lead) and its shadow
# The hook cell 5-3-4-1 | b2 in E minor (B G A E | F: Track 1's and Track 3's form of it), then the shape the user
# sang (5 6 5 4 3 4, here with the minor sixth), then Track 1's bright G-D-C climbed to a held E:
# E is the 3rd of C, the 4th of B7sus4 and the root of the final chorus. The tune holds; the floor moves.
VOICE = [  # (waltz bar, beat, length in beats, pitch, velocity, new breath?)
    (0, 0, 3.0, 59, 58, 1), (1, 0, 2.0, 55, 62, 0), (1, 2, 1.0, 57, 60, 0), (2, 0, 3.0, 52, 66, 0), (3, 0, 1.8, 53, 60, 0),
    (3, 2, 1.0, 57, 70, 1), (4, 0, 1.0, 71, 86, 0), (4, 1, 1.0, 72, 90, 0), (4, 2, 1.0, 71, 84, 0), (5, 0, 3.0, 69, 80, 0),
    (6, 0, 2.0, 67, 84, 0), (6, 2, 1.0, 69, 90, 0), (7, 0, 2.6, 71, 96, 0),
    (8, 0, 1.0, 71, 98, 1), (8, 1, 3.0, 74, 104, 0), (9, 1, 2.0, 78, 110, 0), (10, 0, 2.0, 79, 118, 0), (10, 2, 8.4, 76, 112, 0),
]
voice, bends = [], [(T0 - D, 0.0)]
for i, (w, bt, ln, p, v, breath) in enumerate(VOICE):
    lag = random.uniform(14, 34) * MS + (22 * MS if breath else 0)
    s = W(w, bt) + lag
    nxt = VOICE[i + 1] if i + 1 < len(VOICE) else None
    legato = nxt is not None and not nxt[5]
    d = ln * D + (60 * MS if legato else -80 * MS)            # overlap = glide (Helm legato), gap = breath
    voice.append((s, d, p, v + random.gauss(0, 2)))
    sec = ln * D / TPS
    if breath:                                               # scoop into the phrase from a quarter-tone below
        for k in range(9): bends.append((s - 10 * MS + k * 14 * MS, -0.22 * (1 - k / 8) ** 2))
    if sec >= 0.65:                                          # vibrato arrives late, deepens, never quite regular
        last = nxt is None
        rate = random.uniform(5.0, 5.7); depth = random.uniform(0.07, 0.11) * (1.7 if last else 1.0) * (0.6 if p < 60 else 1.0)
        t = 0.42 if not last else 0.6; ph = 0.0
        while t < sec - 0.06:
            grow = min(1.0, (t - 0.4) / (0.55 if not last else 2.6))
            if last and t > sec - 1.6: rate = max(3.4, rate - 0.03)   # the last note tires as the tempo sags
            bends.append((s + t * TPS, depth * grow * math.sin(ph) + random.gauss(0, 0.004)))
            ph += 2 * math.pi * rate * 0.014; t += 0.014
        bends.append((s + sec * TPS, 0.0))
bends.append((SAG + 5 * D, 0.0))
bends.sort(); keep = []
for t, b in bends:                                           # Ardour thins bend points that sit on top of each other
    if not keep or t - keep[-1][0] >= 9 * MS: keep.append((t, b))
write_midi(MD + "V5_16_Voice.mid", voice, keep)

SHADOW = [(4, 0, 3.0, 71, 62), (5, 0, 3.0, 69, 60), (6, 0, 3.0, 67, 64), (7, 0, 2.6, 71, 72),
          (8, 1, 3.0, 74, 84), (9, 1, 2.0, 78, 92), (10, 0, 2.0, 79, 100), (10, 2, 7.6, 76, 96)]
write_midi(MD + "V5_17_Violin.mid", [(W(w, bt) - 150 * MS + random.gauss(0, 12) * MS, ln * D + 200 * MS, p, v) for w, bt, ln, p, v in SHADOW])

# ------------------------------------------------------------------ bass: the floor falls a semitone a bar
bass = moved("V3_02_Bass.mid")
for w, (root, _) in enumerate(FLOOR13):
    if w == 1: continue
    ln = 5.8 if w == 0 else 2.75
    bass.append([W(w) + late(6, 20), ln * D, root, 58 + 3 * w + random.gauss(0, 2)])
    if w >= 8:                                               # the waltz gets its feet: a pickup on beat 3
        fifth = {43: 50, 42: 45, 48: 43}[root]
        bass.append([W(w, 2) + late(4, 14), 0.8 * D, fifth if w < 11 else 48, 70 + 2 * w])
write_midi(MD + "V5_02_Bass.mid", bass)

# ------------------------------------------------------------------ Rhodes: one rolled chord per waltz bar, then pah-pah
rh = moved("V3_03_Rhodes.mid")
for w, (_, ch) in enumerate(FLOOR13):
    if not ch: continue
    back = late(10, 26); roll = random.uniform(22, 46) * MS
    ln = 5.6 if w == 0 else 2.7
    for i, p in enumerate(ch):
        rh.append([W(w) + back + i * roll, ln * D - i * roll, p, 44 + 2.5 * w + (7 if i == len(ch) - 1 else 0) + random.gauss(0, 2.5)])
    if w >= 8:
        for bt in (1, 2):
            b2 = late(6, 18)
            for i, p in enumerate(ch[-2:]): rh.append([W(w, bt) + b2 + i * 9 * MS, 0.55 * D, p, 50 + 3 * w - 6 * (bt == 2) + random.gauss(0, 3)])
write_midi(MD + "V5_03_Rhodes.mid", rh)

# ------------------------------------------------------------------ music box: now the accompanist (it led the lift)
box = moved("V4_14_Music_Box.mid")
PAH = {2: (79, 83), 3: (79, 82), 4: (77, 81), 5: (76, 85), 6: (76, 79), 7: (76, 83)}
for w, (a, b) in PAH.items():
    box.append([W(w, 1) + random.gauss(0, 3) * MS, 0.9 * D, a, 52 + 3 * w + random.gauss(0, 2)])
    box.append([W(w, 2) + random.gauss(0, 3) * MS, 0.9 * D, b, 48 + 3 * w + random.gauss(0, 2)])
RUN = {8: (79, 83, 86, 83, 86, 91), 9: (78, 81, 86, 81, 86, 90), 10: (76, 79, 84, 79, 84, 88), 11: (76, 79, 84, 90, 88, 91)}
for w, notes in RUN.items():
    for i, p in enumerate(notes):
        box.append([W(w, i * 0.5) + random.gauss(0, 2.5) * MS, 0.45 * D, p, 66 + 4 * (w - 8) + (8 if i % 2 == 0 else 0) + i + random.gauss(0, 2)])
write_midi(MD + "V5_14_Music_Box.mid", box)

# ------------------------------------------------------------------ sitar answers; toy piano says Track 3's hook at pitch
sit = moved("V4_12_Sitar.mid")
for w, fall in ((3, (82, 81, 79)), (7, (83, 81, 79))):       # the 5-4-3 fall, in the minor
    t = W(w, 1.5) + late(0, 10)
    for i, p in enumerate(fall): sit.append([t + i * 0.25 * D + random.gauss(0, 4) * MS, (0.22 if i < 2 else 1.1) * D, p, 74 + 8 * i + random.gauss(0, 3)])
for i in range(6):                                           # floor 13's last bar: it strums the note the Voice is holding
    sit.append([W(11, i * 0.5) + random.gauss(0, 4) * MS, 0.3 * D, 76, 58 + 8 * i + random.gauss(0, 3)])
write_midi(MD + "V5_12_Sitar.mid", sit)

toy = moved("V3_13_Toy_Piano.mid")
for bt, ln, p, v in ((0, 1.0, 88, 70), (1.0, 0.5, 85, 60), (1.5, 0.75, 86, 66), (2.25, 0.75, 81, 62)):   # E C# D A over A/C#
    toy.append([W(5, bt) + late(4, 16), ln * D, p, v + random.gauss(0, 3)])
toy.append([W(6) + late(10, 22), 2.4 * D, 82, 72])           # | Bb: the augmented sixth over C7 ...
toy.append([W(7) + late(10, 22), 1.2 * D, 83, 58])           # ... opens outward to B
write_midi(MD + "V5_13_Toy_Piano.mid", toy)

# ------------------------------------------------------------------ choir: comes in under the Voice, breathing
def breathe(notes, lo=10, hi=38):
    by = collections.defaultdict(list)
    for n in notes: by[round(n[0] / (D / 8))].append(n)
    out = []
    for _, ch in sorted(by.items()):
        ch.sort(key=lambda n: n[2]); b = int(ch[0][0] // BAR) + 1; L = max(loose(b), 0.25)
        for i, (s, d, p, v) in enumerate(ch):
            out.append([s + i * random.uniform(lo, hi) * L * MS, d - random.uniform(0, 70) * L * MS, p, v + random.gauss(0, 3) + (4 if i == len(ch) - 1 else 0)])
    return out
choir = breathe(moved("08_Robot_Choir.mid"))
CH13 = {4: (65, 69), 5: (64, 69), 6: (64, 67), 7: (64, 67, 71), 8: (67, 71, 74), 9: (66, 69, 74), 10: (64, 67, 72), 11: (64, 67, 72, 78)}
for w, ch in CH13.items():
    for i, p in enumerate(ch):
        choir.append([W(w) + late(20, 50) + i * 14 * MS, 2.85 * D, p, 40 + 6 * (w - 4) + random.gauss(0, 2)])
write_midi(MD + "V5_08_Robot_Choir.mid", choir)

# ------------------------------------------------------------------ pad, guitar, chip: only when the lights come on
pad = moved("H_05_Pad.mid")
for w, ch in ((8, (55, 59, 62)), (9, (54, 57, 62)), (10, (55, 60, 64)), (11, (55, 60, 64, 66))):
    for i, p in enumerate(ch): pad.append([W(w) + i * random.uniform(10, 30) * MS, 2.9 * D, p, 62 + 5 * (w - 8) + random.gauss(0, 3)])
write_midi(MD + "V5_05_Pad.mid", pad)

gtr = moved("H_06_Muted_Guitar.mid")
for w, (lo, hi) in ((8, (59, 62)), (9, (57, 62)), (10, (55, 60)), (11, (55, 60))):
    for bt in (1, 2):                                        # oom (bass) - chank - chank
        t = W(w, bt) + late(2, 12)
        gtr.append([t, 0.2 * D, lo, 70 + 5 * (w - 8) + random.gauss(0, 4)]); gtr.append([t + 7 * MS, 0.2 * D, hi, 72 + 5 * (w - 8) + random.gauss(0, 4)])
write_midi(MD + "V5_06_Muted_Guitar.mid", gtr)

chip = moved("04_Chip_Arp.mid")
n16 = collections.Counter()
for n in chip:                                               # the machine stays on the grid, but it counts in threes
    b = int(n[0] // BAR) + 1; k = n16[b]; n16[b] += 1
    two_bar = ((n[0] % (2 * BAR)) / (2 * BAR))
    n[3] = 52 + (16 if k % 3 == 0 else 0) + 8 * two_bar + random.gauss(0, 1.5)
for w, tones in ((10, (84, 88, 91)), (11, (84, 88, 90))):    # the arcade wakes up two bars before the trapdoor
    for i in range(12):
        chip.append([W(w, i * 0.25), 0.2 * D, tones[i % 3] + (12 if i % 4 == 3 else 0), 44 + 3 * i + 14 * (w - 10)])
write_midi(MD + "V5_04_Chip_Arp.mid", chip)

for src, dst in (("V3_10_Game_FX.mid", "V5_10_Game_FX.mid"), ("V3_11_Lead_Synth.mid", "V5_11_Lead_Synth.mid")):
    write_midi(MD + dst, moved(src))

# ------------------------------------------------------------------ drums: one drummer, bar by bar
K, RIM, SN, HH, PH, OH, TL, TH, CR, RD = 36, 37, 38, 42, 44, 46, 45, 50, 49, 51
ST = D / 4


def pattern(b):
    """the written part for OLD bar b: {pitch: {16th step: velocity}}"""
    p = collections.defaultdict(dict)
    def put(pitch, steps, v):
        for s in steps: p[pitch][s] = v
    def hats(v=70, sixteenths=False, opens=()):
        for s in range(0, 16, 1 if sixteenths else 2):
            if s in opens: p[OH][s] = v + 8
            else: p[HH][s] = v + (12 if s % 4 == 0 else 0) - (16 if s % 2 else 0)
    if b < 5: return p
    if b in (5, 6): hats(44 + 5 * (b - 5))
    elif b == 7: hats(56); put(K, (0, 8), 82)
    elif b == 8: hats(62); put(K, (0, 4, 8, 12), 92); p[SN].update({12: 56, 13: 68, 14: 84, 15: 100})
    elif b < 17:                                             # verse 1: tight, dry, eighth-note hats that never open
        hats(66); put(K, (0, 8, 10), 96); put(SN, (4, 12), 98)
        if b % 4 == 0: p[K][15] = 78
        if b % 4 == 2: p[K].pop(10); p[K][11] = 88           # the kick answers the bass a sixteenth later
        if b == 12: p[OH][14] = 70; p[HH].pop(14)
        if b == 16: p[SN].update({14: 78, 15: 96})
    elif b < 21:                                             # pre: four on the floor, hats start to open
        hats(72, opens=(2, 6, 10, 14) if b >= 19 else ()); put(K, (0, 4, 8, 12), 100); put(SN, (4, 12), 100)
        if b == 20: p[SN].update({8: 66, 10: 82, 12: 98, 13: 108}); p[HH].pop(14, None); p[OH].pop(14, None)
    elif b < 29:
        if b >= 27: put(K, (0, 8), 88); put(OH, (2, 6, 10, 14), 66)
        else:
            hats(80, opens=(14,) if b % 2 == 0 else ()); put(K, (0, 7, 8) if b % 2 else (0, 8, 11), 108); put(SN, (4, 12), 110)
            p[SN].update({7: 30} if b % 2 == 0 else {9: 28, 15: 24})
            if b == 21: p[CR][0] = 106
            if b == 24: p[SN][13] = 40; p[K][14] = 92
            if b == 26: p[SN].update({14: 84, 15: 98})
    elif b < 37:                                             # verse 2: toms instead of hats
        if b == 32: return p
        put(K, (0, 3, 8, 11), 102); put(SN, (4, 12), 104)
        g = (b - 29) * 3
        put(TL, (2, 6, 10, 14), 68 + g); p[TH][15] = 64 + g
        if b >= 33: put(HH, range(1, 16, 2), 42 + g); p[SN].update({7: 30, 9: 34})
        if b == 31: p[SN].update({13: 68, 14: 86}); p[K].pop(11, None)
        if b == 34: p[TH][7] = 72; p[TL].pop(6)
        if b == 36: p.clear(); put(K, (0,), 108); p[TH].update({4: 82, 5: 86, 6: 92}); p[TL].update({7: 96, 8: 100, 9: 104, 10: 108, 11: 114})
    elif b < 45:                                             # chorus 2
        hats(84, opens=(2, 6, 10, 14)); put(K, (0, 7, 8, 14) if b % 2 else (0, 8, 11), 112); put(SN, (4, 12), 114)
        p[SN].update({9: 30} if b % 2 else {7: 28, 15: 26})
        if b in (37, 41): p[CR][0] = 110
        if b == 40: p[SN][14] = 60; p[SN][15] = 44
        if b == 44: p[SN].update({12: 96, 13: 102, 14: 108, 15: 118}); p[TH][10] = 90; p[TL][11] = 94
    elif b < 57:
        f = b - 44
        if 5 <= f <= 8: put(K, (0,), 82); put(RIM, (4, 12), 68); hats(46); p[K].update({10: 60} if f in (6, 8) else {})
        elif f < 5: hats(72 + 3 * f); put(K, (0, 4, 8, 12), 104); put(SN, (4, 12), 104); p[SN].update({15: 26 + 4 * f})
        else:
            hats(80 + 2 * (f - 8), opens=(2, 6, 10, 14)); put(K, (0, 4, 8, 12), 110); put(SN, (0, 4, 8, 12), 94 + 5 * (f - 8)); p[CR][0] = 94 + 5 * (f - 8)
            if f == 12:
                for s in range(8, 16): p[SN][s] = 82 + 5 * (s - 8)
    elif b == 58: put(K, (0, 8), 96); p[CR][0] = 100; p[SN].update({s: 50 + 8 * (s - 8) for s in range(8, 16, 2)}); p[TL].update({13: 88, 15: 102})
    elif b < 65:
        hats(88, opens=(2, 6, 10, 14)); put(K, (0, 7, 8, 14) if b % 2 else (0, 8, 11), 116); put(SN, (4, 12), 118)
        p[SN].update({9: 32} if b % 2 else {7: 30, 15: 28})
        if b in (59, 63): p[CR][0] = 118
    elif b == 65: hats(88); put(K, (0, 4, 8, 12), 116); put(SN, (4, 12, 14, 15), 116)
    elif b == 66: put(K, (0,), 120); put(SN, (0,), 120); put(CR, (0,), 120)
    elif b == 67: put(K, (4, 8, 12), 120); put(SN, (4, 8, 12), 120)
    elif b == 68: put(K, (0,), 124); put(SN, (0,), 124); put(CR, (0,), 124)
    elif b == 69: hats(68); put(K, (0, 8), 88); put(SN, (4,), 78)
    return p


class Walk:                                                  # a limb drifts; it does not jitter
    def __init__(self, step, lim): self.x, self.step, self.lim = 0.0, step, lim
    def __call__(self):
        self.x = max(-self.lim, min(self.lim, self.x * 0.92 + random.gauss(0, self.step))); return self.x
hat_t, hat_v, sn_v, k_v = Walk(1.0, 4.5), Walk(1.6, 6), Walk(1.3, 5), Walk(1.0, 4)


def lay(ob):                                                 # where the snare sits against the grid, in ms
    if ob < 17: return 8
    if ob < 21: return 5
    if ob < 29: return 4
    if ob < 37: return 6
    if ob < 45: return 3
    if ob < 49: return 4
    if ob < 53: return 9
    if ob < 57: return 1 - (ob - 53)                         # floors 9-12: he starts to rush
    return 3


A = []
for nb in range(1, 78):
    if 57 <= nb <= 65: continue
    ob = nb if nb < 57 else nb - INS
    L = loose(nb); p = pattern(ob); base = (nb - 1) * BAR
    two_hands = any(s % 2 for s in p.get(HH, {}))
    loud_sn = {s for s, v in p.get(SN, {}).items() if v > 60}
    fill = sorted(s for s in list(p.get(SN, {})) + list(p.get(TL, {})) + list(p.get(TH, {})) if s >= 8)
    is_fill = ob in (8, 16, 20, 26, 31, 36, 44, 56, 58, 65) and len(fill) >= 2
    for pitch, steps in p.items():
        for s, v in steps.items():
            t = base + s * ST; vv = v
            if pitch in (HH, OH):
                if two_hands and s in loud_sn: continue                  # the hat hand is on the snare
                if s == 0 and 0 in p.get(CR, {}): continue                # ... or on the crash
                if s == 2 and 0 in p.get(CR, {}): vv -= 10                # and comes back a little late
                t += hat_t() * L * MS + (2.5 * MS * L if s % 4 == 2 else 0)
                vv += hat_v() * max(L, .2) + 3 * math.sin(math.pi * ((nb % 2) * 16 + s) / 32)
            elif pitch in (SN, RIM):
                ghost = v < 46
                t += (lay(ob) + random.gauss(0, 4 if ghost else 1.5)) * L * MS
                vv += (random.gauss(0, 4) if ghost else sn_v() * max(L, .15) + (3 if s == 12 else 0))
            elif pitch == K:
                t += ((-2 if 21 <= ob < 27 or 37 <= ob < 45 or ob >= 59 else 0) + random.gauss(0, 1.2)) * L * MS
                vv += k_v() * max(L, .15) + (3 if s == 0 else -2)
            elif pitch == CR: t += 3 * L * MS
            else: t += random.gauss(0, 3) * L * MS; vv += random.gauss(0, 3) * L
            if is_fill and s in fill: t -= 1.3 * fill.index(s) * L * MS   # fills run downhill
            A.append((t, ST * .8, pitch, vv))
    for s in p.get(OH, {}):                                               # the foot closes what the hand opened
        if s + 2 < 16 and s + 2 not in p.get(HH, {}) and s + 2 not in p.get(OH, {}):
            A.append((base + (s + 2) * ST + random.gauss(0, 3) * L * MS, ST * .5, PH, 38 + random.gauss(0, 4)))
    if is_fill and ob in (26, 44, 65) and fill:                           # a flam on the last stroke
        A.append((base + fill[-1] * ST - 30 * MS, ST * .3, SN, 40))

# the 13th floor: a foot keeping three while the kick keeps four; they meet every twelve beats
for w in range(1, 12):
    for bt in (1, 2): A.append((W(w, bt) + random.gauss(0, 5) * MS, ST * .5, PH, 26 + 3 * w + (0 if bt == 1 else -4) + random.gauss(0, 3)))
for beat in range(12, 36, 4): A.append((T0 + beat * D + random.gauss(0, 2) * MS, ST, K, (60 if beat < 24 else 86) + random.gauss(0, 3)))
for w in (5, 7): A.append((W(w, 2) + late(4, 12), ST, RIM, 48 + random.gauss(0, 4)))
for w in range(8, 12):
    for bt in range(3): A.append((W(w, bt) + random.gauss(0, 3) * MS, ST, RD, 60 + 5 * (w - 8) + (12 if bt == 0 else 0) + random.gauss(0, 3)))
    if w > 8: A.append((W(w) + random.gauss(0, 2) * MS, ST, K, 72 + 4 * (w - 8)))          # ... and now it keeps three as well
    if w < 11: A.append((W(w, 1.75) + late(2, 8), ST * .5, SN, 26 + random.gauss(0, 3))); A.append((W(w, 2) + late(4, 9), ST, SN, 52 + 6 * (w - 8)))
roll = [0, .5, 1, 1.5, 2, 2.25, 2.5, 2.75]
for i, bt in enumerate(roll): A.append((W(11, bt) + (6 - 1.4 * i) * MS, ST * .5, SN, 46 + 9.5 * i + random.gauss(0, 2)))
write_midi(MD + "V5_01_Drums_A.mid", A)

B = []                                                                    # the crushed parallel kit: kick and snare only
for t, d, pitch, v in A:
    nb = int((t + 30 * MS) // BAR) + 1
    if pitch in (K, SN) and v > 60 and (29 <= nb < 45 or 53 <= nb < 57 or 66 <= nb < 77) and nb != 32:
        B.append((t - 28 * BAR, d, pitch, v))
write_midi(MD + "V5_01b_Drums_B.mid", B)
print("v5 music written to", MD, "| drums", len(A), "voice", len(voice), "bend points", len(keep))
