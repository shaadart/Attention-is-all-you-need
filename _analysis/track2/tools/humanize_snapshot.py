"""Step D phase 4: human layer + instrumental melody, written to a NEW snapshot.
Original AIAYN_Track2.ardour and its MIDI files are not touched."""
import sys, os, random, struct, collections, xml.etree.ElementTree as ET
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../track1/tools"))
from smf import read
SES = "2/Track2_Ardour"; MD = SES + "/interchange/Track2_Ardour/midifiles"
D = 19200; BAR = 4 * D; MS = D / 468.75
random.seed(4417)

def loose(bar):
    """How free the human layer is (1 = freest, 0 = locked to the grid)."""
    if bar < 9: return 0.6
    if bar < 17: return 1.0
    if bar < 21: return 0.7
    if bar < 29: return 1.0
    if bar < 37: return 0.8
    if bar < 45: return 1.0
    if bar < 57: return 0.8 - 0.6 * (bar - 45) / 11      # the grid closes in, floor by floor
    if bar < 59: return 0.5
    if bar < 65: return 0.15
    if bar < 69: return 0.0                               # TARGET / CONFIRMED / 3-2-1 / YES: the machine
    return 0.6

def write(name, notes):
    ev = []
    for s, d, p, v in notes:
        s = max(0, int(round(s))); d = max(240, int(round(d))); v = max(1, min(127, int(round(v))))
        ev.append((s, 1, 0x90, p, v)); ev.append((s + d, 0, 0x80, p, 0))
    ev.sort()
    out = bytearray(); t = 0
    def vlq(n):
        b = [n & 0x7f]; n >>= 7
        while n: b.append((n & 0x7f) | 0x80); n >>= 7
        return bytes(reversed(b))
    for tt, _, st, p, v in ev:
        out += vlq(tt - t) + bytes([st, p, v]); t = tt
    out += b"\x00\xff\x2f\x00"
    open(os.path.join(MD, name), "wb").write(b"MThd" + struct.pack(">IHHH", 6, 0, 1, D) + b"MTrk" + struct.pack(">I", len(out)) + bytes(out))

def load(name):
    div, notes, *_ = read(os.path.join(MD, name)); assert div == D
    return [[s, d, p, v] for s, d, p, v, ch in notes]
def bar_of(s, off=0): return s // BAR + 1 + off
def beat_of(s): return (s % BAR) / D          # 0-based beat in bar
def chords(notes):
    g = collections.defaultdict(list)
    for n in notes: g[n[0]].append(n)
    return [sorted(v, key=lambda n: n[2]) for _, v in sorted(g.items())]
BREATH = (20, 36)                              # the bar before each chorus: beat 4 is air

# ---- Rhodes: rolled chords, voiced top note, laid back, phrase dynamics
out = []
for ch in chords(load("03_Rhodes.mid")):
    b = bar_of(ch[0][0]); L = loose(b)
    if b in BREATH and beat_of(ch[0][0]) >= 3: continue
    back = random.uniform(4, 16) * L * MS; spread = random.uniform(7, 20) * L * MS
    arc = 6 * L * (1 - abs(((b - 1) % 2) + beat_of(ch[0][0]) / 4 - 1))      # 2-bar swell
    dv = random.gauss(0, 5) * L
    for i, (s, d, p, v) in enumerate(ch):
        top = 7 if i == len(ch) - 1 and len(ch) > 1 else 0
        out.append((s + back + i * spread, d * (1 + random.uniform(-.15, .2) * L), p, v + arc + dv + top - 2 * (len(ch) - 1 - i) * L))
write("H_03_Rhodes.mid", out)

