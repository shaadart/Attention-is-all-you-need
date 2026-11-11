"""Renders each MIDI part through sfizz in SoundCraft and compares it with the fluidsynth original."""
import json, subprocess, sys, os
from song import *
from sfizzstate import sfizz_state
from make_smf import PARTS
from an_lib import rd

SFZ = {"Bass": "bass", "Rhodes": "rhodes", "Piano": "piano", "Guitar": "guitar-clean", "Guitar Mutes": "guitar-mute", "Strings": "strings",
       "Trumpet": "trumpet", "Tenor": "tenor-sax", "Trombone": "trombone", "Sarangi": "sarangi-fiddle", "Bansuri": "bansuri-flute", "Choir": "choir"}
SFIZZ = "vst3:E8FAB71815ED46E38B5983101E12993F"
TMP = f"{OUT}/tmp"
os.makedirs(TMP, exist_ok=True)
gain = json.load(open("gains.json")) if os.path.exists("gains.json") else {}
only = sys.argv[1:] or [p[0] for p in PARTS]
L = []
c = lambda i, **p: L.append(i + " " + json.dumps(p))
for k, (name, stem, ch, prog) in enumerate(PARTS):
    c("file.import_midi", path=f"{OUT}/midi/parts/{name}.mid", tempo_map=(k == 0))
    c("mix.instrument", track=name, plugin=SFIZZ)
    c("mix.insert_state", track=name, slot="instrument", state=sfizz_state(f"{OUT}/sfz/{SFZ[name]}/{SFZ[name]}.sfz", volume_db=gain.get(name, 0.0)))
groups = [["Guitar", "Guitar Mutes"] if n == "Guitar" else [n] for n in only if n != "Guitar Mutes"]
for g in groups:
    c("mix.clear_solos")
    c("mix.solo", tracks=g, value=True)
    c("file.bounce_mix", path=f"{TMP}/v_{g[0].replace(' ', '_')}.wav", normalize=False, dither=False)
open(f"{TMP}/validate.script", "w").write("\n".join(L) + "\n")
r = subprocess.run(["soundcraft-cli", "script", f"{TMP}/validate.script"], capture_output=True, text=True)
if r.returncode:
    print(r.stdout[-600:], r.stderr[-600:])
    sys.exit(1)
STEM = {p[0]: p[1] for p in PARTS}
res = {}
print(f"{'part':9}{'dRMS':>7}{'envcorr':>8}{'lag ms':>7}   band diffs dB (<250, 250-1k, 1k-4k, 4k+)   section dRMS")
for g in groups:
    a = rd(f"{OUT}/raw/{STEM[g[0]]}.wav").mean(axis=1) * 1.0
    b = rd(f"{TMP}/v_{g[0].replace(' ', '_')}.wav").mean(axis=1)
    n = min(len(a), len(b))
    a, b = a[:n], b[:n]
    ra, rb = np.sqrt((a ** 2).mean()), np.sqrt((b ** 2).mean())
    d = 20 * np.log10(rb / ra)
    hop = 4800
    ea = 20 * np.log10(np.sqrt((a[:n // hop * hop].reshape(-1, hop) ** 2).mean(axis=1)) + 1e-7)
    eb = 20 * np.log10(np.sqrt((b[:n // hop * hop].reshape(-1, hop) ** 2).mean(axis=1)) + 1e-7)
    act = ea > ea.max() - 40
    cor = float(np.corrcoef(ea[act], eb[act])[0, 1])
    # alignment from the fine envelope
    h2 = 240
    fa = np.sqrt((a[:n // h2 * h2].reshape(-1, h2) ** 2).mean(axis=1)); fb = np.sqrt((b[:n // h2 * h2].reshape(-1, h2) ** 2).mean(axis=1))
    xc = [np.dot(fa[20:-20], np.roll(fb, s)[20:-20]) for s in range(-10, 11)]
    lag = (int(np.argmax(xc)) - 10) * 5
    def bands(x):
        P = (np.abs(np.fft.rfft(x[:len(x) // 8192 * 8192].reshape(-1, 8192) * np.hanning(8192), axis=1)) ** 2).sum(axis=0)
        fq = np.fft.rfftfreq(8192, 1 / SR)
        return np.array([P[(fq >= l) & (fq < h)].sum() for l, h in [(20, 250), (250, 1000), (1000, 4000), (4000, 20000)]])
    bd = 10 * np.log10(bands(b) / bands(a) + 1e-12) - d
    sec = []
    for s_ in ("Verse", "Chorus", "Bridge", "Build", "Final Chorus"):
        x0, x1 = int(T(B(SEC[s_][0])) * SR), int(T(B(SEC[s_][1])) * SR)
        p, q = np.sqrt((a[x0:x1] ** 2).mean()), np.sqrt((b[x0:x1] ** 2).mean())
        sec.append("  -  " if p < 1e-5 else f"{20*np.log10((q+1e-9)/p):5.1f}")
    res[g[0]] = d
    print(f"{g[0]:9}{d:7.2f}{cor:8.3f}{lag:7d}   " + " ".join(f"{v:6.1f}" for v in bd) + "     " + " ".join(sec))
json.dump(res, open("last_diffs.json", "w"))
