"""v4: the fair on the school ground. Reads the v3 snapshot, writes V4_*.mid and AIAYN_Track2_v4.ardour.
Adds: the wheel tune (music box lead through the 12-floor lift), sitar jhala on floors 11-12,
gain automation (Crowd Bus "cheers", pad, robot choir, music box, lead) and a pan sway on the music box.
Nothing else is modified; no plugin is added or re-tuned."""
import sys, os, random, struct, xml.etree.ElementTree as ET
sys.path.insert(0, "_analysis/track1/tools"); from smf import read
SES = "2/Track2_Ardour"; MD = SES + "/interchange/Track2_Ardour/midifiles"
D = 19200; BAR = 4 * D; MS = D / 468.75
random.seed(4417)
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, "humanize_snapshot.py")).read(); ns = {}
exec(src[src.index("def loose"):src.index("def load")], {"D": D, "os": os, "struct": struct, "MD": MD}, ns)
loose, write = ns["loose"], ns["write"]
def load(n): return [[s, d, p, v] for s, d, p, v, ch in read(os.path.join(MD, n))[1]]

# ---------- the wheel tune. Offsets are semitones above the floor's root; chord on every floor is R 3 5 6.
# Motif = the shape the user sang (5 6 5 4 3 4). It always stops on the 4th, which is not in the chord.
# The 4th of one floor is the major 3rd of the next: the melody never resolves, the building rises under it.
P5, M6, P4, M3 = 7, 9, 5, 4
FLOORS = {
    1: [(1, 2.6, P5)],                                                          # one held note, as sung
    2: [(1, .5, P5), (1.5, .5, M6), (2, 1.6, P5)],
    3: [(.5, .5, P5), (1, .5, M6), (1.5, .5, P5), (2, .5, P4), (2.5, 1.2, M3)],
    4: [(.5, .5, P5), (1, .5, M6), (1.5, .5, P5), (2, .5, P4), (2.5, .5, M3), (3, 1, P4)],   # whole motif, left hanging
    5: [(0, 2.8, M3), (3, 1, P4)],                                              # small and close: the pivot note alone
    6: [(1, 1.5, M3), (3, 1, P4)],
    7: [(0, 1.5, M3), (1.5, .5, P5), (2, 1, M3), (3, 1, P4)],
    8: [(0, 1, P5), (1, 1, M6), (2, .5, P5), (2.5, .5, P4), (3, .5, M3), (3.5, .5, P4)],     # motif returns, twice as slow
    9: [(i * .5, .45, o) for i, o in enumerate((P5, M6, P5, P4, M3, P4, P5, P4))],           # eighths
    10: [(i * .75, .6, o) for i, o in enumerate((P5, M6, P5, P4, M3))] + [(3.5, .5, P4)],    # 3 against 4
    11: [(i * .25, .22, o) for i, o in enumerate((P5, M6, P5, P4) * 3 + (M3, P4, M3, P4))],  # sixteenths
    12: [(t, .3, M6) for t in (0, 1, 2, 2.5, 3, 3.33, 3.67)],                   # one note, faster and faster; then air
}
VEL = {1: 48, 2: 54, 3: 62, 4: 70, 5: 40, 6: 46, 7: 56, 8: 68, 9: 80, 10: 90, 11: 100, 12: 110}
box = load("14_Music_Box.mid")
for f, notes in FLOORS.items():
    b = 44 + f; root = 76 + f - 1; L = loose(b)
    for i, (bt, dur, off) in enumerate(notes):
        t = (b - 1) * BAR + bt * D + random.gauss(0, 5) * L * MS + (8 * MS if f < 9 else 0)
        accent = 6 if bt == int(bt) else 0
        box.append([t, dur * D, root + off, VEL[f] + accent + random.gauss(0, 3) + (i * 2 if f >= 9 else 0)])
write("V4_14_Music_Box.mid", box)

# ---------- sitar jhala: drone strokes on the floor's root between the beats, floors 11 and 12 only
sit = load("V3_12_Sitar.mid")
for f in (11, 12):
    b = 44 + f; root = 76 + f - 1
    for beat in range(3):                                   # beat 4 stays with the existing pickup / the snare roll
        for k in ((2,), (1, 2, 3))[f - 11]:
            sit.append([(b - 1) * BAR + (beat + k / 4) * D + random.gauss(0, 3) * MS, D * .2, root, 52 + 8 * (f - 11) + 5 * beat + random.gauss(0, 4)])
