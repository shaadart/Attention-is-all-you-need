"""v8 music: the drums re-voiced so they are warm, the drummer's farewell, the flute.
Reads the V7/V6 MIDI files as the user last saved them, writes V8_*.mid next to them. No existing file is changed.

  drums    same written part and same human timing engine as v7. What changed is the TOUCH: measured on this kit, a hat
           or a cymbal hit at the same velocity is as loud as the kick and the snare and sits at 5-7 kHz, and the half-open
           hat sizzles for 850 ms. So: hats live in the kit's third sample layer (soft, 2 kHz), the half-open hat is rare and
           quiet, the ride tip (the warm cymbal of this kit) carries the choruses, no ride bell, soft crashes, a soft rim.
  61-62    the farewell. He leaves by the door he came in (bars 5-8 backwards): snare becomes rim, the kick thins,
           the hats fade, the foot closes the hat on beat 3 of bar 62, beat 4 is air. Nothing is played from bar 63 on.
  flute    seven notes (bars 53-55): F, F sharp into the light, then Track 3's hook complete (5-3-4-1 in G), ending on
           the G the Voice is rising to. At the end of the song the Voice tries that hook alone and cannot finish it.
usage: python3 v8_music.py [session_dir]"""
import sys, os, random, math, collections, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v5lib import *

SES = sys.argv[1] if len(sys.argv) > 1 else "2/Track2_Ardour"
MD = SES + "/interchange/Track2_Ardour/midifiles/"
random.seed(8081)
T0 = 50 * BAR; TGT = 62 * BAR                               # bar 51 (Lights Out), bar 63 (TARGET)
ST = D / 4
W = lambda w, beat=0.0: T0 + (3 * w + beat) * D           # waltz bar w (0..7)
def late(lo=8, hi=24): return random.uniform(lo, hi) * MS

# ------------------------------------------------------------------ every part that is not rewritten: a byte copy under a V8 name
KEEP = ("V7_02_Bass", "V7_03_Rhodes", "V7_04_Chip_Arp", "V6_05_Pad", "V6_06_Guitar", "V6_08_Robot_Choir", "V7_17_Violin", "V6_10_Game_FX",
        "V6_11_Lead_Synth", "V6_12_Sitar", "V6_13_Toy_Piano", "V6_14_Music_Box", "V6_16_Voice")
for n in KEEP: shutil.copyfile(MD + n + ".mid", MD + "V8_" + n[3:] + ".mid")

# ------------------------------------------------------------------ flute: beats after bar 51
FL = ((10.0, 1.45, 77, 52), (11.5, 0.5, 78, 60), (12.0, 0.95, 79, 70), (13.0, 1.9, 86, 74), (15.0, 0.95, 83, 68), (16.0, 1.9, 84, 72), (18.0, 2.6, 79, 64))
write_midi(MD + "V8_18_Flute.mid", [(T0 + b * D + late(6, 20), d * D, p, v + random.gauss(0, 2)) for b, d, p, v in FL])

# ------------------------------------------------------------------ drums
K, STK, RIM, SN, SE, FT, HH, FE, PH, T1, SO, OP, CR, RD = 36, 35, 37, 38, 40, 41, 42, 43, 44, 45, 46, 48, 49, 51
KIT = {K, RIM, SN, SE, FT, HH, FE, PH, T1, SO, OP, CR, RD}   # no choke samples (50, 52, 58), no bell (53), no stick click


def touch(pitch, v):
    """how hard each surface is struck. Layer tops of the kit: 26 / 52 / 77 / 102 / 127."""
    if pitch == HH: return min(76, 44 + (v - 38) * 0.5)               # third layer: 2 kHz, not 7
    if pitch in (SO, OP): return min(54, 36 + (v - 60) * 0.4)         # a half-open hat only breathes
    if pitch == PH: return min(v, 48)
    if pitch == CR: return max(60, min(80, 64 + (v - 100) * 0.6))
    if pitch == RD: return max(50, min(84, v - 10))
    if pitch == RIM: return min(62, 42 + (v - 44) * 0.45)
    if pitch in (SN, SE): return v if v < 50 else min(102, 62 + (v - 62) * 0.7)   # ghosts stay where they are heard
    if pitch == K: return min(104, 60 + (v - 60) * 0.75)
    return min(100, 60 + (v - 60) * 0.8)                              # toms


def loose(b):                                                # how human the bar is; 0 = the machine's grid
    if b < 9: return 0.6
    if b < 17: return 1.0
    if b < 21: return 0.7
    if b < 29: return 1.0
    if b < 37: return 0.8
    if b < 45: return 1.0
    if b < 51: return 0.8 - 0.5 * (b - 45) / 5
    if b < 61: return 0.5
    return 0.9                                               # the farewell is a person


