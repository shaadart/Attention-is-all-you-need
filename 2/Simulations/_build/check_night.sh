#!/usr/bin/env bash
# Run the automatic checks of fix prompt section 9 on 00_the_night.html (headless, small frames). Prints a JSON report.
#   2/Simulations/_build/check_night.sh            -> render/check_night.json
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"; OUT="${OUT:-$HERE/render/check_night.json}"
agent-browser set viewport 640 360 >/dev/null
agent-browser open "file://$HERE/00_the_night.html?capture&w=640&h=360" >/dev/null
agent-browser wait 3000 >/dev/null
for _ in $(seq 60); do [[ "$(agent-browser eval "typeof AIAYN.renderAt")" == *function* ]] && break; agent-browser wait 500 >/dev/null; done   # the page is ready once A.run has started (fonts, art, p5 lens, map)
agent-browser eval "$(cat "$HERE/_build/check_night.js")" >/dev/null
for p in guard:0 guard:1 guard:2 guard:3 guard:4 guard:5 guard:6 guard:7 guard:8 guard:9 light1 light2 blink furnace softmax format tiles slide centre:0 centre:1 centre:2 centre:3 centre:4 centre:5 dream; do agent-browser eval "AIAYN_CHECK.part('$p')"; done
agent-browser eval "AIAYN_CHECK.report()" | python3 -c "import json,sys; d=json.loads(json.load(sys.stdin)); open(sys.argv[1],'w').write(json.dumps(d,indent=1)); print(json.dumps({k:(v.get('pass') if isinstance(v,dict) and 'pass' in v else v) for k,v in d.items()},indent=1))" "$OUT"
echo "wrote $OUT"
