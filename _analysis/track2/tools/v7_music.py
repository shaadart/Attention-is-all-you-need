"""v7 music: the drums re-performed on the kit's real note map, the Lights Out passage (bars 51-53), the drummer's last bar.
Reads V6_*.mid, writes V7_*.mid next to them. No existing file is changed.

  drums    v6 sent "high tom" to note 50, which on this kit is a choked crash; toms are now 45 (rack) and 41 (floor).
           One body clock shared by all limbs, hands of unequal strength, ghosts on centre and edge, flams, drags,
           fills that rush and land late, velocities spread over the kit's five sample layers.
  bar 51   the band holds its breath: the Voice enters alone, the floor (F) arrives two beats late, a tritone under it.
  51-53    twelve lights go out one by one (twelve pitch classes, each a tone of the chord under it); the violin's
           thirteenth rising note; the kick is a resting heartbeat (half of 128 is about 62 a minute).
  bar 66   YES is the last hit. The stick is dropped and bounces to rest; one rim click on beat 4, the sound and the beat
           of his first backbeat (bar 8); no drums after that.
usage: python3 v7_music.py [session_dir]"""
import sys, os, random, math, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v5lib import *

SES = sys.argv[1] if len(sys.argv) > 1 else "2/Track2_Ardour"
MD = SES + "/interchange/Track2_Ardour/midifiles/"
random.seed(7071)
LIFT = 44 * BAR; T0 = 50 * BAR; FIN = 56 * BAR; TGT = 62 * BAR; REG = 66 * BAR
TPS = D * 128 / 60
ST = D / 4
W = lambda w, beat=0.0: T0 + (3 * w + beat) * D           # waltz bar w (0..7)
def late(lo=8, hi=24): return random.uniform(lo, hi) * MS
def v6(name): return [list(n) for n in read_notes(MD + name)]
def in_w0(s): return W(0) - 40 * MS <= s < W(1) - 40 * MS

# ------------------------------------------------------------------ bar 51: the breath. The floor arrives late.
bass = v6("V6_02_Bass.mid")
for n in bass:
    if in_w0(n[0]): n[0] = W(0, 2) + late(10, 24); n[1] = 0.95 * D; n[3] = 50
write_midi(MD + "V7_02_Bass.mid", bass)

rh = v6("V6_03_Rhodes.mid"); t = W(0, 1.5) + late(6, 16)
for n in sorted((n for n in rh if in_w0(n[0])), key=lambda n: n[2]):
    n[0] = t; n[1] = W(1) - 0.06 * D - t; n[3] = max(30, n[3] - 6); t += random.uniform(70, 110) * MS
write_midi(MD + "V7_03_Rhodes.mid", rh)

# ------------------------------------------------------------------ violin: the 13th rising note threads the silence, then falls to the #11 of Eb
vln = v6("V6_17_Violin.mid")
for n in vln:
    if n[2] == 82 and LIFT < n[0] < T0: n[1] = T0 - 0.15 * D - n[0]
a = T0 - 0.3 * D + late(0, 10)
vln += [[a, W(2) + 0.12 * D - a, 83, 56], [W(2) - 0.04 * D + late(0, 12), 3.0 * D, 81, 47]]
write_midi(MD + "V7_17_Violin.mid", vln)

# ------------------------------------------------------------------ the lights: twelve notes, twelve pitch classes, on the machine's grid, each one sagging as it dies
ROW = (88, 81, 83, 79, 90, 84, 82, 87, 80, 86, 77, 85)      # E A B | G F# C | Bb Eb Ab | D F C#  over Fmaj7#11, Cmaj7/E, Ebmaj9, Bm7b5/D
STEPS = (3, 6, 10, 13, 18, 21, 26, 31, 34, 36, 41, 46)      # sixteenths after bar 51; never a pattern
assert len({p % 12 for p in ROW}) == 12
chip = v6("V6_04_Chip_Arp.mid"); cb = [(T0 - D, 0.0)]
for i, (p, st) in enumerate(zip(ROW, STEPS)):
    s = T0 + st * ST; ln = min(0.6, ((STEPS + (99,))[i + 1] - st) / 4 - 0.1) * D; chip.append([s, ln, p, 66 - 3.2 * i])
    cb.append((s - 6 * MS, 0.0))
    for k in range(9): cb.append((s + (0.4 + 0.6 * k / 8) * ln, -(k / 8) ** 2))    # the second half of each note falls two semitones
cb.append((W(4) - D, 0.0))
write_midi(MD + "V7_04_Chip_Arp.mid", chip, cb)

