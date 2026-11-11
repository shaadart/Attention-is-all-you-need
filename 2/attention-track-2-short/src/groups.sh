#!/bin/bash
# Solo bounces with the limiter bypassed, one at a time (parallel runs exhaust memory).
D=/tmp/claude-1000/-home-shaad-temp-projects-soundcraft/c8138c6f-2fdc-46f4-93eb-4936d2be423e/scratchpad/t3
P=/home/shaad/Music/attention-track-2-short
mkdir -p $D/solo
run() {
  { cat "$P/build.script"; echo 'mix.insert_bypass {"track":"Master 1","slot":"c","value":true}'; echo "mix.solo {\"tracks\":$2,\"value\":true}"; } > $D/solo/$1.script
  soundcraft-cli script $D/solo/$1.script --bounce $D/solo/$1.wav > /dev/null 2>&1
}
for g in "drums:[\"Kick\",\"Snare\",\"Hats\",\"Tabla\",\"Dhol\",\"Drum Bus\"]" "bass:[\"Bass\"]" "keys:[\"Rhodes\",\"Piano\",\"Guitar\"]" "strings:[\"Strings\"]" \
         "horns:[\"Trumpet\",\"Tenor\",\"Trombone\",\"Horn Bus\"]" "melody:[\"Sarangi\",\"Bansuri\"]" "lead:[\"LeadVox\"]" "gang:[\"GangVox\",\"Choir\"]" "crowd:[\"Crowd\",\"Applause\",\"Claps\"]"; do
  run "${g%%:*}" "${g#*:}"
done
cd $D && python3 - <<'P'
from an_lib import *
secs = ["Intro", "Verse", "Chorus", "Bridge", "Build", "Final Chorus"]
print(f"{'group':8}" + "".join(s[:7].rjust(8) for s in secs) + "  | chorus: 120-500 .5-2k 2-6k 6k+")
for g in "drums bass keys strings horns melody lead gang crowd".split():
    x = rd(f"solo/{g}.wav").mean(axis=1)
    row = ""
    for s in secs:
        a, e = SEC[s]
        y = x[int(T(B(a)) * SR):int(T(B(e)) * SR)]
        row += f"{20*np.log10(np.sqrt((y**2).mean())+1e-9):8.1f}"
    a, e = SEC["Chorus"]
    y = x[int(T(B(a)) * SR):int(T(B(e)) * SR)]
    P_ = (np.abs(np.fft.rfft(y[:len(y) // 8192 * 8192].reshape(-1, 8192) * np.hanning(8192), axis=1)) ** 2).mean(axis=0)
    fq = np.fft.rfftfreq(8192, 1 / SR)
    print(f"{g:8}{row}  | " + " ".join(f"{10*np.log10(P_[(fq>=l)&(fq<h)].sum()+1e-9):5.0f}" for l, h in [(120, 500), (500, 2000), (2000, 6000), (6000, 18000)]))
P
rm -f $D/solo/*.wav