def lay(b):                                                  # where the backbeat sits behind the click, ms
    if b < 17: return 9
    if b < 21: return 5
    if b < 29: return 4
    if b < 37: return 6
    if b < 45: return 3
    if b < 49: return 5
    if b < 51: return 0 - 2 * (b - 49)                       # he rushes the last floors
    return 4 if b < 61 else 10


def pattern(b):
    """the written part for bar b: {pitch: {16th step: velocity}} (velocities as written in v7; touch() sets the weight)"""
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
        hats(60 + 2 * (b - 17), opens=(14,) if b == 19 else ()); put(K, (0, 4, 8, 12), 90)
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
    elif b < 45:                                             # chorus 2: the whole kit, ghost notes; the hat opens once every two bars
        hats(84, opens=(14,) if b % 2 == 0 else ()); put(K, (0, 7, 8, 14) if b % 2 else (0, 8, 11), 112); put(SN, (4, 12), 114)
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
        elif n == 5: hats(84); put(K, (0, 4, 8, 12), 110); put(SN, (0, 4, 8, 12), 100); p[CR][0] = 100
        else:
            put(K, (0, 4, 8, 12), 112); p[CR][0] = 108
            p[SN].update({0: 104, 2: 106, 4: 108, 6: 110, 8: 98, 9: 102, 10: 108, 11: 112, 12: 118, 13: 124})   # ... and the last two sixteenths are air
    elif b < 61:                                             # final chorus: the ride tip, eighths; the foot keeps two and four
        for s in range(0, 16, 2): p[RD][s] = 92 if s % 4 == 0 else 76
        put(PH, (4, 12), 44); put(K, (0, 7, 8, 14) if b % 2 else (0, 8, 11), 116); put(SN, (4, 12), 118)
        p[SN].update({9: 47, 15: 39} if b % 2 else {7: 45, 10: 37, 15: 47})
        if b == 57: p[CR][0] = 118
        if b == 60: p[SN][14] = 64; p[K][15] = 96; [p[RD].pop(s) for s in (12, 14)]; put(HH, (12, 14), 74)   # the hand comes back to the hat
    elif b == 61: hats(66); put(K, (0, 8), 84); put(RIM, (4, 12), 66)       # the farewell: the snare is a rim again (verse 1)
    elif b == 62:                                                           # ... the kick once, the hats fade, the foot closes the hat. Beat 4 is air.
        p[K][0] = 70; p[HH].update({0: 70, 2: 58, 4: 46, 6: 38}); p[PH][8] = 36
    return p


class Walk:                                                  # slow drift, never white noise
    def __init__(self, step, lim): self.x, self.step, self.lim = 0.0, step, lim
    def __call__(self):
        self.x = max(-self.lim, min(self.lim, self.x * 0.92 + random.gauss(0, self.step))); return self.x
body, hat_t, hat_v, sn_v, k_v = Walk(0.8, 5.0), Walk(0.8, 3.5), Walk(1.6, 6), Walk(1.3, 5), Walk(1.0, 4)
FILLS = (16, 20, 26, 31, 36, 44, 48, 50)

A = []; last = {}; landed = False
def hit(t, pitch, v, d=ST * .8):
    v = max(6, min(127, touch(pitch, v)))
    if round(v) == last.get(pitch): v += random.choice((-2, 2))   # the same sample is never fired twice at the same level
    last[pitch] = round(v); A.append((t, d, pitch, v))

