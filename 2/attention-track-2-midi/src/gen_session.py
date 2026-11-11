"""Writes the soundcraft-cli script that mixes the stems."""
import json
from song import *

L = []


def c(cid, **p):
    L.append(cid + " " + json.dumps(p))


S_ = lambda beat: int(float(T(beat)) * SR)
TR = "Kick Snare Hats Tabla Dhol Claps Bass Rhodes Piano Guitar Strings Trumpet Tenor Trombone Sarangi Bansuri LeadVox Close GangVox Choir Crowd Applause Hum Tone".split()
c("event.tempo", bpm=112, at=0)
c("event.tempo", bpm=115, at=S_(B(SEC["Chorus"][0] + 9)))
c("event.tempo", bpm=112, at=S_(B(SEC["Bridge"][0])))
c("event.tempo", bpm=118, at=S_(B(SEC["Final Chorus"][0])))
for t in TR:
    c("track.new", kind="audio", format="stereo", name=t)
    c("file.import_audio", path=f"{OUT}/stems/{t}.wav", track=t, at=0)
for b in ("Room", "Plate", "Echo", "Drums", "Horns", "Ride"):
    c("mix.new_bus", name=b)
c("track.new", rows=[{"kind": "aux", "format": "stereo", "name": n} for n in ("Drum Bus", "Horn Bus", "Ride Bus", "Room Return", "Plate Return", "Echo Return")])
c("track.input", tracks=["Drum Bus"], input="Drums")
c("track.input", tracks=["Horn Bus"], input="Horns")
c("track.input", tracks=["Ride Bus"], input="Ride")
c("track.input", tracks=["Room Return"], input="Room")
c("track.input", tracks=["Plate Return"], input="Plate")
c("track.input", tracks=["Echo Return"], input="Echo")
c("track.output", tracks=["Kick", "Snare", "Hats", "Tabla", "Dhol"], output="Drums")
c("track.output", tracks=["Trumpet", "Tenor", "Trombone"], output="Horns")
# Everything but the lead, the hum and the tone rides one fader: that fader is the song opening up.
c("track.output", tracks=["Drum Bus", "Horn Bus", "Claps", "Bass", "Rhodes", "Piano", "Guitar", "Strings", "Sarangi", "Bansuri", "GangVox", "Choir", "Crowd", "Applause"], output="Ride")

