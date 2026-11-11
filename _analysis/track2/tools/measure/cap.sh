#!/bin/bash
# cap.sh <snapshot> <tag> <t0> <t1> src1 [src2 [src3]]  -> $SP/cap/<tag>_<n>.wav (stereo)
SP=/tmp/claude-1000/-home-shaad-Music-Attention-is-all-you-need/2bf70923-8094-4b8f-b40d-2d97892a2689/scratchpad
snap=$1; tag=$2; t0=$3; t1=$4; shift 4
A=$SP/T2/Track2_Ardour/interchange/Track2_Ardour/audiofiles
mkdir -p $SP/cap; rm -f "$A"/Take*_2[234]\ *
cd $SP/T2 && timeout 400 ardour9-lua $SP/tools/rec.lua $SP/T2/Track2_Ardour "$snap" $t0 $t1 "${SPEED:-10x Speed}" "$@" 2>&1 | grep -E "done at|assert|rror" 
i=0
for pre in "22 LEAD" "23 VOCAL" "24 CROWD"; do
  i=$((i+1)); [ $i -gt $# ] && break
  L=$(ls "$A"/Take*_"$pre"*%L.wav 2>/dev/null | head -1); R="${L%\%L.wav}%R.wav"
  [ -f "$L" ] && ffmpeg -v error -y -i "$L" -i "$R" -filter_complex "[0:a][1:a]join=inputs=2:channel_layout=stereo" -c:a pcm_f32le "$SP/cap/${tag}_$i.wav" && echo "ok $SP/cap/${tag}_$i.wav = ${!i}"
done
