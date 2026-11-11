"""v5 snapshot: reads AIAYN_Track2_v4.ardour, writes AIAYN_Track2_v5.ardour. No earlier snapshot or MIDI file is changed.
Run v5_music.py first (it writes the V5_*.mid files this snapshot points at).

  structure  8 bars inserted after bar 57 (tempo map, markers, regions, automation all moved)
  sounds     Track 3's real bass and guitar patches (both were the empty Zyn default);
             Track 3's sitar and glockenspiel loaded into the two samplers (both were empty and silent);
             two unused trigger tracks become the Voice (Helm) and its shadow, a violin, on the Vocal Bus
  mix        fader, pan, bus and master settings measured from stems (see STEP_F_v5.md)
  automation cheers, pad, choir, music box, lead, voice, chip-arp pan, drum-room depth
usage: python3 v5_snapshot.py [session_dir] [mix.json]"""
import sys, os, re, copy, glob, json, shutil, base64
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v5lib import *

SES = sys.argv[1] if len(sys.argv) > 1 else "2/Track2_Ardour"
HERE = os.path.dirname(os.path.abspath(__file__))
MIX = json.load(open(sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "v5_mix.json")))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
T3 = os.path.join(ROOT, "3/test")
s = Session(SES + "/AIAYN_Track2_v4.ardour"); r = s.r
INS_Q = 32; CUT_Q = 228                                     # 8 bars, inserted at old bar 58

# ---------------------------------------------------------------- tempo map
tm = r.find("TempoMap"); tempos = tm.find("Tempos"); old = list(tempos)
old_map = sorted((float(t.get("quarters").split(":")[0]), int(t.get("sclock")), float(t.get("npm"))) for t in old)
def sc_of(q, m):
    q0, s0, npm = [x for x in m if x[0] <= q][-1]
    return int(round(s0 + (q - q0) * 60 / npm * SC))
def q_of(sclock, m):
    q0, s0, npm = [x for x in m if x[1] <= sclock][-1]
    return q0 + (sclock - s0) / SC * npm / 60
plan = [(0, 128.0), (224, 122.0), (232, 124.0), (240, 126.0), (248, 128.0),          # the wheel stops, then the clock comes back
        (260, 125.0), (261, 121.0), (262, 117.0), (263, 113.0), (264, 128.0)]        # bar 66: the sag; bar 67: final chorus
plan += [(q + INS_Q, npm) for q, _, npm in old_map if q >= 272]                      # the slide, untouched
new_map = []; sclock = 0
for i, (q, npm) in enumerate(plan):
    if i: sclock += (q - plan[i - 1][0]) * 60 / plan[i - 1][1] * SC
    new_map.append((q, int(round(sclock)), npm))
