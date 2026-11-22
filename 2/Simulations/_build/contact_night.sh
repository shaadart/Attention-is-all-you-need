#!/usr/bin/env bash
# A contact sheet of 00_the_night.html at given bars (fix prompt section 9): frames via AIAYN.renderAt + toDataURL, like render_night.sh.
#   2/Simulations/_build/contact_night.sh                      -> render/phase1/night_contact.jpg (+ one JPEG per frame in render/phase1/frames/)
#   BARS="21 23 27.5" OUT=render/x.jpg W=3840 H=2160 2/Simulations/_build/contact_night.sh
# A bar below 1 is read as seconds of the boot pre-roll (e.g. -3).
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
W="${W:-1920}"; H="${H:-1080}"; OUT="${OUT:-$HERE/render/phase1/night_contact.jpg}"; DIR="$(dirname "$OUT")/frames"
BARS="${BARS:--5 -0.6 1 2.6 5.5 7.6 8.95 9.0 9.12 11 14 16.5 18.25 19.5 20.8 21 22.5 25 27.6 28.6 29.0 30.5 32.4 33.5 35.6 36.8 38 41.2 45.5 48.04 50 51.05 51.6 53.7 54.0 54.02 58.6 61.5 63.5 65.5 66.05 67.5 69.5 71.95 72.4}"
mkdir -p "$DIR"; rm -f "$DIR"/*.jpg
agent-browser set viewport "$W" "$H" >/dev/null
agent-browser open "file://$HERE/00_the_night.html?capture&w=$W&h=$H" >/dev/null
agent-browser wait 3000 >/dev/null
for _ in $(seq 60); do [[ "$(agent-browser eval "typeof AIAYN.renderAt")" == *function* ]] && break; agent-browser wait 500 >/dev/null; done   # the page is ready once A.run has started (fonts, art, p5 lens, map)
k=0
for b in $BARS; do
  f=$(printf '%s/%02d_%s.jpg' "$DIR" "$k" "$b")
  agent-browser eval "(() => { const b = $b, t = b < 1 ? b : AIAYN.secAtBar(b); AIAYN.renderAt(t); return document.getElementById('c').toDataURL('image/jpeg', 0.9); })()" > "$DIR/f.txt"
  python3 -c "import base64,json,sys; s=json.load(open(sys.argv[1])); open(sys.argv[2],'wb').write(base64.b64decode(s.split(',',1)[1]))" "$DIR/f.txt" "$f"
  k=$((k + 1))
done
rm -f "$DIR/f.txt"
agent-browser eval "JSON.stringify({ fails: NIGHT.FAILS, guard: AIAYN.guardHits, missingArt: AIAYN.artMissing() })"
python3 - "$DIR" "$OUT" <<'EOF'
import sys, glob, os
from PIL import Image, ImageDraw, ImageFont
d, out = sys.argv[1], sys.argv[2]; files = sorted(glob.glob(os.path.join(d, "*.jpg"))); cols = 5; tw = 480
ims = [Image.open(f) for f in files]; th = round(tw * ims[0].height / ims[0].width); rows = -(-len(ims) // cols)
sheet = Image.new("RGB", (cols * tw, rows * (th + 22)), (24, 24, 28)); dr = ImageDraw.Draw(sheet)
try: font = ImageFont.load_default(size=14)
except TypeError: font = ImageFont.load_default()
for k, (f, im) in enumerate(zip(files, ims)):
    x, y = (k % cols) * tw, (k // cols) * (th + 22); sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, y))
    b = float(os.path.basename(f)[3:-4]); dr.text((x + 6, y + th + 3), (f"boot {b:+.1f} s" if b < 1 else f"bar {b}"), fill=(230, 230, 240), font=font)
sheet.save(out, quality=88); print("wrote", out, sheet.size)
EOF
