"""Prints the crack and glitch edits from the summed instrument bus, exactly as post.py edits stems."""
import json
from song import *
ps = open("post.py").read()
ns = {}
exec(ps[:ps.index("for name in NAMES")], ns)
x = ns["rd"](f"{OUT}/tmp/inst_bus.wav")
N = ns["N"]
x = np.vstack([x, np.zeros((max(0, N - len(x)), 2))])[:N]
y = ns["crack"](ns["glitch"](x))
out = np.zeros_like(x)
S_ = lambda beat: int(float(T(beat)) * SR)
WIN = [(S_(CRACK_A), S_(CRACK_F))]
for beat, ln in ns["GL"]:
    a = S_(beat)
    Lg = S_(beat + ln) - a
    WIN.append((a + Lg, a + 3 * Lg))
for a, b in WIN:
    out[a:b] = y[a:b]
ns["wr"](f"{OUT}/stems/CrackPrint.wav", out)
print("bus rms dB", round(20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-12), 1), "print peak", round(float(np.abs(out).max()), 3),
      "print seconds", round(float((np.abs(out).max(axis=1) > 0).sum()) / SR, 2))
