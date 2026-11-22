#!/usr/bin/env bash
# E14 · compression test. Encode 30 s of chorus 1 and the lift at roughly YouTube rates (1080p ~8 Mb/s, 2160p ~40 Mb/s;
# libx264 and libvpx-vp9), then measure what the encode did to them: SSIM, and the banding proxy (how many distinct
# levels survive in the darkest gradients) on a frame from each.
#   2/Simulations/_build/compression_test.sh render/the_night_draft.mp4 [out_dir]
set -euo pipefail
IN="$1"; OUT="${2:-$(dirname "$IN")/compression}"; mkdir -p "$OUT"
H=$(ffprobe -v error -select_streams v:0 -show_entries stream=height -of default=nw=1:nk=1 "$IN" | head -1); RATE=$([ "$H" -ge 2000 ] && echo 40M || echo 8M)
S0=$(python3 -c "print(6 + 20 * 4 * 60 / 128)")                          # bar 21 on the render clock (6 s pre-roll)
S1=$(python3 -c "print(6 + 44 * 4 * 60 / 128)")                          # bar 45
for seg in chorus1:$S0 lift:$S1; do name=${seg%%:*}; ss=${seg#*:}
  ffmpeg -y -loglevel error -ss "$ss" -t 15 -i "$IN" -an -c:v ffv1 "$OUT/${name}_src.mkv"
  ffmpeg -y -loglevel error -i "$OUT/${name}_src.mkv" -c:v libx264 -b:v $RATE -maxrate $RATE -bufsize $RATE -pix_fmt yuv420p "$OUT/${name}_x264.mp4"
  ffmpeg -y -loglevel error -i "$OUT/${name}_src.mkv" -c:v libvpx-vp9 -b:v $RATE -deadline good -cpu-used 4 -row-mt 1 -pix_fmt yuv420p "$OUT/${name}_vp9.webm"
  for enc in x264.mp4 vp9.webm; do
    ssim=$(ffmpeg -i "$OUT/${name}_${enc}" -i "$OUT/${name}_src.mkv" -lavfi ssim -f null - 2>&1 | grep -o "All:[0-9.]*" | tail -1)
    ffmpeg -y -loglevel error -ss 7 -i "$OUT/${name}_${enc}" -frames:v 1 "$OUT/${name}_${enc%%.*}.png"
    levels=$(python3 -c "
from PIL import Image; import numpy as np, sys
a=np.asarray(Image.open(sys.argv[1]).convert('L')).astype(int); d=a[a<70]
print(len(np.unique(d)), 'levels below 70/255 over', d.size, 'px')" "$OUT/${name}_${enc%%.*}.png")
    echo "  $name $enc @ $RATE: SSIM $ssim · $levels"
  done
done
echo "wrote $OUT"
