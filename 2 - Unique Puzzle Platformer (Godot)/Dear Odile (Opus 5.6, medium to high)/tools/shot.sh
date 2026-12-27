#!/bin/bash
# usage: tools/shot.sh "<args>" ["<args>" ...]    one windowed run per argument, in parallel; check first
cd "$(dirname "$0")/.."; G="${GODOT:-../../.godot-engine/godot.exe}"; [ -f "$G" ] || G=$(command -v godot)
O=$(tools/check.sh); echo "$O" | grep -q "bad=0" || { echo "$O"; exit 1; }
for a in "$@"; do timeout 20 "$G" --path . --resolution 1280x720 -- win=1 $a 2>&1 | grep -A2 -E "SCRIPT ERROR|SHADER ERROR|shader" | head -8 & done; wait
