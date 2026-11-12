"""v8 snapshot: reads AIAYN_Track2_v7.ardour (as the user last saved it), writes AIAYN_Track2_v8.ardour. Nothing else is changed.
Run v8_music.py and v8_audio.py first. Every number in MIX was set against a measured stem.

  kept      the user's v7 edits: chip-arp intro notes deleted, Voice region ending at bar 71, Pad region trim, the Voice's
            mute and Helm-volume lanes, 11 Lead muted
  sources   every MIDI source points at a V8 copy, so saving v8 in Ardour can never rewrite a file v7 uses
  drums     warm chain on the Drum Bus; the fader is now the LAST processor of the Drum Bus, the Distorted Drum Bus and
            the Vocal Bus, so a fader move also closes the reverb and delay behind it; both drum buses close before TARGET
  tails     Vocal Bus: the echo is off from bar 70 and the bus closes after the Voice's last note (bar 71);
            Bass Bus and Instruments close at the cut; the key-click region after TARGET is muted
  new       18 Flute (Helm) and 19 GHOST (the user's voice, granular), both into the Vocal Bus
usage: python3 v8_snapshot.py [session_dir] [--force]"""
import sys, os, copy, json, re, base64, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v5lib import *

SES = next((a for a in sys.argv[1:] if not a.startswith("--")), "2/Track2_Ardour")
MIX = {
    "drum_fader_db": -1.5, "dist_fader_db": -16.0,
    "drum_tape": {"tone_treble": 0.45, "tape_saturation": 0.68},
    "drum_eq": {"freql": 90, "gl": 1.5, "freq1": 380, "g1": -2.5, "bw1": 1.0, "freq2": 1600, "g2": 0, "freq3": 3800, "g3": -2.0, "bw3": 1.3,
                "freq4": 6000, "g4": 0, "freqh": 6000, "gh": -3},
    "drum_room": {"dry_level": 62, "early_level": 20, "high_cut": 5500},
    "drum_comp": {"att": 6, "rel": 140, "rat": 3, "thr": -22, "mak": 5},
    "flute_fader_db": -20.0, "flute_pan": 0.62, "ghost_fader_db": -16.0,
    "flute_patch": {"osc_1_waveform": 0, "osc_1_volume": 0.75, "osc_1_transpose": 0, "osc_2_waveform": 1, "osc_2_transpose": 0, "osc_2_volume": 0.2, "osc_2_tune": 0.03,
                    "noise_volume": 0.06, "sub_volume": 0, "filter_on": 1, "cutoff": 98, "resonance": 0.2, "keytrack": 0.6, "fil_env_depth": 6,
                    "fil_attack": 0.35, "fil_decay": 1.2, "fil_sustain": 0.7, "amp_attack": 0.33, "amp_decay": 1.2, "amp_sustain": 0.85, "amp_release": 0.55,
                    "legato": 1, "portamento": -6.5, "velocity_track": 0.5, "mono_lfo_1_sync": 0, "mono_lfo_1_frequency": 2.35, "mono_lfo_1_amplitude": 0,
                    "mono_lfo_1_waveform": 0, "mod_attack": 0.95, "mod_decay": 1.5, "mod_sustain": 1, "mod_release": 0.5,
                    "modulations": [{"source": "mono_lfo_1", "destination": "osc_1_tune", "amount": 0.12}, {"source": "mono_lfo_1", "destination": "osc_2_tune", "amount": 0.12},
                                    {"source": "mod_envelope", "destination": "mono_lfo_1_amplitude", "amount": 1.0}]},
}
s = Session(SES + "/AIAYN_Track2_v7.ardour"); r = s.r
tmap = sorted((float(t.get("quarters").split(":")[0]), int(t.get("sclock")), float(t.get("npm"))) for t in r.find("TempoMap").find("Tempos"))
def sc(bar):                                                 # bar (1-based, fractional) -> superclock
    q = (bar - 1) * 4; q0, s0, npm = [x for x in tmap if x[0] <= q][-1]
    return int(round(s0 + (q - q0) * 60 / npm * SC))
