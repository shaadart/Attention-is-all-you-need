#!/usr/bin/env bash
# Clean rebuild of Models/Attention_Trilogy_Master.blend. Usage: build/run_all.sh [first_group]
set -euo pipefail
cd "$(dirname "$0")/.."
B="blender -b --factory-startup"
rm -f Attention_Trilogy_Master.blend1
$B -P build/g0_robot.py 2>&1 | grep -E "BUILT|ROBOT|Error|Traceback" -A6 || true
for g in g1_hand g2_t0props g3_t1 g4_t2 g5_t3 g6_stage; do
  [ -f build/$g.py ] || continue
  $B Attention_Trilogy_Master.blend -P build/$g.py 2>&1 | grep -E "BUILT|HAND|STAGE|Error|Traceback" -A8 || true
done
rm -f Attention_Trilogy_Master.blend1