EQ, CO, SA, PR, ME, CH_, DS, AP = "eq_7band", "compressor", "saturator", "plate_reverb", "mod_delay", "chorus", "de_esser", "auto_pan"
FX = {
    "Kick": [(EQ, dict(hpf_on=1, hpf_freq=32, low_mid_freq=340, low_mid_gain=-5, low_shelf_freq=75, low_shelf_gain=3, high_mid_freq=3200, high_mid_gain=2)), (CO, dict(threshold=-16, ratio=3, attack=12, release=90))],
    "Snare": [(EQ, dict(hpf_on=1, hpf_freq=110, low_mid_freq=210, low_mid_gain=2.5, high_shelf_freq=6000, high_shelf_gain=3)), (CO, dict(threshold=-18, ratio=3, attack=8, release=110))],
    "Hats": [(EQ, dict(hpf_on=1, hpf_freq=380, high_shelf_freq=9000, high_shelf_gain=2))],
    "Tabla": [(EQ, dict(hpf_on=1, hpf_freq=70, mid_freq=1100, mid_gain=-2, high_mid_freq=3400, high_mid_gain=2))],
    "Dhol": [(EQ, dict(hpf_on=1, hpf_freq=45, low_mid_freq=400, low_mid_gain=-3, high_mid_freq=2600, high_mid_gain=2)), (CO, dict(threshold=-16, ratio=3, attack=6, release=90))],
    "Claps": [(EQ, dict(hpf_on=1, hpf_freq=450, lpf_on=1, lpf_freq=8000))],
    "Bass": [(CO, dict(threshold=-20, ratio=3.5, attack=9, release=110, makeup=2)), (SA, dict(drive=6, tone=4200, mix=45)), (EQ, dict(low_mid_freq=260, low_mid_gain=-1.5, lpf_on=1, lpf_freq=3800))],
    "Rhodes": [(CH_, dict(rate=.5, depth=30, mix=22)), (AP, dict(width=26, rate=96)), (EQ, dict(hpf_on=1, hpf_freq=130, low_mid_freq=320, low_mid_gain=-2))],
    "Piano": [(EQ, dict(hpf_on=1, hpf_freq=140, high_mid_freq=2600, high_mid_gain=1.5))],
    "Guitar": [(CO, dict(threshold=-18, ratio=3, attack=4, release=80)), (EQ, dict(hpf_on=1, hpf_freq=240, mid_freq=1700, mid_gain=3, lpf_on=1, lpf_freq=7500))],
    "Strings": [(EQ, dict(hpf_on=1, hpf_freq=170, high_shelf_freq=7000, high_shelf_gain=-2))],
    "Trumpet": [(EQ, dict(hpf_on=1, hpf_freq=260, high_mid_freq=2600, high_mid_gain=2))],
    "Tenor": [(EQ, dict(hpf_on=1, hpf_freq=160, mid_freq=1200, mid_gain=2))],
    "Trombone": [(EQ, dict(hpf_on=1, hpf_freq=90))],
    "Horn Bus": [(CO, dict(threshold=-16, ratio=2.5, attack=10, release=120))],
    "Sarangi": [(EQ, dict(hpf_on=1, hpf_freq=280, mid_freq=1700, mid_gain=6, mid_q=1.4, lpf_on=1, lpf_freq=6500, high_mid_freq=3600, high_mid_gain=2)), (SA, dict(drive=5, tone=7000, mix=35))],
    "LeadVox": [(EQ, dict(hpf_on=1, hpf_freq=75, low_shelf_freq=170, low_shelf_gain=3.5, low_mid_freq=420, low_mid_gain=-2, high_mid_freq=3000, high_mid_gain=4, high_shelf_freq=7000, high_shelf_gain=5)),
                (DS, {}), (CO, dict(threshold=-24, ratio=3.5, attack=7, release=120, makeup=4)), (SA, dict(drive=4, tone=9000, mix=30))],
    "GangVox": [(EQ, dict(hpf_on=1, hpf_freq=170, low_mid_freq=450, low_mid_gain=-3, high_mid_freq=2700, high_mid_gain=3)), (CO, dict(threshold=-20, ratio=3, attack=8, release=130))],
    "Choir": [(EQ, dict(hpf_on=1, hpf_freq=240, high_shelf_freq=6000, high_shelf_gain=2))],
    "Crowd": [(EQ, dict(hpf_on=1, hpf_freq=220, lpf_on=1, lpf_freq=6000, mid_freq=1400, mid_gain=-2))],
    "Applause": [(EQ, dict(hpf_on=1, hpf_freq=320))],
    "Hum": [(EQ, dict(hpf_on=1, hpf_freq=38, lpf_on=1, lpf_freq=5000))],
    "Drum Bus": [(CO, dict(threshold=-14, ratio=2.5, attack=18, release=140, mix=70)), (SA, dict(drive=4, tone=11000, mix=30))],
    "Room Return": [("room_reverb", dict(mix=100, pre_delay=6, decay=.75, size=42, damping=6500, low_cut=170))],
    "Plate Return": [(PR, dict(mix=100, pre_delay=24, decay=2.1, damping=7500, low_cut=220))],
    "Echo Return": [(ME, dict(time=402, feedback=28, mix=100, lpf=3600, mod_rate=.3, mod_depth=4)), (EQ, dict(hpf_on=1, hpf_freq=260))],
}
# Out of the box: less 200-500 Hz everywhere it piles up, more air on top.
FX["Bansuri"] = [(EQ, dict(hpf_on=1, hpf_freq=320, low_mid_freq=600, low_mid_gain=-2, high_shelf_freq=7000, high_shelf_gain=2.5))]
FX["Rhodes"][2] = (EQ, dict(hpf_on=1, hpf_freq=150, low_mid_freq=330, low_mid_gain=-4.5, high_mid_freq=2400, high_mid_gain=2))
FX["Bass"][2] = (EQ, dict(low_mid_freq=300, low_mid_gain=-3.5, mid_freq=900, mid_gain=1.5, lpf_on=1, lpf_freq=4200))
FX["Piano"] = [(EQ, dict(hpf_on=1, hpf_freq=150, low_mid_freq=320, low_mid_gain=-3.5, high_mid_freq=2600, high_mid_gain=2, high_shelf_freq=9000, high_shelf_gain=2))]
FX["Guitar"][1] = (EQ, dict(hpf_on=1, hpf_freq=260, low_mid_freq=420, low_mid_gain=-3, mid_freq=1800, mid_gain=3, lpf_on=1, lpf_freq=8500))
FX["Strings"] = [(EQ, dict(hpf_on=1, hpf_freq=190, low_mid_freq=380, low_mid_gain=-3.5, high_shelf_freq=8000, high_shelf_gain=1))]
FX["Snare"][0] = (EQ, dict(hpf_on=1, hpf_freq=120, low_mid_freq=400, low_mid_gain=-3, high_shelf_freq=6500, high_shelf_gain=4))
FX["LeadVox"][0] = (EQ, dict(hpf_on=1, hpf_freq=90, low_shelf_freq=160, low_shelf_gain=1, low_mid_freq=380, low_mid_gain=-4.5, high_mid_freq=3000, high_mid_gain=4.5, high_shelf_freq=7000, high_shelf_gain=5.5))
FX["GangVox"][0] = (EQ, dict(hpf_on=1, hpf_freq=190, low_mid_freq=420, low_mid_gain=-5, high_mid_freq=2800, high_mid_gain=4, high_shelf_freq=8000, high_shelf_gain=3))
FX["Choir"] = [(EQ, dict(hpf_on=1, hpf_freq=260, low_mid_freq=420, low_mid_gain=-4, high_shelf_freq=6000, high_shelf_gain=2.5))]
SL = "abcdefghij"
for t, chain in FX.items():
    for i, (pl, pr) in enumerate(chain):
        c("mix.insert", track=t, slot=SL[i], plugin=pl, params=pr)