for t in old: tempos.remove(t)
for q, sclock, npm in new_map:
    t = copy.deepcopy(old[0]); t.set("npm", repr(npm)); t.set("enpm", repr(npm)); t.set("sclock", str(sclock))
    t.set("quarters", "%d:0" % q); t.set("bbt", "%d|%d|0" % (q // 4 + 1, q % 4 + 1)); tempos.append(t)
def sc(bar): return sc_of((bar - 1) * 4, new_map)            # new bar number (may be fractional) -> superclock
def nb(b): return b if b < 58 else b + 8                     # old bar -> new bar

# ---------------------------------------------------------------- sources, regions, markers
swap = {"V3_01_Drums_A.mid": "V5_01_Drums_A.mid", "V3_01b_Drums_B.mid": "V5_01b_Drums_B.mid", "V3_02_Bass.mid": "V5_02_Bass.mid",
        "V3_03_Rhodes.mid": "V5_03_Rhodes.mid", "04_Chip_Arp.mid": "V5_04_Chip_Arp.mid", "H_05_Pad.mid": "V5_05_Pad.mid",
        "H_06_Muted_Guitar.mid": "V5_06_Muted_Guitar.mid", "08_Robot_Choir.mid": "V5_08_Robot_Choir.mid", "V3_10_Game_FX.mid": "V5_10_Game_FX.mid",
        "V3_11_Lead_Synth.mid": "V5_11_Lead_Synth.mid", "V4_12_Sitar.mid": "V5_12_Sitar.mid", "V3_13_Toy_Piano.mid": "V5_13_Toy_Piano.mid",
        "V4_14_Music_Box.mid": "V5_14_Music_Box.mid", "15_Key_Clicks_trigger.mid": "V5_16_Voice.mid", "09_Crowd_trigger.mid": "V5_17_Violin.mid"}
for src in r.iter("Source"):
    if src.get("name") in swap:
        new = swap.pop(src.get("name")); assert os.path.exists(os.path.join(SES, "interchange/Track2_Ardour/midifiles", new)), new
        src.set("name", new)
assert not swap, swap
CUT_B = CUT_Q * BT; INS_B = INS_Q * BT
for pl in r.find("Playlists"):
    for rg in pl.findall("Region"):
        ln, pos = rg.get("length").split("@")
        if rg.get("type") == "midi":
            L, P = int(ln[1:]), int(pos[1:])
            if P + L > CUT_B: rg.set("length", "b%d@b%d" % (L + INS_B, P))
            if rg.get("name").startswith("15_Key"): rg.set("name", "Voice 13th floor")
            if rg.get("name").startswith("09_Crowd"): rg.set("name", "Violin shadow")
        else:
            P = int(pos[1:])
            if P >= sc_of(CUT_Q, old_map): rg.set("length", "%s@a%d" % (ln, sc_of(q_of(P, old_map) + INS_Q, new_map)))
locs = r.find("Locations")
for l in locs:
    for k in ("start", "end"):
        v = int(l.get(k)[1:])
        if v >= CUT_B: l.set(k, "b%d" % (v + INS_B))
    if l.get("name").startswith("TOP:"): l.set("name", "13th FLOOR: a waltz, 12 bars of 3 inside 9 bars of 4 (the Voice)")
def marker(bar, name):
    m = copy.deepcopy(next(x for x in locs if x.get("flags") == "IsMark")); b = "b%d" % ((bar - 1) * 4 * BT)
    m.set("id", s.new_id()); m.set("name", name); m.set("start", b); m.set("end", b); locs.append(m)
marker(60, "the Voice climbs an octave; kick keeps 4 against the waltz")
marker(63, "lights on: G - D - C (Track 1's 'class is done')")

# ---------------------------------------------------------------- real sounds
def zyn(track, t3_state):                                    # Track 3's own patch instead of the Zyn default
    p = s.proc(track, "ZynAddSubFX"); d = os.path.join(SES, "plugins", p.get("id"), "state50")
    shutil.copytree(os.path.join(T3, "plugins", t3_state), d, dirs_exist_ok=True); p.find("lv2").set("state-dir", "state50")
zyn("02 Bass", "186874/state2"); zyn("06 Muted", "549033/state10")

t3 = ET.parse(os.path.join(T3, "master-2.ardour")).getroot()
def load_library(proc, t3_track):                            # Track 3's loaded DecentSampler state instead of an empty sampler
    rt = next(x for x in t3.iter("Route") if x.get("name") == t3_track)
    src = next(p for p in rt.findall("Processor") if p.get("type") == "vst3" and "Decent" in p.get("name")).find("vst3")
    old_v = proc.find("vst3"); i = list(proc).index(old_v); proc.remove(old_v); proc.insert(i, copy.deepcopy(src))
load_library(s.proc("12 Sitar", "DecentSampler"), "sitar (high ovtave)")
load_library(s.proc("14 Music", "DecentSampler"), "Glok")

def reroute(track, frm, to):
    for io in s.route(track).findall("IO"):
        if io.get("direction") == "Output":
            for p in io.findall("Port"):
                for c in p.findall("Connection"):
                    if c.get("other", "").startswith(frm + "/"): c.set("other", c.get("other").replace(frm + "/", to + "/"))
    tname = s.route(track).get("name")
    for bus, add in ((frm, False), (to, True)):
        for io in s.route(bus).findall("IO"):
            if io.get("direction") != "Input": continue
            for i, p in enumerate(io.findall("Port")):
                for c in p.findall("Connection"):
                    if c.get("other", "").startswith(tname + "/"): p.remove(c)
                if add: ET.SubElement(p, "Connection").set("other", "%s/audio_out %d" % (tname, i + 1))

# the Voice: Helm, one voice, legato glide, a triangle with a sine an octave above (an ondes Martenot, roughly)
V = "15 Key"; rt = s.route(V); rt.remove(s.proc(V, "ACE Reasonable"))
helm = s.clone_proc("11 Lead", "Helm", V, SES, before_type="amp")
lv2 = helm.find("lv2"); hd = os.path.join(SES, "plugins", helm.get("id"))
for d in glob.glob(hd + "/state*"):
    if os.path.basename(d) != lv2.get("state-dir"): shutil.rmtree(d)
st = os.path.join(hd, lv2.get("state-dir"), "state.ttl"); t = open(st).read()
m = re.search(r'(<urn:juce:stateBinary> """)(.*?)(""")', t, re.S)
j = json.loads(base64.b64decode(m.group(2)).decode().rstrip("\x00")); j["settings"].update(MIX["voice_patch"]); j["patch_name"] = "The Voice (13th floor)"
open(st, "w").write(t[:m.start(2)] + base64.encodebytes(json.dumps(j, indent=2).replace("\n", "\r\n").encode() + b"\x00").decode() + t[m.end(2):])
reroute(V, "Master", "Vocal Bus"); s.mute(V, False)

# its shadow: Track 3's Folk Art Violin
F = "09 Crowd"; rt = s.route(F); rt.remove(s.proc(F, "ACE Reasonable"))
load_library(s.clone_proc("12 Sitar", "DecentSampler", F, SES, before_type="amp"), "String 1")
reroute(F, "Crowd Bus", "Vocal Bus"); s.mute(F, False)

# the room the Voice sings in
s.mute("Vocal Bus", False)
s.clone_proc("Crowd Bus", "Dragonfly Hall", "Vocal Bus", SES, before_type="meter")
s.clone_proc("11 Lead", "ACE Delay", "Vocal Bus", SES, before_type="meter")
if MIX.get("drum_tape"): s.clone_proc("Guitar Bus", "CHOWTapeModel", "Drum Bus", SES, after_type="amp")

# ---------------------------------------------------------------- air: wind at the top, and the E6 ring after the cut (v5_audio.py)
def add_audio(track, base, pos, name, fade_gain=1.0):
    AF = os.path.join(SES, "interchange/Track2_Ardour/audiofiles"); n = (os.path.getsize(os.path.join(AF, base + "%L.wav")) - 44) // 4
    length = n * (SC // 48000); srcs = r.find("Sources"); tmpl = next(x for x in srcs if x.get("type") == "audio"); ids = []
    for c, ch in enumerate("LR"):
        e = copy.deepcopy(tmpl); e.set("name", "%s%%%s.wav" % (base, ch)); e.set("id", s.new_id()); e.set("channel", "0"); srcs.append(e); ids.append(e.get("id"))
        w = copy.deepcopy(r.find("Regions")[0]); w.set("name", "%s%%%s" % (base, ch)); w.set("id", s.new_id()); w.set("length", "a%d@a0" % length)
        w.set("source-0", ids[-1]); w.set("master-source-0", ids[-1]); r.find("Regions").append(w)
    pl = next(p for p in r.find("Playlists") if p.get("name").startswith(track))
    rg = copy.deepcopy(next(p for p in r.find("Playlists") if p.get("name").startswith("20 DRONE")).find("Region"))
    for e in rg.iter():
        if e.get("id"): e.set("id", s.new_id())
    rg.set("name", name); rg.set("start", "a0"); rg.set("sync-position", "a0"); rg.set("length", "a%d@a%d" % (length, pos)); rg.set("scale-amplitude", repr(fade_gain))
    for k, v in (("source-0", ids[0]), ("source-1", ids[1]), ("master-source-0", ids[0]), ("master-source-1", ids[1])): rg.set(k, v)
    env = rg.find("Envelope")
    if env is not None: env.find("AutomationList").find("events").text = "a0 1\na%d 1\n" % length
    pl.append(rg)
add_audio("25 E6", "V5_wind", sc(56.75), "WIND at the top of the wheel")
add_audio("25 E6", "V5_ring", sc(82), "E6 RING after the cut")

# ---------------------------------------------------------------- mix (every number here was set against a measured stem)
for k, v in MIX["fader_db"].items(): s.fader_db(k, v)
for k, v in MIX["pan"].items(): s.pan(k, v)
for route, plugin, sym, val in MIX["ports"]: s.port(route, plugin, sym, val)
for route, plugin, on in MIX.get("active", []): s.proc(route, plugin).set("active", "1" if on else "0")

# ---------------------------------------------------------------- automation
def gain(prefix, pts):
    al = next(a for a in s.amp(prefix).iter("AutomationList") if a.get("automation-id") == "gain")
    base = s.fader_db(prefix); s.set_events(al, [(sc(b), base * k) for b, k in pts])
def pan(prefix, pts):
    al = next(a for a in s.route(prefix).find("Pannable").iter("AutomationList") if a.get("automation-id") == "pan-azimuth")
    s.set_events(al, [(sc(b), v) for b, v in pts])
def param(route, plugin, sym, pts):                          # plugin parameter lane, in beat time
    p = s.proc(route, plugin); n = next(c.get("parameter") for c in p.findall("Controllable") if c.get("symbol") == sym)
    au = p.find("Automation"); al = next((a for a in au if a.get("automation-id") == "parameter-" + n), None)
    if al is None:
        al = copy.deepcopy(au[0]); al.set("id", s.new_id()); al.set("automation-id", "parameter-" + n); au.append(al)
    al.set("interpolation-style", "Linear"); al.set("state", "Play")
    for e in al.findall("events"): al.remove(e)
    ET.SubElement(al, "events").text = "".join("b%d %.6g\n" % (round((b - 1) * 4 * BT), v) for b, v in sorted(pts))

ch = [(1, .3)]                                               # the cheers: each one rises fast, dies slowly, is a different size
def cheer(b, peak, tail=2.0, rest=.45): ch.extend([(b - .06, rest), (b + .2, peak), (b + tail, rest)])
cheer(8, .6, 1.0, .3); cheer(21, 1.0); cheer(28, .5, 1.0, .25); cheer(37, 1.25); cheer(43, 1.0, 1.5)
ch += [(53, .7), (54, .9), (55, 1.1), (56, 1.4), (56.95, 1.6), (57.02, .12), (62.9, .12),     # the top: the fair is far below
       (63.2, .3), (65.9, .9), (66.9, 1.3)]                                                   # lights on: they look up
cheer(67, 1.6, 3.0, .6); cheer(73, 1.2, .9, .6); cheer(74, 1.2, .9, .6); cheer(76, 1.3, .9, .5)
ch += [(78, .3), (81, .05)]
gain("Crowd Bus", ch)
gain("05 Pad", [(1, 1), (27, 1), (28, .5), (29, 1), (45, .7), (56.9, 1.25), (57, .5), (63, .5), (65.9, .9), (66, .9), (66.9, 1), (67, 1)])
gain("08 Robot Choir", [(1, 1), (49, .75), (52.9, 1.3), (53, 1), (60, .6), (63, .8), (65.9, 1.1), (66, 1)])
gain("Bass Bus", [(1, 1), (56.9, 1), (57, .5), (62.9, .55), (63, .8), (65.9, .9), (66, 1)])              # the floor is far below
gain("14 Music Box", [(1, 1), (44.5, 1), (45, 1.6), (53, 2), (56.9, 2.5), (57, 1.2), (63, 1.4), (65.9, 1.8), (66, 1.2), (67, 1.2)])
gain("11 Lead", [(1, 1), (66.9, 1), (67, 1.26), (77, 1.26)])
gain("25 E6", [(56.7, 0), (57.1, 1), (60, 1), (63, .6), (65.5, .35), (66.9, 0), (81.9, 0), (82, 1), (84, 1)])   # wind in, thinning as the lights come on; then the ring
gain("15 Key", [(56.5, .65), (57, .65), (60, 1), (63, 1), (65.9, 1.1), (66.9, .95), (67.25, 0)])   # the held E dissolves into the chorus
sway = [(44.9, .5)]
for f in range(1, 13): sway += [(44 + f + .25, .5 - .02 * f), (44 + f + .75, .5 + .02 * f)]
pan("14 Music Box", sway + [(57, .45), (67, .5)])
cp = MIX["pan"]["04 Chip"]; lights = [(44.9, cp)]            # chip arp: the arcade lights chase left-right, one side per floor
for f in range(1, 13): side = .28 if f % 2 else .72; lights += [(44 + f, side), (44 + f + .94, side)]
pan("04 Chip", lights + [(57, cp)])
param("Drum Bus", "Dragonfly Hall", "late_level", [(1, 3), (56.9, 3), (57, 16), (63, 10), (65.9, 8), (66, 3)])   # the kit recedes at the top

s.save(SES + "/AIAYN_Track2_v5.ardour")
# ---------------------------------------------------------------- names (done on the text so every port and connection follows)
p = SES + "/AIAYN_Track2_v5.ardour"; x = open(p, encoding="utf-8").read()
for a, b in (("15 Key Clicks trigger (sampler)", "16 The Voice (Helm)"), ("09 Crowd trigger (replace with sampler)", "17 Violin (shadow of the Voice)"),
             ("06 Muted Guitar (Zyn pluck; swap to sfizz)", "06 Guitar (Zyn, Track 3 patch)"),
             ("25 E6 RING + SILENCE", "25 AIR (wind at the top, E6 ring)")):
    assert a in x, a; x = x.replace(a, b)
open(p, "w", encoding="utf-8").write(x)
t = ET.parse(p).getroot(); ids = [e.get("id") for e in t.iter() if e.get("id")]
dup = {i for i in ids if ids.count(i) > 1} if len(ids) != len(set(ids)) else set()
print("wrote", p, "| elements", len(ids), "| duplicate ids", len(dup), "| end of song at", round(sc(82) / SC, 2), "s")