# ---- Pad: staggered entries and releases, swell through the lift
out = []
for ch in chords(load("05_Pad.mid")):
    b = bar_of(ch[0][0]); L = max(loose(b), 0.3)
    for i, (s, d, p, v) in enumerate(ch):
        if b in BREATH: d = min(d, 3 * D)
        lift = (b - 45) * 2.5 if 45 <= b < 57 else 0
        out.append((s + i * random.uniform(8, 30) * L * MS, d - random.uniform(0, 60) * MS, p, v - 6 + lift + random.gauss(0, 3)))
write("H_05_Pad.mid", out)

# ---- Bass: pocket, accents, walk-ups into chord changes
bass = load("02_Bass.mid"); out = []
first = {}
for s, d, p, v in bass: first.setdefault(bar_of(s), p)
for s, d, p, v in bass:
    b = bar_of(s); L = loose(b); bt = beat_of(s)
    if b in BREATH and bt >= 3.5: continue
    late = (random.uniform(5, 13) if bt % 1 else random.uniform(-2, 4)) * L * MS
    acc = 7 if bt == 0 else (-5 if bt % 1 else 0)
    out.append((s + late, d * (1 + random.uniform(-.2, .35) * L), p, v + (acc + random.gauss(0, 4)) * max(L, .2)))
for b in list(range(21, 29)) + list(range(33, 45)) + list(range(59, 64)):
    nx, cur = first.get(b + 1), first.get(b)
    if nx is None or cur is None or nx % 12 == cur % 12 or b in BREATH: continue
    if any(bar_of(s) == b and beat_of(s) >= 3.5 for s, *_ in bass):
        out = [n for n in out if not (bar_of(n[0] - 20 * MS) == b and beat_of(n[0] - 20 * MS) >= 3.45)]
    out.append(((b - 1) * BAR + 3.5 * D + 8 * loose(b) * MS, 0.42 * D, nx - (1 if b % 2 else 2), 88))   # semitone or whole step below
write("H_02_Bass.mid", out)

# ---- Guitar: strummed double stops, backbeat accent
out = []
for ch in chords(load("06_Muted_Guitar.mid")):
    b = bar_of(ch[0][0]); L = loose(b); bt = beat_of(ch[0][0])
    if b in BREATH and bt >= 3: continue
    j = random.gauss(0, 4) * L * MS; dv = random.gauss(0, 6) * L + (5 if int(bt) in (1, 3) else 0) * L
    for i, (s, d, p, v) in enumerate(ch):
        out.append((s + j + i * random.uniform(5, 11) * L * MS, d, p, v + dv))
write("H_06_Muted_Guitar.mid", out)

# ---- Drums: kick stays put, backbeat leans back, hats breathe
for src, dst, off in (("01_Drums_A.mid", "H_01_Drums_A.mid", 0), ("01b_Drums_B_from_bar29.mid", "H_01b_Drums_B.mid", 28)):
    out = []
    for s, d, p, v in load(src):
        L = loose(bar_of(s, off))
        if p in (38, 39, 37): s += random.uniform(4, 9) * L * MS; v += random.gauss(0, 4) * L
        elif p in (42, 46, 70): s += random.gauss(0, 2.5) * L * MS; v += random.gauss(0, 5) * L
        elif p in (45, 50): s += random.uniform(0, 6) * L * MS; v += random.gauss(0, 5) * L
        out.append((s, d, p, v))
    write(dst, out)

# ---- Sitar: twelve flicks that grow instead of twelve copies
out = []
for s, d, p, v in load("12_Sitar.mid"):
    k = bar_of(s + D) - 45
    out.append((s + random.gauss(0, 5) * MS, d * random.uniform(.9, 1.3), p, 66 + 3.4 * max(k, 0) + random.gauss(0, 3)))
write("H_12_Sitar.mid", out)

# ---- Lead: the melody, now instrumental. Verse = the shape sung in takes 424-426
#      (5-6-5-4-3, the long D#); chorus = Track 3's cell 5-3-4-1|2, developed; lift = one note per floor.
N = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def m(n):
    pc = N[n[0]] + n.count('#') - n.count('b'); return 12 * (int(n[-1]) + 1) + pc
