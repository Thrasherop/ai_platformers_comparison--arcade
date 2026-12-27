#!/bin/bash
# usage: tools/human.sh "L:h1,h2" ...   a plain deliberate player: which fall depths get across? prints the routes
cd "$(dirname "$0")/.."
for g in "$@"; do L=${g%%:*}; for h in $(echo ${g#*:} | tr ',' ' '); do
 while [ $(jobs -rp | wc -l) -ge ${J:-6} ]; do wait -n; done
 { timeout 90 "${GODOT:-godot}" --path . --headless --audio-driver Dummy --fixed-fps 120 res://tools/human.tscn -- level=$L hop=$h 2>&1 | grep -vE "^Godot|^$" | cut -c1-200 > "$TEMP/human_${L}_$h.txt"; cat "$TEMP/human_${L}_$h.txt"; } &
done; done; wait
