"""v3: band drums (no claps), rebuilt intro, lead shares the melody with toy piano and sitar.
Reads the 'human' snapshot + H_*.mid, writes V3_*.mid and AIAYN_Track2_v3.ardour. Nothing else is modified."""
import sys, os, random, collections, xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util
SES = "2/Track2_Ardour"; MD = SES + "/interchange/Track2_Ardour/midifiles"
D = 19200; BAR = 4 * D; ST = D // 4; MS = D / 468.75
random.seed(128)
sys.path.insert(0, "_analysis/track1/tools"); from smf import read
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "humanize_snapshot.py")).read()
ns = {}; exec(src[src.index("def loose"):src.index("def load")], {"D": D, "os": os, "struct": __import__("struct"), "MD": MD}, ns)
loose, write = ns["loose"], ns["write"]
def load(n): return [[s, d, p, v] for s, d, p, v, ch in read(os.path.join(MD, n))[1]]
bar_of = lambda s: int(s // BAR) + 1
K, RIM, SN, HH, OH, TL, TH, CR = 36, 37, 38, 42, 46, 45, 50, 49

# ---------- drums: one drummer, written bar by bar
def bar_pat(b):
    """returns {pitch: {step: velocity}}"""
    p = collections.defaultdict(dict)
    def put(pitch, steps, v):
        for s in steps: p[pitch][s] = v
    def hats(v=70, sixteenths=False, opens=()):
        for s in range(0, 16, 1 if sixteenths else 2):
            if s in opens: p[OH][s] = v + 8
            else: p[HH][s] = v + (14 if s % 4 == 0 else 0) - (16 if s % 2 else 0)
    if b < 5: return p
    if b in (5, 6): hats(46 + 4 * (b - 5))
    elif b == 7: hats(56); put(K, (0, 8), 84)
    elif b == 8: hats(62); put(K, (0, 4, 8, 12), 92); put(SN, (12, 13, 14, 15), 0); p[SN].update({12: 58, 13: 70, 14: 84, 15: 100})
    elif b < 17:                                           # verse 1: tight, dry, straight
        hats(66); put(K, (0, 8, 10), 96); put(SN, (4, 12), 98)
        if b % 4 == 0: p[K][15] = 80
        if b == 16: p[SN].update({14: 80, 15: 96})
    elif b < 21:                                           # pre: the floor arrives
        hats(72, opens=(2, 6, 10, 14) if b >= 19 else ()); put(K, (0, 4, 8, 12), 100); put(SN, (4, 12), 100)
        if b == 20: p[SN].update({8: 70, 10: 84, 12: 98, 13: 108}); p[HH].pop(14, None); p[OH].pop(14, None)   # beat 4 "and": air
    elif b < 29:
        if b >= 27: put(K, (0, 8), 90); put(OH, (2, 6, 10, 14), 70)            # softmax: the room empties
        else:
            hats(80, opens=(14,) if b % 2 == 0 else ()); put(K, (0, 7, 8) if b % 2 else (0, 8, 11), 108); put(SN, (4, 12), 110)
            p[SN].update({7: 34} if b % 2 == 0 else {9: 30}); p[SN][4] = p[SN][12] = 110
            if b == 21: p[CR][0] = 108
            if b == 26: p[SN].update({14: 84, 15: 98})
    elif b < 37:                                           # verse 2: toms instead of hats, pressure
        if b == 32: return p
        put(K, (0, 3, 8, 11), 102); put(SN, (4, 12), 104)
        g = (b - 29) * 3
        put(TL, (2, 6, 10, 14), 70 + g); p[TH][15] = 66 + g
        if b >= 33: put(HH, range(1, 16, 2), 44 + g); p[SN].update({7: 32, 9: 36})
        if b == 31: p[SN].update({13: 70, 14: 86}); p[K].pop(11, None)
        if b == 36: p.clear(); put(K, (0,), 108); p[TH].update({4: 84, 5: 88, 6: 92}); p[TL].update({7: 96, 8: 100, 9: 104, 10: 108, 11: 112})  # beat 4: air
    elif b < 45:                                           # chorus 2: opens up
        hats(84, opens=(2, 6, 10, 14)); put(K, (0, 7, 8, 14) if b % 2 else (0, 8, 11), 112); put(SN, (4, 12), 114)
        p[SN].update({9: 32})
        if b in (37, 41): p[CR][0] = 112
        if b == 44: p[SN].update({12: 96, 13: 102, 14: 108, 15: 116}); p[TH][10] = 90; p[TL][11] = 94
    elif b < 57:
        f = b - 44                                         # floor 1..12
        if 5 <= f <= 8: put(K, (0,), 84); put(RIM, (4, 12), 70); hats(48)       # he looks down: close and small
        elif f < 5: hats(74 + 2 * f); put(K, (0, 4, 8, 12), 104); put(SN, (4, 12), 104)
        else:
            hats(80 + 2 * (f - 8), opens=(2, 6, 10, 14)); put(K, (0, 4, 8, 12), 110); put(SN, (0, 4, 8, 12), 96 + 5 * (f - 8)); p[CR][0] = 96 + 5 * (f - 8)
            if f == 12:
                for s in range(8, 16): p[SN][s] = 84 + 5 * (s - 8)
    elif b == 57: put(K, (0,), 84); put(HH, (0, 3, 6, 9, 12, 15), 54)
    elif b == 58: put(K, (0, 8), 90); p[SN].update({s: 50 + 8 * (s - 8) for s in range(8, 16, 2)}); p[TL].update({13: 88, 15: 100})
    elif b < 65:
        hats(88, opens=(2, 6, 10, 14)); put(K, (0, 7, 8, 14) if b % 2 else (0, 8, 11), 116); put(SN, (4, 12), 118)
        if b in (59, 63): p[CR][0] = 118
    elif b == 65: hats(88); put(K, (0, 4, 8, 12), 116); put(SN, (4, 12, 14, 15), 116)
    elif b == 66: put(K, (0,), 120); put(SN, (0,), 120); put(CR, (0,), 120)
    elif b == 67: put(K, (4, 8, 12), 120); put(SN, (4, 8, 12), 120)
    elif b == 68: put(K, (0,), 124); put(SN, (0,), 124); put(CR, (0,), 124)
    elif b == 69: hats(70); put(K, (0, 8), 90); put(SN, (4,), 80)
    return p
A, B = [], []
for b in range(1, 70):
    L = loose(b)
    for pitch, steps in bar_pat(b).items():
        for s, v in steps.items():
            if not v: continue
            t = (b - 1) * BAR + s * ST
            if pitch in (SN, RIM): t += random.uniform(3, 9) * L * MS
            elif pitch != K: t += random.gauss(0, 2.5) * L * MS
            vv = v + random.gauss(0, 4 if pitch != K else 2) * max(L, .15)
            A.append((t, ST * .8, pitch, vv))
            if pitch in (K, SN) and v > 60 and (29 <= b < 45 or 53 <= b < 69) and b not in (32,):
                B.append((t - 28 * BAR, ST * .8, pitch, vv))        # crushed parallel layer: kick and snare only
write("V3_01_Drums_A.mid", A); write("V3_01b_Drums_B.mid", B)

# ---------- melody shared out: lead states, toy piano and sitar answer
lead = load("H_11_Lead_Synth.mid"); toy = load("13_Toy_Piano.mid"); sit = load("H_12_Sitar.mid")
TO_TOY = {11: 12, 12: 12, 15: 12, 16: 12, 23: 12, 24: 12, 43: 12, 44: 12}      # bar: transpose
TO_SIT = {39: 12, 40: 12}
keep = []
for s, d, p, v in lead:
    b = bar_of(s - 30 * MS) if s > 30 * MS else 1
    if b in TO_TOY: toy.append([s, d, p + TO_TOY[b], min(v, 84)]);  \
        (keep.append([s, d, p, v - 14]) if b in (43, 44) else None)            # last statement of chorus 2: both, in octaves
    elif b in TO_SIT: sit.append([s, min(d, D * .6), p + TO_SIT[b], 96])
    elif 49 <= b <= 52: pass                                                   # floors 5-8 belong to the choir
    else: keep.append([s, d, p, v - (4 if b >= 59 else 12)])
for i, (pp, bt) in enumerate(((83, 0), (80, 1.5), (81, 2), (76, 3))):          # bar 32, in the silence: Track 3's hook, barely there
    toy.append([31 * BAR + bt * D + 14 * MS, D * .7, pp, 44 - 3 * i])
write("V3_11_Lead_Synth.mid", keep); write("V3_13_Toy_Piano.mid", toy); write("V3_12_Sitar.mid", sit)

# ---------- intro: Rhodes alone first, bass under bar 7, no coins
rh = load("H_03_Rhodes.mid")
rh += [[s - 2 * BAR, d, p, v - 22 + 6 * (bar_of(s) - 5)] for s, d, p, v in rh if bar_of(s) in (5, 6)]
write("V3_03_Rhodes.mid", rh)
bs = load("H_02_Bass.mid"); bs.append([6 * BAR + 10 * MS, 3.6 * D, 28, 78]); write("V3_02_Bass.mid", bs)
write("V3_10_Game_FX.mid", [n for n in load("10_Game_FX.mid") if bar_of(n[0]) >= 9])

# ---------- snapshot
t = ET.parse(SES + "/AIAYN_Track2_human.ardour"); r = t.getroot()
swap = {"H_01_Drums_A.mid": "V3_01_Drums_A.mid", "H_01b_Drums_B.mid": "V3_01b_Drums_B.mid", "H_02_Bass.mid": "V3_02_Bass.mid",
        "H_03_Rhodes.mid": "V3_03_Rhodes.mid", "10_Game_FX.mid": "V3_10_Game_FX.mid", "H_11_Lead_Synth.mid": "V3_11_Lead_Synth.mid",
        "13_Toy_Piano.mid": "V3_13_Toy_Piano.mid", "H_12_Sitar.mid": "V3_12_Sitar.mid"}
for s in r.iter("Source"):
    if s.get("name") in swap: s.set("name", swap.pop(s.get("name")))
assert not swap, swap
for rg in r.iter("Region"):
    if rg.get("name", "").startswith("CLICKS intro"): rg.set("muted", "1")
def fader(prefix, db):
    for rt in r.iter("Route"):
        if rt.get("name").startswith(prefix):
            for pr in rt.findall("Processor"):
                if pr.get("type") == "amp":
                    for c in pr.iter("Controllable"):
                        if c.get("name") == "gaincontrol": c.set("value", repr(10 ** (db / 20))); print("fader", rt.get("name"), db)
def port(prefix, plugin, sym, val):
    for rt in r.iter("Route"):
        if rt.get("name").startswith(prefix):
            for pr in rt.findall("Processor"):
                if plugin in pr.get("name", ""):
                    for po in pr.iter("Port"):
                        if po.get("symbol") == sym: po.set("value", str(val)); print("set", rt.get("name"), plugin, sym, val)
fader("11 Lead", -17); fader("13 Toy", -12); fader("12 Sitar", -10); fader("01 Drums A", -5); fader("Distorted Drum Bus", -14)
port("Drum Bus", "Dragonfly", "late_level", 3); port("Drum Bus", "Dragonfly", "early_level", 12)      # drier, closer room
port("Drum Bus", "ACE Compressor", "att", 25); port("Drum Bus", "ACE Compressor", "mak", 4)            # let the stick through
t.write(SES + "/AIAYN_Track2_v3.ardour", encoding="UTF-8", xml_declaration=True)