# ------------------------------------------------------------------ drums
K, STK, RIM, SN, SE, FT, HH, FE, PH, T1, SO, OP, CR, RD, RB = 36, 35, 37, 38, 40, 41, 42, 43, 44, 45, 46, 48, 49, 51, 53
KIT = set(range(35, 62)) - {50, 52, 58}                      # no choke samples are ever played


def loose(b):                                                # how human the bar is; 0 = the machine's grid
    if b < 9: return 0.6
    if b < 17: return 1.0
    if b < 21: return 0.7
    if b < 29: return 1.0
    if b < 37: return 0.8
    if b < 45: return 1.0
    if b < 51: return 0.8 - 0.5 * (b - 45) / 5
    if b < 63: return 0.35
    return 0.0


def lay(b):                                                  # where the backbeat sits behind the click, ms
    if b < 17: return 9
    if b < 21: return 5
    if b < 29: return 4
    if b < 37: return 6
    if b < 45: return 3
    if b < 49: return 5
    if b < 51: return 0 - 2 * (b - 49)                       # he rushes the last floors
    return 3


def pattern(b):
    """the written part for bar b: {pitch: {16th step: velocity}}"""
    p = collections.defaultdict(dict)
    def put(pitch, steps, v):
        for s in steps: p[pitch][s] = v
    def hats(v=70, sixteenths=False, opens=()):
        for s in range(0, 16, 1 if sixteenths else 2):
            if s in opens: p[SO][s] = v + 8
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
            for q in (HH, SO): [p[q].pop(s, None) for s in (12, 14)]         # beat 4: nobody plays
    elif b < 29:                                             # chorus 1: full backbeat, few ghosts
        if b >= 27: put(K, (0, 8), 84); put(SO, (2, 6, 10, 14), 62)
        else:
            hats(72, opens=(14,) if b % 2 == 0 else ()); put(K, (0, 7, 8) if b % 2 else (0, 8, 11), 102); put(SN, (4, 12), 100)
            if b >= 23: p[SN].update({7: 38} if b % 2 == 0 else {9: 36})
            if b == 21: p[CR][0] = 100
            if b == 26: p[SN].update({14: 80, 15: 94})
    elif b < 37:                                             # verse 2: the floor tom, centre and edge
        if b == 32: return p
        put(K, (0, 3, 8, 11), 102); put(SN, (4, 12), 104)
        g = (b - 29) * 3
        put(FT, (2, 10), 70 + g); put(FE, (6, 14), 62 + g); p[T1][15] = 64 + g
        if b >= 33: put(HH, range(1, 16, 2), 42 + g); p[SN].update({7: 40, 9: 46})
        if b == 31: p[SN].update({13: 68, 14: 86}); p[K].pop(11, None)
        if b == 34: p[T1][7] = 72; p[FE].pop(6)
        if b == 36: p.clear(); put(K, (0,), 108); p[T1].update({4: 82, 5: 86, 6: 92}); p[FT].update({7: 96, 8: 100, 9: 104, 10: 108, 11: 114})
    elif b < 45:                                             # chorus 2: the whole kit, ghost notes, open hats
        hats(84, opens=(2, 6, 10, 14)); put(K, (0, 7, 8, 14) if b % 2 else (0, 8, 11), 112); put(SN, (4, 12), 114)
        p[SN].update({9: 45, 15: 37} if b % 2 else {7: 43, 10: 35, 15: 45})
        if b in (37, 41): p[CR][0] = 110
        if b == 40: p[SN][14] = 60; p[SN][15] = 44
        if b == 44: p[SN].update({12: 96, 13: 102, 14: 108, 15: 118}); p[T1][10] = 90; p[FT][11] = 94
    elif b < 51:                                             # the lift, two floors a bar
        n = b - 44
        if n <= 2: hats(74 + 4 * n); put(K, (0, 4, 8, 12), 104); put(SN, (4, 12), 104); p[SN][15] = 38 + 5 * n
        elif n <= 4:
            put(K, (0,), 84); put(RIM, (4, 12), 68); hats(46)
            if n == 4: p[K][10] = 62; p[FT].update({12: 70, 13: 78}); p[T1].update({14: 86, 15: 94}); p[RIM].pop(12)
        elif n == 5: hats(84, opens=(2, 6, 10, 14)); put(K, (0, 4, 8, 12), 110); put(SN, (0, 4, 8, 12), 100); p[CR].update({0: 100, 8: 104})
        else:
            put(K, (0, 4, 8, 12), 112); p[CR][0] = 108
            p[SN].update({0: 104, 2: 106, 4: 108, 6: 110, 8: 98, 9: 102, 10: 108, 11: 112, 12: 118, 13: 124})   # ... and the last two sixteenths are air
    elif b < 63:                                             # final chorus: the ride, the biggest the kit gets
        put(SO, (2, 6, 10), 92); p[OP if b % 2 == 0 else SO][14] = 94
        put(RB if b >= 61 else RD, (0, 4, 8, 12), 88); put(K, (0, 7, 8, 14) if b % 2 else (0, 8, 11), 116); put(SN, (4, 12), 118)
        p[SN].update({9: 47, 15: 39} if b % 2 else {7: 45, 10: 37, 15: 47})
        if b in (57, 61): p[CR][0] = 118
        if b == 60: p[SN][14] = 64; p[K][15] = 96
    elif b == 63: hats(88); put(K, (0, 4, 8, 12), 116); put(SN, (4, 12, 14, 15), 116)      # TARGET: his hands, the machine's clock
    elif b == 64: put(K, (0,), 120); put(SN, (0,), 120); put(CR, (0,), 120)
    elif b == 65: put(K, (4, 8, 12), 120); put(SN, (4, 8, 12), 120)
    elif b == 66: put(K, (0,), 124); put(SN, (0,), 124); put(CR, (0,), 124)                 # YES
    return p


