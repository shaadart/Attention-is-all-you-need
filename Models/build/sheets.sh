#!/usr/bin/env bash
# One 1920x1080 contact sheet per track -> Models/previews/contact_T*.png. Usage: build/sheets.sh [T0 T1 T2 T3]
set -euo pipefail
cd "$(dirname "$0")/.."
TMP=previews/_cells; mkdir -p $TMP
M=Attention_Trilogy_Master.blend
ids() { python3 -c "import json;print(' '.join(a['id'] for a in json.load(open('_spec.json'))['assets'] if a['col']=='$1'))"; }
sheet() {  # name files...
  local name=$1; shift
  local args=()
  for f in "$@"; do l=$(basename "$f" .png); l=${l#_cell_}; l=${l#_shot_}; args+=( -label "$l" "$f" ); done
  magick montage "${args[@]}" -tile 5x3 -geometry 372x279+6+6 -background '#0c0d10' -fill '#d8d4c8' -font DejaVu-Sans-Mono -pointsize 12 miff:- \
    | magick - -resize 1920x1080 -background '#0c0d10' -gravity center -extent 1920x1080 previews/contact_$name.png
}
for t in "${@:-T0 T1 T2 T3}"; do for T in $t; do
  A=$(ids $T)
  blender -b $M -P build/render_bay.py -- --res 576 --spp 40 --out $TMP $A 2>&1 | grep -E "Error|Traceback" -A5 || true
  files=(); for a in $A; do files+=( $TMP/_cell_$a.png ); done
  case $T in
    T1) S=T1_Classroom; shots="";;
    T2) S=T2_OpsRoom; shots="";;
    T3) S=T3_Aftermath; shots="T3_CAM_PullBack@1 T3_CAM_PullBack@1900 T3_CAM_PullBack@3300 T3_CAM_PullBack@5395 T3_CAM_Typing T3_CAM_CozyRoom T3_CAM_YourChair T3_CAM_Sill T3_CAM_Handle";;
    *) S="";;
  esac
  if [ -n "$S" ]; then
    rm -f $TMP/_shot_${T}_*.png
    blender -b $M -P build/render_shots.py -- --res 576 --spp 48 --out $TMP $S $shots 2>&1 | grep -E "Error|Traceback" -A5 || true
    for f in $(ls $TMP/_shot_${T}_*.png | sort); do files+=( $f ); done
  fi
  sheet $T "${files[@]}"
done; done