for b in range(1, 63):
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
            t = base + s * ST + clock[s] * L * MS; vv = v + arc * L; pp = pitch
            if s == 0 and landed: t += 7 * L * MS            # after a fill the arm has to travel: the downbeat is a little late
            if pitch in (HH, SO, OP, RD):
                if two_hands and s in loud_sn: continue      # the hand is on the snare
                if s == 0 and 0 in p.get(CR, {}): continue
                if s == 2 and 0 in p.get(CR, {}): vv -= 10
                t += (hat_t() + (2.5 if s % 4 == 2 else 0) + (1.5 if s % 2 else 0)) * L * MS
                vv += hat_v() * max(L, .2) + 3 * math.sin(math.pi * ((b % 2) * 16 + s) / 32)
                if random.random() < .03 * L: vv -= 14       # a stroke that did not quite land
            elif pitch in (SN, RIM):
                ghost = v < 50
                t += (lay(b) + (5 + random.gauss(0, 4) if ghost else random.gauss(0, 1.5))) * L * MS
                vv = (v + random.gauss(0, 3)) if ghost else vv + sn_v() * max(L, .15) + (3 if s == 12 else 0)
                if pitch == SN and ghost and random.random() < .5: pp = SE             # ghosts wander between centre and edge
                if is_fill and s in fill and fill.index(s) % 2: vv -= 5 * L            # the weaker hand
            elif pitch == K:
                t += ((-2 if 21 <= b < 27 or 37 <= b < 45 or 57 <= b < 61 else 0) + random.gauss(0, 1.2)) * L * MS
                vv += k_v() * max(L, .15) + (3 if s == 0 else -2)
                if s + 1 in steps or s + 2 in steps and s % 4: vv -= 8 * L             # a double: the first stroke is the lighter one
            elif pitch == CR: t += 3 * L * MS
            elif pitch == PH: t += random.gauss(0, 3) * L * MS
            else:
                t += random.gauss(0, 3) * L * MS; vv += random.gauss(0, 3) * L
                if is_fill and s in fill and fill.index(s) % 2: vv -= 5 * L
            if is_fill and s in fill: t -= 1.3 * fill.index(s) * L * MS                # fills rush
            hit(t, pp, vv, ST * .5 if pitch == PH else ST * .8)
    for s in list(p.get(SO, {})) + list(p.get(OP, {})):      # the foot closes what the hand opened
        if s + 2 < 16 and not any(s + 2 in p.get(q, {}) for q in (HH, SO, OP)):
            hit(base + (s + 2) * ST + random.gauss(0, 3) * L * MS, PH, 38 + random.gauss(0, 4), ST * .5)
    if is_fill and b in (26, 36, 44, 50):                    # a flam on the last note of the big fills
        hit(base + fill[-1] * ST - 30 * MS, SE if b != 36 else FE, 46 + random.gauss(0, 3), ST * .3)
    if (37 <= b < 45 or 57 <= b < 61) and b % 4 == 2:        # a drag into the second backbeat
        for ms, v in ((58, 34), (31, 42)): hit(base + 12 * ST + (lay(b) - ms + random.gauss(0, 3)) * L * MS, SE, v + random.gauss(0, 2), ST * .3)
    landed = is_fill

# bars 51-56, as in v7. Lights out: four beats of nobody, then a resting heart (two beats apart, lub-dub) under a foot keeping three.
for q in (4, 6, 8, 10):
    t = T0 + q * D + random.gauss(0, 9) * MS
    hit(t, K, 58 + random.gauss(0, 2.5), ST); hit(t + (0.56 + random.gauss(0, .02)) * D, K, 42 + random.gauss(0, 2.5), ST)
for w in range(2, 8):
    for bt in (1, 2): hit(W(w, bt) + random.gauss(0, 5) * MS, PH, 28 + 4 * w + (0 if bt == 1 else -4) + random.gauss(0, 3), ST * .5)
for beat in (12, 16, 20): hit(T0 + beat * D + random.gauss(0, 2) * MS, K, 84 + random.gauss(0, 3), ST)   # lights on: the kick keeps four
hit(W(3, 2) + late(4, 12), RIM, 50, ST)
for w in range(4, 8):
    for bt in range(3): hit(W(w, bt) + random.gauss(0, 3) * MS, RD, 70 + 5 * (w - 4) + (12 if bt == 0 else 0) + random.gauss(0, 3), ST)
    if w > 4: hit(W(w) + random.gauss(0, 2) * MS, K, 72 + 4 * (w - 4), ST)
    if w < 7: hit(W(w, 1.75) + late(2, 8), SE, 34 + random.gauss(0, 3), ST * .5); hit(W(w, 2) + late(4, 9), SN, 52 + 6 * (w - 4), ST)
for i, bt in enumerate((0, .5, 1, 1.5, 2, 2.25, 2.5, 2.75)):
    hit(W(7, bt) + (6 - 1.4 * i) * MS, SN if i % 2 == 0 else SE, 46 + 9.5 * i - (4 if i % 2 else 0) + random.gauss(0, 2), ST * .5)

A.sort()
LAST = 61 * BAR + 2.5 * D                                    # bar 62, the middle of beat 3: nothing sounds after the foot
assert all(n[2] in KIT for n in A) and max(n[0] + n[1] for n in A) < LAST, "a drum after the farewell, or a note outside the kit"
write_midi(MD + "V8_01_Drums_A.mid", A)

B = []                                                       # crushed parallel kit: kick and snare, verse 2 to bar 60; it leaves before he does
for t, d, pitch, v in A:
    b = int((t + 30 * MS) // BAR) + 1
    if pitch in (K, SN) and v > 60 and (29 <= b < 45 or 49 <= b < 51 or 57 <= b < 61) and b != 32: B.append((t - 28 * BAR, d, pitch, v))
assert max(t + d for t, d, _, _ in B) + 28 * BAR < 60 * BAR
write_midi(MD + "V8_01b_Drums_B.mid", B)

layer = collections.Counter(sum(round(v) > top for top in (26, 52, 77, 102)) for _, _, _, v in A)
cym = [v for _, _, p, v in A if p in (HH, SO, OP, RD, CR)]
print("v8 music written | drums", len(A), "| by sample layer (soft to hard)", [layer[i] for i in range(5)],
      "| loudest cymbal velocity %d" % max(cym), "| last drum at bar %.2f" % (max(n[0] for n in A) / BAR + 1), "| flute notes", len(FL))