class Walk:                                                  # slow drift, never white noise
    def __init__(self, step, lim): self.x, self.step, self.lim = 0.0, step, lim
    def __call__(self):
        self.x = max(-self.lim, min(self.lim, self.x * 0.92 + random.gauss(0, self.step))); return self.x
body, hat_t, hat_v, sn_v, k_v = Walk(0.8, 5.0), Walk(0.8, 3.5), Walk(1.6, 6), Walk(1.3, 5), Walk(1.0, 4)
FILLS = (16, 20, 26, 31, 36, 44, 48, 50)

A = []; last = {}; landed = False
def hit(t, pitch, v, d=ST * .8):
    v = max(6, min(127, v))
    if round(v) == last.get(pitch): v += random.choice((-2, 2))   # the same sample is never fired twice at the same level
    last[pitch] = round(v); A.append((t, d, pitch, v))

for b in range(1, 67):
    if 51 <= b <= 56: continue
    L = loose(b); p = pattern(b); base = (b - 1) * BAR
    clock = [body() for _ in range(16)]                      # one clock for every limb: hits on the same step move together
    two_hands = any(s % 2 for s in p.get(HH, {}))
    loud_sn = {s for s, v in p.get(SN, {}).items() if v > 60}
    fill = sorted(s for q in (SN, FT, FE, T1) for s, v in p.get(q, {}).items() if s >= 8 and v > 50)
    is_fill = b in FILLS and len(fill) >= 2
    arc = 2.5 * math.sin(math.pi * ((b - 1) % 4) / 4)        # a four-bar breath in every limb
    for pitch, steps in p.items():
        for s, v in sorted(steps.items()):
            t = base + s * ST + clock[s] * L * MS; vv = v + arc * L
            if s == 0 and landed: t += 7 * L * MS            # after a fill the arm has to travel: the downbeat is a little late
            if pitch in (HH, SO, OP, RD, RB):
                if two_hands and s in loud_sn: continue      # the hand is on the snare
                if s == 0 and 0 in p.get(CR, {}): continue
                if s == 2 and 0 in p.get(CR, {}): vv -= 10
                t += (hat_t() + (2.5 if s % 4 == 2 else 0) + (1.5 if s % 2 else 0)) * L * MS
                vv += hat_v() * max(L, .2) + 3 * math.sin(math.pi * ((b % 2) * 16 + s) / 32)
                if random.random() < .03 * L: vv -= 14       # a stroke that did not quite land
                if pitch == HH and vv > 96 and random.random() < .15 * L: pitch = SO   # a loud hat is never fully shut
            elif pitch in (SN, RIM):
                ghost = v < 50                               # ghosts sit in the second sample layer: the kit drops about 25 dB by velocity 30
                t += (lay(b) + (5 + random.gauss(0, 4) if ghost else random.gauss(0, 1.5))) * L * MS
                vv = (v + random.gauss(0, 3)) if ghost else vv + sn_v() * max(L, .15) + (3 if s == 12 else 0)
                if pitch == SN and ghost and random.random() < .5: pitch = SE          # ghosts wander between centre and edge
                if is_fill and s in fill and fill.index(s) % 2: vv -= 5 * L            # the weaker hand
            elif pitch == K:
                t += ((-2 if 21 <= b < 27 or 37 <= b < 45 or 57 <= b < 63 else 0) + random.gauss(0, 1.2)) * L * MS
                vv += k_v() * max(L, .15) + (3 if s == 0 else -2)
                if s + 1 in steps or s + 2 in steps and s % 4: vv -= 8 * L             # a double: the first stroke is the lighter one
            elif pitch == CR: t += 3 * L * MS
            else:
                t += random.gauss(0, 3) * L * MS; vv += random.gauss(0, 3) * L
                if is_fill and s in fill and fill.index(s) % 2: vv -= 5 * L
            if is_fill and s in fill: t -= 1.3 * fill.index(s) * L * MS                # fills rush
            hit(t, pitch, vv)
    for s in list(p.get(SO, {})) + list(p.get(OP, {})):      # the foot closes what the hand opened
        if s + 2 < 16 and not any(s + 2 in p.get(q, {}) for q in (HH, SO, OP)):
            hit(base + (s + 2) * ST + random.gauss(0, 3) * L * MS, PH, 38 + random.gauss(0, 4), ST * .5)
    if is_fill and b in (26, 36, 44, 50):                    # a flam on the last note of the big fills
        hit(base + fill[-1] * ST - 30 * MS, SE if b != 36 else FE, 46 + random.gauss(0, 3), ST * .3)
    if (37 <= b < 45 or 57 <= b < 63) and b % 4 == 2:        # a drag into the second backbeat
        for ms, v in ((58, 34), (31, 42)): hit(base + 12 * ST + (lay(b) - ms + random.gauss(0, 3)) * L * MS, SE, v + random.gauss(0, 2), ST * .3)
    landed = is_fill

