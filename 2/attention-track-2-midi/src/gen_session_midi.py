"""The MIDI version of the short edit: same mix, with the pitched parts as editable MIDI tracks.

Pass "print" bounces the summed instrument bus so the crack and glitch edits can be printed;
pass "final" adds the window gating and that print, and Track 3's toy piano at the end.
"""
import json, sys
from song import *
from make_smf import PARTS, smf, tempo_track, track_bytes, tick, vlq
from sfizzstate import sfizz_state

MODE = sys.argv[1] if len(sys.argv) > 1 else "final"
L = []


def c(cid, **p):
    L.append(cid + " " + json.dumps(p))


S_ = lambda beat: int(float(T(beat)) * SR)
SFIZZ = "vst3:E8FAB71815ED46E38B5983101E12993F"
DEXED = "vst3:ABCDEF019182FAEB4447534244657864"
SFZ = {"Bass": "bass", "Rhodes": "rhodes", "Piano": "piano", "Guitar Clean": "guitar-clean", "Guitar Mutes": "guitar-mute", "Strings": "strings",
       "Trumpet": "trumpet", "Tenor": "tenor-sax", "Trombone": "trombone", "Sarangi": "sarangi-fiddle", "Bansuri": "bansuri-flute", "Choir": "choir"}
TRIM = json.load(open("gains.json"))
MIDI_TRACKS = list(SFZ)
AUDIO = "Kick Snare Hats Tabla Dhol Claps LeadVox Close GangVox Crowd Applause Hum Tone".split()

if MODE == "final":
    # Track 3's toy piano: created with Dexed (switching an imported track to Dexed leaves it silent),
    # first, so its clip id is known: track 1, clip 2. Notes come from the phrase file's ticks.
    import base64
    from make_toy import NOTES, t0 as TOY_T0
    c("track.new", kind="instrument", format="stereo", name="Track 3 Toy Piano", instrument=DEXED)
    c("mix.insert_state", track="Track 3 Toy Piano", slot="instrument", state=base64.b64encode(open(f"{OUT}/src/dexed_toy_piano.state", "rb").read()).decode())
    c("midi.new_clip", track="Track 3 Toy Piano", start=S_(B(SEC["Outro"][0])), end=S_(B(TOTAL_BARS * 4 / 4 + 1)))
    _c0 = tick(float(T(B(SEC["Outro"][0]))))
    for b_, l_, p_, v_ in NOTES:
        s_ = TOY_T0 + (b_ - 1.5) * 60 / 128
        c("midi.note_add", clip=2, pitch=p_, start_ticks=tick(s_) - _c0, length_ticks=tick(s_ + l_ * 60 / 128) - tick(s_), velocity=v_)
for k, (name, stem, ch, prog) in enumerate(PARTS):
    c("file.import_midi", path=f"{OUT}/midi/parts/{name}.mid", tempo_map=(k == 0))
c("track.rename", track="Guitar", name="Guitar Clean")
for t in MIDI_TRACKS:
    c("mix.instrument", track=t, plugin=SFIZZ)
    c("mix.insert_state", track=t, slot="instrument", state=sfizz_state(f"{OUT}/sfz/{SFZ[t]}/{SFZ[t]}.sfz"))
    # Matches each sfizz instrument to the level fluidsynth gave the same notes.
    c("mix.trim", tracks=[t], db=TRIM["Guitar" if t.startswith("Guitar") else t])
for t in AUDIO:
    c("track.new", kind="audio", format="stereo", name=t)
    c("file.import_audio", path=f"{OUT}/stems/{t}.wav", track=t, at=0)
if MODE == "final":
    c("track.new", kind="audio", format="stereo", name="Crack Print")
    c("file.import_audio", path=f"{OUT}/stems/CrackPrint.wav", track="Crack Print", at=0)
for b in ("Room", "Plate", "Echo", "Drums", "Horns", "Ride", "Inst", "Gtr"):
    c("mix.new_bus", name=b)
c("track.new", rows=[{"kind": "aux", "format": "stereo", "name": n} for n in ("Guitar", "Instruments", "Drum Bus", "Horn Bus", "Ride Bus", "Room Return", "Plate Return", "Echo Return")])
for aux, bus in (("Guitar", "Gtr"), ("Instruments", "Inst"), ("Drum Bus", "Drums"), ("Horn Bus", "Horns"), ("Ride Bus", "Ride"), ("Room Return", "Room"), ("Plate Return", "Plate"), ("Echo Return", "Echo")):
    c("track.input", tracks=[aux], input=bus)
