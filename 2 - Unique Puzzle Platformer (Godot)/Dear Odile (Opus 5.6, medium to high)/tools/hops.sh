#!/bin/bash
# usage: tools/hops.sh "L:h1,h2,.." ...   re-verify specific hops, one process each (max ~12 at once)
cd "$(dirname "$0")/.."; G="${GODOT:-../../.godot-engine/godot.exe}"; [ -f "$G" ] || G=$(command -v godot)
O=$(tools/check.sh); echo "$O" | grep -q "bad=0" || { echo "$O"; exit 1; }
for g in "$@"; do L=${g%%:*}; for h in $(echo ${g#*:} | tr ',' ' '); do
 while [ $(jobs -rp | wc -l) -ge 12 ]; do wait -n; done
 timeout ${T:-60} "$G" --path . --headless --fixed-fps 120 res://swarm.tscn -- level=$L hop=$h n=${N:-120} 2>&1 | grep -E "^L[0-9]|SCRIPT ERROR" | cut -c1-190 &
done; done; wait
