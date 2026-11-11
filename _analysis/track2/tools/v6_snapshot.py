"""v5 snapshot: reads AIAYN_Track2_v4.ardour, writes AIAYN_Track2_v6.ardour. No earlier snapshot or MIDI file is changed.
Run v5_audio.py and v6_music.py first.

  structure  71 bars: lift 45-50, 13th floor 51-56, final chorus in F 57-66, the drop 67-71
  sounds     Track 3's real bass and guitar patches (both were the empty Zyn default);
             Track 3's sitar and glockenspiel loaded into the two samplers (both were empty and silent);
             two unused trigger tracks become the Voice (Helm) and its shadow, a violin, on the Vocal Bus
  mix        fader, pan, bus and master settings measured from stems (see STEP_F_v5.md)
  automation cheers, pad, choir, music box, lead, voice, chip-arp pan, drum-room depth
usage: python3 v6_snapshot.py [session_dir] [mix.json]"""
import sys, os, re, copy, glob, json, shutil, base64
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v5lib import *

SES = sys.argv[1] if len(sys.argv) > 1 else "2/Track2_Ardour"
HERE = os.path.dirname(os.path.abspath(__file__))
MIX = json.load(open(sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "v6_mix.json")))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
T3 = os.path.join(ROOT, "3/test")
s = Session(SES + "/AIAYN_Track2_v4.ardour"); r = s.r
# ---------------------------------------------------------------- tempo map (old bars 45-58 are replaced by 12 new bars: 45-56)
tm = r.find("TempoMap"); tempos = tm.find("Tempos"); old = list(tempos)
old_map = sorted((float(t.get("quarters").split(":")[0]), int(t.get("sclock")), float(t.get("npm"))) for t in old)
def sc_of(q, m):
    q0, s0, npm = [x for x in m if x[0] <= q][-1]
    return int(round(s0 + (q - q0) * 60 / npm * SC))
def q_of(sclock, m):
    q0, s0, npm = [x for x in m if x[1] <= sclock][-1]
    return q0 + (sclock - s0) / SC * npm / 60
SHIFT_Q = -8; OLD_FINAL_Q = 232                               # old bar 59 (final chorus) is new bar 57
plan = [(0, 128.0), (200, 122.0), (208, 125.0), (216, 128.0),                     # bar 51: the wheel stops; the clock comes back
        (220, 126.0), (221, 122.0), (222, 118.0), (223, 113.0), (224, 128.0)]     # bar 56 sags into the final chorus
plan += [(q + SHIFT_Q, npm) for q, _, npm in old_map if q >= 272]                 # the slide, untouched
new_map = []; sclock = 0
for i, (q, npm) in enumerate(plan):
    if i: sclock += (q - plan[i - 1][0]) * 60 / plan[i - 1][1] * SC
    new_map.append((q, int(round(sclock)), npm))
