#!/usr/bin/env bash
# Phase 8 · six vertical 9:16 loops cut from a render of the Night (centre-third rule: no reframing, just the centre column).
#   2/Simulations/_build/loops_916.sh render/the_night_master.mp4 [out_dir]
# Times are on the render's clock: the render starts 6 s before bar 1 (the boot pre-roll), 128 BPM until bar 51.
set -euo pipefail
IN="$1"; OUT="${2:-$(dirname "$IN")/loops_916}"; mkdir -p "$OUT"
bar() { python3 -c "print(6 + ($1 - 1) * 4 * 60 / 128)"; }                      # bars 1-50 only (constant tempo)
H=$(ffprobe -v error -select_streams v:0 -show_entries stream=height -of default=nw=1:nk=1 "$IN" | head -1); CW=$(( H * 9 / 16 / 2 * 2 ))
cut() { local name="$1" b0="$2" b1="$3"; local s0 s1; s0=$(bar "$b0"); s1=$(bar "$b1")
  ffmpeg -y -loglevel error -ss "$s0" -to "$s1" -i "$IN" -vf "crop=${CW}:${H}:(iw-${CW})/2:0,scale=-2:1920:flags=lanczos" -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a aac -b:a 192k "$OUT/$name.mp4"
  echo "  $name: bars $b0-$b1"; }
cut 01_kaleidoscope 21 23
cut 02_furnace_flare 28.75 30
cut 03_the_stem 45 47
cut 04_tightly 35 36
# bars 63-72 sit after the tempo map's first change: take them from the session's own clock
t() { python3 -c "
T=[[0,128],[200,122],[208,125],[216,128],[220,126],[221,122],[222,118],[223,113],[224,128],[264,127],[265,125.17],[266,122.8],[267,120],[268,116.82],[269,113.3],[270,109.48],[271,105.37],[272,101],[273,96.38],[274,91.52],[275,86.43],[276,81.13],[277,75.62],[278,69.91],[279,64]]
q=($1-1)*4; s=0
for i,(qq,b) in enumerate(T):
  q1=T[i+1][0] if i+1<len(T) else 1e9
  if q<q1: print(6+s+(q-qq)*60/b); break
  s+=(q1-qq)*60/b"; }
cutt() { local name="$1" s0 s1; s0=$(t "$2"); s1=$(t "$3")
  ffmpeg -y -loglevel error -ss "$s0" -to "$s1" -i "$IN" -vf "crop=${CW}:${H}:(iw-${CW})/2:0,scale=-2:1920:flags=lanczos" -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a aac -b:a 192k "$OUT/$name.mp4"
  echo "  $name: bars $2-$3"; }
cutt 05_captcha 65.5 66.75
cutt 06_square_to_cursor 71 72.6
echo "wrote $OUT"