c("track.output", tracks=["Kick", "Snare", "Hats", "Tabla", "Dhol"], output="Drums")
c("track.output", tracks=["Trumpet", "Tenor", "Trombone"], output="Horns")
c("track.output", tracks=["Guitar Clean", "Guitar Mutes"], output="Gtr")
# Every instrument meets on one bus, so its sum can be printed for the crack.
c("track.output", tracks=["Bass", "Rhodes", "Piano", "Strings", "Sarangi", "Bansuri", "Choir", "Guitar", "Horn Bus"], output="Inst")
c("track.output", tracks=["Drum Bus", "Instruments", "Claps", "GangVox", "Crowd", "Applause"] + (["Crack Print"] if MODE == "final" else []), output="Ride")

src = open("gen_session.py").read()
exec(src[src.index("EQ, CO, SA, PR"):src.index("SL = \"abcdefghij\"")])
SL = "abcdefghij"
for t, chain in FX.items():
    for i, (pl, pr) in enumerate(chain):
        c("mix.insert", track=t, slot=SL[i], plugin=pl, params=pr)
exec(src[src.index("SEND = ["):src.index("for t, b, db in SEND:")])
if MODE == "final":
    SEND += [("Crack Print", "Plate", -9), ("Crack Print", "Room", -18), ("Crack Print", "Echo", -18), ("Track 3 Toy Piano", "Plate", -10)]
for t, b, db in SEND:
    c("mix.send", track=t, bus=b, level_db=db)
exec(open("levels.py").read())
VOL["Track 3 Toy Piano"] = TOY_DB = -16.0
VOL["Crack Print"] = 0.0
for t, db in VOL.items():
    if MODE == "final" or t not in ("Track 3 Toy Piano", "Crack Print"):
        c("mix.volume", tracks=[t], db=db)
exec(src[src.index("PAN = {"):src.index("c(\"track.new\", kind=\"master\"")])
c("track.new", kind="master", format="stereo", name="Master 1")
exec(src[src.index("c(\"mix.insert\", track=\"Master 1\", slot=\"a\""):src.index("def curve(")])
exec(src[src.index("def curve("):src.index("open(f\"{OUT}/build.script\"")])

if MODE == "print":
    c("file.bounce_mix", path=f"{OUT}/tmp/inst_bus.wav", source="Inst", normalize=False, dither=False)
    open(f"{OUT}/tmp/print.script", "w").write("\n".join(L) + "\n")
    sys.exit(0)

# Gating: where the old stems were silenced, cut or edited, the MIDI tracks drop out (their sends with
# them) and the print plays the edit.
ps = open("post.py").read()
ns = {}
exec(ps[:ps.index("for name in NAMES")], ns)
END = S_(TOTAL_BARS * 4 + 4)
WIN = [(S_(a), S_(e), 72) for a, e, _ in SILENCE] + [(S_(CUT), END, 48)]
for beat, ln in ns["GL"]:
    a = S_(beat)
    Lg = S_(beat + ln) - a
    WIN.append((a + Lg, a + 3 * Lg, 0))
WIN.append((S_(CRACK_A), S_(CRACK_F), 0))
br, bu = SEC["Bridge"][0], SEC["Build"][0]
ride = {"Sarangi": [(S_(x * 4), d) for x, d in [(0, 0), (br - .01, 0), (br, -6), (bu - .01, -6), (bu, 0)]]}


def level(t, at):
    base = 0.0 if t.startswith("Guitar ") else VOL[t]
    if t in ride:
        xs, ys = zip(*ride[t])
        return base + float(np.interp(at, xs, ys))
    return base


for t in MIDI_TRACKS:
    for a, b, fade in sorted(WIN):
        if fade:
            c("automation.set_point", track=t, param="volume", at=a, value=level(t, a))
            c("automation.set_point", track=t, param="volume", at=a + fade, value=-144)
        else:
            c("automation.set_point", track=t, param="volume", at=a - 1, value=level(t, a))
            c("automation.set_point", track=t, param="volume", at=a, value=-144)
        if b < END:
            c("automation.set_point", track=t, param="volume", at=b - 1, value=-144)
            c("automation.set_point", track=t, param="volume", at=b, value=level(t, b))
# The song ends on the toy piano's tail: a short master fade, then Track 3.
END_T = float(open(f"{OUT}/tmp/end_seconds.txt").read())
c("automation.set_point", track="Master 1", param="volume", at=int((END_T - 1.2) * SR), value=0)
c("automation.set_point", track="Master 1", param="volume", at=int(END_T * SR), value=-50)
open(f"{OUT}/build.script", "w").write("\n".join(L) + "\n")
json.dump([(a, b) for a, b, f in WIN if f == 0], open(f"{OUT}/tmp/print_windows.json", "w"))
print(len(L), "lines", len(WIN), "windows")