M = []
def ph(bar, s):
    for tok in s.split():
        n, bt, du = tok.split('/'); M.append((bar, float(bt), float(du), m(n)))
# verse 1: long, behind the beat
ph(9, "B4/3/1 C#5/4/2.4"); ph(10, "B4/2.5/1.5 A4/4/.5 G#4/4.5/1.4")
ph(11, "A4/2.5/1 G#4/3.5/.5 F#4/4/1"); ph(12, "F#4/1/1 E4/2/.5 D#4/2.5/2.3")
ph(13, "B4/3/1 C#5/4/2.4"); ph(14, "E5/2.5/1 C#5/3.5/.5 B4/4/1.4")
ph(15, "A4/2/1 G#4/3/1 F#4/4/1"); ph(16, "F#4/1/2")
# pre-chorus: one rising line, the Lydian D# over A
ph(17, "A4/1/3"); ph(18, "B4/1/3"); ph(19, "C#5/1/2 D#5/3/1"); ph(20, "E5/1/2")
# chorus 1: hook, hook answered, hook lifted, hook alone
ph(21, "B4/1/1.5 G#4/2.5/.5 A4/3/.75 E4/4/.9"); ph(22, "F#4/1/2.5")
ph(23, "B4/1/1.5 G#4/2.5/.5 A4/3/.75 E4/4/.9"); ph(24, "G#4/1/2.5")
ph(25, "B4/1/1.5 C#5/2.5/.5 E5/3/.75 C#5/4/.9"); ph(26, "B4/1/1 A4/2/2")
ph(27, "B4/1/1.5 G#4/2.5/.5 A4/3/.75 E4/4/.9"); ph(28, "F#4/1/3")
# verse 2: the same shape under pressure, climbing to the song's first F#5
ph(29, "B4/2.5/.5 C#5/3/.5 B4/3.5/.5 G#4/4/1.4"); ph(30, "B4/2.5/.5 C#5/3/.5 E5/3.5/.5 D#5/4/1.6")
ph(31, "C#5/2/1 B4/3/1 G#4/4/.9")
ph(33, "A4/1/1.5 C#5/2.5/1.5"); ph(34, "B4/1/1.5 D#5/2.5/1.5"); ph(35, "C#5/1/1.5 E5/2.5/1.5"); ph(36, "F#5/1/2")
# chorus 2: never the same twice
ph(37, "B4/1/1.5 G#4/2.5/.5 A4/3/.75 E4/4/.9"); ph(38, "F#4/1/1.5 G#4/3/.5 B4/3.5/1.4")
ph(39, "B4/1/1.5 G#4/2.5/.5 A4/3/.75 E4/4/.9"); ph(40, "G#4/1/2.5")
ph(41, "B4/1/1.5 C#5/2.5/.5 E5/3/.75 C#5/4/.9"); ph(42, "D#5/1/1 B4/2/2")
ph(43, "E5/1/1.5 C#5/2.5/.5 B4/3/.75 A4/4/.9"); ph(44, "G#4/1/1 F#4/2/2")
# lift: one held note per floor (the fifth of each chord), as sung in take 424
for i, n in enumerate("B4 C5 C#5 D5 D#5 E5 F5 F#5 G5 G#5 A5 Bb5".split()): ph(45 + i, n + "/1/3.6")
ph(57, "E5/1/3.8")                              # the 13th floor: home's tonic as a major 7th over F
# final: the hook as jukebox keys, then yes on the high tonic
ph(59, "B4/1/.3 G#4/2.5/.3 A4/3/.3 E4/4/.3"); ph(60, "F#4/1/.3")
ph(61, "B4/1/.3 C#5/2.5/.3 E5/3/.3 C#5/4/.3"); ph(62, "G#4/1/.3")
ph(63, "E5/1/.3 C#5/2.5/.3 B4/3/.3 A4/4/.3"); ph(64, "B4/1/.3")
ph(65, "B4/1/1"); ph(66, "G#4/1/1"); ph(67, "A4/2/.5 A4/3/.5 A4/4/.5"); ph(68, "E5/1/3")
out = [(s, d, p, v) for s, d, p, v in load("11_Lead_Synth.mid")
       if (bar_of(s), int(beat_of(s))) in ((20, 3), (36, 3)) or bar_of(s) == 58]   # keep the level-up, the 5-4-3 fall, the sag