for t in old: tempos.remove(t)
for q, sclock, npm in new_map:
    t = copy.deepcopy(old[0]); t.set("npm", repr(npm)); t.set("enpm", repr(npm)); t.set("sclock", str(sclock))
    t.set("quarters", "%d:0" % q); t.set("bbt", "%d|%d|0" % (q // 4 + 1, q % 4 + 1)); tempos.append(t)
def sc(bar): return sc_of((bar - 1) * 4, new_map)

# ---------------------------------------------------------------- sources, regions, markers
swap = {"V3_01_Drums_A.mid": "V6_01_Drums_A.mid", "V3_01b_Drums_B.mid": "V6_01b_Drums_B.mid", "V3_02_Bass.mid": "V6_02_Bass.mid",
        "V3_03_Rhodes.mid": "V6_03_Rhodes.mid", "04_Chip_Arp.mid": "V6_04_Chip_Arp.mid", "H_05_Pad.mid": "V6_05_Pad.mid",
        "H_06_Muted_Guitar.mid": "V6_06_Guitar.mid", "08_Robot_Choir.mid": "V6_08_Robot_Choir.mid", "V3_10_Game_FX.mid": "V6_10_Game_FX.mid",
        "V3_11_Lead_Synth.mid": "V6_11_Lead_Synth.mid", "V4_12_Sitar.mid": "V6_12_Sitar.mid", "V3_13_Toy_Piano.mid": "V6_13_Toy_Piano.mid",
        "V4_14_Music_Box.mid": "V6_14_Music_Box.mid", "15_Key_Clicks_trigger.mid": "V6_16_Voice.mid", "09_Crowd_trigger.mid": "V6_17_Violin.mid"}
for src in r.iter("Source"):
    if src.get("name") in swap:
        new = swap.pop(src.get("name")); assert os.path.exists(os.path.join(SES, "interchange/Track2_Ardour/midifiles", new)), new
        src.set("name", new)
assert not swap, swap
END_B = 72 * 4 * BT; OLD_LIFT_B = 176 * BT; OLD_FINAL_B = OLD_FINAL_Q * BT; SHIFT_B = SHIFT_Q * BT
for pl in r.find("Playlists"):
    for rg in pl.findall("Region"):
        ln, pos = rg.get("length").split("@")
        if rg.get("type") == "midi":
            P = int(pos[1:]); rg.set("length", "b%d@b%d" % (END_B - P, P))
            if rg.get("name").startswith("15_Key"): rg.set("name", "Voice")
            if rg.get("name").startswith("09_Crowd"): rg.set("name", "Violin")
        else:
            P = int(pos[1:])
            if P >= sc_of(OLD_FINAL_Q, old_map): rg.set("length", "%s@a%d" % (ln, sc_of(q_of(P, old_map) + SHIFT_Q, new_map)))
locs = r.find("Locations")
for l in list(locs):
    v0 = int(l.get("start")[1:])
    if l.get("flags") == "IsMark" and OLD_LIFT_B <= v0 < OLD_FINAL_B: locs.remove(l); continue
    for k in ("start", "end"):
        v1 = int(l.get(k)[1:])
        if v1 >= OLD_FINAL_B: l.set(k, "b%d" % (v1 + SHIFT_B))
    if l.get("name").startswith("FINAL"): l.set("name", "FINAL in F major (a semitone up): the Voice stays, above the hook")
    if l.get("name").startswith("SLIDE"): l.set("name", "THE DROP. Regret: Dm, Bm7b5, E7sus4. The Voice starts Track 3's hook and cannot finish it")
def marker(bar, name):
    m = copy.deepcopy(next(x for x in locs if x.get("flags") == "IsMark")); b = "b%d" % round((bar - 1) * 4 * BT)
    m.set("id", s.new_id()); m.set("name", name); m.set("start", b); m.set("end", b); locs.append(m)
marker(45, "LIFT: twelve floors in six bars (violin: one rising note per floor)")
marker(48, "floor 7 (Bb): the drawing")
marker(51, "13th FLOOR: a waltz, 8 bars of 3 inside 6 bars of 4 (the Voice)")
marker(54, "lights on: G - D - C7 (Track 1's 'class is done', but C is now the way out)")
marker(20.75, "one beat of air")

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
def add_audio(track, base, pos, name, fade_gain=1.0, max_len=None):
    AF = os.path.join(SES, "interchange/Track2_Ardour/audiofiles"); n = (os.path.getsize(os.path.join(AF, base + "%L.wav")) - 44) // 4
    full = n * (SC // 48000); length = min(full, max_len) if max_len else full; srcs = r.find("Sources"); tmpl = next(x for x in srcs if x.get("type") == "audio"); ids = []
    for c, ch in enumerate("LR"):
        e = copy.deepcopy(tmpl); e.set("name", "%s%%%s.wav" % (base, ch)); e.set("id", s.new_id()); e.set("channel", "0"); srcs.append(e); ids.append(e.get("id"))
        w = copy.deepcopy(r.find("Regions")[0]); w.set("name", "%s%%%s" % (base, ch)); w.set("id", s.new_id()); w.set("length", "a%d@a0" % full)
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
add_audio("25 E6", "V5_wind", sc(50.75), "WIND at the top of the wheel", max_len=sc(57) - sc(50.75))
add_audio("25 E6", "V5_wind", sc(67), "WIND after the drop", max_len=sc(72) - sc(67))
add_audio("25 E6", "V5_ring", sc(72), "E6 RING after the cut")
s.mute("11 Lead", True)                                      # the user muted the lead in v5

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

ch = [(1, .3)]                                               # the cheers
def cheer(b, peak, tail=2.0, rest=.45): ch.extend([(b - .06, rest), (b + .2, peak), (b + tail, rest)])
cheer(8, .6, 1.0, .3); cheer(21, 1.0); cheer(28, .5, 1.0, .25); cheer(37, 1.25); cheer(43, 1.0, 1.5)
ch += [(49, .8), (50, 1.2), (50.95, 1.6), (51.02, .12), (53.9, .12), (54.2, .3), (56.9, 1.2)]       # the top: far below; lights on: they look up
cheer(57, 1.6, 3.0, .6); cheer(63, 1.2, .9, .6); cheer(64, 1.2, .9, .6)
ch += [(65.94, .7), (66.15, 1.8), (66.97, 1.7), (67.0, 0.0), (72, 0.0)]                             # the biggest roar, on YES, switched off
gain("Crowd Bus", ch)
gain("Instruments", [(1, 1), (16.9, 1), (17, .85), (20.9, .85), (21, 1)])                             # the pre-chorus holds back so chorus 1 can arrive
gain("01 Drums A", [(1, .71), (20.9, .71), (21, .94), (36.9, .94), (37, 1), (56.9, 1), (57, 1.06)])  # the kit grows with the song
gain("05 Pad", [(1, 1), (27, 1), (28, .5), (29, 1), (45, .7), (50.9, 1.25), (51, .5), (54, .5), (56.9, .9), (57, 1), (66.95, 1), (67, .6)])
gain("08 Robot Choir", [(1, 1), (47, .9), (48.9, 1.3), (49, 1), (52, .6), (54, .8), (56.9, 1.1), (57, 1), (66.95, 1), (67, .7)])
gain("Bass Bus", [(1, 1), (16.9, 1), (17, .8), (20.9, .8), (21, 1), (50.9, 1), (51, .5), (53.9, .55), (54, .8), (56.9, .9), (57, 1), (66.95, 1), (67, .7)])
gain("14 Music Box", [(1, 1), (44.5, 1), (45, 1.6), (49, 2), (50.9, 2.5), (51, 1.2), (54, 1.4), (56.9, 1.8), (57, 1.2)])
gain("25 E6", [(50.7, 0), (51.1, 1), (54, .6), (56.5, .3), (56.95, 0), (66.95, 0), (67.15, .8), (71.9, .8), (72, 1), (74, 1)])
gain("15 Key", [(50.5, .65), (51, .65), (53.25, 1), (56.9, 1.1), (57, MIX["voice_final"]), (62.97, MIX["voice_final"]), (63.02, 0),   # TARGET cuts it off mid-breath
                (66.9, 0), (67, 1.6), (70, 1.5), (71.9, .9), (72, 0)])
gain("09 Crowd", [(44.9, 1), (50.9, 1.3), (51, 1), (57, 1), (62.97, 1), (63.02, 0)])
sway = [(44.9, .5)]
for f in range(1, 13): sway += [(45 + (f - 1) / 2 + .12, .5 - .02 * f), (45 + (f - 1) / 2 + .37, .5 + .02 * f)]
pan("14 Music Box", sway + [(51, .45), (57, .5)])
cp = MIX["pan"]["04 Chip"]; lights = [(44.9, cp)]            # chip arp: the lights chase left-right, one side per floor
for f in range(1, 13): side = .28 if f % 2 else .72; lights += [(45 + (f - 1) / 2, side), (45 + (f - 1) / 2 + .47, side)]
pan("04 Chip", lights + [(51, cp)])
param("Drum Bus", "Dragonfly Hall", "late_level", [(1, 3), (50.9, 3), (51, 16), (54, 10), (56.9, 6), (57, 3)])

s.save(SES + "/AIAYN_Track2_v6.ardour")
# ---------------------------------------------------------------- names (done on the text so every port and connection follows)
p = SES + "/AIAYN_Track2_v6.ardour"; x = open(p, encoding="utf-8").read()
for a, b in (("15 Key Clicks trigger (sampler)", "16 The Voice (Helm)"), ("09 Crowd trigger (replace with sampler)", "17 Violin (shadow of the Voice)"),
             ("06 Muted Guitar (Zyn pluck; swap to sfizz)", "06 Guitar (Zyn, Track 3 patch)"),
             ("25 E6 RING + SILENCE", "25 AIR (wind at the top, E6 ring)")):
    assert a in x, a; x = x.replace(a, b)
for a, b in (("chandelier returns", "Bm7b5: the Voice holds A"), ("E7sus4: first D natural; satellite", "E7sus4: the Voice tries again and stops on D"),
             ("HELD 64: classroom; projector click", "HELD at 64 BPM: the D hangs")): x = x.replace('name="%s"' % a, 'name="%s"' % b)
open(p, "w", encoding="utf-8").write(x)
t = ET.parse(p).getroot(); ids = [e.get("id") for e in t.iter() if e.get("id")]
dup = {i for i in ids if ids.count(i) > 1} if len(ids) != len(set(ids)) else set()
print("wrote", p, "| elements", len(ids), "| duplicate ids", len(dup), "| end of song at", round(sc(82) / SC, 2), "s")