SEND = [("Snare", "Room", -12), ("Kick", "Room", -20), ("Hats", "Room", -22), ("Tabla", "Room", -9), ("Dhol", "Room", -10), ("Claps", "Room", -6), ("Crowd", "Room", -6),
        ("Rhodes", "Plate", -16), ("Piano", "Plate", -14), ("Guitar", "Room", -18), ("Strings", "Plate", -6), ("Trumpet", "Plate", -12), ("Tenor", "Plate", -12),
        ("Trombone", "Plate", -12), ("Sarangi", "Plate", -6), ("Sarangi", "Echo", -14), ("LeadVox", "Plate", -18), ("LeadVox", "Echo", -20), ("GangVox", "Plate", -8),
        ("Choir", "Plate", -8), ("Tone", "Plate", -4), ("Applause", "Plate", -14)]
SEND += [("Bansuri", "Plate", -8), ("Bansuri", "Echo", -15)]
for t, b, db in SEND:
    c("mix.send", track=t, bus=b, level_db=db)

exec(open("levels.py").read())
for t, db in VOL.items():
    c("mix.volume", tracks=[t], db=db)
PAN = {"Kick": (-.04, .04), "Snare": (-.06, .06), "Hats": (.1, .4), "Tabla": (-.45, -.15), "Dhol": (.05, .4), "Bass": (-.03, .03), "Rhodes": (-.45, .35), "Piano": (-.35, .55),
       "Guitar": (-.8, -.3), "Strings": (-1, 1), "Trumpet": (0, .35), "Tenor": (-.45, -.1), "Trombone": (.15, .55), "Sarangi": (.1, .4), "LeadVox": (0, 0), "Hum": (-.1, .1), "Tone": (0, 0),
       "Choir": (-.9, .9), "Crowd": (-1, 1), "Applause": (-1, 1)}
PAN["Bansuri"] = (-.3, .05)
for t, (a, b) in PAN.items():
    c("mix.pan", tracks=[t], pan=a, index=0)
    c("mix.pan", tracks=[t], pan=b, index=1)
c("track.new", kind="master", format="stereo", name="Master 1")
c("mix.insert", track="Master 1", slot="a", plugin=EQ, params=dict(low_mid_freq=330, low_mid_gain=-2, low_mid_q=.8, high_shelf_freq=10000, high_shelf_gain=2.5))
c("mix.insert", track="Master 1", slot="b", plugin=SA, params=dict(drive=2.5, tone=15000, mix=35))
c("mix.insert", track="Master 1", slot="c", plugin="maximizer", params=MAX)

for n, a, in [(s, SEC[s][0]) for s, _ in SECTIONS]:
    c("markers.add", name=n, at=S_(B(a)))
c("markers.add", name="Chorus pass 2", at=S_(B(SEC["Chorus"][0] + 8)))
for nm, beat in (("Stop", B(SEC["Verse"][1] - 1, 8)), ("Hard Cut", CUT), ("System Tone", TONE)):
    c("markers.add", name=nm, at=S_(beat))

def curve(track, pts, ref=0.0):
    """pts: (bar, dB). Straight lines between them."""
    for bar, db in pts:
        c("automation.set_point", track=track, param="volume", at=S_(bar * 4), value=db + ref)


exec(open("rides.py").read())
AUX = ["Room Return", "Plate Return", "Echo Return"]


def kill(track, a, b, level):
    c("automation.set_point", track=track, param="volume", at=a - 96, value=level)
    c("automation.set_point", track=track, param="volume", at=a, value=-144)
    c("automation.set_point", track=track, param="volume", at=b, value=-144)
    c("automation.set_point", track=track, param="volume", at=b + 96, value=level)


for beat_a, beat_b, total in SILENCE:
    a, b = S_(beat_a), S_(beat_b)
    for t in AUX:
        kill(t, a, b, VOL[t])
    if total:
        kill("Master 1", a, b, 0)
for t in AUX:
    kill(t, S_(CUT), S_(TONE) - 4800, VOL[t])
# After the hard cut nothing plays but the tone, so the master stays open only for it.
kill("Master 1", S_(CUT) + 48, S_(TONE) - 480, 0)
open(f"{OUT}/build.script", "w").write("\n".join(L) + "\n")
print(len(L), "lines")
