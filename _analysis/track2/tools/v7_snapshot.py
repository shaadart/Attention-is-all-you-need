"""v7 snapshot: reads AIAYN_Track2_v6.ardour (as last saved), writes AIAYN_Track2_v7.ardour. Nothing else is changed.
Run v7_music.py first. Settings that were chosen against a measured stem are in v7_mix.json.

  music       six V7 MIDI files replace their V6 versions (drums A and B, bass, Rhodes, chip arp, violin)
  Lights Out  the Instruments bus gets an EQ and a hall that do nothing until bar 51: there the top end goes dark and
              the room becomes very large, and at bar 54 (lights on) both return. The chip-arp lights fail left and right.
  drums       room automation: dry for the machine's count, open on YES. Drum-bus chain per v7_mix.json.
  session     markers for the new events; a comment on every route that changed, saying what its plugins are for
usage: python3 v7_snapshot.py [session_dir] [mix.json]"""
import sys, os, copy, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v5lib import *

SES = sys.argv[1] if len(sys.argv) > 1 else "2/Track2_Ardour"
HERE = os.path.dirname(os.path.abspath(__file__))
MIX = json.load(open(sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "v7_mix.json")))
s = Session(SES + "/AIAYN_Track2_v6.ardour"); r = s.r
tmap = sorted((float(t.get("quarters").split(":")[0]), int(t.get("sclock")), float(t.get("npm"))) for t in r.find("TempoMap").find("Tempos"))
def sc(bar):                                                 # bar (1-based, fractional) -> superclock
    q = (bar - 1) * 4; q0, s0, npm = [x for x in tmap if x[0] <= q][-1]
    return int(round(s0 + (q - q0) * 60 / npm * SC))

# ---------------------------------------------------------------- music
swap = {"V6_%s.mid" % n: "V7_%s.mid" % n for n in ("01_Drums_A", "01b_Drums_B", "02_Bass", "03_Rhodes", "04_Chip_Arp", "17_Violin")}
for src in r.iter("Source"):
    if src.get("name") in swap:
        new = swap.pop(src.get("name")); assert os.path.exists(os.path.join(SES, "interchange/Track2_Ardour/midifiles", new)), new
        src.set("name", new)
assert not swap, swap

# ---------------------------------------------------------------- markers
locs = r.find("Locations")
def marker(bar, name):
    m = copy.deepcopy(next(x for x in locs if x.get("flags") == "IsMark")); b = "b%d" % round((bar - 1) * 4 * BT)
    m.set("id", s.new_id()); m.set("name", name); m.set("start", b); m.set("end", b); locs.append(m)
for l in locs:
    if l.get("name").startswith("13th FLOOR"): l.set("name", "LIGHTS OUT (13th floor): the Voice alone, the floor arrives two beats late")
    if l.get("name").startswith("lights on"): l.set("name", "LIGHTS ON: G - D - C7; the top end and the small room come back")
marker(50.875, "air: only the violin's 13th note crosses")
marker(52, "heartbeat (kick, half tempo); twelve lights go out; a waltz, 8 bars of 3 inside 6 bars of 4")
marker(66.25, "DRUMS END HERE: the stick is dropped, bounces, one rim click on beat 4. No drums after bar 66")

# ---------------------------------------------------------------- automation helpers
def param(route, plugin, sym, pts):                          # plugin parameter lane, in beat time
    p = s.proc(route, plugin); n = next(c.get("parameter") for c in p.findall("Controllable") if c.get("symbol") == sym)
    au = p.find("Automation"); al = next((a for a in au if a.get("automation-id") == "parameter-" + n), None)
    if al is None:
        al = copy.deepcopy(au[0]); al.set("id", s.new_id()); al.set("automation-id", "parameter-" + n); au.append(al)
    al.set("interpolation-style", "Linear"); al.set("state", "Play")
    for e in al.findall("events"): al.remove(e)
    ET.SubElement(al, "events").text = "".join("b%d %.6g\n" % (round((b - 1) * 4 * BT), v) for b, v in sorted(pts))
def events(al): return [(int(a[1:]), float(b)) for a, b in (ln.split() for ln in (al.findtext("events") or "").strip().split("\n") if ln.strip())]

# ---------------------------------------------------------------- Lights Out: the room itself changes
s.clone_proc("Crowd Bus", "ACE EQ", "Instruments", SES, before_type="meter")
s.clone_proc("Vocal Bus", "Dragonfly Hall", "Instruments", SES, before_type="meter")
for sym, val in MIX["instruments_eq"].items(): s.port("Instruments", "ACE EQ", sym, val)
for sym, val in MIX["instruments_hall"].items(): s.port("Instruments", "Dragonfly Hall", sym, val)
D0, D1, ON = 50.97, 51.0, 54.0
param("Instruments", "ACE EQ", "gh", [(1, 0), (D0, 0), (D1, MIX["dark_shelf_db"]), (ON - .15, MIX["dark_shelf_db"]), (ON + .05, 0)])
param("Instruments", "Dragonfly Hall", "late_level", [(1, 0), (D0, 0), (D1, MIX["dark_hall_late"]), (ON, MIX["dark_hall_late"]), (55.5, 8), (56.9, 0)])

al = next(a for a in s.route("04 Chip").find("Pannable").iter("AutomationList") if a.get("automation-id") == "pan-azimuth")
ev = [e for e in events(al) if e[0] < sc(51) - 1000]; cp = float(next(c for c in s.route("04 Chip").find("Pannable").findall("Controllable") if c.get("name") == "pan-azimuth").get("value"))
for i, st in enumerate((3, 6, 10, 13, 18, 21, 26, 31, 34, 36, 41, 46)):                                  # the steps of v7_music.py's lights
    side = .5 + (.34 - .02 * i) * (1 if i % 2 else -1); b = 51 + st / 16
    ev += [(sc(b - .02), side), (sc(b + .1), side)]
s.set_events(al, ev + [(sc(ON), cp)])

# ---------------------------------------------------------------- drums: the room follows the story
param("Drum Bus", "Dragonfly Hall", "late_level", [(1, 3), (50.9, 3), (51, 16), (54, 10), (56.9, 6), (57, 3), (62.9, 3), (63, 1), (65.97, 1), (66, MIX["yes_room_late"]), (72, MIX["yes_room_late"])])
for route, plugin, sym, val in MIX.get("ports", []): s.port(route, plugin, sym, val)
for src, plugin, dst, where, ports in MIX.get("clone", []):
    s.clone_proc(src, plugin, dst, SES, **where)
    for sym, val in ports.items(): s.port(dst, plugin, sym, val, nth=-1 if "before_type" in where else 0)
for k, v in MIX.get("fader_db", {}).items(): s.fader_db(k, v)

# ---------------------------------------------------------------- every changed route says what it is for
for prefix, text in MIX["comments"].items():
    rt = s.route(prefix); c = rt.find("Comment")
    if c is None: c = ET.SubElement(rt, "Comment")
    c.text = text

out = SES + "/AIAYN_Track2_v7.ardour"; assert not os.path.exists(out) or "--force" in sys.argv, out + " exists (pass --force to rebuild it)"
s.save(out)
ids = [e.get("id") for e in ET.parse(out).getroot().iter() if e.get("id")]
print("wrote", out, "| elements", len(ids), "| duplicate ids", len(ids) - len(set(ids)))