# bars 51-56. Lights out: four beats of nobody, then a resting heart (two beats apart, lub-dub) under a foot keeping three.
for q in (4, 6, 8, 10):
    t = T0 + q * D + random.gauss(0, 9) * MS
    hit(t, K, 58 + random.gauss(0, 2.5), ST); hit(t + (0.56 + random.gauss(0, .02)) * D, K, 42 + random.gauss(0, 2.5), ST)
for w in range(2, 8):
    for bt in (1, 2): hit(W(w, bt) + random.gauss(0, 5) * MS, PH, 28 + 4 * w + (0 if bt == 1 else -4) + random.gauss(0, 3), ST * .5)
for beat in (12, 16, 20): hit(T0 + beat * D + random.gauss(0, 2) * MS, K, 84 + random.gauss(0, 3), ST)   # lights on: the kick keeps four
hit(W(3, 2) + late(4, 12), RIM, 50, ST)
for w in range(4, 8):
    for bt in range(3): hit(W(w, bt) + random.gauss(0, 3) * MS, RD, 60 + 5 * (w - 4) + (12 if bt == 0 else 0) + random.gauss(0, 3), ST)
    if w > 4: hit(W(w) + random.gauss(0, 2) * MS, K, 72 + 4 * (w - 4), ST)
    if w < 7: hit(W(w, 1.75) + late(2, 8), SE, 34 + random.gauss(0, 3), ST * .5); hit(W(w, 2) + late(4, 9), SN, 52 + 6 * (w - 4), ST)
for i, bt in enumerate((0, .5, 1, 1.5, 2, 2.25, 2.5, 2.75)):
    hit(W(7, bt) + (6 - 1.4 * i) * MS, SN if i % 2 == 0 else SE, 46 + 9.5 * i - (4 if i % 2 else 0) + random.gauss(0, 2), ST * .5)

# bar 66, after YES: the stick is let go. A dropped stick bounces like a ball: each gap and each hit is 0.74 of the one before.
t = 65 * BAR + 1.05 * D + late(0, 12); v = 62.0; gap = 0.24 * TPS; n_bounce = 0
while v > 9:
    hit(t, SN if v > 20 else SE, v, ST * .3); t += gap; gap *= 0.74; v *= 0.74; n_bounce += 1
hit(65 * BAR + 3 * D + 20 * MS, RIM, 84, ST * .5)            # one rim click on beat 4: the same sound, on the same beat, as his first backbeat in bar 8

A.sort()
assert all(n[2] in KIT for n in A) and max(n[0] + n[1] for n in A) < REG, "a drum after YES, or a note outside the kit"
write_midi(MD + "V7_01_Drums_A.mid", A)

B = []                                                       # crushed parallel kit: kick and snare, from verse 2; it does not hear the stick fall
for t, d, pitch, v in A:
    b = int((t + 30 * MS) // BAR) + 1
    if pitch in (K, SN) and v > 60 and (29 <= b < 45 or 49 <= b < 51 or 57 <= b < 67) and b != 32 and t < 65 * BAR + D: B.append((t - 28 * BAR, d, pitch, v))
write_midi(MD + "V7_01b_Drums_B.mid", B)

layer = collections.Counter(sum(round(v) > top for top in (26, 52, 77, 102)) for _, _, _, v in A)
print("v7 music written | drums", len(A), "| by sample layer (soft to hard)", [layer[i] for i in range(5)],
      "| stick bounces", n_bounce, "| last drum at bar %.2f" % (max(n[0] for n in A) / BAR + 1))
