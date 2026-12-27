#!/bin/bash
# usage: tools/hops.sh "L:h1,h2,.." ...   re-verify specific hops, one process each (J at once, default 12). TOP=1: only let go at the top
cd "$(dirname "$0")/.."; O=$(tools/check.sh); echo "$O" | grep -q "bad=0" || { echo "$O"; exit 1; }
for g in "$@"; do L=${g%%:*}; for h in $(echo ${g#*:} | tr ',' ' '); do
 while [ $(jobs -rp | wc -l) -ge ${J:-12} ]; do wait -n; done
 timeout ${T:-60} "${GODOT:-godot}" --path . --headless --audio-driver Dummy --fixed-fps 120 res://swarm.tscn -- level=$L hop=$h n=${N:-120} top=${TOP:-0} 2>&1 | grep -E "^L[0-9]|SCRIPT ERROR" | cut -c1-190 &
done; done; wait
