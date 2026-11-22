#!/usr/bin/env bash
# Render 00_the_night.html to an MP4 animatic: 24 fps, the 3840x2160 (16:9) master, with the existing bounce muxed under it.
# Needs: agent-browser (headless Chromium), python3, ffmpeg.
#   2/Simulations/_build/render_night.sh            -> 2/Simulations/render/the_night_previz.mp4
#   W=1920 H=1080 2/Simulations/_build/render_night.sh   (draft)
#   W=1920 H=1080 FROM_BAR=21 TO_BAR=29 OUT=render/x.mp4 2/Simulations/_build/render_night.sh   (a clip, with its stretch of the bounce)
# The audio is 2/Track2_Ardour/export/session.wav (v7 bounce; same tempo map as v8). Nothing new is rendered from Ardour.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
REPO="$(cd "$HERE/../.." && pwd)"
FPS="${FPS:-24}"; W="${W:-3840}"; H="${H:-2160}"
FRAMES="${FRAMES:-$(mktemp -d)}"; OUT="${OUT:-$HERE/render/the_night_previz.mp4}"
WAV="$REPO/2/Track2_Ardour/export/session.wav"
mkdir -p "$FRAMES" "$(dirname "$OUT")"

agent-browser set viewport "$W" "$H" >/dev/null
agent-browser open "file://$HERE/00_the_night.html?capture&w=$W&h=$H" >/dev/null
agent-browser wait 2000 >/dev/null
for _ in $(seq 60); do [[ "$(agent-browser eval "typeof AIAYN.renderAt")" == *function* ]] && break; agent-browser wait 500 >/dev/null; done   # the page is ready once A.run has started (fonts, art, p5 lens, map)
# timeline: the cold open (NIGHT.PRE s, silent), the song to the cut at bar 72, then 5 s (E6 ring + silence)
if [[ -n "${FROM_BAR:-}" ]]; then read -r T0 T1 < <(agent-browser eval "[AIAYN.secAtBar($FROM_BAR), AIAYN.secAtBar(${TO_BAR:-72})].join(' ')" | tr -d '"')
else read -r T0 T1 < <(agent-browser eval "[-NIGHT.PRE, AIAYN.secAtBar(72) + 5].join(' ')" | tr -d '"'); fi
N=$(python3 -c "print(int(round(($T1 - ($T0)) * $FPS)))")
echo "rendering $N frames ($T0 .. $T1 s) at $FPS fps into $FRAMES"
for ((f = 0; f < N; f++)); do
  agent-browser eval "AIAYN.renderAt($T0 + $f / $FPS); document.getElementById('c').toDataURL('image/jpeg', 0.92)" > "$FRAMES/f.txt"
  python3 -c "import base64,json,sys; s=json.load(open(sys.argv[1])); open(sys.argv[2],'wb').write(base64.b64decode(s.split(',',1)[1]))" "$FRAMES/f.txt" "$(printf '%s/%05d.jpg' "$FRAMES" "$f")"
  (( f % 240 == 0 )) && echo "  frame $f / $N"
done
rm -f "$FRAMES/f.txt"
DELAY_MS=$(python3 -c "print(max(0, int(-($T0) * 1000)))"); SKIP=$(python3 -c "print(max(0.0, $T0))")
if [[ -f "$WAV" && "$SKIP" != "0.0" ]]; then
  ffmpeg -y -loglevel error -framerate "$FPS" -i "$FRAMES/%05d.jpg" -ss "$SKIP" -i "$WAV" -map 0:v -map 1:a \
    -c:v libx264 -pix_fmt yuv420p -crf 18 -c:a aac -b:a 192k -shortest "$OUT"
elif [[ -f "$WAV" ]]; then
  ffmpeg -y -loglevel error -framerate "$FPS" -i "$FRAMES/%05d.jpg" -i "$WAV" \
    -filter_complex "[1:a]adelay=${DELAY_MS}|${DELAY_MS},apad[a]" -map 0:v -map "[a]" \
    -c:v libx264 -pix_fmt yuv420p -crf 18 -c:a aac -b:a 192k -shortest "$OUT"
else
  ffmpeg -y -loglevel error -framerate "$FPS" -i "$FRAMES/%05d.jpg" -c:v libx264 -pix_fmt yuv420p -crf 18 "$OUT"
fi
echo "wrote $OUT"