write("V4_12_Sitar.mid", sit)

# ---------- snapshot
t = ET.parse(SES + "/AIAYN_Track2_v3.ardour"); r = t.getroot()
swap = {"14_Music_Box.mid": "V4_14_Music_Box.mid", "V3_12_Sitar.mid": "V4_12_Sitar.mid"}
for s in r.iter("Source"):
    if s.get("name") in swap: s.set("name", swap.pop(s.get("name")))
assert not swap, swap

SC = 282240000                                              # superclock ticks per second
tm = sorted((float(x.get("quarters").split(":")[0]), int(x.get("sclock")), float(x.get("npm"))) for x in r.iter("Tempo"))
def sc(bar):                                                # bar number (1-based, may be fractional) -> superclock
    q = (bar - 1) * 4
    q0, s0, npm = [x for x in tm if x[0] <= q][-1]
    return int(s0 + (q - q0) * 60 / npm * SC)
def events(al, pts):
    al.set("state", "Play")
    for e in al.findall("events"): al.remove(e)
    ET.SubElement(al, "events").text = "".join("a%d %.6g\n" % (sc(b), v) for b, v in sorted(pts))
def route(prefix): return next(rt for rt in r.iter("Route") if rt.get("name").startswith(prefix))
def gain(prefix, pts):
    amp = next(p for p in route(prefix).findall("Processor") if p.get("type") == "amp")
    base = float(next(c for c in amp.iter("Controllable") if c.get("name") == "gaincontrol").get("value"))
    events(next(a for a in amp.iter("AutomationList") if a.get("automation-id") == "gain"), [(b, base * k) for b, k in pts])
    print("gain", prefix, len(pts), "points, base", round(base, 3))
def pan(prefix, pts):
    events(next(a for a in route(prefix).find("Pannable").iter("AutomationList") if a.get("automation-id") == "pan-azimuth"), pts)
    print("pan", prefix, len(pts), "points")

# Cheers: every cheer rises fast and dies slowly; none is the same size. Multipliers of the bus fader.
ch = [(1, .3)]
def cheer(b, peak, tail=2.0, rest=.45): ch.extend([(b - .06, rest), (b + .2, peak), (b + tail, rest)])
cheer(8, .6, 1.0, .3)            # they arrive: far away
cheer(21, 1.0)                   # chorus 1
cheer(28, .5, 1.0, .25)          # softmax: the room empties around her
cheer(37, 1.25); cheer(43, 1.0, 1.5)
ch += [(53, .7), (54, .9), (55, 1.1), (56, 1.4), (56.95, 1.6),   # last four floors: one breath in, no decay
       (57.02, .15), (58.9, .15)]                                # top of the wheel: the crowd is a long way down
cheer(59, 1.6, 3.0, .6)          # the release: the biggest one
cheer(65, 1.2, .9, .6); cheer(66, 1.2, .9, .6); cheer(68, 1.3, .9, .5)
ch += [(70, .3), (73, .05)]      # the slide: left behind
gain("Crowd Bus", ch)
gain("05 Pad", [(1, 1), (27, 1), (28, .5), (29, 1), (45, .7), (56.9, 1.25), (57, .75), (58.9, .85), (59, 1)])
gain("08 Robot Choir", [(1, 1), (49, .75), (52.9, 1.3), (53, 1)])          # floors 5-8: the choir leans in
gain("14 Music Box", [(1, 1), (44.5, 1), (45, 2.5), (53, 3), (56.9, 4), (57, 1.6), (59, 1.6)])   # -20 dB -> -12 -> -8 dB
gain("11 Lead", [(1, 1), (58.9, 1), (59, 1.26), (69, 1.26)])                # +2 dB for the final chorus
sway = [(44.9, .5)]                                                         # the car swings wider as the wheel climbs
for f in range(1, 13): sway += [(44 + f + .25, .5 - .02 * f), (44 + f + .75, .5 + .02 * f)]
pan("14 Music Box", sway + [(57, .5)])
t.write(SES + "/AIAYN_Track2_v4.ardour", encoding="UTF-8", xml_declaration=True)
print("wrote v4")