def bt(bar): return round((bar - 1) * 4 * BT)                # bar -> beat-time ticks
CUT = sc(72); MF = SES + "/interchange/Track2_Ardour/midifiles/"

# ---------------------------------------------------------------- sources: V8 copies only
for src in r.find("Sources"):
    n = src.get("name")
    if src.get("type") == "midi" and n[:3] in ("V6_", "V7_"):
        assert os.path.exists(MF + "V8_" + n[3:]), n
        src.set("name", "V8_" + n[3:])

# ---------------------------------------------------------------- helpers
def gain_lane(prefix): return next(a for a in s.amp(prefix).iter("AutomationList") if a.get("automation-id") == "gain")
def events(al): return [(int(a[1:]), float(b)) for a, b in (ln.split() for ln in (al.findtext("events") or "").strip().split("\n") if ln.strip())]
def param(route, plugin, sym, pts):                          # plugin parameter lane, in beat time
    p = s.proc(route, plugin); n = next(c.get("parameter") for c in p.findall("Controllable") if c.get("symbol") == sym)
    au = p.find("Automation"); al = next((a for a in au if a.get("automation-id") == "parameter-" + n), None)
    if al is None:
        al = copy.deepcopy(au[0]); al.set("id", s.new_id()); al.set("automation-id", "parameter-" + n); au.append(al)
    al.set("interpolation-style", "Linear"); al.set("state", "Play"); al.set("time-domain", "BeatTime")
    for e in al.findall("events"): al.remove(e)
    ET.SubElement(al, "events").text = "".join("b%d %.6g\n" % (bt(b), v) for b, v in sorted(pts))
def fader_last(bus):                                         # the fader becomes the last processor: it now closes the plugins' tails too
    rt = s.route(bus); amp = s.amp(bus); rt.remove(amp)
    rt.insert(list(rt).index(next(p for p in rt.findall("Processor") if p.get("type") == "meter")), amp)
def comment(prefix, text):
    rt = s.route(prefix); c = rt.find("Comment")
    if c is None: c = ET.SubElement(rt, "Comment")
    c.text = text
locs = r.find("Locations")
def marker(bar, name):
    m = copy.deepcopy(next(x for x in locs if x.get("flags") == "IsMark")); b = "b%d" % bt(bar)
    m.set("id", s.new_id()); m.set("name", name); m.set("start", b); m.set("end", b); locs.append(m)

def clone_track(src_prefix, name, order):
    """a new track: a copy of src with fresh ids, its own empty playlist, no automation, connected to the Vocal Bus"""
    src = s.route(src_prefix); old = src.get("name"); new = copy.deepcopy(src); ids = {}
    for e in new.iter():
        if e.get("id"): ids[e.get("id")] = s.new_id(); e.set("id", ids[e.get("id")])
        for k, v in e.attrib.items():
            if old in v: e.set(k, v.replace(old, name))
    for p in new.findall("Processor"):                       # plugin state folders follow their processor
        o = next(k for k, v in ids.items() if v == p.get("id")); lv2 = p.find("lv2"); od = os.path.join(SES, "plugins", o)
        if lv2 is not None and os.path.isdir(od):
            shutil.copytree(os.path.join(od, lv2.get("state-dir")), os.path.join(SES, "plugins", p.get("id"), lv2.get("state-dir")), dirs_exist_ok=True)
    for al in new.iter("AutomationList"):
        al.set("state", "Off")
        for e in al.findall("events"): al.remove(e)
    for rt in r.iter("Route"):                               # make room in the track order
        pi = rt.find("PresentationInfo")
        if int(pi.get("order")) >= order: pi.set("order", str(int(pi.get("order")) + 1))
    new.find("PresentationInfo").set("order", str(order))
    tb = next(p for p in new.findall("Processor") if p.get("type") == "triggerbox")
    tb.set("order", str(1 + max(int(p.get("order")) for p in r.iter("Processor") if p.get("type") == "triggerbox")))
    kind = "midi-playlist" if new.get("default-type") == "midi" else "audio-playlist"
    opl = next(p for p in r.find("Playlists") if p.get("id") == src.get(kind)); pl = copy.deepcopy(opl)
    for rg in pl.findall("Region"): pl.remove(rg)
    pl.set("id", s.new_id()); pl.set("name", name); pl.set("orig-track-id", new.get("id")); new.set(kind, pl.get("id")); r.find("Playlists").append(pl)
    for io in new.findall("IO"):
        if io.get("direction") == "Output":
            for i, port in enumerate(p for p in io.findall("Port") if p.get("type") == "audio"):
                for c in port.findall("Connection"): port.remove(c)
                ET.SubElement(port, "Connection").set("other", "Vocal Bus/audio_in %d" % (i + 1))
    vin = next(io for io in s.route("Vocal Bus").findall("IO") if io.get("direction") == "Input")
    for i, port in enumerate(vin.findall("Port")): ET.SubElement(port, "Connection").set("other", "%s/audio_out %d" % (name, i + 1))
    r.find("Routes").append(new)
    return new, pl

