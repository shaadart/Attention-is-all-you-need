"""Clears the stored parameter values of hosted (VST3/CLAP) instruments in a SoundCraft session.

`mix.instrument` stores every parameter of a hosted plugin, and sfizz and JUCE plugins expose MIDI
controllers as parameters that it stores at 0. The engine pushes stored values into the plugin, so
CC7/CC11 = 0 silences the instrument whenever an instance starts after the clip's own CC messages
have played. With no stored values, the plugin keeps the values its state and SFZ give it.
"""
import json, sys
p = sys.argv[1]
s = json.load(open(p))
n = 0
for t in s["tracks"]:
    ins = t.get("instrument")
    if ins and str(ins.get("plugin", "")).startswith(("vst3:", "clap:")) and ins.get("params"):
        ins["params"] = {}
        n += 1
json.dump(s, open(p, "w"), indent=1)
print("cleared stored parameters on", n, "instrument tracks")