by = collections.defaultdict(list)
for x in M: by[x[0]].append(x)
for bar, bt, du, p in M:
    L = loose(bar); top = max(x[3] for x in by[bar])
    v = 84 + (8 if p == top else 0) + (6 if du >= 2 else 0) + random.gauss(0, 4) * L
    if 9 <= bar < 17: v -= 10
    if 45 <= bar < 57: v = (56 if 49 <= bar <= 52 else 66) + (bar - 45) * 4      # floors 5-8: close, quiet
    if bar == 57: v = 60
    if 59 <= bar < 68: v = 100
    if bar == 68: v = 118
    s = (bar - 1) * BAR + (bt - 1) * D + (random.uniform(6, 24) if du >= 1 else random.uniform(0, 10)) * L * MS
    out.append((s, du * D * (1 + random.uniform(-.05, .08) * L), p, v))
write("H_11_Lead_Synth.mid", out)

# ---- Snapshot
t = ET.parse(SES + "/AIAYN_Track2.ardour"); r = t.getroot()
swap = {"01_Drums_A.mid": "H_01_Drums_A.mid", "01b_Drums_B_from_bar29.mid": "H_01b_Drums_B.mid", "02_Bass.mid": "H_02_Bass.mid",
        "03_Rhodes.mid": "H_03_Rhodes.mid", "05_Pad.mid": "H_05_Pad.mid", "06_Muted_Guitar.mid": "H_06_Muted_Guitar.mid",
        "11_Lead_Synth.mid": "H_11_Lead_Synth.mid", "12_Sitar.mid": "H_12_Sitar.mid"}
for s in r.iter("Source"):
    if s.get("name") in swap: s.set("name", swap[s.get("name")])
log = []
routes = {rt.get("name"): rt for rt in r.iter("Route")}
for name, rt in routes.items():
    if name[:2] in ("05", "08", "09", "11"):                      # routed to a bus AND to Master
        for io in rt.findall("IO"):
            for port in io.findall("Port"):
                cs = port.findall("Connection")
                if len(cs) > 1:
                    for c in cs:
                        if c.get("other", "").startswith("Master/"): port.remove(c); log.append("unrouted %s -> %s" % (port.get("name"), c.get("other")))
for io in routes["Master"].findall("IO"):
    for port in io.findall("Port"):
        for c in port.findall("Connection"):
            if c.get("other", "")[:2] in ("05", "08", "09", "11"): port.remove(c)
def mute(rt):
    rt.find("MuteMaster").set("muted", "1")
    for c in rt.findall("Controllable"):
        if c.get("name") == "mute": c.set("value", "1")
for name, rt in routes.items():
    if name[:2] in ("07", "09", "15"): mute(rt); log.append("muted " + name)
    if name[:2] == "11":
        for pr in rt.findall("Processor"):
            if pr.get("type") == "amp":
                for c in pr.iter("Controllable"):
                    if c.get("name") == "gaincontrol": c.set("value", "0.31622776"); log.append("lead fader -> -10 dB")
for pl in r.iter("Playlist"):
    if pl.get("name", "")[:2] == "07":
        for rg in pl.findall("Region"): pl.remove(rg); log.append("removed region " + rg.get("name"))
t.write(SES + "/AIAYN_Track2_human.ardour", encoding="UTF-8", xml_declaration=True)
print("\n".join(log))