# ---------------------------------------------------------------- 1. drums: warm chain, fader last, closed before TARGET
for sym, v in MIX["drum_tape"].items(): s.port("Drum Bus", "CHOWTapeModel", sym, v)
for sym, v in MIX["drum_eq"].items(): s.port("Drum Bus", "ACE EQ", sym, v)
for sym, v in MIX["drum_room"].items(): s.port("Drum Bus", "Dragonfly Hall", sym, v)
for sym, v in MIX["drum_comp"].items(): s.port("Drum Bus", "ACE Compressor", sym, v)
param("Drum Bus", "Dragonfly Hall", "late_level", [(1, 5), (50.9, 5), (51, 16), (54, 10), (56.9, 6), (57, 5), (60.9, 5), (62.5, 13), (72, 13)])
for bus, db, close in (("Drum Bus", MIX["drum_fader_db"], 63.0), ("Distorted Drum Bus", MIX["dist_fader_db"], 61.0)):
    fader_last(bus); g = s.fader_db(bus, db); s.mute(bus, False)
    s.set_events(gain_lane(bus), [(0, g), (sc(close - .08), g), (sc(close), 0)])

# ---------------------------------------------------------------- 2. tails
fader_last("Vocal Bus")
s.set_events(gain_lane("Vocal Bus"), [(0, 1.0), (sc(71.0), 1.0), (sc(71.2), 0.35), (sc(71.375), 0)])   # the Voice stops at bar 71 (the user's trim); its room closes by beat 2.5
param("Vocal Bus", "ACE Delay", "drywet", [(1, 16), (50.95, 16), (51, 27), (53.9, 27), (54.05, 16), (69.9, 16), (70, 0), (73, 0)])
param("Vocal Bus", "ACE Delay", "feedback", [(1, 22), (50.95, 22), (51, 40), (53.9, 40), (54.05, 22), (73, 22)])
for bus in ("Bass Bus", "Instruments"):                      # nothing of the band survives the cut
    al = gain_lane(bus); ev = events(al); s.set_events(al, ev + [(CUT - SC // 50, ev[-1][1]), (CUT, 0)])
for pl in r.find("Playlists"):
    for rg in pl.findall("Region"):
        if rg.get("name").startswith("CLICKS final"): rg.set("muted", "1")           # typewriter clicks are percussion: none after TARGET

# ---------------------------------------------------------------- 3. Lift -> Lights On
# the shaft grows as the lift rises, so the lift's last chord rings into the two beats of nobody
param("Instruments", "Dragonfly Hall", "late_level", [(1, 0), (45, 0), (50.9, 7), (51, 34), (54, 34), (55.5, 8), (56.9, 0)])

fl, pl = clone_track("16 The Voice", "18 Flute (Helm, finishes the phrase)", 25)
helm = next(p for p in fl.findall("Processor") if p.get("name") == "Helm"); st = os.path.join(SES, "plugins", helm.get("id"), helm.find("lv2").get("state-dir"), "state.ttl")
t = open(st).read(); m = re.search(r'(<urn:juce:stateBinary> """)(.*?)(""")', t, re.S)
j = json.loads(base64.b64decode(m.group(2)).decode().rstrip("\x00")); j["settings"].update(MIX["flute_patch"]); j["patch_name"] = "Flute (the one who finishes the phrase)"
open(st, "w").write(t[:m.start(2)] + base64.encodebytes(json.dumps(j, indent=2).replace("\n", "\r\n").encode() + b"\x00").decode() + t[m.end(2):])
srcs = r.find("Sources"); ms = copy.deepcopy(next(x for x in srcs if x.get("name") == "V8_16_Voice.mid")); ms.set("id", s.new_id()); ms.set("name", "V8_18_Flute.mid"); srcs.append(ms)
rg = copy.deepcopy(next(p for p in r.find("Playlists") if p.get("name").startswith("16 The Voice")).find("Region"))
rg.set("id", s.new_id()); rg.set("name", "Flute"); rg.set("length", "b%d@b0" % bt(72)); rg.set("source-0", ms.get("id")); rg.set("master-source-0", ms.get("id")); pl.append(rg)

gh, gpl = clone_track("25 AIR", "19 GHOST (your voice, granular)", 26)
AF = os.path.join(SES, "interchange/Track2_Ardour/audiofiles"); n = (os.path.getsize(os.path.join(AF, "V8_ghost%L.wav")) - 44) // 4; length = n * (SC // 48000); gid = []
tmpl = next(x for x in srcs if x.get("type") == "audio")
for ch in "LR":
    e = copy.deepcopy(tmpl); e.set("name", "V8_ghost%%%s.wav" % ch); e.set("id", s.new_id()); e.set("channel", "0"); srcs.append(e); gid.append(e.get("id"))
    w = copy.deepcopy(r.find("Regions")[0]); w.set("name", "V8_ghost%%%s" % ch); w.set("id", s.new_id()); w.set("length", "a%d@a0" % length)
    w.set("source-0", gid[-1]); w.set("master-source-0", gid[-1]); r.find("Regions").append(w)
g = copy.deepcopy(next(p for p in r.find("Playlists") if p.get("name").startswith("20 DRONE")).find("Region"))
for e in g.iter():
    if e.get("id"): e.set("id", s.new_id())
g.set("name", "GHOST: your voice inside the Voice (bars 51-53)"); g.set("start", "a0"); g.set("sync-position", "a0"); g.set("length", "a%d@a%d" % (length, sc(51))); g.set("scale-amplitude", "1")
for k, v in (("source-0", gid[0]), ("source-1", gid[1]), ("master-source-0", gid[0]), ("master-source-1", gid[1])): g.set(k, v)
env = g.find("Envelope")
if env is not None: env.find("AutomationList").find("events").text = "a0 1\na%d 1\n" % length
gpl.append(g)

for prefix, db, pan in (("18 Flute", MIX["flute_fader_db"], MIX["flute_pan"]), ("19 GHOST", MIX["ghost_fader_db"], 0.5)):
    s.fader_db(prefix, db); s.pan(prefix, pan); s.mute(prefix, False)
gf = s.fader_db("18 Flute")                                  # the flute starts far away and comes near as the light arrives
s.set_events(gain_lane("18 Flute"), [(0, gf * .5), (sc(53.5), gf * .5), (sc(54.25), gf), (sc(72), gf)])

# ---------------------------------------------------------------- markers
for l in locs:
    n = l.get("name")
    if n.startswith("DRUMS END HERE"):
        l.set("name", "DRUMS END HERE: the foot closes the hat on beat 3, beat 4 is air. No drums from TARGET on"); l.set("start", "b%d" % bt(62.5)); l.set("end", "b%d" % bt(62.5))
    if n.startswith("HELD at 64 BPM"): l.set("name", "HELD at 64 BPM: the Voice stops here (your trim); its room closes by beat 2.5")
    if n.startswith("LIGHTS ON"): l.set("name", "LIGHTS ON: G - D - C7; the flute resolves to G; the ghost is cut off")
marker(51.125, "the ghost: your own voice, frozen on B, inside the Voice")
marker(53.5, "flute: F, F sharp, into the light; then Track 3's hook complete (5-3-4-1), meeting the Voice on G")
marker(61, "the drummer's farewell: he leaves by the door he came in (bars 5-8 backwards)")

# ---------------------------------------------------------------- every changed route says what it is for
comment("Drum Bus", "v8 chain, in this order. 1 CHOW Tape: saturation, treble tone lowered. 2 ACE EQ: +1.5 dB below 90 Hz, -2.5 dB at 380 Hz, -2 dB at 3.8 kHz, "
        "high shelf -3 dB from 6 kHz (measured: the kit carried everything above 2 kHz in the whole mix). 3 Dragonfly Hall as a small dark room (0.4 s, early reflections up, "
        "top cut at 5.5 kHz); its 'late level' is automated: 5 normally, 16 at Lights Out, 13 as he leaves. 4 ACE Compressor 3:1, attack 6 ms: rounds the stick. "
        "5 THE FADER IS LAST, so it also closes the room: its automation shuts the bus at bar 63 (TARGET). A drum note written after bar 62 will not sound; "
        "to change that, edit the gain automation of this bus.")
comment("Distorted Drum Bus", "Parallel crushed kit, kick and snare only, bars 29-60: Gx amp > tape > Zyn distortion > fader (last). The fader automation closes the bus at bar 61.")
comment("01 Drums A", "The drummer (v8_music.py). Blonde Bop note map: 36 kick, 37 side stick, 38 snare, 40 snare edge, 41/43 floor tom centre/edge, 45 tom, 42 hat, "
        "46 half-open, 48 open, 44 pedal, 49 crash, 51 ride. v8 touch: hats stay under velocity 77 (the kit's third layer is soft and dark; the fourth is 7 kHz), "
        "half-open hats under 55, crashes under 81, rim under 63, no ride bell. Last note: the pedal hat on beat 3 of bar 62.")
comment("01b Drums B", "Copy of the loud kicks and snares of 01 Drums A, bars 29-60, sent to the Distorted Drum Bus. Its region starts at bar 29.")
comment("Vocal Bus", "v8: compressor > EQ > hall (2.4 s) > delay > FADER (last, so it closes the hall and the delay). The delay opens at Lights Out (wet 27, feedback 40, "
        "bars 51-53) and is off from bar 70. The fader automation closes the bus between beat 1 and beat 2.5 of bar 71, after the Voice's last note. "
        "Carries: 16 The Voice, 17 Violin, 18 Flute, 19 GHOST.")
comment("18 Flute", "Helm: a sine with a little triangle and breath noise, slow attack, vibrato that arrives late. Seven notes, bars 53-55. "
        "The fader automation brings it from far to near as the lights come on.")
comment("19 GHOST", "Audio made by v8_audio.py from your Take424 (the held B3 and B flat), cleaned, tuned and frozen by granular synthesis. Bars 51-53 only. Mute this track to remove it.")
comment("Instruments", "v8: the hall's late level now also rises through the lift (0 at bar 45 to 7 at bar 51), then Lights Out as in v7 "
        "(high shelf -14 dB, 5 s hall, bars 51-53). The fader automation closes the bus at the cut (bar 72).")
comment("Bass Bus", "v8: the fader automation closes the bus at the cut (bar 72); the last bass note used to ring about half a second past it.")
comment("21 KEY CLICKS", "v8: the region 'CLICKS final+slide (bars 65-71)' is muted (no percussion after TARGET). Un-mute the region to bring the typewriter back.")

out = SES + "/AIAYN_Track2_v8.ardour"; assert not os.path.exists(out) or "--force" in sys.argv, out + " exists (pass --force to rebuild it)"
s.save(out)
ids = [e.get("id") for e in ET.parse(out).getroot().iter() if e.get("id")]
print("wrote", out, "| elements", len(ids), "| duplicate ids", len(ids) - len(set(ids)))
